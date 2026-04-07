#!/usr/bin/env python3
from __future__ import annotations

import csv
import json
import os
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urlparse

REPO_ROOT = Path(__file__).resolve().parents[4]
PAGE_DIR = REPO_ROOT / 'meridianjournal/demo/loop-console'
PACK_DIR = REPO_ROOT / 'meridianjournal/day2/content-pack'
REPLAY_PATH = REPO_ROOT / 'meridianjournal/day2/replay/2026-04-06-07-replay-log.csv'
MEMO_TEMPLATE_PATH = REPO_ROOT / 'meridianjournal/day2/replay/2026-04-07-2day-replay-decision-memo-template.md'
OUTPUT_PATH = PAGE_DIR / 'data/demo-snapshot.json'

STATUS_ORDER = ['completed', 'pending', 'risk']
TAG_GROUP_ORDER = ['状态', '平台', '内容对象', '资产格式', '存储位置', '业务字段']
WORKFLOW_ORDER = ['IDEA_CAPTURED', 'BRIEF_READY', 'DRAFT_READY', 'APPROVED', 'PUBLISHED', 'REPLAY_READY', 'REPLAY_ANALYZED']
SHIFTABLE_REPLAY_FIELDS = [
    'utm_campaign',
    'utm_content',
    't_plus_hours',
    'impressions',
    'likes',
    'comments',
    'saves_or_collects',
    'shares',
    'link_clicks',
    'newsletter_signups',
    'product_page_visits',
]


def page_href(path: Path) -> str:
    return os.path.relpath(path, PAGE_DIR).replace(os.sep, '/')


def repo_path(path: Path) -> str:
    return path.relative_to(REPO_ROOT).as_posix()


def split_sections(text: str, level: int) -> dict[str, str]:
    prefix = '#' * level + ' '
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for line in text.splitlines():
        if line.startswith(prefix):
            current = line[len(prefix):].strip()
            sections[current] = []
            continue
        if current is not None:
            sections[current].append(line)
    return {key: '\n'.join(value).strip() for key, value in sections.items()}


def extract_list_items(text: str) -> list[str]:
    items: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        numbered = re.match(r'^\d+\.\s+(.*)$', line)
        bullet = re.match(r'^-\s+(.*)$', line)
        if numbered:
            items.append(numbered.group(1).strip())
        elif bullet:
            items.append(bullet.group(1).strip())
    return items


def normalize_inline(value: str) -> str:
    value = value.strip()
    value = re.sub(r'^Cover:\s*', '', value)
    value = re.sub(r'^CTA:\s*', '', value)
    if value.startswith('`') and value.endswith('`'):
        value = value[1:-1]
    return value.strip()


def strip_backticks(value: str) -> str:
    value = value.strip()
    if value.startswith('`') and value.endswith('`'):
        return value[1:-1].strip()
    return value


def build_storage_locations(item_type: str) -> list[str]:
    base = ['day2/content-pack', 'day2/replay', 'demo/loop-console']
    if item_type in {'ig_post', 'pin'}:
        return base + ['day2/content-pack/assets']
    return base


def derive_campaign(url: str | None, fallback: str | None) -> str:
    if url:
        parsed = parse_qs(urlparse(url).query)
        value = parsed.get('utm_campaign', [None])[0]
        if value:
            return value
    return fallback or 'unknown_campaign'


def normalize_replay_row(row: dict[str, str]) -> dict[str, str]:
    normalized = {key: (value or '').strip() for key, value in row.items()}
    if (
        normalized.get('t_plus_hours')
        and not normalized['t_plus_hours'].isdigit()
        and normalized.get('impressions', '').isdigit()
    ):
        values = [normalized.get(field, '') for field in SHIFTABLE_REPLAY_FIELDS]
        shifted = values[1:] + ['']
        for field, value in zip(SHIFTABLE_REPLAY_FIELDS, shifted):
            normalized[field] = value
    return normalized


