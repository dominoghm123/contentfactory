#!/usr/bin/env python3
import argparse
import datetime as dt
import json
import os
import re
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KEYWORDS_PATH = os.path.join(BASE_DIR, "keywords.md")
RAW_DIR = os.path.join(os.path.dirname(__file__), "raw")

SPIDER_DIR = os.environ.get(
    "SPIDER_XHS_PATH",
    os.path.join(BASE_DIR, "third_party", "Spider_XHS-master"),
)


def read_keywords(path: str) -> List[str]:
    if not os.path.exists(path):
        return []
    keywords: List[str] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            keywords.append(line)
    return keywords


def read_cookies(spider_dir: str) -> Optional[str]:
    env_override = os.environ.get("XHS_COOKIES")
    if env_override:
        return env_override
    env_path = os.path.join(spider_dir, ".env")
    if not os.path.exists(env_path):
        return None
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith("COOKIES="):
                val = line.split("=", 1)[1].strip()
                # strip optional quotes
                if (val.startswith("'") and val.endswith("'")) or (val.startswith('"') and val.endswith('"')):
                    val = val[1:-1]
                return val
    return None


def ensure_spider_import(spider_dir: str) -> None:
    if not os.path.isdir(spider_dir):
        raise FileNotFoundError(f"Spider_XHS not found at {spider_dir}")
    if spider_dir not in sys.path:
        sys.path.insert(0, spider_dir)


def coerce_int(val: Any) -> int:
    try:
        if val is None:
            return 0
        if isinstance(val, str):
            return int(float(val))
        return int(val)
    except Exception:
        return 0


def extract_author_from_search(note: Dict[str, Any]) -> Tuple[Optional[str], Optional[str]]:
    # Search results usually contain note_card.user
    user = None
    if isinstance(note.get("note_card"), dict):
        user = note.get("note_card", {}).get("user")
    if not user and isinstance(note.get("user"), dict):
        user = note.get("user")
    if not user:
        return None, None
    user_id = user.get("user_id") or user.get("id")
    nickname = user.get("nickname") or user.get("name")
    return (str(user_id) if user_id is not None else None), nickname


def extract_engagement_from_search(note: Dict[str, Any]) -> int:
    info = None
    if isinstance(note.get("note_card"), dict):
        info = note.get("note_card", {}).get("interact_info")
    if not info and isinstance(note.get("interact_info"), dict):
        info = note.get("interact_info")
    if info:
        return coerce_int(info.get("liked_count")) + coerce_int(info.get("collected_count")) + coerce_int(info.get("comment_count"))
    return coerce_int(note.get("like_count")) + coerce_int(note.get("collect_count")) + coerce_int(note.get("comment_count"))


def note_url(note_id: str, xsec_token: str, source: str = "pc_search") -> str:
    return f"https://www.xiaohongshu.com/explore/{note_id}?xsec_token={xsec_token}&xsec_source={source}"


def user_url(user_id: str, xsec_token: str, source: str = "pc_search") -> str:
    return f"https://www.xiaohongshu.com/user/profile/{user_id}?xsec_token={xsec_token}&xsec_source={source}"


