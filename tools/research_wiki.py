from typing import List, Optional
#!/usr/bin/env python3
"""
持久化研究知识库管理工具。

用法：
    python research_wiki.py init                         # 初始化知识库
    python research_wiki.py add-paper "标题" --venue HPCA --year 2025
    python research_wiki.py add-idea "标题" --direction "PIM"
    python research_wiki.py add-result "实验" --metrics "IPC=2.5"
    python research_wiki.py search "prefetch"
    python research_wiki.py status
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path


WIKI_DIR = "research-wiki"
ENTRIES_FILE = os.path.join(WIKI_DIR, "entries.jsonl")
INDEX_FILE = os.path.join(WIKI_DIR, "index.json")


def init_wiki():
    """初始化研究知识库目录。"""
    os.makedirs(WIKI_DIR, exist_ok=True)
    if not os.path.exists(ENTRIES_FILE):
        with open(ENTRIES_FILE, "w") as f:
            pass
    if not os.path.exists(INDEX_FILE):
        with open(INDEX_FILE, "w") as f:
            json.dump({"papers": 0, "ideas": 0, "results": 0, "created": datetime.now().isoformat()}, f)
    print(f"知识库已初始化于 {WIKI_DIR}/")


def add_entry(entry_type: str, title: str, **kwargs):
    """向知识库添加条目。"""
    os.makedirs(WIKI_DIR, exist_ok=True)

    entry = {
        "type": entry_type,
        "title": title,
        "timestamp": datetime.now().isoformat(),
        **kwargs,
    }

    with open(ENTRIES_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    # 更新索引
    index = load_index()
    if entry_type in index:
        index[entry_type] += 1
    with open(INDEX_FILE, "w") as f:
        json.dump(index, f, indent=2)

    print(f"已添加 {entry_type}: {title}")


def load_index() -> dict:
    """加载知识库索引。"""
    if os.path.exists(INDEX_FILE):
        with open(INDEX_FILE, "r") as f:
            return json.load(f)
    return {"papers": 0, "ideas": 0, "results": 0}


def search_wiki(query: str) -> List[dict]:
    """按关键词搜索知识库条目。"""
    results = []
    query_lower = query.lower()

    if not os.path.exists(ENTRIES_FILE):
        return results

    with open(ENTRIES_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            entry = json.loads(line)
            # 在标题和所有字符串值中搜索
            searchable = json.dumps(entry, ensure_ascii=False).lower()
            if query_lower in searchable:
                results.append(entry)

    return results


def format_entries(entries: List[dict]) -> str:
    """将条目格式化为 Markdown。"""
    lines = [f"# 研究知识库 — 搜索结果", f"", f"- **找到条目数**: {len(entries)}", f""]

    for entry in entries:
        lines.extend([
            f"## [{entry['type'].upper()}] {entry['title']}",
            f"",
            f"- **添加时间**: {entry['timestamp'][:10]}",
        ])
        for key, value in entry.items():
            if key not in ("type", "title", "timestamp"):
                lines.append(f"- **{key}**: {value}")
        lines.extend(["", "---", ""])

    return "\n".join(lines)


def show_status():
    """显示知识库状态。"""
    index = load_index()
    lines = [
        "# 研究知识库状态",
        "",
        f"- **位置**: {os.path.abspath(WIKI_DIR)}",
        f"- **论文**: {index.get('papers', 0)}",
        f"- **创意**: {index.get('ideas', 0)}",
        f"- **结果**: {index.get('results', 0)}",
        f"- **创建时间**: {index.get('created', '未知')}",
    ]

    if os.path.exists(ENTRIES_FILE):
        with open(ENTRIES_FILE, "r") as f:
            total = sum(1 for line in f if line.strip())
        lines.append(f"- **总条目数**: {total}")

    print("\n".join(lines))


def main():
    parser = argparse.ArgumentParser(description="研究知识库管理工具")
    subparsers = parser.add_subparsers(dest="command")

    # init
    subparsers.add_parser("init", help="初始化知识库")

    # add-paper
    paper_parser = subparsers.add_parser("add-paper", help="添加论文条目")
    paper_parser.add_argument("title", help="论文标题")
    paper_parser.add_argument("--venue", help="会议名称")
    paper_parser.add_argument("--year", type=int, help="发表年份")
    paper_parser.add_argument("--authors", help="作者（逗号分隔）")
    paper_parser.add_argument("--contribution", help="关键贡献")
    paper_parser.add_argument("--link", help="论文链接")

    # add-idea
    idea_parser = subparsers.add_parser("add-idea", help="添加研究创意")
    idea_parser.add_argument("title", help="创意标题")
    idea_parser.add_argument("--direction", help="研究方向")
    idea_parser.add_argument("--insight", help="关键洞察")
    idea_parser.add_argument("--score", type=int, help="评估分数（1-20）")

    # add-result
    result_parser = subparsers.add_parser("add-result", help="添加实验结果")
    result_parser.add_argument("title", help="实验名称")
    result_parser.add_argument("--metrics", help="关键指标（key=value，逗号分隔）")
    result_parser.add_argument("--simulator", help="使用的模拟器")
    result_parser.add_argument("--benchmark", help="使用的基准测试")

    # search
    search_parser = subparsers.add_parser("search", help="搜索知识库条目")
    search_parser.add_argument("query", help="搜索查询")

    # status
    subparsers.add_parser("status", help="显示知识库状态")

    args = parser.parse_args()

    if args.command == "init":
        init_wiki()
    elif args.command == "add-paper":
        add_entry("papers", args.title, venue=args.venue, year=args.year,
                  authors=args.authors, contribution=args.contribution, link=args.link)
    elif args.command == "add-idea":
        add_entry("ideas", args.title, direction=args.direction, insight=args.insight,
                  score=args.score)
    elif args.command == "add-result":
        add_entry("results", args.title, metrics=args.metrics, simulator=args.simulator,
                  benchmark=args.benchmark)
    elif args.command == "search":
        results = search_wiki(args.query)
        if results:
            print(format_entries(results))
        else:
            print("未找到条目。")
    elif args.command == "status":
        show_status()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
