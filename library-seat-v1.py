from pathlib import Path
import base64
from urllib.parse import urljoin
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import ddddocr as docr


# 下载验证码图片
def download_captcha(page) -> Path:
    img = page.locator(".captcha-wrap img").first
    src = img.get_attribute("src")
    if not src:
        raise RuntimeError("Failed to find captcha image src")

    if src.startswith("data:"):
        _, payload = src.split(",", 1)
        if ";base64" in src:
            data = base64.b64decode(payload)
        else:
            data = payload.encode("utf-8")
    else:
        src = urljoin(page.url, src)
        data = page.request.get(src).body()

    captcha_path = Path("captcha.png")
    captcha_path.write_bytes(data)
    return captcha_path


# 识别验证码
def classification(image_path: Path | str) -> str:
    ocr = docr.DdddOcr()
    img_bytes = Path(image_path).read_bytes()
    result = ocr.classification(img_bytes)
    return str(result)


def login(page, username: str, password: str):
    print("[1/5] 使用现有浏览器页面...")
    print("[2/5] 打开登录页...")
    page.goto("http://222.26.125.253/libseat/#/login")

    print("[3/5] 下载并识别验证码...")
    captcha_path = download_captcha(page)

    print("[4/5] 填写账号密码并提交...")
    page.locator('input[placeholder="请输入账号"]').fill(username)
    page.locator('input[placeholder="请输入密码"]').fill(password)
    captcha_result = classification(captcha_path)
    page.locator('input[placeholder="请输入验证码"]').fill(captcha_result)
    page.get_by_role("button", name="登录").click()

    # 等待页面状态变化
    try:
        page.wait_for_load_state("networkidle", timeout=8000)
    except Exception:
        pass

    page.screenshot(path="login_result.png", full_page=True)

    # 粗略判断：若 URL 不再是登录页，通常表示已登录成功
    if "#/login" not in page.url:
        print("[5/5] 登录成功：已跳转到登录页之外")
    else:
        print("[5/5] 可能登录失败：仍在登录页，请查看 login_result.png 或页面提示")


# 统一预约时间配置（此处可替换时间）
START_TIME = "19:00"
END_TIME = "22:00"

# 选择馆和房间，进入座位选择界面
def select_room(page) -> bool:
    try:
        # 两个场馆地点选择框
        place_inputs = page.locator('input[placeholder="请选择场馆地点"]')
        place_inputs.nth(0).click()
        page.locator('.el-select-dropdown__item:has-text("崇山校区图书馆")').last.click()

        place_inputs.nth(1).click()
        page.locator('.el-select-dropdown__item:has-text("3楼层")').last.click()

        room = page.locator('.room-name:has-text("三楼智慧研修空间")').first
        room.wait_for(state="visible", timeout=8000)
        room.click()

        page.locator(".seat-info .seat-desk").first.wait_for(state="visible", timeout=8000)
        return True

    except PlaywrightTimeoutError as e:
        print("timeout:", e)
        return False
    except Exception as e:
        print("error:", e)
        return False

    
# 关闭预约时间选择弹窗（如果存在）
def close_time_dialog(page):
    try:
        reserve_box = page.locator(".reserve-box")
        reserve_box.wait_for(state="visible", timeout=1500)
        reserve_box.locator(".close-icon").click()
        reserve_box.wait_for(state="hidden", timeout=3000)
    except Exception:
        pass

# 尝试为指定座位选择预约时间，成功返回 True，失败（时间不可选或其他问题）返回 False
def try_select_time_for_seat(page, seat_locator, start_time=START_TIME, end_time=END_TIME):
    seat_locator.click()

    reserve_box = page.locator(".reserve-box")
    reserve_box.wait_for(state="visible", timeout=3000)

    start_area = reserve_box.locator(".time-box .times").nth(0)
    end_area = reserve_box.locator(".time-box .times").nth(1)

    start_option = start_area.locator(f'label:has-text("{start_time}")')
    if start_option.count() == 0:
        close_time_dialog(page)
        return False

    start_option.first.click()

    end_option = end_area.locator(f'label:has-text("{end_time}")')
    try:
        end_option.first.wait_for(state="visible", timeout=2000)
    except PlaywrightTimeoutError:
        close_time_dialog(page)
        return False

    if end_option.count() == 0:
        close_time_dialog(page)
        return False

    end_option.first.click()
    return True

# 遍历座位列表，尝试为每个座位选择预约时间，找到第一个成功的座位并返回其编号，如果没有找到则返回 None
def find_seat_for_time_range(page, start_time=START_TIME, end_time=END_TIME):
    seats = page.locator(".seat-info .seat-desk")
    count = seats.count()

    for i in range(count):
        seat = seats.nth(i)

        try:
            seat_no = seat.locator(".seat-name").inner_text().strip()
        except Exception:
            seat_no = f"第{i+1}个座位"

        try:
            print(f"尝试座位: {seat_no}")
            if try_select_time_for_seat(page, seat, start_time, end_time):
                print(f"找到座位: {seat_no}")
                return seat_no
        except Exception as e:
            print(f"座位 {seat_no} 失败: {e}")
            close_time_dialog(page)

    return None

# 主流程
with sync_playwright() as p:
    browser = p.chromium.launch(headless=False, slow_mo=200)
    page = browser.new_page()

    login(page, username="xxxxxxxxxxx", password="xxxxxx")   # 替换为你的账号密码

    if not select_room(page):
        print("选馆或选房间失败，请检查页面加载状态或选择器")
        page.screenshot(path="select_room_error.png", full_page=True)
        browser.close()
        raise SystemExit(1)

    seat_no = find_seat_for_time_range(page, START_TIME, END_TIME)

    if seat_no:
        print(f"已选中座位 {seat_no}，时间段 {START_TIME}-{END_TIME}")
        page.locator(".reserve-box .submit-btn").click()
    else:
        print(f"没找到 {START_TIME} 到 {END_TIME} 的可用座位")

    page.wait_for_timeout(5000)
    browser.close()