def derive_module_status(item: dict, replay_rows: list[dict]) -> dict[str, str]:
    production = 'completed' if ((item['sourceDocs'] and item['assetPaths']) or item['assetType'] == 'threads_post') else 'risk'

    management_required = [
        item['contentId'],
        item['platform'],
        item['assetType'],
        item['storageFormat'],
        item['storagePath'],
        item['campaign'],
        item['version'],
        item['sourceDocs'],
    ]
    management = 'completed' if all(management_required) else 'risk'

    has_publish_url = any((row.get('publish_url') or '').strip() for row in replay_rows)
    has_missing_url = any((row.get('data_quality_flag') or '').strip() == 'MISSING_URL' for row in replay_rows)
    distribution = 'completed' if has_publish_url else ('risk' if has_missing_url else 'pending')

    checkpoints = {int(row['t_plus_hours']): row for row in replay_rows if (row.get('t_plus_hours') or '').isdigit()}
    replay = 'completed'
    for hour in (2, 24):
        row = checkpoints.get(hour)
        if row is None:
            replay = 'pending' if replay != 'risk' else replay
            continue
        if (row.get('data_quality_flag') or '').strip():
            replay = 'risk'
            break
        if not (row.get('publish_url') or '').strip():
            replay = 'risk'
            break
        if not (row.get('impressions') or '').strip() or not (row.get('link_clicks') or '').strip():
            replay = 'pending' if replay != 'risk' else replay
    return {
        'production': production,
        'management': management,
        'distribution': distribution,
        'replay': replay,
    }


def aggregate_status(module_status: dict[str, str]) -> str:
    values = set(module_status.values())
    if 'risk' in values:
        return 'risk'
    if 'pending' in values:
        return 'pending'
    return 'completed'


def derive_workflow_stage(replay_rows: list[dict], has_publish_url: bool) -> str:
    has_clean_replay = bool(replay_rows) and all(not (row.get('data_quality_flag') or '').strip() for row in replay_rows)
    if has_clean_replay and any((row.get('t_plus_hours') or '').strip() == '24' for row in replay_rows):
        return 'REPLAY_ANALYZED'
    if replay_rows:
        return 'REPLAY_READY'
    if has_publish_url:
        return 'PUBLISHED'
    return 'APPROVED'


def parse_pack(pack_path: Path) -> dict:
    text = pack_path.read_text(encoding='utf-8')
    sections = split_sections(text, 2)
    match = re.match(r'(?P<date>\d{4}-\d{2}-\d{2})-social-pack-(?P<version>v\d+)\.md', pack_path.name)
    if not match:
        raise ValueError(f'Unexpected pack filename: {pack_path.name}')

    run_date = match.group('date')
    version = match.group('version')
    core_angle = strip_backticks(sections.get('Core angle', ''))

    image_assets = sections.get('Image assets (ready to post)', '')
    ig_assets = [PACK_DIR / path for path in re.findall(r'`(assets/[^`]*ig_post_[^`]+\.png)`', image_assets)]
    pin_assets = [PACK_DIR / path for path in re.findall(r'`(assets/[^`]*pin_[^`]+\.png)`', image_assets)]

    ig_heading = next(key for key in sections if key.startswith('IG Post'))
    ig_number = re.search(r'IG Post\s+(\d+)', ig_heading).group(1)
    ig_content_id = f'ig_post_{ig_number.zfill(2)}'
    ig_body = split_sections(sections[ig_heading], 3)
    carousel_lines = [normalize_inline(item) for item in extract_list_items(ig_body.get('Carousel (6 slides)', ''))]
    caption = '\n'.join(line.strip() for line in ig_body.get('Caption', '').splitlines() if line.strip())
    utm_links = re.findall(r'`(https?://[^`]+)`', ig_body.get('UTM links', ''))
    hashtags = [strip_backticks(item) for item in re.findall(r'`([^`]+)`', ig_body.get('Hashtags', ''))]

    pinterest_entries: list[dict] = []
    current_entry: dict | None = None
    for raw_line in sections.get('Pinterest (4 pins)', '').splitlines():
        line = raw_line.strip()
        title_match = re.match(r'^\d+\.\s+`(.+?)`', line)
        if title_match:
            if current_entry:
                pinterest_entries.append(current_entry)
            current_entry = {'title': title_match.group(1), 'linkNote': ''}
            continue
        if line.startswith('Link:') and current_entry is not None:
            current_entry['linkNote'] = line.replace('Link:', '').strip()
    if current_entry:
        pinterest_entries.append(current_entry)

    threads_lines = [strip_backticks(part) for part in re.findall(r'`([^`]+)`', sections.get('Threads (1 post)', ''))]
    publish_checklist = [normalize_inline(item) for item in extract_list_items(sections.get('Publish checklist', ''))]
    threads_match = re.search(r'`(threads_post_\d+)`', sections.get('Publish checklist', ''))
    threads_content_id = threads_match.group(1) if threads_match else f'threads_post_{ig_number.zfill(2)}'

    return {
        'runDate': run_date,
        'version': version,
        'coreAngle': core_angle,
        'sourceDoc': repo_path(pack_path),
        'sourceHref': page_href(pack_path),
        'ig': {
            'contentId': ig_content_id,
            'title': carousel_lines[0] if carousel_lines else core_angle,
            'hook': carousel_lines[0] if carousel_lines else core_angle,
            'cta': next((line for line in carousel_lines if 'link in bio' in line.lower() or 'playbook' in line.lower()), ''),
            'slides': carousel_lines,
            'caption': caption,
            'hashtags': hashtags,
            'assetPaths': [page_href(path) for path in ig_assets],
            'assetRepoPaths': [repo_path(path) for path in ig_assets],
            'productUrl': utm_links[0] if utm_links else '',
            'newsletterUrl': utm_links[1] if len(utm_links) > 1 else '',
        },
        'pinterest': [
            {
                'contentId': asset_path.stem,
                'title': pinterest_entries[index]['title'] if index < len(pinterest_entries) else asset_path.stem,
                'linkNote': pinterest_entries[index]['linkNote'] if index < len(pinterest_entries) else '',
                'assetPath': page_href(asset_path),
                'assetRepoPath': repo_path(asset_path),
            }
            for index, asset_path in enumerate(pin_assets)
        ],
        'threads': {
            'contentId': threads_content_id,
            'title': threads_lines[0] if threads_lines else core_angle,
            'text': '\n'.join(threads_lines),
        },
        'publishChecklist': publish_checklist,
    }


