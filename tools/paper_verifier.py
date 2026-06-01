from typing import List, Optional
#!/usr/bin/env python3
"""
论文验证工具：检查引用、声明和格式。

用法：
    python paper_verifier.py PAPER.md
    python paper_verifier.py PAPER.md --strict
    python paper_verifier.py PAPER.md --check-citations --check-claims
"""

import argparse
import re
import sys
from pathlib import Path


def check_structure(content: str, strict: bool = False) -> List[dict]:
    """检查论文章节结构。"""
    issues = []

    optional_variants = {
        "Introduction": ["introduction", "1\\. introduction", "# introduction", "引言"],
        "Background": ["background", "motivation", "background and motivation",
                       "2\\. background", "3\\. motivation", "背景", "动机"],
        "Evaluation": ["evaluation", "experiments", "results", "experimental results",
                       "4\\. evaluation", "5\\. experiments", "评估", "实验"],
        "Related Work": ["related work", "5\\. related", "6\\. related", "相关工作"],
        "Conclusion": ["conclusion", "conclusions", "summary", "结论"],
    }

    content_lower = content.lower()

    for section, variants in optional_variants.items():
        found = any(v in content_lower for v in variants)
        if not found:
            level = "ERROR" if strict else "WARNING"
            issues.append({
                "level": level,
                "type": "structure",
                "message": f"未找到 '{section}' 部分。预期变体: {', '.join(variants[:3])}",
            })

    return issues


def check_citations(content: str) -> List[dict]:
    """检查引用格式和一致性。"""
    issues = []

    # 查找所有引用：\cite{key} 或 [number]
    cite_commands = re.findall(r'\\cite\{([^}]+)\}', content)

    # 检查空引用
    for cite in cite_commands:
        if not cite.strip():
            issues.append({
                "level": "ERROR",
                "type": "citation",
                "message": "发现空的 \\cite{} 命令",
            })

    # 检查重复引用键
    all_keys = []
    for cite in cite_commands:
        keys = [k.strip() for k in cite.split(",")]
        all_keys.extend(keys)

    seen = set()
    for key in all_keys:
        if key in seen:
            issues.append({
                "level": "WARNING",
                "type": "citation",
                "message": f"重复的引用键: {key}",
            })
        seen.add(key)

    # 检查参考文献部分是否有 "et al."（常见错误）
    ref_section = content[content.lower().rfind("references"):] if "references" in content.lower() else ""
    if "et al." in ref_section:
        issues.append({
            "level": "ERROR",
            "type": "citation",
            "message": "参考文献部分发现 'et al.' — 应列出所有作者",
        })

    return issues


def check_figures(content: str) -> List[dict]:
    """检查图表引用和标题。"""
    issues = []

    # 查找图表环境
    fig_envs = re.findall(r'\\begin\{figure\}.*?\\end\{figure\}', content, re.DOTALL)

    for i, fig in enumerate(fig_envs, 1):
        if '\\caption' not in fig:
            issues.append({
                "level": "WARNING",
                "type": "figure",
                "message": f"图表 {i} 没有标题",
            })

    return issues


def check_tables(content: str) -> List[dict]:
    """检查表格格式。"""
    issues = []

    # 查找表格环境
    table_envs = re.findall(r'\\begin\{table\}.*?\\end\{table\}', content, re.DOTALL)

    for i, table in enumerate(table_envs, 1):
        if '\\caption' not in table:
            issues.append({
                "level": "WARNING",
                "type": "table",
                "message": f"表格 {i} 没有标题",
            })

    return issues


def check_claims(content: str) -> List[dict]:
    """检查无支持的声明。"""
    issues = []

    # 查找绝对声明（附近无引用）
    claim_patterns = [
        (r'(?:always|never|all|none|every|no)\s+\w+\s+(?:is|are|has|have)', "绝对声明"),
        (r'(?:significantly|dramatically|substantially|greatly)\s+(?:improves?|reduces?|increases?)', "强烈声明"),
        (r'(?:best|worst|fastest|slowest|most|least)\s+\w+', "最高级声明"),
    ]

    for pattern, desc in claim_patterns:
        matches = list(re.finditer(pattern, content, re.IGNORECASE))
        for match in matches:
            # 检查附近 100 字符内是否有引用
            start = max(0, match.start() - 100)
            end = min(len(content), match.end() + 100)
            context = content[start:end]
            if '\\cite' not in context and '[' not in context:
                issues.append({
                    "level": "WARNING",
                    "type": "claim",
                    "message": f"可能无支持的{desc}: '{match.group()[:50]}...'",
                })

    return issues


def format_report(issues: List[dict], file_path: str) -> str:
    """格式化验证报告。"""
    lines = [
        f"# 论文验证报告",
        f"",
        f"- **文件**: {file_path}",
        f"- **总问题数**: {len(issues)}",
        f"- **错误**: {sum(1 for i in issues if i['level'] == 'ERROR')}",
        f"- **警告**: {sum(1 for i in issues if i['level'] == 'WARNING')}",
        f"",
    ]

    if not issues:
        lines.append("✅ 未发现问题！")
        return "\n".join(lines)

    # 按类型分组
    by_type = {}
    for issue in issues:
        by_type.setdefault(issue["type"], []).append(issue)

    for issue_type, type_issues in sorted(by_type.items()):
        lines.extend([
            f"## {issue_type.title()} 问题",
            f"",
        ])
        for issue in type_issues:
            icon = "❌" if issue["level"] == "ERROR" else "⚠️"
            lines.append(f"- {icon} {issue['message']}")

        lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="验证体系结构论文")
    parser.add_argument("file", help="要验证的论文文件（Markdown 或 LaTeX）")
    parser.add_argument("--strict", action="store_true", help="严格模式（警告变为错误）")
    parser.add_argument("--check-citations", action="store_true", help="仅检查引用")
    parser.add_argument("--check-claims", action="store_true", help="仅检查声明")
    parser.add_argument("--output", help="输出文件")

    args = parser.parse_args()

    file_path = Path(args.file)
    if not file_path.exists():
        print(f"文件未找到: {file_path}", file=sys.stderr)
        sys.exit(1)

    content = file_path.read_text(encoding="utf-8")

    issues = []
    if not args.check_citations and not args.check_claims:
        # 检查所有
        issues.extend(check_structure(content, args.strict))
        issues.extend(check_citations(content))
        issues.extend(check_figures(content))
        issues.extend(check_tables(content))
        issues.extend(check_claims(content))
    else:
        if args.check_citations:
            issues.extend(check_citations(content))
        if args.check_claims:
            issues.extend(check_claims(content))

    report = format_report(issues, str(file_path))

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"报告已写入 {args.output}", file=sys.stderr)
    else:
        print(report)

    # 如果有错误则以错误退出
    if any(i["level"] == "ERROR" for i in issues):
        sys.exit(1)


if __name__ == "__main__":
    main()
