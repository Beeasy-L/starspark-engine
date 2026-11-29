"""M2 六幕 IR 的零依赖校验与反例；不是通用 JSON Schema 解释器。"""
from pathlib import Path
import copy
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'schema'))
from validate_s1_s3 import validate as validate_m1

IR_PATH = ROOT / 'slope_s1_s3.ir.json'
OUT = ROOT / 'schema' / 'validation_s1_s6_results.json'


def validate(deck):
    errors = [error for error in validate_m1(deck) if not error.startswith('deps 声明不符合 M1')]
    def require(condition, message):
        if not condition:
            errors.append(message)
    deps = deck.get('deps', {})
    meta = deck.get('meta') or {}
    six_act = meta.get('lesson') == 'six-act'
    long_course = meta.get('lesson') == 'long-course'
    require(deps.get('katex') is True, '六幕公式依赖必须声明 katex=true')
    if not six_act and not long_course:
        require(deps.get('aiNetwork') is True, 'S5 必须声明 aiNetwork=true')
    scenes = deck.get('scenes', [])
    if long_course:
        require(isinstance(scenes, list) and 15 <= len(scenes) <= 20, '长课必须为 15–20 页')
        require([s.get('id') for s in scenes] == [f's{i}' for i in range(1, len(scenes) + 1)], '长课场景顺序必须为 S1–SN')
        require(meta.get('pages') == len(scenes), 'meta.pages 必须等于场景数')
    else:
        require(isinstance(scenes, list) and len(scenes) == 6, '标杆必须为六幕')
        require([s.get('id') for s in scenes] == ['s1', 's2', 's3', 's4', 's5', 's6'], '场景顺序必须为 S1–S6')
    has_ai = False
    for scene in scenes:
        for step in scene.get('steps', []):
            interaction = step.get('interaction')
            if not isinstance(interaction, dict):
                continue
            kind = interaction.get('type')
            if kind == 'choice':
                for option in interaction.get('options', []):
                    for name in option.get('setVars', {}):
                        require(name in deck.get('vars', {}), f'choice setVars 引用未声明变量：{name}')
            if kind == 'ai-chat':
                has_ai = True
                require(interaction.get('slot') == 'tutor', 'AI 必须使用 tutor 槽位')
                for key in ('system', 'seed', 'offlineLabel', 'go'):
                    require(isinstance(interaction.get(key), str) and interaction[key], f'ai-chat 缺少 {key}')
                require('离线' in interaction.get('offlineLabel', ''), 'AI 降级必须明示离线')
                require(isinstance(interaction.get('maxTurns'), int) and interaction['maxTurns'] >= 1, 'maxTurns 必须为正整数')
                cards = interaction.get('fallbackCards')
                require(isinstance(cards, list) and cards, 'AI 必须有离线问答卡')
                for card in cards if isinstance(cards, list) else []:
                    require(isinstance(card.get('question'), str) and card['question'], '问答卡缺 question')
                    require(isinstance(card.get('answer'), str) and card['answer'], '问答卡缺 answer')
            if kind == 'quiz':
                require(isinstance(interaction.get('go'), str), '填空 quiz 缺 go')
                blanks = interaction.get('blanks')
                require(isinstance(blanks, list) and blanks, '填空 quiz 缺 blanks')
                for blank in blanks if isinstance(blanks, list) else []:
                    require(isinstance(blank.get('acceptedAnswers'), list) and blank['acceptedAnswers'], '填空缺少可接受答案')
    if not six_act and not long_course:
        require(has_ai, 'S5 必须包含 ai-chat')
    return errors


def invalid_samples(valid):
    samples = []
    value = copy.deepcopy(valid)
    value['deps']['aiNetwork'] = False
    samples.append(('01_ai_dependency_missing', value, 'S5 必须声明 aiNetwork=true'))
    value = copy.deepcopy(valid)
    value['scenes'][4]['steps'][0]['interaction']['slot'] = 'author'
    samples.append(('02_wrong_ai_slot', value, 'AI 必须使用 tutor 槽位'))
    value = copy.deepcopy(valid)
    value['scenes'][4]['steps'][0]['interaction']['offlineLabel'] = '预设回答'
    samples.append(('03_offline_not_disclosed', value, 'AI 降级必须明示离线'))
    value = copy.deepcopy(valid)
    value['scenes'][4]['steps'][0]['interaction']['fallbackCards'] = []
    samples.append(('04_missing_fallback_cards', value, 'AI 必须有离线问答卡'))
    value = copy.deepcopy(valid)
    value['scenes'][3]['steps'][0]['interaction']['options'][0]['go'] = 's4:not-found'
    samples.append(('05_s4_dead_branch', value, '分支/场景跳转无法解析'))
    value = copy.deepcopy(valid)
    value['scenes'][5]['steps'][0]['interaction']['blanks'][0]['acceptedAnswers'] = []
    samples.append(('06_empty_summary_answers', value, '填空缺少可接受答案'))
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
    print('RESULT: 六幕合法 IR 通过；6/6 M2 错误样例被拦截')


if __name__ == '__main__':
    sys.exit(main())