def read_replay_rows() -> dict[str, list[dict]]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    with REPLAY_PATH.open(encoding='utf-8') as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            normalized = normalize_replay_row(row)
            grouped[normalized['content_id']].append(normalized)
    return grouped


def build_items(packs: list[dict], replay_rows_by_content: dict[str, list[dict]]) -> list[dict]:
    items: list[dict] = []
    for pack in packs:
        common_source_docs = [pack['sourceDoc'], repo_path(REPLAY_PATH)]
        common_source_hrefs = [pack['sourceHref'], page_href(REPLAY_PATH)]

        ig = pack['ig']
        ig_rows = replay_rows_by_content.get(ig['contentId'], [])
        ig_campaign = derive_campaign(ig['productUrl'], ig_rows[0]['utm_campaign'] if ig_rows else None)
        ig_has_publish_url = any((row.get('publish_url') or '').strip() for row in ig_rows)
        ig_item = {
            'contentId': ig['contentId'],
            'platform': 'instagram',
            'assetType': 'ig_post',
            'storageFormat': 'png',
            'storageFormats': ['png', 'md', 'csv', 'url'],
            'storagePath': 'day2/content-pack/assets',
            'storagePaths': build_storage_locations('ig_post'),
            'campaign': ig_campaign,
            'version': pack['version'],
            'title': ig['title'],
            'summary': ig['caption'].split('\n')[0] if ig['caption'] else pack['coreAngle'],
            'sourceDoc': pack['sourceDoc'],
            'sourceDocs': common_source_docs,
            'sourceHrefs': common_source_hrefs,
            'assetPaths': ig['assetPaths'],
            'assetRepoPaths': ig['assetRepoPaths'],
            'narrative': {
                'coreAngle': pack['coreAngle'],
                'hook': ig['hook'],
                'caption': ig['caption'],
                'cta': ig['cta'],
            },
            'riskFlag': ' | '.join(sorted({row['data_quality_flag'] for row in ig_rows if row.get('data_quality_flag')})),
            'notes': '',
        }
        ig_item['moduleStatus'] = derive_module_status(ig_item, ig_rows)
        ig_item['status'] = aggregate_status(ig_item['moduleStatus'])
        ig_item['workflowStage'] = derive_workflow_stage(ig_rows, ig_has_publish_url)
        items.append(ig_item)

        for pin in pack['pinterest']:
            pin_rows = replay_rows_by_content.get(pin['contentId'], [])
            pin_campaign = pin_rows[0]['utm_campaign'] if pin_rows else ig_campaign
            pin_has_publish_url = any((row.get('publish_url') or '').strip() for row in pin_rows)
            pin_item = {
                'contentId': pin['contentId'],
                'platform': 'pinterest',
                'assetType': 'pin',
                'storageFormat': 'png',
                'storageFormats': ['png', 'md', 'csv', 'url'],
                'storagePath': 'day2/content-pack/assets',
                'storagePaths': build_storage_locations('pin'),
                'campaign': pin_campaign,
                'version': pack['version'],
                'title': pin['title'],
                'summary': pin['linkNote'] or pack['coreAngle'],
                'sourceDoc': pack['sourceDoc'],
                'sourceDocs': common_source_docs,
                'sourceHrefs': common_source_hrefs,
                'assetPaths': [pin['assetPath']],
                'assetRepoPaths': [pin['assetRepoPath']],
                'narrative': {
                    'coreAngle': pack['coreAngle'],
                    'hook': pin['title'],
                    'caption': pin['linkNote'],
                    'cta': 'Open linked playbook or newsletter',
                },
                'riskFlag': ' | '.join(sorted({row['data_quality_flag'] for row in pin_rows if row.get('data_quality_flag')})),
                'notes': '',
            }
            pin_item['moduleStatus'] = derive_module_status(pin_item, pin_rows)
            pin_item['status'] = aggregate_status(pin_item['moduleStatus'])
            pin_item['workflowStage'] = derive_workflow_stage(pin_rows, pin_has_publish_url)
            items.append(pin_item)

        threads = pack['threads']
        thread_rows = replay_rows_by_content.get(threads['contentId'], [])
        thread_campaign = thread_rows[0]['utm_campaign'] if thread_rows else ig_campaign
        thread_has_publish_url = any((row.get('publish_url') or '').strip() for row in thread_rows)
        thread_item = {
            'contentId': threads['contentId'],
            'platform': 'threads',
            'assetType': 'threads_post',
            'storageFormat': 'md',
            'storageFormats': ['md', 'csv', 'url'],
            'storagePath': 'day2/content-pack',
            'storagePaths': build_storage_locations('threads_post'),
            'campaign': thread_campaign,
            'version': pack['version'],
            'title': threads['title'],
            'summary': threads['text'].split('\n')[0] if threads['text'] else pack['coreAngle'],
            'sourceDoc': pack['sourceDoc'],
            'sourceDocs': common_source_docs,
            'sourceHrefs': common_source_hrefs,
            'assetPaths': [],
            'assetRepoPaths': [],
            'narrative': {
                'coreAngle': pack['coreAngle'],
                'hook': threads['title'],
                'caption': threads['text'],
                'cta': 'Drive readers back to the playbook / newsletter ecosystem',
            },
            'riskFlag': ' | '.join(sorted({row['data_quality_flag'] for row in thread_rows if row.get('data_quality_flag')})),
            'notes': '',
        }
        thread_item['moduleStatus'] = derive_module_status(thread_item, thread_rows)
        thread_item['status'] = aggregate_status(thread_item['moduleStatus'])
        thread_item['workflowStage'] = derive_workflow_stage(thread_rows, thread_has_publish_url)
        items.append(thread_item)

    for item in items:
        business_tags = [f"campaign:{item['campaign']}", f"version:{item['version']}", f"risk_flag:{item['riskFlag'] or 'NONE'}"]
        item['tagValues'] = {
            '状态': [item['workflowStage']],
            '平台': [item['platform']],
            '内容对象': [item['assetType']],
            '资产格式': item['storageFormats'],
            '存储位置': item['storagePaths'],
            '业务字段': business_tags,
        }
    return items


