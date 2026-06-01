from typing import List, Optional
#!/usr/bin/env python3
"""
计算机体系结构会议截止日期查询工具。

用法：
    python conf_deadline_checker.py
    python conf_deadline_checker.py --venue HPCA
    python conf_deadline_checker.py --upcoming 90
"""

import argparse
from datetime import datetime, timedelta


# 典型截止日期模式（近似 — 请根据官方 CFP 验证）
# 这些是常规截止日期；部分会议有多轮投稿
CONFERENCES = [
    {
        "name": "HPCA",
        "full": "IEEE International Symposium on High-Performance Computer Architecture",
        "typical_deadline_month": 6,  # 6 月
        "typical_deadline_day": 15,
        "notification_month": 10,
        "conference_month": 2,  # 次年
        "url": "https://hpca-conf.org/",
    },
    {
        "name": "ISCA",
        "full": "ACM/IEEE International Symposium on Computer Architecture",
        "typical_deadline_month": 11,  # 11 月
        "typical_deadline_day": 15,
        "notification_month": 3,
        "conference_month": 6,
        "url": "https://iscaconf.org/",
    },
    {
        "name": "MICRO",
        "full": "IEEE/ACM International Symposium on Microarchitecture",
        "typical_deadline_month": 5,  # 5 月
        "typical_deadline_day": 15,
        "notification_month": 8,
        "conference_month": 10,
        "url": "https://microarch.org/",
    },
    {
        "name": "ASPLOS",
        "full": "ACM International Conference on Architectural Support for Programming Languages and Operating Systems",
        "typical_deadline_month": 4,  # 4 月（春季轮）
        "typical_deadline_day": 15,
        "notification_month": 7,
        "conference_month": 3,
        "url": "https://www.asplos-conference.org/",
        "note": "ASPLOS 每年有多轮投稿（春季、夏季、秋季）",
    },
    {
        "name": "DAC",
        "full": "ACM/IEEE Design Automation Conference",
        "typical_deadline_month": 11,  # 11 月
        "typical_deadline_day": 15,
        "notification_month": 3,
        "conference_month": 7,
        "url": "https://www.dac.com/",
    },
]


def get_next_deadline(conf: dict, after_date: datetime) -> dict:
    """估算会议的下一个截止日期。"""
    year = after_date.year

    # 尝试今年的截止日期
    try:
        deadline = datetime(year, conf["typical_deadline_month"], conf["typical_deadline_day"])
    except ValueError:
        deadline = datetime(year, conf["typical_deadline_month"], 28)

    if deadline <= after_date:
        # 明年的截止日期
        try:
            deadline = datetime(year + 1, conf["typical_deadline_month"],
                              conf["typical_deadline_day"])
        except ValueError:
            deadline = datetime(year + 1, conf["typical_deadline_month"], 28)

    days_until = (deadline - after_date).days

    return {
        "name": conf["name"],
        "full": conf["full"],
        "estimated_deadline": deadline.strftime("%Y-%m-%d"),
        "days_until": days_until,
        "url": conf["url"],
        "note": conf.get("note", ""),
    }


def format_markdown(deadlines: List[dict]) -> str:
    """将截止日期格式化为 Markdown。"""
    now = datetime.now()
    lines = [
        f"# 体系结构会议截止日期",
        f"",
        f"- **当前日期**: {now.strftime('%Y-%m-%d')}",
        f"- **注意**: 截止日期是基于典型模式的近似估算。",
        f"  请始终根据官方 Call for Papers 验证。",
        f"",
    ]

    # 按距截止日期天数排序
    deadlines.sort(key=lambda d: d["days_until"])

    for d in deadlines:
        urgency = ""
        if d["days_until"] < 30:
            urgency = " ⚠️ **即将截止**"
        elif d["days_until"] < 90:
            urgency = " 📅"

        lines.extend([
            f"## {d['name']}{urgency}",
            f"",
            f"- **全称**: {d['full']}",
            f"- **估算截止日期**: {d['estimated_deadline']}",
            f"- **距截止天数**: {d['days_until']}",
            f"- **网址**: {d['url']}",
        ])

        if d["note"]:
            lines.append(f"- **备注**: {d['note']}")

        lines.extend(["", "---", ""])

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="查询体系结构会议截止日期")
    parser.add_argument("--venue", help="特定会议（HPCA,ISCA,MICRO,ASPLOS,DAC）")
    parser.add_argument("--upcoming", type=int, default=365,
                        help="显示 N 天内的截止日期（默认：365）")
    parser.add_argument("--output", help="输出文件")

    args = parser.parse_args()

    now = datetime.now()

    if args.venue:
        venues = [v.strip().upper() for v in args.venue.split(",")]
        confs = [c for c in CONFERENCES if c["name"] in venues]
    else:
        confs = CONFERENCES

    deadlines = [get_next_deadline(c, now) for c in confs]
    deadlines = [d for d in deadlines if d["days_until"] <= args.upcoming]

    if not deadlines:
        print("未找到即将到期的截止日期。", file=sys.stderr)
        return

    output = format_markdown(deadlines)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"已写入 {args.output}", file=sys.stderr)
    else:
        print(output)


if __name__ == "__main__":
    main()
