"""sp-1.0 零依赖校验：本 M1 schema 使用的约束 + 跨场景引用闭包。
不是通用 JSON Schema 解释器；schema 保留 Draft 2020-12 供标准校验器复用。
"""
from pathlib import Path
import copy
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / 'schema' / 'sp-1.0.schema.json'
IR_PATH = ROOT / 'slope_s1_s3.ir.json'
OUT = ROOT / 'schema' / 'validation_results.json'
ID = re.compile(r'^[A-Za-z][A-Za-z0-9_-]*$')
VAR = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*$')
TARGET = re.compile(r'^[A-Za-z_][A-Za-z0-9_.-]*$')
LAYOUTS = {'cover', 'closing', 'bullets', 'two_col', 'grid', 'kpi', 'timeline', 'steps', 'compare', 'quote', 'table', 'zigzag', 'caption', 'motion', 'sim', 'example', 'recap', 'challenge'}
MOLDS = {'title-hero', 'split-lab', 'quiz-checkpoint', 'summary-star', 'teach-demo', 'sim'}
ATOMS = {'text.typein', 'text.fadein', 'text.stagger', 'shape.draw', 'shape.grow', 'shape.morph', 'chart.plot', 'chart.data', 'chart.compare', 'focus.spotlight', 'focus.highlight', 'focus.laser', 'board.handwrite', 'board.arrow', 'board.circle', 'fx.starfield', 'fx.glow', 'fx.particles', 'fx.poem', 'trans.fade', 'trans.slide', 'trans.zoom', 'anim.teach'}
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
    require(deck.get('deps') == {'katex': False, 'three': False, 'chart': 'builtin'}, 'deps 声明不符合 M1 无 KaTeX/3D 基线')
    variables = deck.get('vars')
    require(isinstance(variables, dict), 'vars 必须为 object')
    if not isinstance(variables, dict):
        variables = {}
    for key in variables:
        require(bool(VAR.fullmatch(key)), f'变量名非法：{key}')
    scenes = deck.get('scenes')
    require(isinstance(scenes, list) and scenes, 'scenes 必须为非空数组')
    if not isinstance(scenes, list):
        return errors
    targets = {'done'}
    ids = set()
    for scene in scenes:
        if not isinstance(scene, dict):
            errors.append('scene 必须为 object')
            continue
        sid = scene.get('id', '<missing>')
        require(isinstance(sid, str) and ID.fullmatch(sid), f'场景 ID 非法：{sid}')
        require(sid not in ids, f'场景 ID 重复：{sid}')
        ids.add(sid)
        require(scene.get('mold') in MOLDS, f'{sid}: mold 不在标杆清单')
        require(scene.get('layout') in LAYOUTS, f'{sid}: layout 不在 15 模具封版')
        require(isinstance(scene.get('variant'), dict) and scene['variant'], f'{sid}: variant 必须非空')
        require(isinstance(scene.get('steps'), list) and scene['steps'], f'{sid}: steps 必须非空')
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
                if atom.get('type') == 'chart.plot':
                    for key in ('fn', 'vars', 'readout'):
                        require(key in atom, f'{sid}:{step_id}: chart.plot 缺 {key}')
                    for name in atom.get('vars', []) + atom.get('readout', []):
                        require(name in variables, f'{sid}:{step_id}: 引用未声明变量 {name}')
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
            if kind == 'choice':
                require(isinstance(interaction.get('options'), list) and len(interaction['options']) >= 2, f'{sid}:{step_id}: choice 至少两个选项')
                for option in interaction.get('options', []):
                    require(isinstance(option.get('text'), str) and option['text'], f'{sid}:{step_id}: 选项缺 text')
                    require(isinstance(option.get('go'), str), f'{sid}:{step_id}: 选项缺 go')
                    if option.get('preserveVars') is True:
                        require(isinstance(option.get('retryNote'), str) and option['retryNote'], f'{sid}:{step_id}: 保留变量回退必须有说明')
            if kind == 'param':
                controls = interaction.get('controls')
                require(isinstance(controls, list) and controls, f'{sid}:{step_id}: param 缺 controls')
                bound = set()
                for control in controls if isinstance(controls, list) else []:
                    require(control.get('bind') in variables, f'{sid}:{step_id}: 控件绑定未声明变量 {control.get("bind")}')
                    bound.add(control.get('bind'))
                    require(control.get('min') < control.get('max') and control.get('step') > 0, f'{sid}:{step_id}: 控件范围或步长非法')
                static_values = interaction.get('staticValues')
                require(isinstance(static_values, dict), f'{sid}:{step_id}: param 缺 staticValues')
                if isinstance(static_values, dict):
                    require(set(static_values) == bound, f'{sid}:{step_id}: staticValues 必须覆盖全部绑定变量')
                    for name, values in static_values.items():
                        require(isinstance(values, list) and 3 <= len(values) <= 5, f'{sid}:{step_id}: {name} 静态关键值必须 3–5 个')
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
    return errors


def invalid_samples(valid):
    samples = []
    value = copy.deepcopy(valid)
    del value['meta']['title']
    samples.append(('01_missing_meta_title', value, '缺少 meta.title'))
    value = copy.deepcopy(valid)
    value['scenes'] = 'not-an-array'
    samples.append(('02_scenes_wrong_type', value, 'scenes 必须为非空数组'))
    value = copy.deepcopy(valid)
    value['scenes'][0]['steps'][0]['atoms'][0]['type'] = 'invented.animation'
    samples.append(('03_unregistered_atom', value, '未注册原子'))
    value = copy.deepcopy(valid)
    value['scenes'][1]['steps'][0]['atoms'][1]['vars'] = ['k', 'undeclared']
    samples.append(('04_undeclared_variable', value, '引用未声明变量'))
    value = copy.deepcopy(valid)
    value['scenes'][2]['steps'][0]['interaction']['options'][0]['go'] = 's3:not-found'
    samples.append(('05_dead_branch', value, '分支/场景跳转无法解析'))
    return samples


def main():
    schema = json.loads(SCHEMA_PATH.read_text(encoding='utf-8'))
    deck = json.loads(IR_PATH.read_text(encoding='utf-8'))
    assert schema['$schema'] == 'https://json-schema.org/draft/2020-12/schema'
    valid_errors = validate(deck)
    results = [{'sample': 'slope_s1_s3.ir.json', 'expected': 'PASS', 'actual': 'PASS' if not valid_errors else 'FAIL', 'errors': valid_errors}]
    for name, sample, expected_error in invalid_samples(deck):
        errors = validate(sample)
        blocked = bool(errors) and any(expected_error in error for error in errors)
        results.append({'sample': name, 'expected': 'BLOCK', 'actual': 'BLOCK' if blocked else 'FAIL', 'errors': errors})
    OUT.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    for result in results:
        print(f"{result['sample']}: {result['actual']} ({'; '.join(result['errors']) or '合法'})")
    assert not valid_errors, valid_errors
    assert all(r['actual'] == r['expected'] for r in results), '有反例未被按预期拦截'
    print('RESULT: 合法 IR 通过；5/5 错误样例被拦截')


if __name__ == '__main__':
    sys.exit(main())
