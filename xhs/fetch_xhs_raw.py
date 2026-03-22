#!/usr/bin/env python3
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import time
from typing import Any, Dict, List, Optional, Tuple

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KEYWORDS_PATH = os.path.join(BASE_DIR, "keywords.md")
RAW_DIR = os.path.join(os.path.dirname(__file__), "raw")

MCPORTER_BIN = os.environ.get("MCPORTER_BIN", "/opt/homebrew/bin/mcporter")

ENDPOINTS = {
    "search": "xiaohongshu.search_feeds",
    "profile": "xiaohongshu.user_profile",
    "collections": "xiaohongshu.user_collections",
    "user_notes": "xiaohongshu.user_notes",
    "collection_notes": "xiaohongshu.collection_notes",
    "note_detail": "xiaohongshu.note_detail",
}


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


def _extract_json_fragment(text: str) -> Optional[str]:
    # Try to extract a JSON object or array from noisy stdout
    obj_match = re.search(r"\{[\s\S]*\}", text)
    arr_match = re.search(r"\[[\s\S]*\]", text)
    if obj_match:
        return obj_match.group(0)
    if arr_match:
        return arr_match.group(0)
    return None


def parse_json_output(text: str) -> Optional[Any]:
    text = text.strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except Exception:
        frag = _extract_json_fragment(text)
        if not frag:
            return None
        try:
            return json.loads(frag)
        except Exception:
            return None


def call_mcporter(endpoint: str, param: Optional[str], errors: List[Dict[str, Any]], context: str) -> Optional[Any]:
    cmd = [MCPORTER_BIN, "call", endpoint]
    if param:
        cmd.append(param)
    try:
        res = subprocess.run(cmd, capture_output=True, text=True)
    except Exception as e:
        errors.append({
            "step": context,
            "error": f"exec_failed: {e}",
            "timestamp": dt.datetime.now().isoformat(),
        })
        return None

    if res.returncode != 0:
        errors.append({
            "step": context,
            "error": f"mcporter_exit_{res.returncode}: {res.stderr.strip()}",
            "timestamp": dt.datetime.now().isoformat(),
        })
        return None

    data = parse_json_output(res.stdout)
    if data is None:
        errors.append({
            "step": context,
            "error": "parse_failed: stdout not valid json",
            "timestamp": dt.datetime.now().isoformat(),
        })
        return None
    return data


def coerce_int(val: Any) -> int:
    try:
        if val is None:
            return 0
        if isinstance(val, str):
            return int(float(val))
        return int(val)
    except Exception:
        return 0


def extract_items(obj: Any) -> List[Dict[str, Any]]:
    if obj is None:
        return []
    if isinstance(obj, list):
        return [x for x in obj if isinstance(x, dict)]
    if isinstance(obj, dict):
        for key in ["items", "data", "notes", "feeds", "list"]:
            if key in obj and isinstance(obj[key], list):
                return [x for x in obj[key] if isinstance(x, dict)]
    return []


def extract_author(note: Dict[str, Any]) -> Tuple[Optional[str], Optional[str]]:
    for key in ["user", "author", "note_user", "userInfo", "user_info"]:
        if key in note and isinstance(note[key], dict):
            user = note[key]
            user_id = user.get("user_id") or user.get("id") or user.get("uid")
            nickname = user.get("nickname") or user.get("name")
            return str(user_id) if user_id is not None else None, nickname
    # Fallback: flat fields
    user_id = note.get("user_id") or note.get("uid")
    nickname = note.get("nickname") or note.get("author")
    return (str(user_id) if user_id is not None else None), nickname


def extract_engagement(note: Dict[str, Any]) -> int:
    like = note.get("like_count") or note.get("liked_count") or note.get("likes")
    collect = note.get("collect_count") or note.get("collected_count") or note.get("collects")
    comment = note.get("comment_count") or note.get("comments_count") or note.get("comments")
    return coerce_int(like) + coerce_int(collect) + coerce_int(comment)


def extract_note_basic(note: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "note_id": note.get("note_id") or note.get("id") or note.get("nid"),
        "title": note.get("title") or note.get("displayTitle") or note.get("desc"),
        "note_type": note.get("note_type") or note.get("type"),
        "publish_time": note.get("publish_time") or note.get("time") or note.get("timestamp"),
        "like_count": coerce_int(note.get("like_count") or note.get("liked_count") or note.get("likes")),
        "collect_count": coerce_int(note.get("collect_count") or note.get("collected_count") or note.get("collects")),
        "comment_count": coerce_int(note.get("comment_count") or note.get("comments_count") or note.get("comments")),
        "share_count": coerce_int(note.get("share_count") or note.get("shared_count") or note.get("shares")),
    }


def extract_note_detail(obj: Any) -> Dict[str, Any]:
    if isinstance(obj, dict):
        note = obj.get("note") if isinstance(obj.get("note"), dict) else obj
    else:
        return {}
    return {
        "content_text": note.get("content_text") or note.get("desc") or note.get("content"),
        "cover_url": note.get("cover_url") or note.get("cover") or note.get("image"),
        "media_urls": note.get("media_urls") or note.get("images") or note.get("video_urls"),
        "topics": note.get("topics") or note.get("topic") or note.get("hashtags"),
        "mentions": note.get("mentions") or note.get("at_users"),
        "location": note.get("location") or note.get("geo"),
    }


