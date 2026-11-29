#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M4.1 课程 brief 生成器：主题 / 笔记 → 结构化 brief → 六幕 IR。

用法：
  # 真实模型：先起本地代理，再让代理把主题写成 brief
  python m4_brief_gen.py --topic "牛顿第三定律" --subject physics --mode model --out m4_brief_newton_ai.json --deck-out m4_newton_ai.ir.json

  # 离线联调：用仓库内的牛顿 fixture 验证完整 JSON / HTTP / 生成链路
  python m4_brief_gen.py --topic "牛顿第三定律" --mode mock --out m4_brief_newton.json --deck-out m4_newton_full.ir.json

  # 只有主题、没有模型：输出明确标注为骨架的 brief，不冒充课程内容
  python m4_brief_gen.py --topic "牛顿第三定律" --subject physics --mode offline --out m4_brief_newton_skeleton.json

只使用 Python 标准库；模型请求走本地代理，Key 不进入网页 / 命令行 / 仓库。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'schema'))

from m4_generate import (  # noqa: E402
    SUBJECTS,
    SUBJECT_ALIASES,
    build_deck,
    default_brief,
)
from validate_s1_s6 import validate as validate_deck  # noqa: E402

DEFAULT_ENDPOINT = 'http://127.0.0.1:8788/api/chat'
DEFAULT_FIXTURE = ROOT / 'm4_brief_newton.json'

SYSTEM_PROMPT = (
    '你是星火次时代交互引擎的课程设计器。你的唯一任务是把一个课程主题设计成一份'
    '可直接编译成六幕交互课件的 JSON brief。只输出严格 JSON 对象：不要 Markdown、'
    '不要代码围栏、不要解释、不要前后缀。内容要具体到能上课，不要写“第 1 点”'
    '“骨架稿”“待补”这类占位话。'
)

BRIEF_TEMPLATE = """{
  "title": "课程标题（4–28 字）",
  "subject": "math | physics | chinese | other",
  "audience": "学段，例如 初二 / 高一",
  "duration": "例如 12min",
  "coreQuestion": "开场要问的核心问题，必须具体、有张力",
  "coverTags": ["三个概念标签，2–6 字"],
  "lead": "拆解页的引导语，一句话说清先比较什么",
  "pointsHeading": "拆解页标题，点出这页要纠正的直觉",
  "points": [
    {"title": "2–8 字小标题", "body": "一条能上课的解释，30–80 字"}
  ],
  "aside": "拆解页的一句金句",
  "check": {
    "prompt": "判断页问题",
    "correct": "正确选项",
    "distractors": ["错误选项 1", "错误选项 2"],
    "feedback": "答对后的解释",
    "retryNote": "答错时回到上一页看哪两条"
  },
  "table": {
    "heading": "对照表标题",
    "lead": "一句表前引导",
    "columns": ["维度", "对象 A", "对象 B"],
    "rows": [["维度 1", "A 的值", "B 的值"]],
    "highlightCol": 1,
    "note": "表后注脚"
  },
  "compare": {
    "heading": "两种理解对照标题",
    "lead": "一句引导",
    "left": {"title": "左边", "note": "左边代表什么"},
    "right": {"title": "右边", "note": "右边代表什么"},
    "rows": [{"label": "比较维度", "left": "左栏", "right": "右栏"}],
    "verdict": "对照后的结论"
  },
  "chat": {
    "opener": "老师开场问题",
    "system": "老师的提问方式，不直接给答案",
    "seed": "学生第一句真实困惑",
    "cards": [{"question": "学生会问的问题", "answer": "离线卡回答"}],
    "boardKicker": "S5 · 小标签",
    "boardTitle": "提问板标题",
    "boardNote": "提问板说明",
    "boardTags": ["三个标签"],
    "inputHint": "输入框示例"
  },
  "summary": {
    "line1": "第一句收束，带 ____",
    "line2": "第二句收束，带 ____",
    "prompt": "填空提示",
    "blanks": [
      {"id": "summary-1", "acceptedAnswers": ["答案 1", "同义答案"], "feedback": "第一空解释"},
      {"id": "summary-2", "acceptedAnswers": ["答案 2", "同义答案"], "feedback": "第二空解释"}
    ],
    "failHint": "填错时回看哪一行"
  }
}"""