def build_tag_tree(items: list[dict]) -> list[dict]:
    tree = []
    for group in TAG_GROUP_ORDER:
        values = []
        seen = set()
        for item in items:
            for value in item['tagValues'][group]:
                if value in seen:
                    continue
                seen.add(value)
                values.append({'label': value, 'value': value})
        if group == '状态':
            values.sort(key=lambda entry: WORKFLOW_ORDER.index(entry['value']) if entry['value'] in WORKFLOW_ORDER else len(WORKFLOW_ORDER))
        else:
            values.sort(key=lambda entry: entry['value'])
        tree.append({'group': group, 'children': values})
    return tree


def build_outputs(packs: list[dict]) -> list[dict]:
    latest_pack = packs[-1]
    return [
        {
            'id': latest_pack['ig']['contentId'],
            'title': '最新 IG 图文',
            'platform': 'instagram',
            'type': 'content',
            'runDate': latest_pack['runDate'],
            'status': 'completed',
            'summary': latest_pack['ig']['hook'],
            'assetPaths': latest_pack['ig']['assetPaths'][:3],
            'sourceDocs': [latest_pack['sourceDoc']],
            'sourceHrefs': [latest_pack['sourceHref']],
            'route': 'production',
            'targetId': latest_pack['ig']['contentId'],
        },
        {
            'id': f"pins_{latest_pack['runDate']}",
            'title': '最新 Pinterest Pins',
            'platform': 'pinterest',
            'type': 'content',
            'runDate': latest_pack['runDate'],
            'status': 'completed',
            'summary': f"{len(latest_pack['pinterest'])} 条 pin 已生成，等待发布与回填。",
            'assetPaths': [entry['assetPath'] for entry in latest_pack['pinterest']],
            'sourceDocs': [latest_pack['sourceDoc']],
            'sourceHrefs': [latest_pack['sourceHref']],
            'route': 'production',
            'targetId': latest_pack['pinterest'][0]['contentId'],
        },
        {
            'id': latest_pack['threads']['contentId'],
            'title': '最新 Threads 文案',
            'platform': 'threads',
            'type': 'content',
            'runDate': latest_pack['runDate'],
            'status': 'completed',
            'summary': latest_pack['threads']['text'].split('\n')[0],
            'assetPaths': [],
            'sourceDocs': [latest_pack['sourceDoc']],
            'sourceHrefs': [latest_pack['sourceHref']],
            'route': 'production',
            'targetId': latest_pack['threads']['contentId'],
        },
        {
            'id': 'replay-log',
            'title': '当前 Replay CSV',
            'platform': 'system',
            'type': 'doc',
            'runDate': latest_pack['runDate'],
            'status': 'risk',
            'summary': '真实 replay 表已接入，但 publish_url 与关键指标仍缺失。',
            'assetPaths': [],
            'sourceDocs': [repo_path(REPLAY_PATH)],
            'sourceHrefs': [page_href(REPLAY_PATH)],
            'route': 'replay',
            'targetId': '',
        },
        {
            'id': 'replay-memo-template',
            'title': '决策 Memo 模板',
            'platform': 'system',
            'type': 'doc',
            'runDate': latest_pack['runDate'],
            'status': 'pending',
            'summary': '当前仍是模板，待真实数据回填后转为正式 memo。',
            'assetPaths': [],
            'sourceDocs': [repo_path(MEMO_TEMPLATE_PATH)],
            'sourceHrefs': [page_href(MEMO_TEMPLATE_PATH)],
            'route': 'replay',
            'targetId': '',
        },
        {
            'id': f"pack_{latest_pack['runDate']}",
            'title': '最新内容包',
            'platform': 'system',
            'type': 'doc',
            'runDate': latest_pack['runDate'],
            'status': 'completed',
            'summary': latest_pack['coreAngle'],
            'assetPaths': [],
            'sourceDocs': [latest_pack['sourceDoc']],
            'sourceHrefs': [latest_pack['sourceHref']],
            'route': 'production',
            'targetId': latest_pack['ig']['contentId'],
        },
    ]


