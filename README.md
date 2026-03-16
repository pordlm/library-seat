#  LNU Library Seat Reservation Script

## 简介

使用 Python 编写的某学校图书馆座位自动预约脚本。
通过 Playwright 自动操作网页，登录系统、识别验证码、进入指定房间，并尝试寻找指定时间段可用的座位进行预约。

## Release Notes

### Alphav3.0
- 新增 Windows 安装程序
- OCR 模块改为可选安装
- 自动检测 Edge / Chrome 浏览器
- GUI 稳定性提升
- 自动创建 Python venv 运行环境

## 功能（v1）

1. 自动打开登录页面

2. 自动下载并识别验证码

3. 自动填写账号和密码

4. 自动进入指定场馆和房间

5. 遍历座位并查找可预约时间段

6. 找到可用座位后自动提交预约

## 依赖

项目依赖以下 Python 库：

1. playwright
2. ddddocr

## 安装

### v1安装
1. 安装 Python 3.9 或更高版本
2. 安装依赖

```bash
pip install -r requirements.txt
```

1. 安装 Playwright 浏览器

```bash
playwright install
```
### Windows 安装

1. 下载 Release 中的 `LibrarySeatInstaller.exe`
2. 双击安装
3. 选择是否安装 OCR 模块
4. 安装完成后桌面会出现启动图标

## 运行（v1）

```bash
python v1.py
```

## 文件结构

```
library-seat-v1.py              主脚本
requirements.txt   Python依赖
README.md          项目说明
```

## 注意

脚本中的账号和密码，以及预约时间的更改，请在代码中自行填写。