def _brief_text(value) -> str:
    return str(value or '').strip()


def _as_list(value):
    return value if isinstance(value, list) else []


def validate_brief(brief: dict) -> list[str]:
    """检查 brief 是否有足够内容生成一节课；不检查 IR 结构。"""
    errors: list[str] = []
    if not isinstance(brief, dict):
        return ['brief 必须是 JSON object']
    title = _brief_text(brief.get('title'))
    if not 2 <= len(title) <= 40:
        errors.append('title 需要 2–40 字')
    if SUBJECT_ALIASES.get(_brief_text(brief.get('subject')).lower()) not in SUBJECTS:
        errors.append('subject 必须是 math / physics / chinese / other')
    for key in ('audience', 'duration', 'coreQuestion', 'lead', 'pointsHeading', 'aside'):
        if not _brief_text(brief.get(key)):
            errors.append(f'{key} 不能为空')
    core = _brief_text(brief.get('coreQuestion'))
    if len(core) < 8:
        errors.append('coreQuestion 至少 8 字，要具体')
    cover_tags = _as_list(brief.get('coverTags'))
    if not 3 <= len(cover_tags) <= 4 or any(not _brief_text(t) for t in cover_tags):
        errors.append('coverTags 需要 3–4 个非空标签')

    points = _as_list(brief.get('points'))
    if len(points) != 4:
        errors.append('points 必须恰好 4 条')
    point_titles = []
    for i, point in enumerate(points, 1):
        if not isinstance(point, dict):
            errors.append(f'points[{i}] 必须是 object')
            continue
        pt = _brief_text(point.get('title'))
        body = _brief_text(point.get('body') or point.get('text'))
        if not 2 <= len(pt) <= 12:
            errors.append(f'points[{i}].title 需要 2–12 字')
        if len(body) < 16:
            errors.append(f'points[{i}].body 至少 16 字')
        if pt:
            point_titles.append(pt)
    if len(set(point_titles)) != len(point_titles):
        errors.append('points 标题不能重复')

    check = brief.get('check')
    if not isinstance(check, dict):
        errors.append('check 必须是 object')
    else:
        for key in ('prompt', 'correct', 'feedback', 'retryNote'):
            if not _brief_text(check.get(key)):
                errors.append(f'check.{key} 不能为空')
        distractors = _as_list(check.get('distractors'))
        if len(distractors) != 2 or any(not _brief_text(d) for d in distractors):
            errors.append('check.distractors 必须恰好 2 个非空选项')
        if _brief_text(check.get('correct')) in {_brief_text(d) for d in distractors}:
            errors.append('check.correct 不能同时出现在 distractors')

    table = brief.get('table')
    if not isinstance(table, dict):
        errors.append('table 必须是 object')
    else:
        columns = _as_list(table.get('columns'))
        rows = _as_list(table.get('rows'))
        if len(columns) != 3 or any(not _brief_text(c) for c in columns):
            errors.append('table.columns 必须恰好 3 个非空列')
        if len(rows) != 4:
            errors.append('table.rows 必须恰好 4 行')
        for i, row in enumerate(rows, 1):
            cells = _as_list(row)
            if len(cells) != 3 or any(not _brief_text(c) for c in cells):
                errors.append(f'table.rows[{i}] 必须恰好 3 个非空单元格')
        highlight = table.get('highlightCol', 1)
        if not isinstance(highlight, int) or not 0 <= highlight < len(columns):
            errors.append('table.highlightCol 必须是合法列索引')
        if not _brief_text(table.get('heading')):
            errors.append('table.heading 不能为空')
        if not _brief_text(table.get('note')):
            errors.append('table.note 不能为空')

    compare = brief.get('compare')
    if not isinstance(compare, dict):
        errors.append('compare 必须是 object')
    else:
        rows = _as_list(compare.get('rows'))
        if len(rows) != 3:
            errors.append('compare.rows 必须恰好 3 行')
        for i, row in enumerate(rows, 1):
            if not isinstance(row, dict) or not all(_brief_text(row.get(k)) for k in ('label', 'left', 'right')):
                errors.append(f'compare.rows[{i}] 需要非空 label / left / right')
        for side in ('left', 'right'):
            item = compare.get(side)
            if not isinstance(item, dict) or not _brief_text(item.get('title')) or not _brief_text(item.get('note')):
                errors.append(f'compare.{side} 需要非空 title / note')
        if not _brief_text(compare.get('verdict')):
            errors.append('compare.verdict 不能为空')

    chat = brief.get('chat')
    if not isinstance(chat, dict):
        errors.append('chat 必须是 object')
    else:
        cards = _as_list(chat.get('cards'))
        if len(cards) != 3:
            errors.append('chat.cards 必须恰好 3 张离线问答卡')
        for i, card in enumerate(cards, 1):
            if not isinstance(card, dict) or not _brief_text(card.get('question')) or not _brief_text(card.get('answer')):
                errors.append(f'chat.cards[{i}] 需要非空 question / answer')
        for key in ('opener', 'system', 'seed', 'boardKicker', 'boardTitle', 'boardNote', 'inputHint'):
            if not _brief_text(chat.get(key)):
                errors.append(f'chat.{key} 不能为空')
        board_tags = _as_list(chat.get('boardTags'))
        if len(board_tags) != 3 or any(not _brief_text(t) for t in board_tags):
            errors.append('chat.boardTags 必须恰好 3 个非空标签')

    summary = brief.get('summary')
    if not isinstance(summary, dict):
        errors.append('summary 必须是 object')
    else:
        for key in ('line1', 'line2', 'prompt', 'failHint'):
            if not _brief_text(summary.get(key)):
                errors.append(f'summary.{key} 不能为空')
        if '____' not in _brief_text(summary.get('line1')):
            errors.append('summary.line1 必须带一个 ____ 空位')
        if '____' not in _brief_text(summary.get('line2')):
            errors.append('summary.line2 必须带一个 ____ 空位')
        blanks = _as_list(summary.get('blanks'))
        if len(blanks) != 2:
            errors.append('summary.blanks 必须恰好 2 个')
        for i, blank in enumerate(blanks, 1):
            if not isinstance(blank, dict):
                errors.append(f'summary.blanks[{i}] 必须是 object')
                continue
            if not _brief_text(blank.get('id')):
                errors.append(f'summary.blanks[{i}].id 不能为空')
            if len(_as_list(blank.get('acceptedAnswers'))) < 2:
                errors.append(f'summary.blanks[{i}] 至少 2 个可接受答案')
            if not _brief_text(blank.get('feedback')):
                errors.append(f'summary.blanks[{i}].feedback 不能为空')

    # 占位话检查：允许空，不允许“第 1 点 / 骨架稿 / 待补”冒充内容。
    all_text = json.dumps(brief, ensure_ascii=False)
    if re.search(r'第\s*\d+\s*点|骨架稿|待补|TODO|这里填|示例内容', all_text):
        errors.append('brief 仍含占位话（第 N 点 / 骨架稿 / 待补 / TODO）')
    return errors


