"""
功能：
随机（指定）下载一篇公众号文章，
验证文章页面是否能够正常访问，并测试正文解析是否正确。

用途：
在批量下载全部文章之前，
先确认解析逻辑正确，避免下载上千篇之后才发现代码有问题。
"""

# JSON 文件解析
import json

# Playwright 浏览器自动化
from playwright.sync_api import sync_playwright


# ==============================
# 配置
# ==============================

# 保存所有文章 URL 的 JSON 文件。
JSON_FILE = "data/urls/all_articles.json"


# ==============================
# 读取文章列表
# ==============================

# 打开之前导出的文章 URL 文件。
with open(JSON_FILE, "r", encoding="utf-8") as f:
    articles = json.load(f)

# 选择要测试的文章。
#
# 可以修改数字测试不同文章，例如：
# articles[0]
# articles[100]
# articles[500]
# articles[1000]
article = articles[1000]


# 输出准备下载的文章信息。
print("标题：", article["title"])
print("URL：", article["url"])


# ==============================
# 启动浏览器
# ==============================

with sync_playwright() as p:

    # 启动 Chromium 浏览器。
    #
    # headless=False
    # 可以看到浏览器实际打开页面，
    # 方便调试页面解析过程。
    browser = p.chromium.launch(
        headless=False
    )

    # 新建一个标签页。
    page = browser.new_page()


    # ==============================
    # 打开公众号文章
    # ==============================

    page.goto(
        article["url"],

        # 等待页面网络请求全部完成，
        # 避免正文尚未加载完成。
        wait_until="networkidle",

        # 最长等待60秒。
        timeout=60000
    )


    # ==============================
    # 获取文章标题
    # ==============================

    # 微信公众号文章标题所在元素：
    #
    # <h1 id="activity-name">
    #
    title = page.locator("#activity-name").inner_text()


    # ==============================
    # 获取发布时间
    # ==============================

    # 发布时间对应：
    #
    # <em id="publish_time">
    #
    publish_time = page.locator(
        "#publish_time"
    ).inner_text()

    # 另一种获取发布时间的方法（备用）。
    # 保留作为参考。
    #
    #publish_time = page.locator(
    #".rich_media_meta.rich_media_meta_text"
    #).first.inner_text()


    # 输出解析结果。
    print("\n实际标题：")
    print(title)

    print("\n发布时间：")
    print(publish_time)


    # ==============================
    # 获取正文内容
    # ==============================

    # 微信公众号正文对应：
    #
    # <div id="js_content">
    #
    content = page.locator(
        "#js_content"
    ).inner_text()


    # 只打印前1000个字符，
    # 避免终端输出过长。
    print("\n正文前1000字符：\n")
    print(content[:1000])


    # 关闭浏览器。
    browser.close()