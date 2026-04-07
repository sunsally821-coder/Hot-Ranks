#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中国热榜聚合器 - China Hot Ranks Aggregator
基于 DailyHotApi 服务，获取 36 个平台的热榜数据

Usage:
    python hot_ranks.py              # 获取默认平台热榜（6 大主流）
    python hot_ranks.py weibo        # 只获取微博热搜
    python hot_ranks.py bilibili     # 只获取 B 站热门
    python hot_ranks.py all          # 获取全部平台热榜
    python hot_ranks.py all --keyword AI  # 在全部平台中搜索 AI 相关热榜

支持平台 (36 个):
- 视频/直播、社交媒体、新闻资讯、技术社区、游戏/ACG、阅读/文化
- 详见 `python hot_ranks.py --list`

API: https://github.com/imsyy/DailyHotApi
"""

import requests
import json
import sys
from datetime import datetime
from html import escape
from typing import List, Dict, Optional


class DailyHotAPI:
    """DailyHotApi 客户端"""
    
    def __init__(self, base_url: str = "http://localhost:6688", timeout: int = 30):
        self.base_url = base_url
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def get_hot_rank(self, platform: str, params: Optional[Dict[str, str]] = None) -> Optional[Dict]:
        """获取指定平台热榜"""
        try:
            url = f"{self.base_url}/{platform}"
            response = self.session.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            
            if data.get('code') == 200:
                return data
            else:
                print(f"⚠️  {platform} 返回错误：{data.get('message', 'Unknown error')}")
                return None
        except requests.exceptions.Timeout:
            print(f"⚠️  {platform} 请求超时 ({self.timeout}秒)")
            return None
        except requests.exceptions.ConnectionError:
            print(f"⚠️  无法连接到 DailyHotApi 服务 ({self.base_url})")
            return None
        except Exception as e:
            print(f"⚠️  {platform} 获取失败：{e}")
            return None


class HotRanksAggregator:
    """热榜聚合器"""
    
    # 平台配置：API 名称 -> 显示名称 -> 官方链接 (36 个稳定平台)
    PLATFORMS = {
        'weibo': ('微博热搜', 'https://s.weibo.com/top/summary/'),
        'zhihu': ('知乎热榜', 'https://www.zhihu.com/hot'),
        'bilibili': ('B 站热门', 'https://www.bilibili.com/v/popular/rank/all'),
        'douyin': ('抖音热点', 'https://www.douyin.com/hot'),
        'csdn': ('CSDN 热榜', 'https://blog.csdn.net/rank/list'),
        'juejin': ('掘金热榜', 'https://juejin.cn/hot/items'),
        'baidu': ('百度热搜', 'https://top.baidu.com/board'),
        'toutiao': ('今日头条', 'https://www.toutiao.com/'),
        '36kr': ('36 氪热榜', 'https://36kr.com/hot-list'),
        'ithome': ('IT 之家热榜', 'https://www.ithome.com/list/'),
        'hupu': ('虎扑热帖', 'https://bbs.hupu.com/all-gambia'),
        'ngabbs': ('NGA 热帖', 'https://ngabbs.com/'),
        'douban-group': ('豆瓣讨论', 'https://www.douban.com/group/explore'),
        'douban-movie': ('豆瓣电影', 'https://movie.douban.com/chart'),
        'weread': ('微信读书', 'https://weread.qq.com/'),
        'jianshu': ('简书热门', 'https://www.jianshu.com/'),
        'guokr': ('果壳热门', 'https://www.guokr.com/'),
        'huxiu': ('虎嗅 24 小时', 'https://www.huxiu.com/moment/'),
        'ifanr': ('爱范儿快讯', 'https://www.ifanr.com/'),
        'sspai': ('少数派热榜', 'https://sspai.com/'),
        '51cto': ('51CTO 推荐榜', 'https://blog.51cto.com/ranking'),
        'acfun': ('AcFun 排行榜', 'https://www.acfun.cn/rank/list/'),
        'kuaishou': ('快手热点', 'https://www.kuaishou.com/'),
        'tieba': ('百度贴吧', 'https://tieba.baidu.com/hottopic'),
        'zhihu-daily': ('知乎日报', 'https://daily.zhihu.com/'),
        'qq-news': ('腾讯新闻', 'https://news.qq.com/'),
        'sina': ('新浪热榜', 'https://sinanews.sina.cn/'),
        'sina-news': ('新浪新闻', 'https://news.sina.cn/'),
        'netease-news': ('网易新闻', 'https://news.163.com/'),
        'thepaper': ('澎湃新闻', 'https://www.thepaper.cn/'),
        'hellogithub': ('HelloGitHub', 'https://hellogithub.com/'),
        'genshin': ('原神最新消息', 'https://www.mihoyo.com/'),
        'miyoushe': ('米游社', 'https://www.miyoushe.com/'),
        'honkai': ('崩坏 3', 'https://bh3.mihoyo.com/'),
        'starrail': ('星穹铁道', 'https://sr.mihoyo.com/'),
        'lol': ('英雄联盟', 'https://lol.qq.com/'),
    }
    
    # 默认抓取的平台（6 大主流）
    DEFAULT_PLATFORMS = ['weibo', 'zhihu', 'bilibili', 'douyin', 'csdn', 'juejin']
    
    # 全部 36 个平台列表
    ALL_PLATFORMS = list(PLATFORMS.keys())
    
    def __init__(self, api_url: str = "http://localhost:6688"):
        self.api = DailyHotAPI(base_url=api_url, timeout=30)
        self.results = {}
        self.last_keyword = None
        self.last_total_platforms = 0
    
    def fetch_platform(self, platform: str, keyword: Optional[str] = None, verbose: bool = True) -> bool:
        """抓取单个平台热榜"""
        if platform not in self.PLATFORMS:
            if verbose:
                print(f"⚠️  未知平台：{platform}")
            return False
        
        name, url = self.PLATFORMS[platform]
        
        if verbose:
            print(f"\n### {name}")
            print(f"网站：{url}\n")
            if keyword:
                print(f"搜索关键词：{keyword}\n")
        
        params = {'limit': '100'} if keyword else None
        data = self.api.get_hot_rank(platform, params=params)
        
        if not data:
            if verbose:
                print(f"⚠️  {name}暂时无法获取")
            return False
        
        items = data.get('data', [])
        if keyword:
            keyword_lower = keyword.lower().strip()
            def matches_keyword(item: Dict) -> bool:
                for field in ('title', 'desc', 'author', 'content', 'subject'):
                    value = item.get(field)
                    if value and keyword_lower in str(value).lower():
                        return True
                return False
            items = [item for item in items if matches_keyword(item)]
        
        items = items[:10]  # 只取 TOP10
        
        if not items:
            if verbose:
                print(f"⚠️  {name}无数据")
            return False
        
        self.results[platform] = {
            'name': name,
            'url': url,
            'items': items,
            'update_time': data.get('updateTime', '')
        }
        
        # 输出热榜
        for i, item in enumerate(items, 1):
            title = item.get('title', '无标题')
            link = item.get('url', '#')
            hot = item.get('hot', item.get('desc', ''))
            
            # 格式化输出
            print(f"{i}. {title}")
            print(f"   🔗 {link}")
        
        return True
    
    def fetch_all(self, platforms: Optional[List[str]] = None, keyword: Optional[str] = None) -> Dict:
        """抓取多个平台热榜"""
        if platforms is None:
            platforms = self.DEFAULT_PLATFORMS

        self.results = {}
        self.last_keyword = keyword
        self.last_total_platforms = len(platforms)
        
        print(f"📊 开始获取热榜数据...")
        print(f"目标平台：{len(platforms)} 个")
        print(f"API 地址：{self.api.base_url}")
        print("=" * 60)
        
        success_count = 0
        for platform in platforms:
            if self.fetch_platform(platform, keyword=keyword):
                success_count += 1
        
        print("\n" + "=" * 60)
        print(f"✅ 抓取完成：{success_count}/{len(platforms)} 平台成功")
        
        return self.results
    
    def list_platforms(self):
        """列出所有支持的平台"""
        print(f"\n📊 支持的热榜平台（{len(self.PLATFORMS)} 个）\n")
        
        # 按类别分组（仅稳定平台）
        categories = {
            '🎬 视频/直播': ['bilibili', 'douyin', 'kuaishou', 'acfun'],
            '💬 社交媒体': ['weibo', 'zhihu', 'zhihu-daily', 'tieba', 'douban-group', 'ngabbs', 'hupu'],
            '📰 新闻资讯': ['baidu', 'thepaper', 'toutiao', '36kr', 'qq-news', 'sina', 'sina-news', 'netease-news', 'huxiu', 'ifanr'],
            '💻 技术社区': ['ithome', 'sspai', 'csdn', 'juejin', '51cto', 'hellogithub'],
            '🎮 游戏/ACG': ['genshin', 'miyoushe', 'honkai', 'starrail', 'lol'],
            '📚 阅读/文化': ['jianshu', 'guokr', 'weread', 'douban-movie'],
        }
        
        for category, platform_keys in categories.items():
            print(f"\n{category}")
            for key in platform_keys:
                if key in self.PLATFORMS:
                    name, url = self.PLATFORMS[key]
                    print(f"  • {name} ({key})")
        
        print(f"\n✅ 共 {len(self.PLATFORMS)} 个平台，全部稳定可用\n")
    
    def export_markdown(self, output_file: Optional[str] = None) -> str:
        """导出为 Markdown 格式"""
        lines = []
        lines.append(f"# 🔥 中国热榜聚合")
        lines.append(f"\n更新时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        for platform, data in self.results.items():
            lines.append(f"\n## {data['name']}")
            lines.append(f"网站：{data['url']}")
            lines.append(f"\n| # | 标题 | 链接 |")
            lines.append(f"|---|------|------|")
            
            for i, item in enumerate(data['items'], 1):
                title = item.get('title', '无标题')
                link = item.get('url', '#')
                lines.append(f"| {i} | {title} | [查看]({link}) |")
        
        markdown = "\n".join(lines)
        
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(markdown)
            print(f"📄 已导出到：{output_file}")
        
        return markdown

    def export_html(self, output_file: Optional[str] = None) -> str:
        """导出为 HTML 页面"""
        generated_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        keyword_text = f"搜索关键词：{escape(self.last_keyword)}" if self.last_keyword else "搜索关键词：全部"
        total_platforms = self.last_total_platforms or len(self.results)
        summary_cards = [
            f'<span class="summary-pill">成功平台：{len(self.results)}/{total_platforms}</span>',
            f'<span class="summary-pill">{keyword_text}</span>',
            f'<span class="summary-pill">生成时间：{escape(generated_at)}</span>',
        ]

        platform_cards = []
        for data in self.results.values():
            update_time = data.get('update_time') or '未提供'
            items_html = []
            for index, item in enumerate(data.get('items', []), 1):
                title = escape(str(item.get('title', '无标题')))
                link = escape(str(item.get('url', '#')))
                items_html.append(
                    f"""
                    <li class="hot-item">
                      <a class="hot-link" href="{link}" target="_blank" rel="noopener noreferrer">
                        <span class="hot-index">{index:02d}</span>
                        <span class="hot-text">{title}</span>
                      </a>
                    </li>
                    """
                )

            if not items_html:
                items_html.append('<li class="hot-item hot-empty">本次没有可展示的数据</li>')

            platform_cards.append(
                f"""
                <section class="platform-card">
                  <div class="platform-header">
                    <div>
                      <p class="platform-label">HOT RANKS</p>
                      <h2>{escape(data['name'])}</h2>
                    </div>
                    <a class="platform-site" href="{escape(data['url'])}" target="_blank" rel="noopener noreferrer">访问平台</a>
                  </div>
                  <p class="platform-update">更新时间：{escape(str(update_time))}</p>
                  <ol class="hot-list">
                    {''.join(items_html)}
                  </ol>
                </section>
                """
            )

        if not platform_cards:
            platform_cards.append(
                """
                <section class="empty-state">
                  <h2>暂无可展示结果</h2>
                  <p>本次抓取没有成功返回平台数据，请确认 DailyHotApi 服务状态或稍后重试。</p>
                </section>
                """
            )

        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>中国热榜聚合</title>
  <style>
    :root {{
      --bg: #f3eadf;
      --bg-accent: #e7d3bf;
      --paper: rgba(255, 250, 244, 0.92);
      --ink: #1f2933;
      --muted: #6b7280;
      --accent: #c56a3d;
      --accent-deep: #7b341e;
      --line: rgba(123, 52, 30, 0.12);
      --shadow: 0 20px 40px rgba(70, 48, 35, 0.12);
    }}

    * {{
      box-sizing: border-box;
    }}

    body {{
      margin: 0;
      min-height: 100vh;
      color: var(--ink);
      font-family: "Noto Serif SC", "Source Han Serif SC", "Songti SC", serif;
      background:
        radial-gradient(circle at top left, rgba(197, 106, 61, 0.18), transparent 28%),
        radial-gradient(circle at top right, rgba(47, 109, 142, 0.14), transparent 24%),
        linear-gradient(180deg, var(--bg) 0%, #f7f1e7 100%);
    }}

    main {{
      width: min(1480px, calc(100% - 32px));
      margin: 0 auto;
      padding: 36px 0 56px;
    }}

    .hero {{
      margin-bottom: 24px;
      padding: 28px;
      border: 1px solid var(--line);
      border-radius: 28px;
      background: linear-gradient(135deg, rgba(255, 247, 239, 0.95), rgba(255, 252, 248, 0.9));
      box-shadow: var(--shadow);
      overflow: hidden;
      position: relative;
    }}

    .hero::after {{
      content: "";
      position: absolute;
      inset: auto -40px -60px auto;
      width: 220px;
      height: 220px;
      border-radius: 50%;
      background: radial-gradient(circle, rgba(197, 106, 61, 0.18), transparent 68%);
      pointer-events: none;
    }}

    .eyebrow {{
      margin: 0 0 10px;
      letter-spacing: 0.18em;
      font-size: 0.78rem;
      color: var(--accent-deep);
    }}

    h1 {{
      margin: 0;
      font-size: clamp(2rem, 4vw, 3.4rem);
      line-height: 1.06;
    }}

    .hero-meta {{
      margin: 14px 0 0;
      max-width: 760px;
      color: var(--muted);
      line-height: 1.7;
      font-size: 1rem;
    }}

    .summary-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      margin-top: 20px;
    }}

    .summary-pill {{
      display: inline-flex;
      align-items: center;
      min-height: 38px;
      padding: 0 14px;
      border-radius: 999px;
      border: 1px solid rgba(123, 52, 30, 0.14);
      background: rgba(255, 255, 255, 0.75);
      color: var(--accent-deep);
      font-size: 0.92rem;
    }}

    .platform-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(310px, 1fr));
      gap: 18px;
    }}

    .platform-card,
    .empty-state {{
      padding: 22px;
      border-radius: 24px;
      border: 1px solid var(--line);
      background: var(--paper);
      box-shadow: var(--shadow);
      backdrop-filter: blur(8px);
    }}

    .platform-header {{
      display: flex;
      justify-content: space-between;
      gap: 16px;
      align-items: flex-start;
    }}

    .platform-label {{
      margin: 0 0 8px;
      font-size: 0.75rem;
      letter-spacing: 0.16em;
      color: var(--accent);
    }}

    h2 {{
      margin: 0;
      font-size: 1.4rem;
      line-height: 1.25;
    }}

    .platform-site {{
      color: var(--accent-deep);
      text-decoration: none;
      white-space: nowrap;
      font-size: 0.9rem;
      border-bottom: 1px solid rgba(123, 52, 30, 0.2);
    }}

    .platform-site:hover,
    .hot-link:hover {{
      opacity: 0.86;
    }}

    .platform-update {{
      margin: 14px 0 0;
      color: var(--muted);
      font-size: 0.88rem;
    }}

    .hot-list {{
      margin: 18px 0 0;
      padding: 0;
      list-style: none;
      display: grid;
      gap: 12px;
    }}

    .hot-item {{
      margin: 0;
    }}

    .hot-link {{
      display: grid;
      grid-template-columns: 42px 1fr;
      gap: 12px;
      align-items: start;
      padding: 12px 14px;
      border-radius: 18px;
      background: rgba(255, 255, 255, 0.72);
      border: 1px solid rgba(123, 52, 30, 0.08);
      color: inherit;
      text-decoration: none;
    }}

    .hot-index {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 42px;
      height: 42px;
      border-radius: 14px;
      background: linear-gradient(180deg, #fff4ea, #f3d5bf);
      color: var(--accent-deep);
      font-weight: 700;
      font-size: 0.95rem;
    }}

    .hot-text {{
      line-height: 1.55;
      word-break: break-word;
    }}

    .hot-empty {{
      padding: 12px 14px;
      border-radius: 18px;
      background: rgba(255, 255, 255, 0.55);
      color: var(--muted);
    }}

    .empty-state h2 {{
      margin-bottom: 10px;
    }}

    .empty-state p {{
      margin: 0;
      color: var(--muted);
      line-height: 1.7;
    }}

    @media (max-width: 720px) {{
      main {{
        width: min(100%, calc(100% - 20px));
        padding-top: 20px;
      }}

      .hero,
      .platform-card,
      .empty-state {{
        padding: 18px;
        border-radius: 20px;
      }}

      .platform-header {{
        flex-direction: column;
      }}

      .platform-site {{
        white-space: normal;
      }}
    }}
  </style>
</head>
<body>
  <main>
    <section class="hero">
      <p class="eyebrow">CHINA HOT RANKS AGGREGATOR</p>
      <h1>中国热榜聚合</h1>
      <p class="hero-meta">每个平台的热搜被整理成独立栏目，适合直接在浏览器中查看、归档或分享。</p>
      <div class="summary-row">
        {''.join(summary_cards)}
      </div>
    </section>
    <section class="platform-grid">
      {''.join(platform_cards)}
    </section>
  </main>
</body>
</html>
"""

        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html)
            print(f"🌐 已导出到：{output_file}")

        return html


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='中国热榜聚合器')
    parser.add_argument(
        'platform',
        nargs='?',
        help='平台名称、逗号分隔的平台列表，或 all/list；留空时抓取默认 6 个平台'
    )
    parser.add_argument('--keyword', '-k', help='搜索关键词，未输入则返回所有')
    parser.add_argument('--api', default='http://localhost:6688', help='DailyHotApi 地址')
    parser.add_argument('--output', '-o', help='导出到 Markdown 文件')
    parser.add_argument('--html-output', help='导出到 HTML 页面')
    parser.add_argument('--list', '-l', action='store_true', help='列出所有支持的平台')
    
    args = parser.parse_args()
    
    aggregator = HotRanksAggregator(api_url=args.api)
    
    if args.list:
        aggregator.list_platforms()
        return
    
    if args.platform is None:
        aggregator.fetch_all(keyword=args.keyword)
    elif args.platform == 'all':
        aggregator.fetch_all(aggregator.ALL_PLATFORMS, keyword=args.keyword)
    elif args.platform == 'list':
        aggregator.list_platforms()
    else:
        # 单个平台
        platforms = args.platform.split(',')
        aggregator.fetch_all(platforms, keyword=args.keyword)
    # 导出
    if args.output:
        aggregator.export_markdown(args.output)
    if args.html_output:
        aggregator.export_html(args.html_output)


if __name__ == '__main__':
    main()