def extract_json(text: str):
    """从模型回复中取出第一个完整 JSON 对象。"""
    if not isinstance(text, str):
        raise ValueError('模型回复不是字符串')
    start = text.find('{')
    if start < 0:
        raise ValueError('模型回复里找不到 JSON 对象')
    try:
        return json.JSONDecoder().raw_decode(text[start:])[0]
    except json.JSONDecodeError as exc:
        raise ValueError(f'JSON 解析失败：{exc}') from exc


def _notes_block(notes: str) -> str:
    notes = (notes or '').strip()
    if not notes:
        return ''
    return f'\n参考材料（只用于提取事实，不要照抄成空话）：\n{notes[:8000]}\n'


def build_prompt(topic: str, subject: str, audience: str, duration: str, notes: str = '', repair_errors=None) -> str:
    lines = [
        '请为下面的课程主题生成一份完整的课程 brief。',
        f'主题：{topic}',
        f'学科：{subject}',
        f'学段：{audience}',
        f'时长：{duration}',
        _notes_block(notes),
        '硬约束：',
        '- 只输出 JSON，对象结构必须和下面的模板一致；不要少字段，不要加解释。',
        '- points 恰好 4 条，每条 title 2–12 字、body 至少 16 字，四条的标题不能重复。',
        '- table 恰好 3 列 × 4 行；compare 恰好 3 行；chat.cards 恰好 3 张。',
        '- check 的正确项和两个错误项要能被学生真的选，错误项不要凑数。',
        '- summary 两句各带一个 ____，两个空各给至少 2 个可接受答案。',
        '- 不要写“第 1 点 / 骨架稿 / 待补 / TODO / 示例内容”这类占位话。',
        '- 内容要具体：用真实概念、真实误解、真实例子；不知道的不要编造。',
        '',
        '模板：',
        BRIEF_TEMPLATE,
    ]
    if repair_errors:
        lines += ['', '上一次输出有以下问题：'] + [f'- {e}' for e in repair_errors]
        lines += ['请保持主题不变，输出一份完整的新 JSON；不要只给补丁。']
    return '\n'.join(lines)


