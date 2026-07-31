"""
功能：
根据 all_articles.json 中保存的文章 URL，
逐篇打开公众号文章页面，提取正文内容，
最终导出为 Markdown 文件。

主要流程：
1. 读取文章列表
2. 读取上次下载进度（支持断点续传）
3. 打开每篇公众号文章
4. 提取标题、发布时间、正文
5. 保存为 Markdown 文件
6. 实时记录下载进度
7. 记录失败文章，方便后续重新下载
"""

# JSON 文件读写
import json

# 文件、目录操作
import os

# 正则表达式（用于处理非法文件名）
import re

# Playwright 浏览器自动化
from playwright.sync_api import sync_playwright


# ==============================
# 配置
# ==============================

# 保存文章 URL 的 JSON 文件。
URL_FILE = "data/urls/all_articles.json"

# Markdown 输出目录。
OUTPUT_DIR = "data/articles"

# 下载进度文件。
# 用于断点续传。
PROGRESS_FILE = "data/progress/export_progress.json"


# 有的文章已经删除；
# 有的是视频页；
# 有的是特殊页面；
# 无法正常解析时保存到 failed_articles.json。
failed_articles = []

FAILED_FILE = "data/progress/failed_articles.json"


# 如果输出目录不存在，则自动创建。
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ==============================
# 文件名安全处理
# ==============================

def safe_filename(name):
    """
    将 Windows/macOS 不允许的文件名字符替换成下划线，
    避免保存 Markdown 时失败。

    同时限制文件名最长120个字符，
    防止路径过长。
    """

    name = re.sub(r'[\\/:*?"<>|]', "_", name)

    return name[:120]


# ==============================
# 读取文章列表
# ==============================

# 加载之前导出的全部文章 URL。
with open(URL_FILE, "r", encoding="utf-8") as f:
    articles = json.load(f)


# ==============================
# 读取下载进度
# ==============================

# 默认从第一篇开始下载。
start_index = 0

# 如果存在进度文件，
# 则从上一次停止的位置继续下载。
if os.path.exists(PROGRESS_FILE):

    with open(PROGRESS_FILE, "r", encoding="utf-8") as f:

        start_index = json.load(f)["index"]

print(f"从第 {start_index} 篇开始")


# ==============================
# 启动浏览器
# ==============================

with sync_playwright() as p:

    # 启动 Chromium 浏览器。
    #
    # headless=True
    # 后台运行，提高下载速度。
    browser = p.chromium.launch(
        headless=True
    )

    # 新建标签页。
    page = browser.new_page()

    # 总文章数量。
    total = len(articles)


    # ==============================
    # 开始批量下载
    # ==============================

    # 从断点位置继续下载。
    for i in range(start_index, total):

    # 以下代码用于开发测试，
    # 可只下载20篇或100篇，
    # 正式运行时保留完整下载。
    #for i in range(start_index,
                   #min(start_index + 20, total)):
                   #min(start_index + 100, total)):

        # 当前文章信息。
        article = articles[i]

        title = article["title"]
        url = article["url"]

        try:

            # 输出当前下载进度。
            print(
                f"[{i+1}/{total}] {title}"
            )


            # 打开公众号文章。
            page.goto(
                url,

                # networkidle 在公众号部分页面容易一直等待，
                # 因此最终改成 domcontentloaded。
                #wait_until="networkidle",
                wait_until="domcontentloaded",

                # 最长等待60秒。
                timeout=60000
            )


            # 开发阶段用于等待页面。
            #page.wait_for_timeout(2000)


            # 最初版本直接判断标题是否存在。
            #
            #if page.locator("#activity-name").count() == 0:
                #raise Exception("未找到标题，疑似删除文章或特殊页面")


            # 改进版本：
            # 等待标题元素最多10秒。
            # 如果仍不存在，
            # 基本可以判定页面无法解析。
            try:

                page.locator("#activity-name").wait_for(
                    timeout=10000
                )

            except:

                raise Exception(
                    "未找到标题，疑似删除文章或特殊页面"
                )


            # ==============================
            # 提取页面内容
            # ==============================

            # 获取真实标题。
            real_title = page.locator(
                "#activity-name"
            ).inner_text().strip()

            # 获取发布时间。
            publish_time = page.locator(
                "#publish_time"
            ).inner_text().strip()

            # 获取正文。
            content = page.locator(
                "#js_content"
            ).inner_text()


            # ==============================
            # 生成 Markdown
            # ==============================

            md = f"""# {real_title}

时间：{publish_time}

---

{content}
"""


            # ==============================
            # 生成文件名
            # ==============================

            # 文件名格式：
            #
            # 000001_文章标题.md
            #
            # 前面的编号便于按发布时间排序。
            filename = (
                f"{i+1:06d}_"
                f"{safe_filename(real_title)}.md"
            )

            save_path = os.path.join(
                OUTPUT_DIR,
                filename
            )


            # ==============================
            # 保存 Markdown
            # ==============================

            with open(
                save_path,
                "w",
                encoding="utf-8"
            ) as f:

                f.write(md)


            # ==============================
            # 保存下载进度
            # ==============================

            # 每成功下载一篇，
            # 都立即保存当前进度。
            #
            # 即使程序中断，
            # 下次也能继续下载。
            with open(
                PROGRESS_FILE,
                "w",
                encoding="utf-8"
            ) as f:

                json.dump(
                    {"index": i + 1},
                    f,
                    ensure_ascii=False
                )


        # ==============================
        # 下载失败
        # ==============================

        except Exception as e:

            print(f"失败：{title}")

            # 保存失败文章，
            # 方便后续重新下载或人工检查。
            failed_articles.append(
                {
                    "index": i + 1,
                    "title": title,
                    "url": url,
                    "error": str(e)
                }
            )


            # 每失败一篇，
            # 都立即写入 failed_articles.json，
            # 防止程序异常退出导致记录丢失。
            with open(
                FAILED_FILE,
                "w",
                encoding="utf-8"
            ) as f:

                json.dump(
                    failed_articles,
                    f,
                    ensure_ascii=False,
                    indent=2
                )

            # 跳过当前文章，
            # 继续下载下一篇。
            continue



#        except Exception as e:

#            print(
#                f"失败：{title}"
#            )

#            print(e)

#            continue


    # 全部下载完成后关闭浏览器。
    browser.close()


# 输出完成信息。
print("全部完成")