"""
功能：
启动 Chrome 浏览器并复用已有用户数据，
登录微信公众号后台，保存登录状态。

用途：
第一次使用项目时运行一次。
登录成功后，后续脚本即可直接复用登录状态，无需再次扫码。
"""

# Playwright：浏览器自动化库
from playwright.sync_api import sync_playwright


# ==============================
# 配置
# ==============================

# Chrome 用户数据目录。
# 登录状态（Cookie、LocalStorage 等）都会保存在这里。
PROFILE_DIR = "/xxx/xxx/xxx/mp_profile"


# ==============================
# 启动 Playwright
# ==============================

with sync_playwright() as p:

    # 启动 Chromium 浏览器。
    #
    # launch_persistent_context 会使用指定目录作为浏览器配置目录，
    # 从而保存登录状态。
    #
    # headless=False 表示显示浏览器窗口，
    # 因为第一次需要扫码登录。
    context = p.chromium.launch_persistent_context(
        PROFILE_DIR,
        headless=False
    )

    # 新建一个浏览器标签页。
    page = context.new_page()

    # 打开微信公众号后台登录页面。
    page.goto("https://mp.weixin.qq.com/")

    # 提示用户扫码登录。
    print("请扫码登录")

    # 程序暂停，等待用户完成登录。
    # 登录成功后按回车继续。
    input("进入公众号后台后按回车...")

    # 关闭浏览器。
    #
    # 登录信息已经保存在 PROFILE_DIR 中，
    # 后续脚本可以直接复用，无需再次扫码。
    context.close()