def summarize_note(detail: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "note_id": detail.get("note_id"),
        "title": detail.get("title"),
        "note_type": detail.get("note_type"),
        "publish_time": detail.get("upload_time"),
        "like_count": coerce_int(detail.get("liked_count")),
        "collect_count": coerce_int(detail.get("collected_count")),
        "comment_count": coerce_int(detail.get("comment_count")),
        "share_count": coerce_int(detail.get("share_count")),
        "tags": detail.get("tags") or [],
        "detail": {
            "content_text": detail.get("desc"),
            "cover_url": detail.get("video_cover") or (detail.get("image_list")[0] if detail.get("image_list") else None),
            "media_urls": detail.get("image_list") or ([detail.get("video_addr")] if detail.get("video_addr") else None),
            "topics": detail.get("tags") or [],
            "mentions": [],
            "location": detail.get("ip_location"),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="YYYY-MM-DD", default=dt.date.today().isoformat())
    parser.add_argument("--sleep", type=float, default=0.5, help="sleep seconds between API calls")
    parser.add_argument("--max-notes-per-user", type=int, default=0, help="0 means no limit")
    parser.add_argument("--search-num", type=int, default=50, help="notes per keyword for candidate discovery")
    args = parser.parse_args()

    os.makedirs(RAW_DIR, exist_ok=True)

    keywords = read_keywords(KEYWORDS_PATH)
    if not keywords:
        print(f"No keywords found in {KEYWORDS_PATH}")
        return 1

    ensure_spider_import(SPIDER_DIR)
    from apis.xhs_pc_apis import XHS_Apis  # type: ignore
    from xhs_utils.data_util import handle_note_info, handle_user_info  # type: ignore

    cookies_str = read_cookies(SPIDER_DIR)
    if not cookies_str:
        print("COOKIES not found. Please set COOKIES in Spider_XHS .env or XHS_COOKIES env var.")
        return 1

    xhs_apis = XHS_Apis()
    errors: List[Dict[str, Any]] = []

    # Search and aggregate candidates
    candidate_map: Dict[str, Dict[str, Any]] = {}
    for kw in keywords:
        try:
            success, msg, notes = xhs_apis.search_some_note(kw, args.search_num, cookies_str)
            if not success:
                raise Exception(msg)
            if not notes:
                errors.append({
                    "step": f"search:{kw}",
                    "error": "no_results",
                    "timestamp": dt.datetime.now().isoformat(),
                })
                continue
            for note in notes:
                user_id, nickname = extract_author_from_search(note)
                if not user_id:
                    continue
                engagement = extract_engagement_from_search(note)
                xsec_token = note.get("xsec_token") or note.get("xsecToken")
                if user_id not in candidate_map:
                    candidate_map[user_id] = {
                        "user_id": user_id,
                        "nickname": nickname,
                        "engagement_total": 0,
                        "source_keywords": set(),
                        "xsec_token": xsec_token,
                    }
                candidate_map[user_id]["engagement_total"] += engagement
                candidate_map[user_id]["source_keywords"].add(kw)
                if not candidate_map[user_id].get("xsec_token") and xsec_token:
                    candidate_map[user_id]["xsec_token"] = xsec_token
        except Exception as e:
            errors.append({
                "step": f"search:{kw}",
                "error": str(e),
                "timestamp": dt.datetime.now().isoformat(),
            })
        time.sleep(args.sleep)

    candidates = list(candidate_map.values())
    for c in candidates:
        c["source_keywords"] = sorted(list(c["source_keywords"]))

    candidates.sort(key=lambda x: x["engagement_total"], reverse=True)
    selected = candidates[:5]

    accounts: List[Dict[str, Any]] = []

    for acc in selected:
        user_id = acc["user_id"]
        nickname = acc.get("nickname")
        xsec_token = acc.get("xsec_token") or ""
        account_entry: Dict[str, Any] = {
            "user_id": user_id,
            "nickname": nickname,
            "profile": {},
            "collections": [],
            "notes": [],
            "top_note": None,
        }

        try:
            success, msg, user_info = xhs_apis.get_user_info(user_id, cookies_str)
            if not success:
                raise Exception(msg)
            if user_info and "data" in user_info:
                user_profile = handle_user_info(user_info["data"], user_id)
                account_entry["profile"] = {
                    "user_id": user_profile.get("user_id"),
                    "nickname": user_profile.get("nickname"),
                    "bio": user_profile.get("desc"),
                    "follower_count": coerce_int(user_profile.get("fans")),
                    "note_count": coerce_int(user_profile.get("interaction")),
                    "verified": None,
                    "tags": user_profile.get("tags"),
                }
        except Exception as e:
            errors.append({
                "step": f"profile:{user_id}",
                "error": str(e),
                "timestamp": dt.datetime.now().isoformat(),
            })

        try:
            url = user_url(user_id, xsec_token or "", "pc_search")
            success, msg, all_notes = xhs_apis.get_user_all_notes(url, cookies_str)
            if not success:
                raise Exception(msg)
            if args.max_notes_per_user and len(all_notes) > args.max_notes_per_user:
                all_notes = all_notes[: args.max_notes_per_user]

            note_summaries: List[Dict[str, Any]] = []
            collection_map: Dict[str, List[Dict[str, Any]]] = {}

            for simple_note in all_notes:
                note_id = simple_note.get("note_id") or simple_note.get("id")
                note_token = simple_note.get("xsec_token") or simple_note.get("xsecToken")
                if not note_id or not note_token:
                    continue
                n_url = note_url(str(note_id), str(note_token), "pc_user")
                success, msg, note_info = xhs_apis.get_note_info(n_url, cookies_str)
                if not success:
                    errors.append({
                        "step": f"note:{note_id}",
                        "error": msg,
                        "timestamp": dt.datetime.now().isoformat(),
                    })
                    continue
                if not note_info or "data" not in note_info or not note_info["data"].get("items"):
                    continue
                item = note_info["data"]["items"][0]
                item["url"] = n_url
                detail = handle_note_info(item)
                summary = summarize_note(detail)
                note_summaries.append(summary)

                tags = summary.get("tags") or []
                collection_name = tags[0] if tags else "未分类"
                collection_map.setdefault(collection_name, []).append(summary)

                time.sleep(args.sleep)

            account_entry["notes"] = note_summaries

            # Build collections and pick top note per collection
            for cname, notes in collection_map.items():
                notes_sorted = sorted(
                    notes,
                    key=lambda n: coerce_int(n.get("like_count")) + coerce_int(n.get("collect_count")) + coerce_int(n.get("comment_count")),
                    reverse=True,
                )
                top_note = notes_sorted[0] if notes_sorted else None
                account_entry["collections"].append({
                    "collection_id": f"tag:{cname}",
                    "collection_name": cname,
                    "note_count": len(notes),
                    "top_note_id": top_note.get("note_id") if top_note else None,
                    "top_note": top_note,
                    "notes_counted": len(notes),
                })

            # If no collections, fallback to top note
            if not account_entry["collections"] and note_summaries:
                notes_sorted = sorted(
                    note_summaries,
                    key=lambda n: coerce_int(n.get("like_count")) + coerce_int(n.get("collect_count")) + coerce_int(n.get("comment_count")),
                    reverse=True,
                )
                account_entry["top_note"] = notes_sorted[0]
        except Exception as e:
            errors.append({
                "step": f"user_notes:{user_id}",
                "error": str(e),
                "timestamp": dt.datetime.now().isoformat(),
            })

        accounts.append(account_entry)

    raw = {
        "run_date": args.date,
        "keywords": keywords,
        "selected_accounts": selected,
        "accounts": accounts,
        "errors": errors,
    }

    out_path = os.path.join(RAW_DIR, f"xhs_raw_{args.date}.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(raw, f, ensure_ascii=False, indent=2)

    print(f"Wrote raw JSON: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
