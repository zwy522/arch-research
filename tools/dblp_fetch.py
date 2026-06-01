from typing import List, Optional
#!/usr/bin/env python3
"""
DBLP 论文检索工具，用于顶级计算机体系结构会议论文集。

用法：
    python dblp_fetch.py --venue HPCA --year 2025
    python dblp_fetch.py --venue ISCA --year 2024 --keyword "prefetch"
    python dblp_fetch.py --venue MICRO,ASPLOS --year 2024 --max-results 30
"""

import argparse
import json
import sys
import urllib.request
import urllib.parse


DBLP_API = "https://dblp.org/search/publ/api"

# 体系结构会议的 DBLP venue 键
VENUE_KEYS = {
    "HPCA": "conf/hpca",
    "ISCA": "conf/isca",
    "MICRO": "conf/micro",
    "ASPLOS": "conf/asplos",
    "DAC": "conf/dac",
}


def fetch_papers(venues: List[str], year: int = None, keyword: str = None,
                 max_results: int = 30) -> List[dict]:
    """从 DBLP 获取论文。"""
    papers = []

    for venue in venues:
        venue_key = VENUE_KEYS.get(venue.upper())
        if not venue_key:
            print(f"未知会议: {venue}", file=sys.stderr)
            continue

        # 构建查询
        query_parts = [f"venue:{venue_key}:"]
        if year:
            query_parts.append(f"year:{year}:")
        if keyword:
            query_parts.append(f"{keyword}")

        query = " ".join(query_parts)

        params = {
            "q": query,
            "format": "json",
            "h": max_results,
            "f": 0,
        }

        url = f"{DBLP_API}?{urllib.parse.urlencode(params)}"

        try:
            with urllib.request.urlopen(url, timeout=30) as response:
                data = json.loads(response.read().decode("utf-8"))
        except Exception as e:
            print(f"从 DBLP 获取 {venue} 时出错: {e}", file=sys.stderr)
            continue

        # 解析结果
        hits = data.get("result", {}).get("hits", {}).get("hit", [])

        for hit in hits:
            info = hit.get("info", {})
            authors_raw = info.get("authors", {}).get("author", [])
            if isinstance(authors_raw, dict):
                authors_raw = [authors_raw]
            authors = [a.get("text", a) if isinstance(a, dict) else str(a) for a in authors_raw]

            papers.append({
                "title": info.get("title", "").rstrip("."),
                "authors": authors,
                "venue": venue.upper(),
                "year": info.get("year", ""),
                "doi": info.get("doi", ""),
                "url": info.get("ee", info.get("url", "")),
                "pages": info.get("pages", ""),
            })

    # 按标题去重
    seen = set()
    unique = []
    for p in papers:
        key = p["title"].lower().strip()
        if key not in seen:
            seen.add(key)
            unique.append(p)

    return unique


def format_markdown(papers: List[dict], venues: List[str], year: int) -> str:
    """将论文格式化为 Markdown。"""
    lines = [
        f"# DBLP 搜索结果",
        f"",
        f"- **会议**: {', '.join(venues)}",
        f"- **年份**: {year or '全部'}",
        f"- **找到论文数**: {len(papers)}",
        f"",
    ]

    # 按会议分组
    by_venue = {}
    for p in papers:
        by_venue.setdefault(p["venue"], []).append(p)

    for venue, venue_papers in sorted(by_venue.items()):
        lines.extend([
            f"## {venue}（{len(venue_papers)} 篇论文）",
            f"",
        ])

        for i, paper in enumerate(venue_papers, 1):
            lines.extend([
                f"### {i}. {paper['title']}",
                f"",
                f"- **作者**: {', '.join(paper['authors'][:5])}" +
                (f" et al." if len(paper['authors']) > 5 else ""),
                f"- **年份**: {paper['year']}",
                f"- **DOI**: {paper['doi']}" if paper['doi'] else "",
                f"- **URL**: {paper['url']}" if paper['url'] else "",
                f"",
            ])

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="从 DBLP 获取体系结构会议论文")
    parser.add_argument("--venue", required=True,
                        help="会议名称，逗号分隔（HPCA,ISCA,MICRO,ASPLOS,DAC）")
    parser.add_argument("--year", type=int, help="发表年份")
    parser.add_argument("--keyword", help="关键词过滤")
    parser.add_argument("--max-results", type=int, default=30, help="每个会议最大结果数（默认：30）")
    parser.add_argument("--output", help="输出文件（默认：标准输出）")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")

    args = parser.parse_args()

    venues = [v.strip() for v in args.venue.split(",")]
    papers = fetch_papers(venues, year=args.year, keyword=args.keyword, max_results=args.max_results)

    if not papers:
        print("未找到论文。", file=sys.stderr)
        sys.exit(1)

    if args.format == "markdown":
        output = format_markdown(papers, venues, args.year)
    else:
        output = json.dumps(papers, indent=2, ensure_ascii=False)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"结果已写入 {args.output}", file=sys.stderr)
    else:
        print(output)


if __name__ == "__main__":
    main()
