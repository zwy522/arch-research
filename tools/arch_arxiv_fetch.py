#!/usr/bin/env python3
"""
arXiv 论文检索工具，过滤计算机体系结构论文（cs.AR）。

用法：
    python arch_arxiv_fetch.py "cache coherence" --max-results 20
    python arch_arxiv_fetch.py "prefetcher" --years 3 --max-results 30
    python arch_arxiv_fetch.py "RISC-V vector" --conference HPCA
"""

import argparse
import sys
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from typing import List, Optional


ARXIV_API = "http://export.arxiv.org/api/query"
ARCH_CATEGORIES = ["cs.AR", "cs.DC", "cs.PF"]  # Architecture, Distributed Computing, Performance

# 会议名称映射（用于过滤）
CONFERENCES = {
    "HPCA": "High-Performance Computer Architecture",
    "ISCA": "Computer Architecture",
    "MICRO": "Microarchitecture",
    "ASPLOS": "Architectural Support",
    "DAC": "Design Automation",
}


def build_query(keywords: str, categories: List[str] = None, years: int = 5) -> str:
    """构建 arXiv API 查询字符串。"""
    if categories is None:
        categories = ARCH_CATEGORIES

    # 构建关键词查询
    keyword_parts = []
    for kw in keywords.split():
        keyword_parts.append(f'all:"{kw}"')
    keyword_query = " AND ".join(keyword_parts)

    # 构建类别查询
    cat_query = " OR ".join(f"cat:{cat}" for cat in categories)

    # 组合
    query = f"({keyword_query}) AND ({cat_query})"

    return query


def fetch_papers(query: str, max_results: int = 50, years: int = 5) -> List[dict]:
    """从 arXiv API 获取论文。"""
    params = {
        "search_query": query,
        "start": 0,
        "max_results": max_results,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
    }

    url = f"{ARXIV_API}?{urllib.parse.urlencode(params)}"

    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            xml_data = response.read().decode("utf-8")
    except Exception as e:
        print(f"Error fetching from arXiv: {e}", file=sys.stderr)
        return []

    # 解析 XML
    root = ET.fromstring(xml_data)
    ns = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}

    papers = []
    cutoff_date = datetime.now() - timedelta(days=years * 365)

    for entry in root.findall("atom:entry", ns):
        title = entry.find("atom:title", ns).text.strip().replace("\n", " ")
        summary = entry.find("atom:summary", ns).text.strip().replace("\n", " ")
        published = entry.find("atom:published", ns).text[:10]
        authors = [a.find("atom:name", ns).text for a in entry.findall("atom:author", ns)]
        link = entry.find("atom:id", ns).text

        # 按日期过滤
        pub_date = datetime.strptime(published, "%Y-%m-%d")
        if pub_date < cutoff_date:
            continue

        # 获取类别
        categories = [c.get("term") for c in entry.findall("atom:category", ns)]

        # 获取 PDF 链接
        pdf_link = ""
        for l in entry.findall("atom:link", ns):
            if l.get("title") == "pdf":
                pdf_link = l.get("href")

        papers.append({
            "title": title,
            "authors": authors,
            "abstract": summary[:500] + "..." if len(summary) > 500 else summary,
            "published": published,
            "link": link,
            "pdf": pdf_link,
            "categories": categories,
        })

    return papers


def format_markdown(papers: List[dict], query: str) -> str:
    """将论文格式化为 Markdown。"""
    lines = [
        f"# arXiv 搜索结果",
        f"",
        f"- **查询**: {query}",
        f"- **找到论文数**: {len(papers)}",
        f"- **日期**: {datetime.now().strftime('%Y-%m-%d')}",
        f"",
    ]

    for i, paper in enumerate(papers, 1):
        lines.extend([
            f"## {i}. {paper['title']}",
            f"",
            f"- **作者**: {', '.join(paper['authors'][:5])}" +
            (f" et al.（共 {len(paper['authors'])} 位）" if len(paper['authors']) > 5 else ""),
            f"- **发布日期**: {paper['published']}",
            f"- **类别**: {', '.join(paper['categories'])}",
            f"- **链接**: {paper['link']}",
            f"- **PDF**: {paper['pdf']}",
            f"",
            f"**摘要**: {paper['abstract']}",
            f"",
            f"---",
            f"",
        ])

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="从 arXiv 获取计算机体系结构论文")
    parser.add_argument("keywords", help="搜索关键词")
    parser.add_argument("--max-results", type=int, default=20, help="最大结果数（默认：20）")
    parser.add_argument("--years", type=int, default=5, help="回溯年数（默认：5）")
    parser.add_argument("--conference", help="按目标会议过滤")
    parser.add_argument("--output", help="输出文件（默认：标准输出）")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown", help="输出格式")

    args = parser.parse_args()

    # 构建并执行查询
    query = build_query(args.keywords, years=args.years)
    papers = fetch_papers(query, max_results=args.max_results, years=args.years)

    if not papers:
        print("未找到论文。", file=sys.stderr)
        sys.exit(1)

    # 格式化输出
    if args.format == "markdown":
        output = format_markdown(papers, args.keywords)
    else:
        import json
        output = json.dumps(papers, indent=2, ensure_ascii=False)

    # 写入输出
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"结果已写入 {args.output}", file=sys.stderr)
    else:
        print(output)


if __name__ == "__main__":
    main()
