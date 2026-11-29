"""M3 表达力样张 IR 的零依赖校验：结构、引用闭包与三种新布局。
不依赖第三方库；与 validate_s1_s3.py 同一套检查风格。
"""
from pathlib import Path
import copy
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
IR_PATH = ROOT / 'rich_blocks.ir.json'
OUT = ROOT / 'schema' / 'validation_m3_results.json'
ID = re.compile(r'^[A-Za-z][A-Za-z0-9_-]*$')
TARGET = re.compile(r'^[A-Za-z_][A-Za-z0-9_.-]*$')
LAYOUTS = {'cover', 'closing', 'bullets', 'two_col', 'grid', 'kpi', 'timeline', 'steps', 'compare', 'quote', 'table', 'zigzag', 'caption'}
MOLDS = {'title-hero', 'split-lab', 'quiz-checkpoint', 'summary-star'}
ATOMS = {'text.typein', 'text.fadein', 'text.stagger', 'shape.draw', 'shape.grow', 'shape.morph', 'chart.plot', 'chart.data', 'chart.compare', 'focus.spotlight', 'focus.highlight', 'focus.laser', 'board.handwrite', 'board.arrow', 'board.circle', 'fx.starfield', 'fx.glow', 'fx.particles', 'fx.poem', 'trans.fade', 'trans.slide', 'trans.zoom'}
INTERACTIONS = {'continue', 'choice', 'param', 'hotspot', 'quiz', 'ai-chat'}


def validate(deck):
    errors = []
    def require(condition, message):
        if not condition:
            errors.append(message)
    require(isinstance(deck, dict), 'deck 必须为 object')
    if not isinstance(deck, dict):
        return errors
    require(deck.get('spec') == 'sp-1.0', 'spec 必须为 sp-1.0')
    meta = deck.get('meta')
    require(isinstance(meta, dict), 'meta 必须为 object')
    if isinstance(meta, dict):
        for key in ('title', 'subject', 'audience', 'duration', 'theme', 'mode', 'supportedModes'):
            require(key in meta, f'缺少 meta.{key}')
        require(meta.get('subject') in {'math', 'physics', 'chinese', 'other'}, 'meta.subject 枚举越界')
        require(meta.get('mode') in {'interactive', 'static'}, 'meta.mode 非法')
        require(isinstance(meta.get('supportedModes'), list) and {'interactive', 'static'} <= set(meta.get('supportedModes', [])), 'supportedModes 必须含 interactive/static')
    deps = deck.get('deps')
    require(isinstance(deps, dict), 'deps 必须为 object')
    if isinstance(deps, dict):
        for key in ('katex', 'three', 'chart', 'aiNetwork'):
            require(key in deps, f'缺少 deps.{key}')
        require(deps.get('chart') == 'builtin', 'chart 必须为 builtin')
    variables = deck.get('vars')
    require(isinstance(variables, dict), 'vars 必须为 object')
    scenes = deck.get('scenes')
    require(isinstance(scenes, list) and scenes, 'scenes 必须为非空数组')
    if not isinstance(scenes, list):
        return errors
    targets = {'done'}
    ids = set()
    layouts = set()
    for scene in scenes:
        if not isinstance(scene, dict):
            errors.append('scene 必须为 object')
            continue
        sid = scene.get('id', '<missing>')
        require(isinstance(sid, str) and ID.fullmatch(sid), f'场景 ID 非法：{sid}')
        require(sid not in ids, f'场景 ID 重复：{sid}')
        ids.add(sid)
        require(scene.get('mold') in MOLDS, f'{sid}: mold 不在标杆清单')
        layout = scene.get('layout')
        require(layout in LAYOUTS, f'{sid}: layout 不在 13 模具封版')
        layouts.add(layout)
        require(isinstance(scene.get('variant'), dict) and scene['variant'], f'{sid}: variant 必须非空')
        require(isinstance(scene.get('steps'), list) and scene['steps'], f'{sid}: steps 必须非空')
        variant = scene.get('variant') or {}
        if layout == 'bullets':
            points = variant.get('points')
            require(isinstance(points, list) and 2 <= len(points) <= 6, f'{sid}: bullets 需要 2–6 个要点')
            for point in points if isinstance(points, list) else []:
                require(isinstance(point.get('title'), str) and point['title'], f'{sid}: 要点缺 title')
                require(isinstance(point.get('body'), str) and point['body'], f'{sid}: 要点缺 body')
        if layout == 'grid':
            cards = variant.get('cards')
            require(isinstance(cards, list) and 2 <= len(cards) <= 6, f'{sid}: grid 需要 2–6 张卡')
            require(isinstance(variant.get('cols'), int) and 1 <= variant['cols'] <= 4, f'{sid}: grid.cols 必须 1–4')
            for card in cards if isinstance(cards, list) else []:
                require(isinstance(card.get('title'), str) and card['title'], f'{sid}: 卡片缺 title')
                require(isinstance(card.get('detail'), str) and card['detail'], f'{sid}: 卡片缺 detail（点卡详解）')
        if layout == 'kpi':
            metrics = variant.get('metrics')
            require(isinstance(metrics, list) and 2 <= len(metrics) <= 4, f'{sid}: kpi 需要 2–4 个指标')
            for metric in metrics if isinstance(metrics, list) else []:
                require(isinstance(metric.get('value'), (int, float)), f'{sid}: 指标 value 必须为数字')
                require(isinstance(metric.get('label'), str) and metric['label'], f'{sid}: 指标缺 label')
                require(isinstance(metric.get('note'), str) and metric['note'], f'{sid}: 指标缺口径注释 note')
        for step in scene.get('steps', []):
            if not isinstance(step, dict):
                errors.append(f'{sid}: step 必须为 object')
                continue
            step_id = step.get('id', '<missing>')
            require(isinstance(step_id, str) and ID.fullmatch(step_id), f'{sid}: step ID 非法：{step_id}')
            targets.add(f'{sid}:{step_id}')
            atoms = step.get('atoms')
            require(isinstance(atoms, list), f'{sid}:{step_id}: atoms 必须为数组')
            for atom in atoms if isinstance(atoms, list) else []:
                require(isinstance(atom, dict), f'{sid}:{step_id}: atom 必须为 object')
                if not isinstance(atom, dict):
                    continue
                require(atom.get('type') in ATOMS, f'{sid}:{step_id}: 未注册原子 {atom.get("type")}')
                require(isinstance(atom.get('target'), str) and TARGET.fullmatch(atom['target']), f'{sid}:{step_id}: target 非法')
            interaction = step.get('interaction')
            if interaction is None:
                continue
            require(isinstance(interaction, dict), f'{sid}:{step_id}: interaction 必须为 object')
            if not isinstance(interaction, dict):
                continue
            require(interaction.get('type') in INTERACTIONS, f'{sid}:{step_id}: interaction.type 非法')
            kind = interaction.get('type')
            if kind == 'continue':
                require(isinstance(interaction.get('go'), str), f'{sid}:{step_id}: continue 缺 go')
            if kind == 'ai-chat':
                require(interaction.get('slot') == 'tutor', f'{sid}:{step_id}: AI 答疑固定使用 tutor 槽位')
                for key in ('system', 'seed', 'offlineLabel', 'go'):
                    require(isinstance(interaction.get(key), str) and interaction[key], f'{sid}:{step_id}: ai-chat 缺少 {key}')
                require('离线' in interaction.get('offlineLabel', ''), f'{sid}:{step_id}: AI 降级必须明示离线')
                cards = interaction.get('fallbackCards')
                require(isinstance(cards, list) and cards, f'{sid}:{step_id}: AI 必须有离线问答卡')
    references = []
    def collect(value):
        if isinstance(value, dict):
            for key, child in value.items():
                if key in {'go', 'onEnd'}:
                    references.append(child)
                else:
                    collect(child)
        elif isinstance(value, list):
            for child in value:
                collect(child)
    collect(scenes)
    for ref in references:
        require(isinstance(ref, str) and ref in targets, f'分支/场景跳转无法解析：{ref}')
    require('done' in references, '至少要有一条路径到达 done')
    require({'bullets', 'grid', 'kpi'} <= layouts, '样张必须覆盖 bullets / grid / kpi 三种布局')
    return errors