def call_model(prompt: str, endpoint: str, timeout: float) -> str:
    body = json.dumps({
        'system': SYSTEM_PROMPT,
        'slot': 'course-designer',
        'maxTurns': 1,
        'messages': [{'role': 'user', 'content': prompt}],
    }, ensure_ascii=False).encode('utf-8')
    req = urllib.request.Request(
        endpoint,
        data=body,
        headers={'Content-Type': 'application/json; charset=utf-8'},
        method='POST',
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode('utf-8', errors='replace')[:300]
        raise RuntimeError(f'模型接口 HTTP {exc.code}: {detail}') from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f'连不上模型接口 {endpoint}: {exc.reason}') from exc
    try:
        payload = json.loads(raw or b'{}')
    except json.JSONDecodeError as exc:
        raise RuntimeError(f'模型接口返回的不是 JSON：{exc}') from exc
    reply = payload.get('reply')
    if not isinstance(reply, str) or not reply.strip():
        raise RuntimeError('模型接口没有 reply 字段，或 reply 为空')
    return reply


def normalize_brief(raw: dict, topic: str, subject: str, audience: str, duration: str) -> dict:
    brief = dict(raw)
    brief['title'] = _brief_text(brief.get('title')) or topic
    raw_subject = _brief_text(brief.get('subject')) or subject
    brief['subject'] = SUBJECT_ALIASES.get(raw_subject.lower(), raw_subject if raw_subject in SUBJECTS else 'other')
    brief['audience'] = _brief_text(brief.get('audience')) or audience
    brief['duration'] = _brief_text(brief.get('duration')) or duration
    return brief


def slugify(topic: str) -> str:
    slug = re.sub(r'[^\w\u4e00-\u9fff]+', '_', topic.strip()).strip('_')
    return slug or 'course'


def load_fixture(path: Path) -> dict:
    if not path.exists():
        raise SystemExit(f'找不到 mock fixture：{path}')
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except json.JSONDecodeError as exc:
        raise SystemExit(f'mock fixture 不是合法 JSON：{exc}')
    if not isinstance(data, dict):
        raise SystemExit('mock fixture 必须是 JSON object')
    return data


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')


def make_brief(args) -> tuple[dict, str]:
    if args.mode == 'mock':
        fixture = load_fixture(Path(args.fixture))
        fixture_title = _brief_text(fixture.get('title'))
        if args.topic and args.topic not in fixture_title and fixture_title not in args.topic:
            raise SystemExit(f'mock fixture 标题为“{fixture_title}”，与主题“{args.topic}”不匹配；请换 --fixture，或用 --mode model / --mode offline')
        raw = fixture
    elif args.mode == 'offline':
        raw = default_brief(args.topic, args.subject)
        raw['audience'] = args.audience
        raw['duration'] = args.duration
    else:
        if not args.topic:
            raise SystemExit('--mode model 必须提供 --topic')
        notes = ''
        if args.notes_file:
            notes_path = Path(args.notes_file)
            if not notes_path.exists():
                raise SystemExit(f'找不到 notes 文件：{notes_path}')
            notes = notes_path.read_text(encoding='utf-8')
        prompt = build_prompt(args.topic, args.subject, args.audience, args.duration, notes)
        reply = call_model(prompt, args.endpoint, args.timeout)
        try:
            raw = extract_json(reply)
        except ValueError as exc:
            raise SystemExit(f'模型第一次回复不是合法 JSON：{exc}')
        if not isinstance(raw, dict):
            raise SystemExit('模型回复的 JSON 根节点必须是 object')

    brief = normalize_brief(raw, args.topic, args.subject, args.audience, args.duration)
    if args.mode != 'offline':
        errors = validate_brief(brief)
        repair_left = min(2, max(0, args.repair))
        while errors and repair_left > 0:
            repair_left -= 1
            print('brief 不完整，尝试让模型修一次：', '; '.join(errors[:4]), file=sys.stderr)
            prompt = build_prompt(args.topic, args.subject, args.audience, args.duration, '', errors)
            reply = call_model(prompt, args.endpoint, args.timeout)
            try:
                raw = extract_json(reply)
            except ValueError as exc:
                raise SystemExit(f'模型修复回复不是合法 JSON：{exc}')
            if not isinstance(raw, dict):
                raise SystemExit('模型修复回复的 JSON 根节点必须是 object')
            brief = normalize_brief(raw, args.topic, args.subject, args.audience, args.duration)
            errors = validate_brief(brief)
        if errors:
            print('brief 校验失败：', file=sys.stderr)
            for error in errors:
                print('-', error, file=sys.stderr)
            raise SystemExit(1)
    return brief, ('mock-fixture' if args.mode == 'mock' else 'offline-skeleton' if args.mode == 'offline' else 'model')


