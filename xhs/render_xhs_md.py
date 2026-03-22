#!/usr/bin/env python3
import argparse
import datetime as dt
import json
import os
from typing import Any, Dict, List

RAW_DIR = os.path.join(os.path.dirname(__file__), "raw")
ANALYSIS_DIR = os.path.join(os.path.dirname(__file__), "analysis")


def load_raw(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def fmt_list(val: Any) -> str:
    if val is None:
        return ""
    if isinstance(val, list):
        return ", ".join([str(x) for x in val])
    return str(val)


def engagement_str(note: Dict[str, Any]) -> str:
    like = note.get("like_count", 0)
    collect = note.get("collect_count", 0)
    comment = note.get("comment_count", 0)
    share = note.get("share_count", 0)
    return f"赞{like} / 藏{collect} / 评{comment} / 转{share}"


def render_top_note(note: Dict[str, Any]) -> List[str]:
    if not note:
        return ["- 无可用笔记"]
    detail = note.get("detail") or {}
    lines = [
        f"- 标题: {note.get('title')}",
        f"- 笔记ID: {note.get('note_id')}",
        f"- 类型: {note.get('note_type')}",
        f"- 发布时间: {note.get('publish_time')}",
        f"- 热度: {engagement_str(note)}",
    ]

    content_text = detail.get("content_text") or ""
    if content_text:
        snippet = content_text[:200].replace("\n", " ")
        lines.append(f"- 内容摘要: {snippet}{'…' if len(content_text) > 200 else ''}")

    lines.append(f"- 话题: {fmt_list(detail.get('topics'))}")
    lines.append(f"- 提及: {fmt_list(detail.get('mentions'))}")
    lines.append(f"- 地点: {fmt_list(detail.get('location'))}")
    lines.append(f"- 封面: {fmt_list(detail.get('cover_url'))}")
    lines.append(f"- 媒体: {fmt_list(detail.get('media_urls'))}")
    return lines


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="YYYY-MM-DD", default=dt.date.today().isoformat())
    args = parser.parse_args()

    os.makedirs(ANALYSIS_DIR, exist_ok=True)

    raw_path = os.path.join(RAW_DIR, f"xhs_raw_{args.date}.json")
    if not os.path.exists(raw_path):
        print(f"Raw file not found: {raw_path}")
        return 1

    raw = load_raw(raw_path)
    out_path = os.path.join(ANALYSIS_DIR, f"xhs_{args.date}.md")

    lines: List[str] = []
    lines.append(f"# XHS Daily Analysis - {args.date}")
    lines.append("")
    lines.append(f"- 关键词: {', '.join(raw.get('keywords', []))}")

    selected = raw.get("selected_accounts", [])
    if selected:
        lines.append("- 账号Top5:")
        for s in selected:
            lines.append(
                f"  - {s.get('nickname')} ({s.get('user_id')}) 互动总和: {s.get('engagement_total')} 来源: {', '.join(s.get('source_keywords', []))}"
            )

    errors = raw.get("errors", [])
    if errors:
        lines.append("")
        lines.append("- 抓取异常:")
        for e in errors:
            lines.append(f"  - {e.get('step')}: {e.get('error')} @ {e.get('timestamp')}")

    lines.append("")
    lines.append("---")
    lines.append("")

    for acc in raw.get("accounts", []):
        profile = acc.get("profile") or {}
        nickname = profile.get("nickname") or acc.get("nickname")
        user_id = profile.get("user_id") or acc.get("user_id")
        lines.append(f"## {nickname} ({user_id})")
        lines.append("")
        lines.append(f"- 简介: {profile.get('bio')}")
        lines.append(f"- 粉丝: {profile.get('follower_count')}")
        lines.append(f"- 笔记数: {profile.get('note_count')}")
        lines.append(f"- 认证: {profile.get('verified')}")
        lines.append(f"- 标签: {fmt_list(profile.get('tags'))}")
        lines.append("")

        collections = acc.get("collections") or []
        if collections:
            lines.append("### 合集")
            lines.append("")
            for c in collections:
                cname = c.get("collection_name") or "未命名合集"
                lines.append(f"#### {cname}")
                lines.append("")
                lines.append(f"- 合集ID: {c.get('collection_id')}")
                lines.append(f"- 合集笔记数: {c.get('note_count')}")
                lines.append(f"- 采样笔记数: {c.get('notes_counted')}")
                top_note = c.get("top_note")
                lines.extend(render_top_note(top_note))
                lines.append("")
        else:
            # Default top note from all notes
            lines.append("### 默认集合（全部笔记）")
            lines.append("")
            top_note = acc.get("top_note")
            lines.extend(render_top_note(top_note))
            lines.append("")

        lines.append("---")
        lines.append("")

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines).rstrip() + "\n")

    print(f"Wrote analysis Markdown: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
