# WeChat Official Account Export

使用 Playwright 自动导出微信公众号后台全部历史文章。

适用于：

- 已拥有公众号管理员权限
- 可登录公众号后台
- 导出全部历史文章（1000+篇）
- 保存为 Markdown 文件

---

## 功能

✔ 自动登录公众号后台（浏览器持久化登录）

✔ 自动遍历全部发表记录

✔ 导出全部文章 URL

✔ 自动打开文章页面

✔ 提取：

- 标题
- 发布时间
- 正文

✔ 保存 Markdown

✔ 支持断点续传

✔ 自动记录失败文章

---

## 项目结构

```text
config/
scripts/
data/
logs/
```

---

## 安装

```bash
python -m venv venv
```

Mac

```bash
source venv/bin/activate
```

Windows

```bash
venv\Scripts\activate
```

安装依赖

```bash
pip install -r requirements.txt
```

安装 Playwright

```bash
playwright install chromium
```

---

## 配置

修改

```
config/config.py
```

填写：

```python
PROFILE_DIR="你的浏览器Profile"

TOKEN="公众号后台token"
```

---

## 使用步骤

### 第一步 登录公众号后台

```
python scripts/login_mp.py
```

第一次扫码即可。

---

### 第二步 导出全部URL

```
python scripts/export_urls.py
```

输出：

```
data/urls/all_articles.json
```

---

### 第三步 测试下载一篇

```
python scripts/test_download_one.py
```

确认能够获取：

- 标题
- 发布时间
- 正文

---

### 第四步 导出全部正文

```
python scripts/export_content.py
```

生成：

```
data/articles/
```

每篇文章保存为：

```
000001_xxx.md
```

---

## 输出格式

```markdown
# 标题

时间：2026-06-01

---

正文……
```

---

## 特性

- 自动断点续传
- 自动跳过失败文章
- 自动保存失败列表
- Markdown 输出
- 支持1000+篇文章

---

## 技术栈

- Python 3.12
- Playwright
- Chromium
- JSON