def main() -> int:
    parser = argparse.ArgumentParser(description='M4.1 课程 brief 生成器')
    parser.add_argument('--topic', help='课程主题；mock 可省略')
    parser.add_argument('--subject', default='other', choices=sorted(SUBJECTS), help='学科')
    parser.add_argument('--audience', default='中学', help='学段')
    parser.add_argument('--duration', default='12min', help='时长')
    parser.add_argument('--notes-file', help='可选：课程笔记 / 教材摘录，交给模型做事实来源')
    parser.add_argument('--mode', choices=['offline', 'mock', 'model'], default='offline', help='offline 骨架 / mock fixture / model 走代理')
    parser.add_argument('--endpoint', default=DEFAULT_ENDPOINT, help='本地代理 /api/chat 地址')
    parser.add_argument('--timeout', type=float, default=120, help='模型请求超时秒')
    parser.add_argument('--repair', type=int, default=1, help='brief 不合格时让模型重写几次（0–2）')
    parser.add_argument('--fixture', default=str(DEFAULT_FIXTURE), help='mock 使用的 fixture JSON')
    parser.add_argument('--out', help='输出 brief 路径；默认 m4_brief_<主题>.json')
    parser.add_argument('--deck-out', help='可选：同时编译六幕 IR 的输出路径')
    parser.add_argument('--variant', choices=['concept', 'practice'], default='concept', help='生成概念课 / 练习课')
    parser.add_argument('--report', help='可选：输出本次生成报告 JSON')
    args = parser.parse_args()

    if not args.topic and args.mode != 'mock':
        raise SystemExit('--topic 不能为空')
    topic = args.topic or '牛顿第三定律'
    slug = slugify(topic)
    out = Path(args.out) if args.out else ROOT / f'm4_brief_{slug}.json'
    report_path = Path(args.report) if args.report else None

    brief, source = make_brief(args)
    write_json(out, brief)
    print(f'BRIEF {out.name}  source={source}  subject={brief.get("subject")}')

    deck_errors = []
    deck_out = None
    if args.deck_out:
        deck_out = Path(args.deck_out)
        deck = build_deck(brief, args.variant)
        deck_errors = validate_deck(deck)
        if deck_errors:
            print('IR 校验失败：', file=sys.stderr)
            for error in deck_errors:
                print('-', error, file=sys.stderr)
        else:
            write_json(deck_out, deck)
            print(f'DECK  {deck_out.name}  {len(deck["scenes"])} 幕  variant={args.variant}')

    result = 'PASS' if not deck_errors else 'FAIL'
    if source == 'offline-skeleton':
        result = 'SKELETON' if not deck_errors else 'FAIL'
    if report_path:
        write_json(report_path, {
            'source': source,
            'fixture': Path(args.fixture).name if args.mode == 'mock' else None,
            'topic': topic,
            'subject': brief.get('subject'),
            'audience': brief.get('audience'),
            'duration': brief.get('duration'),
            'brief': out.name,
            'deck': deck_out.name if deck_out else None,
            'variant': args.variant if deck_out else None,
            'brief_errors': [] if source in ('model', 'mock-fixture') else ['offline-skeleton：未做内容完整性校验'],
            'deck_errors': deck_errors,
            'result': result,
        })
    if deck_errors:
        raise SystemExit(1)
    print(f'RESULT {result}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