def build_modules(items: list[dict]) -> list[dict]:
    definitions = [
        ('production', '01 内容生产', '内容包、封面、文案与图片资产已经成型，当前重点是维持产出连续性。'),
        ('management', '02 内容管理', '标签树与对象元数据已进入 MVP，可视化梳理内容对象和存储格式。'),
        ('distribution', '03 内容分发', '当前仍为手动分发模式，发布 URL 和时间戳回填是主要风险源。'),
        ('replay', '04 数据回测', '真实 CSV 已接入，但当前关键字段缺失，结论可信度仍偏低。'),
    ]
    modules = []
    for module_id, label, summary in definitions:
        counter = Counter(item['moduleStatus'][module_id] for item in items)
        counts = {status: counter.get(status, 0) for status in STATUS_ORDER}
        status = 'risk' if counts['risk'] else 'pending' if counts['pending'] else 'completed'
        modules.append({
            'id': module_id,
            'label': label,
            'status': status,
            'counts': counts,
            'summary': summary,
        })
    return modules


def build_distribution_details(items: list[dict], replay_rows_by_content: dict[str, list[dict]]) -> list[dict]:
    rows = []
    for item in items:
        replay_rows = replay_rows_by_content.get(item['contentId'], [])
        t2 = next((row for row in replay_rows if row.get('t_plus_hours') == '2'), None)
        t24 = next((row for row in replay_rows if row.get('t_plus_hours') == '24'), None)
        publish_url = next(((row.get('publish_url') or '').strip() for row in replay_rows if (row.get('publish_url') or '').strip()), '')
        publish_time = next(((row.get('publish_time_local') or '').strip() for row in replay_rows if (row.get('publish_time_local') or '').strip()), '')
        risk_notes = []
        if not publish_url:
            risk_notes.append('publish_url 缺失')
        if not publish_time:
            risk_notes.append('publish_time_local 未回填')
        risk_notes.append('当前仍为手动分发')
        rows.append({
            'contentId': item['contentId'],
            'platform': item['platform'],
            'status': item['moduleStatus']['distribution'],
            'publishUrl': publish_url,
            'publishTimeLocal': publish_time,
            'campaign': item['campaign'],
            'sourceHref': item['sourceHrefs'][0],
            'checkpoints': {
                '2h': 'risk' if t2 and (t2.get('data_quality_flag') or '').strip() else ('completed' if t2 else 'pending'),
                '24h': 'risk' if t24 and (t24.get('data_quality_flag') or '').strip() else ('completed' if t24 else 'pending'),
            },
            'riskNotes': risk_notes,
        })
    return rows