def extract_profile(obj: Any, fallback_nickname: Optional[str]) -> Dict[str, Any]:
    user = obj.get("user") if isinstance(obj, dict) and isinstance(obj.get("user"), dict) else obj
    if not isinstance(user, dict):
        user = {}
    return {
        "user_id": user.get("user_id") or user.get("id") or user.get("uid"),
        "nickname": user.get("nickname") or user.get("name") or fallback_nickname,
        "bio": user.get("bio") or user.get("desc") or user.get("signature"),
        "follower_count": coerce_int(user.get("follower_count") or user.get("followers") or user.get("fans")),
        "note_count": coerce_int(user.get("note_count") or user.get("notes") or user.get("posts")),
        "verified": user.get("verified") or user.get("is_verified"),
        "tags": user.get("tags") or user.get("tag_list") or user.get("fields"),
    }


def extract_collections(obj: Any) -> List[Dict[str, Any]]:
    items = extract_items(obj)
    collections: List[Dict[str, Any]] = []
    for c in items:
        collections.append({
            "collection_id": c.get("collection_id") or c.get("id") or c.get("cid"),
            "collection_name": c.get("collection_name") or c.get("name") or c.get("title"),
            "note_count": coerce_int(c.get("note_count") or c.get("count")),
            "top_note_id": c.get("top_note_id") or c.get("topNoteId"),
        })
    return collections


def choose_top_note(notes: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not notes:
        return None
    def score(n: Dict[str, Any]) -> int:
        return coerce_int(n.get("like_count")) + coerce_int(n.get("collect_count")) + coerce_int(n.get("comment_count"))
    return sorted(notes, key=score, reverse=True)[0]


def fetch_notes_for_collection(collection_id: str, errors: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    data = call_mcporter(ENDPOINTS["collection_notes"], f"collection_id:{collection_id}", errors, "collection_notes")
    items = extract_items(data)
    return [extract_note_basic(x) for x in items]


def fetch_notes_for_user(user_id: str, errors: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    data = call_mcporter(ENDPOINTS["user_notes"], f"user_id:{user_id}", errors, "user_notes")
    items = extract_items(data)
    return [extract_note_basic(x) for x in items]


def fetch_note_detail(note_id: str, errors: List[Dict[str, Any]]) -> Dict[str, Any]:
    data = call_mcporter(ENDPOINTS["note_detail"], f"note_id:{note_id}", errors, "note_detail")
    return extract_note_detail(data)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="YYYY-MM-DD", default=dt.date.today().isoformat())
    parser.add_argument("--sleep", type=float, default=0.5, help="sleep seconds between API calls")
    args = parser.parse_args()

    os.makedirs(RAW_DIR, exist_ok=True)

    keywords = read_keywords(KEYWORDS_PATH)
    if not keywords:
        print(f"No keywords found in {KEYWORDS_PATH}")
        return 1

    errors: List[Dict[str, Any]] = []

    # Search and aggregate candidates
    candidate_map: Dict[str, Dict[str, Any]] = {}
    for kw in keywords:
        data = call_mcporter(ENDPOINTS["search"], f"keyword:{kw}", errors, f"search:{kw}")
        items = extract_items(data)
        for note in items:
            user_id, nickname = extract_author(note)
            if not user_id:
                continue
            engagement = extract_engagement(note)
            if user_id not in candidate_map:
                candidate_map[user_id] = {
                    "user_id": user_id,
                    "nickname": nickname,
                    "engagement_total": 0,
                    "source_keywords": set(),
                }
            candidate_map[user_id]["engagement_total"] += engagement
            candidate_map[user_id]["source_keywords"].add(kw)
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
        account_entry: Dict[str, Any] = {
            "user_id": user_id,
            "nickname": nickname,
            "profile": {},
            "collections": [],
            "notes": [],
            "top_note": None,
        }

        profile_data = call_mcporter(ENDPOINTS["profile"], f"user_id:{user_id}", errors, "profile")
        if profile_data is not None:
            account_entry["profile"] = extract_profile(profile_data, nickname)
        time.sleep(args.sleep)

        collections_data = call_mcporter(ENDPOINTS["collections"], f"user_id:{user_id}", errors, "collections")
        collections = extract_collections(collections_data)

        if collections:
            for c in collections:
                cid = c.get("collection_id")
                if not cid:
                    continue
                notes = fetch_notes_for_collection(str(cid), errors)
                top_note = choose_top_note(notes)
                if top_note and top_note.get("note_id"):
                    detail = fetch_note_detail(str(top_note["note_id"]), errors)
                    top_note["detail"] = detail
                c["top_note"] = top_note
                c["notes_counted"] = len(notes)
                account_entry["collections"].append(c)
                time.sleep(args.sleep)
        else:
            # Fallback to all notes
            notes = fetch_notes_for_user(str(user_id), errors)
            account_entry["notes"] = notes
            top_note = choose_top_note(notes)
            if top_note and top_note.get("note_id"):
                detail = fetch_note_detail(str(top_note["note_id"]), errors)
                top_note["detail"] = detail
            account_entry["top_note"] = top_note
            time.sleep(args.sleep)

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
