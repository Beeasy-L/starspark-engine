#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M5 教学动画样张构建器（零新增依赖）。

把现有六幕 deck 的 S2 替换为 motion 教学动画页，输出：
- samples/m5/specs/*.json  可复用的 S2 规格
- samples/m5/*.ir.json     完整六幕样张
- schema/m5_*_results.json 构建与校验结果

用法：
    python m5_motion_build.py
"""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parent
SAMPLES = ROOT / 'samples' / 'm5'
SPECS = SAMPLES / 'specs'
SCHEMA = ROOT / 'schema'
sys.path.insert(0, str(SCHEMA))
from validate_s1_s6 import validate as validate_six  # noqa: E402


def actor(aid, kind, **kw):
    d = {'id': aid, 'type': kind}
    d.update(kw)
    return d


def beat(at, kicker, text):
    return {'at': at, 'kicker': kicker, 'text': text}


def tween(at, dur, target, prop, frm, to, ease='out'):
    return {'at': at, 'dur': dur, 'target': target, 'prop': prop, 'from': frm, 'to': to, 'ease': ease}


def scene(title, heading, stage_title, lead, beats, actors, timeline, duration):
    return {
        'id': 's2',
        'title': title,
        'mold': 'teach-demo',
        'layout': 'motion',
        'variant': {
            'kind': 'motion',
            'heading': heading,
            'stageTitle': stage_title,
            'lead': lead,
            'beats': beats,
            'stage': {'w': 1000, 'h': 560},
            'actors': actors,
            'timeline': timeline,
            'duration': duration,
            'staticNote': '静态投影固定展示动画终帧；交互版可重播、暂停、快进，不依赖外部动画库。',
        },
        'steps': [{
            'id': 's2-open',
            'atoms': [{'type': 'anim.teach', 'target': 'motion-stage'}],
            'interaction': {'type': 'continue', 'go': 's3:s3-check'},
        }],
        'onEnd': 's3:s3-check',
    }


def tangent_scene():
    C = {'cx': 400, 'cy': 280, 'r': 150}
    actors = [
        actor('halo', 'circle', cx=C['cx'], cy=C['cy'], r=C['r'] + 22, stroke='rgba(111,211,199,.16)', strokeWidth=1, fill='none'),
        actor('circle', 'circle', cx=C['cx'], cy=C['cy'], r=C['r'], stroke='var(--ink3)', strokeWidth=2.5, fill='none'),
        actor('center', 'circle', cx=C['cx'], cy=C['cy'], r=4.5, fill='var(--gold)'),
        actor('radius', 'line', x1=400, y1=280, x2=400, y2=430, stroke='#6FD3C7', strokeWidth=2.5),
        actor('radiusLabel', 'text', x=386, y=374, text='r', size=24, fill='#6FD3C7', font='mono', anchor='end'),
        actor('line', 'line', x1=180, y1=520, x2=620, y2=520, stroke='var(--gold)', strokeWidth=5, opacity=0),
        actor('perp', 'line', x1=400, y1=280, x2=400, y2=520, stroke='rgba(242,198,109,.8)', strokeWidth=2, opacity=0),
        actor('dLabel', 'text', x=412, y=505, text='d', size=24, fill='var(--gold)', font='mono', anchor='start', opacity=0),
        actor('tangentDot', 'circle', cx=400, cy=430, r=6, fill='var(--gold)', opacity=0),
        actor('rightAngle', 'path', d='M 400 430 L 424 430 L 424 406', stroke='var(--gold)', strokeWidth=2.4, fill='none', opacity=0),
        actor('i1', 'circle', cx=273, cy=360, r=5, fill='#6FD3C7', opacity=0),
        actor('i2', 'circle', cx=527, cy=360, r=5, fill='#6FD3C7', opacity=0),
        actor('modeFar', 'text', x=500, y=88, text='相离 · d > r', size=27, fill='var(--gold)', font='mono'),
        actor('modeTangent', 'text', x=500, y=88, text='相切 · d = r', size=27, fill='var(--gold)', font='mono', opacity=0),
        actor('modeSecant', 'text', x=500, y=88, text='相交 · d < r', size=27, fill='#6FD3C7', font='mono', opacity=0),
        actor('modeFinal', 'text', x=500, y=88, text='相切 · d = r', size=27, fill='var(--gold)', font='mono', opacity=0),
        actor('status', 'text', x=500, y=54, text='d = r 是切线的边界', size=18, fill='var(--ink2)', font='mono', opacity=0),
    ]
    beats = [
        beat(0, '01 · 先看距离', '直线在圆外：d > r，没有公共点，叫相离。'),
        beat(1200, '02 · 推到临界', '直线推到 d = r：只有一个公共点，这条线才叫切线。'),
        beat(2300, '03 · 再近一点', 'd < r 时直线穿进圆里，出现两个交点，不再是切线。'),
        beat(3400, '04 · 退回边界', '退回 d = r 收住：切线是临界位置，不是“看起来碰一下”。'),
    ]
    tl = [
        tween(0, 420, 'line', 'opacity', 0, 1),
        tween(0, 1200, 'line', 'y', 520, 430, 'inOut'),
        tween(0, 1200, 'perp', 'y2', 520, 430, 'inOut'),
        tween(0, 1200, 'dLabel', 'y', 505, 410, 'inOut'),
        tween(350, 800, 'perp', 'dash', 0, 1),
        tween(350, 450, 'dLabel', 'opacity', 0, 1),
        tween(1200, 350, 'tangentDot', 'opacity', 0, 1),
        tween(1200, 350, 'rightAngle', 'opacity', 0, 1),
        tween(1200, 350, 'modeFar', 'opacity', 1, 0),
        tween(1200, 350, 'modeTangent', 'opacity', 0, 1),
        tween(2300, 900, 'line', 'y', 430, 360, 'inOut'),
        tween(2300, 900, 'perp', 'y2', 430, 360, 'inOut'),
        tween(2300, 900, 'dLabel', 'y', 410, 340, 'inOut'),
        tween(2250, 300, 'tangentDot', 'opacity', 1, 0),
        tween(2250, 300, 'rightAngle', 'opacity', 1, 0),
        tween(2300, 300, 'modeTangent', 'opacity', 1, 0),
        tween(2300, 300, 'modeSecant', 'opacity', 0, 1),
        tween(2350, 350, 'i1', 'opacity', 0, 1),
        tween(2350, 350, 'i2', 'opacity', 0, 1),
        tween(3400, 800, 'line', 'y', 360, 430, 'inOut'),
        tween(3400, 800, 'perp', 'y2', 360, 430, 'inOut'),
        tween(3400, 800, 'dLabel', 'y', 340, 410, 'inOut'),
        tween(3350, 300, 'i1', 'opacity', 1, 0),
        tween(3350, 300, 'i2', 'opacity', 1, 0),
        tween(3400, 300, 'modeSecant', 'opacity', 1, 0),
        tween(3400, 400, 'tangentDot', 'opacity', 0, 1),
        tween(3400, 400, 'rightAngle', 'opacity', 0, 1),
        tween(3450, 400, 'modeFinal', 'opacity', 0, 1),
        tween(3800, 400, 'status', 'opacity', 0, 1),
    ]
    return scene(
        '教学动画',
        '把直线推近圆，切线在哪里',
        '盯住 d 和 r，不要盯“碰到了没有”',
        '看 d 和 r，不看“像不像碰到”。',
        beats, actors, tl, 4500,
    )


def series_scene():
    top_items = []
    bottom_items = []
    xs = []
    for i in range(10):
        x = 122 + i * 78
        cx = x + 27
        xs.append(cx)
        top_items.append(actor('t%d' % i, 'rect', x=x, y=150, w=54, h=60, rx=6, fill='rgba(242,198,109,.10)', stroke='rgba(242,198,109,.55)', strokeWidth=1.4))
        top_items.append(actor('tn%d' % i, 'text', x=cx, y=180, text=str(i + 1), size=25, fill='var(--gold)', font='mono'))
        bottom_items.append(actor('b%d' % i, 'rect', x=x, y=390, w=54, h=60, rx=6, fill='rgba(111,211,199,.09)', stroke='rgba(111,211,199,.55)', strokeWidth=1.4))
        bottom_items.append(actor('bn%d' % i, 'text', x=cx, y=420, text=str(10 - i), size=25, fill='#6FD3C7', font='mono'))
    actors = [
        actor('topLabel', 'text', x=122, y=116, text='正着写：1 → 10', size=18, fill='var(--ink2)', font='mono', anchor='start'),
        actor('topRow', 'group', items=top_items),
        actor('bottomRow', 'group', items=bottom_items, opacity=0),
        actor('formulaNote', 'text', x=500, y=410, text='两行相加：每对 11，共 10 对，除以 2 回到一行', size=19, fill='var(--ink2)', opacity=0),
        actor('pairBadge', 'text', x=500, y=360, text='每一对都是 11', size=26, fill='var(--gold)', opacity=0),
        actor('formula', 'text', x=500, y=490, text='11 × 10 ÷ 2 = 55', size=38, fill='var(--gold)', font='mono', opacity=0),
    ]
    for i, cx in enumerate(xs):
        actors.append(actor('p%d' % i, 'line', x1=cx, y1=216, x2=cx, y2=270, stroke='rgba(242,198,109,.82)', strokeWidth=2, opacity=0))
    beats = [
        beat(0, '01 · 正着写', '先把 1 到 10 排成一行，这是原数列。'),
        beat(800, '02 · 倒着写', '再倒着写一遍 10 到 1，上下对齐。'),
        beat(1700, '03 · 首尾配对', '每一对上下相加都是 11，一共有 10 对。'),
        beat(2400, '04 · 除以 2', '两行相加是 110；原数列只算一遍，所以 110 ÷ 2 = 55。'),
    ]
    tl = [
        tween(0, 420, 'topLabel', 'opacity', 0, 1),
        tween(0, 420, 'topRow', 'opacity', 0, 1),
        tween(700, 420, 'bottomRow', 'opacity', 0, 1),
        tween(1000, 900, 'bottomRow', 'ty', 0, -120, 'inOut'),
        tween(1700, 450, 'pairBadge', 'opacity', 0, 1),
    ]
    for i in range(10):
        tl.append(tween(1700 + i * 35, 420, 'p%d' % i, 'opacity', 0, 1))
    tl.extend([
        tween(2250, 500, 'formula', 'opacity', 0, 1),
        tween(2350, 500, 'formulaNote', 'opacity', 0, 1),
    ])
    return scene(
        '教学动画',
        '等差数列：为什么可以首尾相加',
        '把数列写两遍，让每一对都变成同一个和',
        '倒着写，让每一对都变成同一个和。',
        beats, actors, tl, 3200,
    )


def newton_scene():
    actors = [
        actor('track', 'line', x1=170, y1=432, x2=830, y2=432, stroke='rgba(255,255,255,.14)', strokeWidth=2),
        actor('blockA', 'rect', x=240, y=240, w=180, h=150, rx=12, fill='rgba(242,198,109,.10)', stroke='rgba(242,198,109,.65)', strokeWidth=2),
        actor('blockB', 'rect', x=580, y=240, w=180, h=150, rx=12, fill='rgba(111,211,199,.09)', stroke='rgba(111,211,199,.65)', strokeWidth=2),
        actor('labelA', 'text', x=330, y=315, text='A', size=46, fill='var(--gold)', font='serif', weight=600),
        actor('labelB', 'text', x=670, y=315, text='B', size=46, fill='#6FD3C7', font='serif', weight=600),
        actor('forceAB', 'arrow', x1=430, y1=292, x2=555, y2=292, stroke='var(--gold)', fill='var(--gold)', strokeWidth=5),
        actor('forceBA', 'arrow', x1=570, y1=360, x2=445, y2=360, stroke='#6FD3C7', fill='#6FD3C7', strokeWidth=5),
        actor('labelAB', 'text', x=492, y=258, text='A 对 B', size=18, fill='var(--gold)', font='mono', opacity=0),
        actor('labelBA', 'text', x=508, y=398, text='B 对 A', size=18, fill='#6FD3C7', font='mono', opacity=0),
        actor('equal', 'text', x=500, y=326, text='等大 · 反向', size=20, fill='var(--ink2)', font='mono', opacity=0),
        actor('badge', 'text', x=500, y=500, text='作用力与反作用力：等大、反向、作用在不同物体', size=24, fill='var(--gold)', opacity=0),
        actor('subBadge', 'text', x=500, y=532, text='所以不能说它们“相互抵消”', size=18, fill='var(--ink2)', opacity=0),
    ]
    beats = [
        beat(0, '01 · A 推 B', 'A 对 B 施加一个作用力，方向向右。'),
        beat(900, '02 · B 推 A', '同时，B 对 A 施加反作用力，方向向左。'),
        beat(1800, '03 · 等大反向', '两个力大小相等、方向相反，但分别作用在 B 和 A 上。'),
        beat(2600, '04 · 不同物体', '作用在不同物体上的力不能抵消；它们同时产生、同时消失。'),
    ]
    tl = [
        tween(0, 500, 'labelA', 'opacity', 0, 1),
        tween(120, 500, 'labelB', 'opacity', 0, 1),
        tween(0, 800, 'forceAB', 'dash', 0, 1),
        tween(350, 400, 'labelAB', 'opacity', 0, 1),
        tween(850, 800, 'forceBA', 'dash', 0, 1),
        tween(1150, 400, 'labelBA', 'opacity', 0, 1),
        tween(1650, 400, 'equal', 'opacity', 0, 1),
        tween(1900, 450, 'badge', 'opacity', 0, 1),
        tween(2200, 450, 'subBadge', 'opacity', 0, 1),
    ]
    return scene(
        '教学动画',
        '牛顿第三定律：这对力为什么不能抵消',
        '两个力都画出来，再看它们作用在谁身上',
        '“等大反向”只对一半；关键在作用在不同物体。',
        beats, actors, tl, 3200,
    )


JOBS = [
    ('tangent', 'samples/math/m4_math_tangent.ir.json', tangent_scene, 'M5 切线判定'),
    ('series', 'samples/math/m4_math_arithmetic_series.ir.json', series_scene, 'M5 等差数列'),
    ('newton', 'm4_newton_full.ir.json', newton_scene, 'M5 牛顿第三定律'),
]


def main():
    SAMPLES.mkdir(parents=True, exist_ok=True)
    SPECS.mkdir(parents=True, exist_ok=True)
    rows = []
    for key, base_rel, fn, label in JOBS:
        base_path = ROOT / base_rel
        deck = json.loads(base_path.read_text(encoding='utf-8'))
        motion = fn()
        deck['scenes'][1] = motion
        deck['meta']['title'] = deck['meta']['title'].replace(' · M4 生成稿', '') + ' · 教学动画'
        out = SAMPLES / ('m5_%s_motion.ir.json' % key)
        spec = SPECS / ('m5_%s_s2.json' % key)
        out.write_text(json.dumps(deck, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        spec.write_text(json.dumps(motion, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        errors = validate_six(deck)
        status = 'PASS' if not errors else 'FAIL'
        report = {
            'sample': label,
            'base': base_rel,
            'output': str(out.relative_to(ROOT)),
            'spec': str(spec.relative_to(ROOT)),
            'status': status,
            'errors': errors,
            'actors': len(motion['variant']['actors']),
            'timeline': len(motion['variant']['timeline']),
            'beats': len(motion['variant']['beats']),
            'duration_ms': motion['variant']['duration'],
        }
        (SCHEMA / ('m5_%s_results.json' % key)).write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        rows.append(report)
        print('%-16s %s  actors=%2d timeline=%2d beats=%d' % (key, status, report['actors'], report['timeline'], report['beats']))
    print('samples:', SAMPLES)
    return 0 if all(r['status'] == 'PASS' for r in rows) else 1


if __name__ == '__main__':
    raise SystemExit(main())
