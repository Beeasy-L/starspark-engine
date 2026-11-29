#!/usr/bin/env python3
"""M4.0 零依赖生成器：把一份课程 brief 编译成六幕 IR 草稿。

用法：
  python m4_generate.py --brief m4_brief_photosynthesis.json --variant concept --out m4_photosynthesis_concept.ir.json
  python m4_generate.py --topic "牛顿第三定律" --subject physics --variant practice --out m4_newton_practice.ir.json

只使用 Python 标准库；生成后立即调用 schema/validate_s1_s6.py 的校验函数。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'schema'))
from validate_s1_s6 import validate  # noqa: E402

SUBJECTS = {'math', 'physics', 'chinese', 'other'}
SUBJECT_ALIASES = {
    '数学': 'math', 'math': 'math',
    '物理': 'physics', 'physics': 'physics',
    '语文': 'chinese', 'chinese': 'chinese',
    '其他': 'other', 'other': 'other',
}


def _list(value, fallback):
    return list(value) if isinstance(value, (list, tuple)) and value else list(fallback)


def _points(brief):
    raw = brief.get('points') or []
    out = []
    for i, p in enumerate(raw):
        if isinstance(p, str):
            out.append({'title': f'第 {i + 1} 点', 'body': p})
        elif isinstance(p, dict):
            out.append({
                'title': str(p.get('title') or f'第 {i + 1} 点'),
                'body': str(p.get('body') or p.get('text') or ''),
            })
    return out or [
        {'title': '先看见问题', 'body': f'不要先背“{brief["title"]}”的结论，先说出它要解决什么。'},
        {'title': '再拆条件', 'body': '把结论成立需要的条件逐条写出来，缺一条就不算说清。'},
        {'title': '找一个反例', 'body': '用一个边界情况检验自己：条件变了，结论还成立吗？'},
        {'title': '用自己的话说', 'body': '合上讲义，用一个例子把概念讲给同桌听。'},
    ]


def _table(brief):
    raw = brief.get('table') or {}
    columns = _list(raw.get('columns'), ['看什么', '要问什么', '能说出什么'])
    rows = raw.get('rows') or [
        ['一个具体例子', '它解决什么问题', '用自己的话复述'],
        ['一个反例', '哪一步变了', '指出误解在哪'],
        ['一个相近概念', '相同点 / 不同点', '给出判断理由'],
        ['一个新问题', '还缺什么信息', '说出下一步怎么查'],
    ]
    clean_rows = []
    for row in rows:
        cells = row.get('cells') if isinstance(row, dict) else row
        clean_rows.append([str(c) for c in (cells or [])])
    return {
        'heading': str(raw.get('heading') or '把关键词排到同一条横线上'),
        'lead': str(raw.get('lead') or '表格不是把话塞进格子，而是让同一维度的内容可以横向比较。'),
        'columns': [str(c) for c in columns],
        'rows': clean_rows,
        'highlightCol': raw.get('highlightCol', 1),
        'note': str(raw.get('note') or '先读行标题，再沿同一列向下；不要从左上角一路扫到底。'),
    }


def _compare(brief):
    raw = brief.get('compare') or {}
    left = raw.get('left') or {'title': '听起来像', 'note': '只记住了一句结论'}
    right = raw.get('right') or {'title': '更稳的理解', 'note': '能说出条件与边界'}
    rows = raw.get('rows') or [
        {'label': '它是什么', 'left': '一句可以背下来的定义', 'right': '能举例子、能说条件的理解'},
        {'label': '怎么检验', 'left': '默写一遍', 'right': '换一个反例再讲一遍'},
        {'label': '遇到新题', 'left': '先找相似题型', 'right': '先判断条件是否仍然成立'},
    ]
    return {
        'heading': str(raw.get('heading') or '两种“懂了”，差在哪里'),
        'lead': str(raw.get('lead') or '左边是熟悉感，右边才是可迁移的理解。'),
        'left': {'title': str(left.get('title') or '听起来像'), 'note': str(left.get('note') or '')},
        'right': {'title': str(right.get('title') or '更稳的理解'), 'note': str(right.get('note') or '')},
        'rows': [
            {
                'label': str(r.get('label') or ''),
                'left': str(r.get('left') or ''),
                'right': str(r.get('right') or ''),
            }
            for r in rows if isinstance(r, dict)
        ],
        'verdict': str(raw.get('verdict') or '能举例子、能说边界，才算真的把概念握住。'),
    }


def _check(brief):
    raw = brief.get('check') or {}
    correct = str(raw.get('correct') or f'先说清“{brief["title"]}”解决什么问题，再举一个例子')
    distractors = _list(raw.get('distractors'), ['先把结论背下来，例子以后再说', '只看标题，跳过条件'])
    return {
        'prompt': str(raw.get('prompt') or f'下面哪种做法，最像在真正理解“{brief["title"]}”？'),
        'correct': correct,
        'distractors': distractors[:2],
        'feedback': str(raw.get('feedback') or '你抓住了“问题 + 例子”，这比背一句结论更靠近理解。'),
        'retryNote': str(raw.get('retryNote') or '回到上一页，把你选的结论和条件重新对一遍。'),
    }


def _chat(brief):
    raw = brief.get('chat') or {}
    cards = raw.get('cards') or [
        {'question': f'“{brief["title"]}”最容易误解在哪？', 'answer': '先找“条件被省略”的地方：结论没有错，错在它只在一定条件下成立。'},
        {'question': '我只会背结论，怎么办？', 'answer': '把结论改写成“如果……那么……”；再举一个例子和一个反例。'},
        {'question': '怎么知道自己真的懂了？', 'answer': '合上讲义，用自己的话讲给同桌听；讲不清的地方就是还没懂的地方。'},
    ]
    return {
        'opener': str(raw.get('opener') or f'先不急着下结论：关于“{brief["title"]}”，你现在最卡的是哪一步？'),
        'system': str(raw.get('system') or '你是一位提问引导型老师，只用问题帮学生比较概念、条件和例子，不直接替学生下结论。'),
        'seed': str(raw.get('seed') or '我知道结论，但说不清为什么。'),
        'cards': [
            {'question': str(c.get('question') or ''), 'answer': str(c.get('answer') or '')}
            for c in cards if isinstance(c, dict) and c.get('question') and c.get('answer')
        ] or [{'question': '我该从哪里开始？', 'answer': '先说出这个概念解决什么问题，再举一个例子。'}],
        'boardKicker': str(raw.get('boardKicker') or 'S5 · 先问再说'),
        'boardTitle': str(raw.get('boardTitle') or '把卡住的地方说清楚'),
        'boardNote': str(raw.get('boardNote') or '不用急着要标准答案：先说你怎么想，老师才知道你卡在哪一步。'),
        'boardTags': _list(raw.get('boardTags'), ['问题', '条件', '例子']),
        'inputHint': str(raw.get('inputHint') or '把卡住的地方写下来，例如：这里为什么要先满足这个条件？'),
    }


def _summary(brief):
    raw = brief.get('summary') or {}
    blanks = raw.get('blanks') or [
        {'id': 'summary-1', 'acceptedAnswers': ['问题', '要解决的问题', '它解决什么问题'], 'feedback': '第一空：它要解决的问题。'},
        {'id': 'summary-2', 'acceptedAnswers': ['条件', '成立的条件', '前提'], 'feedback': '第二空：结论成立的条件。'},
    ]
    clean = []
    for i, b in enumerate(blanks[:2]):
        clean.append({
            'id': str(b.get('id') or f'summary-{i + 1}'),
            'acceptedAnswers': _list(b.get('acceptedAnswers'), ['用自己的话说']),
            'feedback': str(b.get('feedback') or '用自己的话把这层意思说清楚。'),
        })
    while len(clean) < 2:
        clean.append({'id': f'summary-{len(clean) + 1}', 'acceptedAnswers': ['用自己的话说'], 'feedback': '用自己的话把这层意思说清楚。'})
    return {
        'line1': str(raw.get('line1') or f'“{brief["title"]}”先解决____'),
        'line2': str(raw.get('line2') or '它成立的关键条件是____'),
        'prompt': str(raw.get('prompt') or '填空：用自己的话把这堂课收成两句。'),
        'staticSummary': str(raw.get('staticSummary') or (
            str(raw.get('line1') or f'“{brief["title"]}”先解决____').replace('____', '{1}') + '，' +
            str(raw.get('line2') or '它成立的关键条件是____').replace('____', '{2}') + '。'
        )),
        'staticVerdict': str(raw.get('staticVerdict') or '把问题、条件和例子串起来，才算真的理解。'),
        'blanks': clean,
        'failHint': str(raw.get('failHint') or '还有空没填对，回到前面的页面找找线索。'),
    }


def default_brief(topic: str, subject: str) -> dict:
    return {
        'title': topic,
        'subject': subject,
        'audience': '中学',
        'duration': '12min',
        'coreQuestion': f'“{topic}”最容易被讲成一句结论，但它真正要解决的问题是什么？',
        'lead': '这是 M4 的骨架稿：先看见问题，再拆概念，做一次判断，对照边界，问一次老师，最后用自己的话收束。',
        'points': [
            {'title': '先看见问题', 'body': f'不要先背“{topic}”的结论，先说出它要解决什么。'},
            {'title': '再拆条件', 'body': '把结论成立需要的条件逐条写出来，缺一条就不算说清。'},
            {'title': '找一个反例', 'body': '用一个边界情况检验自己：条件变了，结论还成立吗？'},
            {'title': '用自己的话说', 'body': '合上讲义，用一个例子把概念讲给同桌听。'},
        ],
        'check': {
            'prompt': f'下面哪种做法，最像在真正理解“{topic}”？',
            'correct': '先说清它解决什么问题，再举一个例子，最后说边界',
            'distractors': ['先把结论背下来，例子以后再说', '只看标题，跳过条件'],
            'feedback': '你抓住了“问题 + 例子 + 边界”，这比背一句结论更靠近理解。',
        },
        'table': {
            'heading': f'把“{topic}”拆成三个可检查的维度',
            'lead': '同一行只问一件事，横向比较才不会变成一堆散点。',
            'columns': ['看什么', '要问什么', '能说出什么'],
            'rows': [
                ['一个具体例子', '它解决什么问题', '用自己的话复述'],
                ['一个反例', '哪一步变了', '指出误解在哪'],
                ['一个相近概念', '相同点 / 不同点', '给出判断理由'],
                ['一个新问题', '还缺什么信息', '说出下一步怎么查'],
            ],
            'highlightCol': 1,
            'note': '先读行标题，再沿同一列向下；这张表是骨架，具体内容要由老师补。',
        },
        'compare': {
            'heading': '两种“懂了”，差在哪里',
            'lead': '左边是熟悉感，右边才是可迁移的理解。',
            'left': {'title': '听起来像', 'note': '只记住了一句结论'},
            'right': {'title': '更稳的理解', 'note': '能说出条件与边界'},
            'rows': [
                {'label': '它是什么', 'left': '一句可以背下来的定义', 'right': '能举例子、能说条件的理解'},
                {'label': '怎么检验', 'left': '默写一遍', 'right': '换一个反例再讲一遍'},
                {'label': '遇到新题', 'left': '先找相似题型', 'right': '先判断条件是否仍然成立'},
            ],
            'verdict': '能举例子、能说边界，才算真的把概念握住。',
        },
        'chat': {
            'boardTitle': '把卡住的地方说清楚',
            'boardNote': '不用急着要标准答案：先说你怎么想，老师才知道你卡在哪一步。',
            'boardTags': ['问题', '条件', '例子'],
        },
        'summary': {
            'line1': f'“{topic}”先解决____',
            'line2': '它成立的关键条件是____',
            'prompt': '填空：用自己的话把这堂课收成两句。',
            'blanks': [
                {'id': 'summary-1', 'acceptedAnswers': ['问题', '要解决的问题', '它解决什么问题'], 'feedback': '第一空：它要解决的问题。'},
                {'id': 'summary-2', 'acceptedAnswers': ['条件', '成立的条件', '前提'], 'feedback': '第二空：结论成立的条件。'},
            ],
        },
    }


def build_deck(brief: dict, variant: str) -> dict:
    title = str(brief.get('title') or '未命名课程').strip()
    subject = SUBJECT_ALIASES.get(str(brief.get('subject') or 'other').lower(), 'other')
    if subject not in SUBJECTS:
        subject = 'other'
    check = _check(brief)
    table = _table(brief)
    compare = _compare(brief)
    chat = _chat(brief)
    summary = _summary(brief)

    s2_variant = table if variant == 'practice' else {
        'heading': str(brief.get('pointsHeading') or '先把问题拆开，再谈结论'),
        'lead': str(brief.get('lead') or ''),
        'points': _points(brief),
        'aside': str(brief.get('aside') or '能用自己的话讲出来，才算把概念握住。'),
        'caption': 'S2 · 先拆问题，再进入判断。',
    }
    s2_layout = 'table' if variant == 'practice' else 'bullets'
    s4_variant = compare if variant == 'practice' else table
    s4_layout = 'compare' if variant == 'practice' else 'table'

    s3_options = [
        {'text': check['correct'], 'go': 's3:s3-correct'},
        {'text': check['distractors'][0], 'go': 's2:s2-open', 'preserveVars': True, 'retryNote': check['retryNote']},
        {'text': check['distractors'][1], 'go': 's2:s2-open', 'preserveVars': True, 'retryNote': check['retryNote']},
    ]

    deck = {
        'spec': 'sp-1.0',
        'meta': {
            'title': f'{title} · M4 生成稿',
            'subject': subject,
            'audience': str(brief.get('audience') or '中学'),
            'duration': str(brief.get('duration') or '12min'),
            'theme': 'starfire-marker',
            'mode': 'interactive',
            'supportedModes': ['interactive', 'static'],
        },
        'deps': {'katex': True, 'three': False, 'chart': 'builtin', 'aiNetwork': True},
        'vars': {},
        'scenes': [
            {
                'id': 's1',
                'title': '开场',
                'mold': 'title-hero',
                'layout': 'cover',
                'variant': {'align': 'center', 'deco': 'edge', 'visual': 'none', 'coverTags': _list(brief.get('coverTags'), ['问题', '条件', '例子'])},
                'steps': [{
                    'id': 's1-open',
                    'atoms': [{'type': 'text.typein', 'target': 's1-title', 'text': str(brief.get('coreQuestion') or f'“{title}”真正要解决的问题是什么？'), 'speed': 42}],
                    'interaction': {'type': 'continue', 'go': 's2:s2-open'},
                }],
                'onEnd': 's2:s2-open',
            },
            {
                'id': 's2',
                'title': '拆解',
                'mold': 'split-lab',
                'layout': s2_layout,
                'variant': s2_variant,
                'steps': [{
                    'id': 's2-open',
                    'atoms': [],
                    'interaction': {'type': 'continue', 'go': 's3:s3-check'},
                }],
                'onEnd': 's3:s3-check',
            },
            {
                'id': 's3',
                'title': '判断',
                'mold': 'quiz-checkpoint',
                'layout': 'steps',
                'variant': {'badge': 'circle'},
                'steps': [
                    {
                        'id': 's3-check',
                        'atoms': [{'type': 'text.fadein', 'target': 's3-question', 'text': check['prompt']}],
                        'interaction': {'type': 'choice', 'prompt': check['prompt'], 'options': s3_options},
                    },
                    {
                        'id': 's3-correct',
                        'atoms': [{'type': 'text.fadein', 'target': 's3-feedback', 'text': check['feedback']}],
                        'interaction': {'type': 'continue', 'go': 's3:s3-end'},
                    },
                    {'id': 's3-end', 'atoms': []},
                ],
                'onEnd': 's4:s4-open',
            },
            {
                'id': 's4',
                'title': '边界',
                'mold': 'split-lab',
                'layout': s4_layout,
                'variant': s4_variant,
                'steps': [{
                    'id': 's4-open',
                    'atoms': [],
                    'interaction': {'type': 'continue', 'go': 's5:s5-open'},
                }],
                'onEnd': 's5:s5-open',
            },
            {
                'id': 's5',
                'title': '答疑',
                'mold': 'split-lab',
                'layout': 'two_col',
                'variant': {
                    'kind': 'chat',
                    'visual': 'none',
                    'opener': chat['opener'],
                    'boardKicker': chat['boardKicker'],
                    'boardTitle': chat['boardTitle'],
                    'boardNote': chat['boardNote'],
                    'boardTags': chat['boardTags'],
                    'inputHint': chat['inputHint'],
                },
                'steps': [{
                    'id': 's5-open',
                    'atoms': [],
                    'interaction': {
                        'type': 'ai-chat',
                        'slot': 'tutor',
                        'system': chat['system'],
                        'seed': chat['seed'],
                        'maxTurns': 8,
                        'timeoutMs': 5000,
                        'offlineLabel': '离线预设 · 非实时 AI',
                        'fallbackCards': chat['cards'],
                        'go': 's6:s6-summary',
                    },
                }],
                'onEnd': 's6:s6-summary',
            },
            {
                'id': 's6',
                'title': '收束',
                'mold': 'summary-star',
                'layout': 'closing',
                'variant': {
                    'kind': 'action',
                    'staticSummary': summary['staticSummary'],
                    'staticVerdict': summary['staticVerdict'],
                },
                'steps': [
                    {
                        'id': 's6-summary',
                        'atoms': [
                            {'type': 'text.stagger', 'target': 's6-fill-k', 'text': summary['line1']},
                            {'type': 'text.stagger', 'target': 's6-fill-b', 'text': summary['line2']},
                        ],
                        'interaction': {
                            'type': 'quiz',
                            'prompt': summary['prompt'],
                            'blanks': summary['blanks'],
                            'failHint': summary['failHint'],
                            'go': 's6:s6-finale',
                        },
                    },
                    {
                        'id': 's6-finale',
                        'atoms': [{'type': 'fx.starfield', 'target': 's6-starfield'}],
                        'interaction': {'type': 'continue', 'go': 's6:s6-end'},
                    },
                    {'id': 's6-end', 'atoms': []},
                ],
                'onEnd': 'done',
            },
        ],
    }
    return deck


def main():
    parser = argparse.ArgumentParser(description='M4.0：brief → 六幕 IR 草稿')
    parser.add_argument('--brief', help='课程 brief JSON 路径；不填则按 --topic 生成骨架稿')
    parser.add_argument('--topic', default='一次函数：斜率与截距', help='课程主题（无 brief 时使用）')
    parser.add_argument('--subject', default='other', choices=sorted(SUBJECTS), help='学科')
    parser.add_argument('--variant', default='concept', choices=['concept', 'practice'], help='概念课 / 练习课')
    parser.add_argument('--out', help='输出 IR 路径；默认 m4_<variant>.ir.json')
    parser.add_argument('--report', help='可选：把校验结果写成 JSON')
    args = parser.parse_args()

    if args.brief:
        brief = json.loads(Path(args.brief).read_text(encoding='utf-8'))
        if not isinstance(brief, dict):
            raise SystemExit('brief 必须是 JSON object')
    else:
        brief = default_brief(args.topic, args.subject)

    deck = build_deck(brief, args.variant)
    errors = validate(deck)
    out = Path(args.out) if args.out else ROOT / f'm4_{args.variant}.ir.json'
    if errors:
        print('校验失败：')
        for error in errors:
            print('-', error)
        raise SystemExit(1)
    out.write_text(json.dumps(deck, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'PASS  {out.name}  {len(deck["scenes"])} 幕  variant={args.variant}')
    if args.report:
        report = {
            'brief': str(Path(args.brief) if args.brief else f'<topic:{args.topic}>'),
            'variant': args.variant,
            'out': out.name,
            'scenes': [{'id': s['id'], 'layout': s['layout'], 'steps': len(s['steps'])} for s in deck['scenes']],
            'errors': [],
            'result': 'PASS',
        }
        Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    return 0


if __name__ == '__main__':
    sys.exit(main())
