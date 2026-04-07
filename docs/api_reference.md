# API 参考文档

## DailyHotAPI 类

### 初始化

```python
from hot_ranks import DailyHotAPI

api = DailyHotAPI(base_url="http://localhost:6688", timeout=30)
```

### get_hot_rank(platform, params=None)

获取指定平台的原始热榜数据。

```python
data = api.get_hot_rank("weibo")
```

返回值：
- 成功时返回 DailyHotApi 的 JSON 字典
- 失败时返回 `None`

---

## HotRanksAggregator 类

### 初始化

```python
from hot_ranks import HotRanksAggregator

aggregator = HotRanksAggregator(api_url="http://localhost:6688")
```

### 主要属性

- `PLATFORMS`: 所有支持平台的映射表
- `DEFAULT_PLATFORMS`: 默认抓取的 6 个平台
- `ALL_PLATFORMS`: 全量平台列表
- `results`: 最近一次抓取成功的平台结果

### fetch_platform(platform, keyword=None, verbose=True)

抓取单个平台热榜，并将成功结果写入 `results`。

```python
aggregator.fetch_platform("zhihu")
aggregator.fetch_platform("weibo", keyword="AI")
```

返回值：
- `True`: 抓取并筛选后有结果
- `False`: 平台不存在、接口失败或无匹配结果

### fetch_all(platforms=None, keyword=None)

抓取多个平台热榜。

```python
# 默认 6 个平台
results = aggregator.fetch_all()

# 指定平台
results = aggregator.fetch_all(["weibo", "zhihu", "bilibili"])

# 全量平台关键词筛选
results = aggregator.fetch_all(aggregator.ALL_PLATFORMS, keyword="AI")
```

返回值：
- 返回 `results` 字典，键为平台标识，值包含平台名、平台链接、热榜条目和更新时间

### list_platforms()

在终端打印所有支持的平台列表。

```python
aggregator.list_platforms()
```

### export_markdown(output_file=None)

将最近一次抓取结果导出为 Markdown。

```python
aggregator.fetch_all()
aggregator.export_markdown("hot-ranks.md")
```

### export_html(output_file=None)

将最近一次抓取结果导出为 HTML 页面。页面按平台分栏目展示，每个平台一张卡片。

```python
aggregator.fetch_all(aggregator.ALL_PLATFORMS, keyword="AI")
aggregator.export_html("hot-ranks-ai.html")
```

---

## 命令行参数

```bash
python3 hot_ranks.py [platform]
```

参数说明：
- 留空：抓取默认 6 个平台
- `all`: 抓取全部 36 个平台
- `list` 或 `--list`: 列出所有支持平台
- `weibo`、`zhihu`、`bilibili`: 抓取单个平台
- `weibo,zhihu,bilibili`: 抓取多个指定平台

可选参数：
- `--keyword`, `-k`: 关键词筛选
- `--api`: 自定义 DailyHotApi 地址
- `--output`, `-o`: 导出 Markdown 文件
- `--html-output`: 导出 HTML 页面

示例：

```bash
# 默认平台
python3 hot_ranks.py

# 全量平台
python3 hot_ranks.py all

# 关键词筛选
python3 hot_ranks.py all --keyword AI

# Markdown 导出
python3 hot_ranks.py --output hot-ranks.md

# HTML 导出
python3 hot_ranks.py all --html-output hot-ranks.html
```

---

## 结果结构

`results` 中每个平台的数据结构示例：

```python
{
    "weibo": {
        "name": "微博热搜",
        "url": "https://s.weibo.com/top/summary/",
        "items": [
            {
                "title": "热榜标题",
                "url": "https://example.com/item"
            }
        ],
        "update_time": "2026-04-07T01:30:34.198Z"
    }
}
```

---

## 错误处理

请求超时、连接失败、平台不存在和接口返回异常时，程序会输出告警信息但继续处理其他平台。

```python
aggregator.fetch_all(["weibo", "zhihu", "unknown-platform"])
```

---

## 说明

- 关键词筛选会在 `title`、`desc`、`author`、`content`、`subject` 字段中做不区分大小写匹配
- 每个平台最终只保留前 10 条结果
- HTML 和 Markdown 导出基于最近一次成功抓取的 `results`
