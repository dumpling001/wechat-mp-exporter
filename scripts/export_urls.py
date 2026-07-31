"""
功能：
导出公众号后台所有已发表文章的标题和公开 URL。

实现思路：
1. 登录公众号后台（复用 Chrome 用户数据）
2. 逐页访问发表记录页面
3. 从 HTML 中提取 publish_page 变量
4. 解析其中的 publish_info
5. 提取 title 和 content_url
6. 保存为 JSON 文件
"""

# Playwright：浏览器自动化库
from playwright.sync_api import sync_playwright

# 正则表达式
import re

# JSON 解析
import json

# HTML 转义字符处理（例如 &quot; -> "）
import html

# 操作文件夹
import os


# ==============================
# 配置
# ==============================

# Chrome 用户数据目录
# 使用已经登录公众号后台的浏览器数据，
# 这样脚本运行时无需再次扫码登录。
PROFILE_DIR = "/xxx/xxx/xxx/mp_profile"

# 公众号后台 token
TOKEN = "xxxxxxxxx"


# ==============================
# 创建输出目录
# ==============================

# 如果 data/urls 不存在，则自动创建。
os.makedirs("data/urls", exist_ok=True)


# ==============================
# 保存全部文章
# ==============================

# 最终所有文章都会放进这个列表。
all_articles = []


# ==============================
# 启动 Playwright
# ==============================

with sync_playwright() as p:

    # 启动 Chromium 浏览器
    # launch_persistent_context 会复用 PROFILE_DIR 中保存的登录状态。
    context = p.chromium.launch_persistent_context(
        PROFILE_DIR,
        headless=True
    )

    # 新建一个浏览器标签页
    page = context.new_page()


    # ==============================
    # 分页参数
    # ==============================

    # begin：
    # 第几条开始获取。
    # begin=0   第一页
    # begin=10  第二页
    # begin=20  第三页……
    begin = 0

    # 每页数量。
    # 公众号后台固定就是10条。
    count = 10


    # ==============================
    # 开始循环抓取所有页面
    # ==============================

    while True:

        # 拼接当前页 URL
        url = (
            f"https://mp.weixin.qq.com/cgi-bin/appmsgpublish"
            f"?sub=list"
            f"&begin={begin}"
            f"&count={count}"
            f"&token={TOKEN}"
            f"&lang=zh_CN"
        )

        print(f"抓取 begin={begin}")

        # 打开发表记录页面
        page.goto(url)

        # 等待页面 DOM 加载完成
        page.wait_for_load_state("domcontentloaded")

        # 获取整个网页 HTML
        source = page.content()


        # ==============================
        # 提取 publish_page
        # ==============================

        # 页面中有：
        #
        # publish_page = {...};
        #
        # 这里利用正则把整个 JSON 提取出来。
        m = re.search(
            r'publish_page\s*=\s*({.*?});\s*isPublishPageNoEncode',
            source,
            re.S
        )

        # 如果没找到 publish_page，
        # 一般说明页面异常或者 token 失效。
        if not m:
            print("未找到 publish_page")
            break


        # 将字符串解析为 Python 字典。
        data = json.loads(m.group(1))


        # publish_list 就是当前页所有文章。
        publish_list = data.get("publish_list", [])


        # 如果没有数据，
        # 说明已经翻到最后一页。
        if not publish_list:
            break


        # ==============================
        # 遍历当前页所有推送
        # ==============================

        for item in publish_list:

            # publish_info 是字符串形式保存的 JSON。
            publish_info = item.get("publish_info", "")


            # 页面里很多引号都变成了：
            #
            # &quot;
            #
            # 需要先恢复成正常 JSON。
            publish_info = html.unescape(
                publish_info
            )


            # 再解析成 Python 字典。
            try:
                publish_info = json.loads(
                    publish_info
                )

            # 某些异常数据直接跳过。
            except:
                continue


            # ==============================
            # 一个推送可能包含多篇文章
            # ==============================

            for art in publish_info.get(
                "appmsg_info",
                []
            ):

                # 保存标题和公开访问链接。
                all_articles.append(
                    {
                        "title": art.get("title"),
                        "url": art.get(
                            "content_url"
                        ),
                    }
                )


        # 翻到下一页
        begin += count


        # 输出当前已经抓取多少篇。
        print(
            f"累计 {len(all_articles)} 篇"
        )


    # 关闭浏览器
    context.close()


# ==============================
# 保存 JSON 文件
# ==============================

with open(
    "data/urls/all_articles.json",
    "w",
    encoding="utf-8"
) as f:

    # 保存为格式化 JSON，
    # ensure_ascii=False 保证中文不会变成 Unicode。
    json.dump(
        all_articles,
        f,
        ensure_ascii=False,
        indent=2
    )


# 输出最终结果
print(
    f"\n完成，共导出 {len(all_articles)} 篇"
)