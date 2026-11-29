"""V1.2 表格版式 + 答疑记忆样张 IR 的零依赖校验。
不依赖第三方库；结构口径与 validate_m3.py 一致。
"""
from pathlib import Path
import copy
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
IR_PATH = ROOT / 'table_v12.ir.json'
OUT = ROOT / 'schema' / 'validation_v12_results.json'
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
    require(isinstance(deck.get('vars'), dict), 'vars 必须为 object')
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
        if layout == 'timeline':
            events = variant.get('events')
            require(isinstance(events, list) and 2 <= len(events) <= 5, f'{sid}: timeline 需要 2–5 个节点')
            for event in events if isinstance(events, list) else []:
                for key in ('time', 'title', 'body'):
                    require(isinstance(event.get(key), str) and event[key], f'{sid}: 时间轴节点缺 {key}')
        if layout == 'compare':
            for key in ('left', 'right'):
                side = variant.get(key)
                require(isinstance(side, dict) and isinstance(side.get('title'), str) and side['title'], f'{sid}: compare 缺 {key}.title')
            rows = variant.get('rows')
            require(isinstance(rows, list) and 2 <= len(rows) <= 5, f'{sid}: compare 需要 2–5 行')
            for row in rows if isinstance(rows, list) else []:
                for key in ('label', 'left', 'right'):
                    require(isinstance(row.get(key), str) and row[key], f'{sid}: 对照行缺 {key}')
        if layout == 'quote':
            require(isinstance(variant.get('quote'), str) and len(variant['quote']) >= 8, f'{sid}: quote 正文太短')
            require(isinstance(variant.get('author'), str) and variant['author'], f'{sid}: quote 缺 author')
        if layout == 'table':
            columns = variant.get('columns')
            require(isinstance(columns, list) and 2 <= len(columns) <= 6, f'{sid}: table 需要 2–6 列')
            for col in columns if isinstance(columns, list) else []:
                require(isinstance(col, str) and col, f'{sid}: 表头列不能为空')
            rows = variant.get('rows')
            require(isinstance(rows, list) and 2 <= len(rows) <= 8, f'{sid}: table 需要 2–8 行')
            for row in rows if isinstance(rows, list) else []:
                cells = row if isinstance(row, list) else ((row or {}).get('cells') if isinstance(row, dict) else None)
                require(isinstance(cells, list), f'{sid}: table 行必须是数组或带 cells')
                if isinstance(cells, list) and isinstance(columns, list):
                    require(len(cells) == len(columns), f'{sid}: table 行列数不一致')
                for cell in cells if isinstance(cells, list) else []:
                    require(isinstance(cell, str) and cell, f'{sid}: table 单元格不能为空')
            hi = variant.get('highlightCol')
            if hi is not None:
                require(isinstance(hi, int) and isinstance(columns, list) and 0 <= hi < len(columns), f'{sid}: highlightCol 越界')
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
            if interaction.get('type') == 'continue':
                require(isinstance(interaction.get('go'), str), f'{sid}:{step_id}: continue 缺 go')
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
    require('table' in layouts, '样张必须覆盖 table 布局')
    return errors


def invalid_samples(valid):
    samples = []
    value = copy.deepcopy(valid)
    value['scenes'][1]['variant']['columns'] = ['版式']
    samples.append(('01_table_too_few_columns', value, 'table 需要 2–6 列'))
    value = copy.deepcopy(valid)
    value['scenes'][1]['variant']['rows'][0] = ['时间轴']
    samples.append(('02_table_row_width_mismatch', value, 'table 行列数不一致'))
    value = copy.deepcopy(valid)
    value['scenes'][1]['variant']['rows'][1][2] = ''
    samples.append(('03_table_empty_cell', value, 'table 单元格不能为空'))
    value = copy.deepcopy(valid)
    value['scenes'][1]['variant']['highlightCol'] = 99
    samples.append(('04_table_highlight_out_of_range', value, 'highlightCol 越界'))
    value = copy.deepcopy(valid)
    value['scenes'][1]['steps'][0]['interaction']['go'] = 's2:not-found'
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
    for row in results:
        detail = '；'.join(row['errors']) if row['errors'] else ''
        print(f"{row['sample']}: {row['actual']}" + (f" ({detail})" if detail else ''))
    assert all(row['actual'] == row['expected'] for row in results), '有反例未按预期拦截'
    print(f'RESULT: V1.2 样张合法；{len(results) - 1}/{len(results) - 1} 错误样例被拦截')


if __name__ == '__main__':
    try:
        main()
    except AssertionError as exc:
        print(exc)
        sys.exit(1)