def build_replay_details(items: list[dict], replay_rows_by_content: dict[str, list[dict]]) -> list[dict]:
    details = []
    for item in items:
        row_map = {int(row['t_plus_hours']): row for row in replay_rows_by_content.get(item['contentId'], []) if (row.get('t_plus_hours') or '').isdigit()}
        checkpoints = []
        for hour in (2, 24):
            row = row_map.get(hour)
            if row is None:
                checkpoints.append({
                    'hour': hour,
                    'status': 'pending',
                    'publishUrl': '',
                    'impressions': '',
                    'linkClicks': '',
                    'dataQualityFlag': '',
                })
                continue
            status = 'completed'
            if (row.get('data_quality_flag') or '').strip() or not (row.get('publish_url') or '').strip():
                status = 'risk'
            elif not (row.get('impressions') or '').strip() or not (row.get('link_clicks') or '').strip():
                status = 'pending'
            checkpoints.append({
                'hour': hour,
                'status': status,
                'publishUrl': (row.get('publish_url') or '').strip(),
                'impressions': (row.get('impressions') or '').strip(),
                'linkClicks': (row.get('link_clicks') or '').strip(),
                'dataQualityFlag': (row.get('data_quality_flag') or '').strip(),
            })
        details.append({
            'contentId': item['contentId'],
            'platform': item['platform'],
            'status': item['moduleStatus']['replay'],
            'workflowStage': item['workflowStage'],
            'checkpoints': checkpoints,
        })
    return details