def invalid_samples(valid):
    samples = []
    value = copy.deepcopy(valid)
    value['scenes'][1]['variant']['points'][0]['body'] = ''
    samples.append(('01_empty_bullet_body', value, '要点缺 body'))
    value = copy.deepcopy(valid)
    value['scenes'][2]['variant']['cards'][0]['detail'] = ''
    samples.append(('02_card_without_detail', value, '卡片缺 detail'))
    value = copy.deepcopy(valid)
    value['scenes'][3]['variant']['metrics'][0]['value'] = '9'
    samples.append(('03_metric_value_not_number', value, '指标 value 必须为数字'))
    value = copy.deepcopy(valid)
    value['scenes'][3]['variant']['metrics'].append({"value": 1, "unit": " 个", "label": "第五个指标", "note": "超额指标用于反例"})
    value['scenes'][3]['variant']['metrics'].append({"value": 2, "unit": " 个", "label": "第六个指标", "note": "超额指标用于反例"})
    samples.append(('04_too_many_metrics', value, 'kpi 需要 2–4 个指标'))
    value = copy.deepcopy(valid)
    value['scenes'][4]['steps'][0]['interaction']['go'] = 's5:not-found'
    samples.append(('05_dead_branch', value, '分支/场景跳转无法解析'))
    return samples


def main():
    deck = json.loads(IR_PATH.read_text(encoding='utf-8'))
    errors = validate(deck)
    results = [{'sample': IR_PATH.name, 'expected': 'PASS', 'actual': 'PASS' if not errors else 'FAIL', 'errors': errors}]
    for name, sample, expected_error in invalid_samples(deck):
        sample_errors = validate(sample)
        blocked = any(expected_error in error for error in sample_errors)
        results.append({'sample': name, 'expected': 'BLOCK', 'actual': 'BLOCK' if blocked else 'FAIL', 'errors': sample_errors})
    OUT.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    for result in results:
        print(f"{result['sample']}: {result['actual']} ({'; '.join(result['errors']) or '合法'})")
    assert not errors, errors
    assert all(r['actual'] == r['expected'] for r in results), '有反例未按预期拦截'
    print('RESULT: M3 样张合法；5/5 M3 错误样例被拦截')


if __name__ == '__main__':
    sys.exit(main())