def build_snapshot() -> dict:
    pack_paths = sorted(PACK_DIR.glob('*-social-pack-v2.md'))
    packs = [parse_pack(path) for path in pack_paths]
    replay_rows_by_content = read_replay_rows()
    items = build_items(packs, replay_rows_by_content)
    modules = build_modules(items)
    outputs = build_outputs(packs)
    tag_tree = build_tag_tree(items)

    latest_updated = max([*(path.stat().st_mtime for path in pack_paths), REPLAY_PATH.stat().st_mtime])
    latest_campaign = derive_campaign(packs[-1]['ig']['productUrl'], packs[-1]['runDate'])

    blockers = [
        {'title': '账号权限仍在推进', 'status': 'pending', 'detail': 'IG Business / Threads / Pinterest 权限核验仍是当前外部依赖。'},
        {'title': 'publish_url 缺失', 'status': 'risk', 'detail': '当前 replay CSV 中所有内容对象仍标记 MISSING_URL。'},
        {'title': '回测核心指标缺失', 'status': 'risk', 'detail': 'impressions / link_clicks 尚未回填，当前结论只能视作低可信度。'},
        {'title': '自动分发待上线', 'status': 'pending', 'detail': 'MVP 明确保持手动分发，自动动作只保留准操作入口。'},
    ]

    decision = {
        'confidence': 'LOW',
        'keep': [
            '保留反常识标题 + systems lens 的解释框架。',
            '保留 IG / Pinterest / Threads 围绕同一核心角度拆分的内容组织方式。',
        ],
        'stop': [
            '停止在没有 publish_url 的情况下将分发视为完成。',
            '停止在关键指标缺失时给出高确定性结论。',
        ],
        'testNext': [
            '对比工具型 hook 与解释型 hook 的点击与收藏差异。',
            '对比 product CTA 与 newsletter CTA 的转化信号。',
            '对比 IG 封面表达与 Pinterest 标题表达的复用效率。',
        ],
        'note': '当前数据仍以风险信号为主，演示时应明确说明：这是“真实数据接入、低可信度回测”的 MVP 状态。',
    }

    actions = [
        {'id': 'build-pack', 'module': 'production', 'label': '生成内容包', 'availability': 'mvp-readonly', 'message': 'MVP 中为只读展示，未来会接入真实内容生成链路。'},
        {'id': 'cover-variants', 'module': 'production', 'label': '生成封面变体', 'availability': 'mvp-readonly', 'message': 'MVP 中仅展示动作入口，未来会接入封面批量生成。'},
        {'id': 'sync-claude', 'module': 'production', 'label': '同步 Claude 决策', 'availability': 'future-live', 'message': '未来版本会把 ClaudeCode 的策略决策直接挂进生产流。'},
        {'id': 'publish-checklist', 'module': 'distribution', 'label': '生成发布清单', 'availability': 'mvp-readonly', 'message': 'MVP 中只展示清单与状态，不会写回数据。'},
        {'id': 'open-pack', 'module': 'distribution', 'label': '打开待发布包', 'availability': 'mvp-readonly', 'message': 'MVP 中通过静态文档跳转查看待发布包。'},
        {'id': 'auto-distribute', 'module': 'distribution', 'label': '自动分发（待上线）', 'availability': 'future-live', 'message': '自动分发明确属于下一阶段，当前只保留界面占位。'},
        {'id': 'replay-refresh', 'module': 'replay', 'label': '刷新回测快照', 'availability': 'mvp-readonly', 'message': 'MVP 中通过重新生成 demo-snapshot.json 刷新页面数据。'},
    ]

    summary_counts = Counter(module['status'] for module in modules)
    return {
        'generatedAt': datetime.now().isoformat(timespec='seconds'),
        'summary': {
            'pending': summary_counts.get('pending', 0),
            'risk': summary_counts.get('risk', 0),
            'completed': summary_counts.get('completed', 0),
            'activeCampaign': latest_campaign,
            'window': f"{packs[0]['runDate']} -> {packs[-1]['runDate']}",
            'lastUpdated': datetime.fromtimestamp(latest_updated).strftime('%Y-%m-%d %H:%M'),
        },
        'modules': modules,
        'outputs': outputs,
        'items': items,
        'tagTree': tag_tree,
        'actions': actions,
        'blockers': blockers,
        'views': {
            'production': {'packs': packs},
            'distribution': {'manualMode': True, 'checklist': packs[-1]['publishChecklist'], 'rows': build_distribution_details(items, replay_rows_by_content)},
            'replay': {'rows': build_replay_details(items, replay_rows_by_content), 'decision': decision, 'confidence': decision['confidence']},
        },
    }


def main() -> None:
    snapshot = build_snapshot()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Wrote snapshot to {OUTPUT_PATH}')


if __name__ == '__main__':
    main()
