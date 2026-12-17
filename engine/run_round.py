"""Запросы к моделям через OpenRouter (выпуск 03, камнепад).
python run_round.py 1 --dry-run          — ничего не отправляет: промпт, модели, оценка цены
python run_round.py 1 [--only claude,gpt] — раунд 1; python run_round.py 2 — раунд 2 (нужен results/round1.json)
Лимит расходов: CAP (по умолчанию $5). Перед каждым вызовом проверяется: потрачено + худший случай вызова ≤ CAP.
Все ответы сохраняются как есть в runs/roundN/<slug>/. Проект, прошедший проверку, — в designs/roundN/<slug>.json."""
import json, os, sys, time, urllib.error, urllib.request
from validate import extract_json, validate, stats

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_OUT = 70000          # потолок длины ответа вместе с размышлениями — одинаковый для всех (в пилоте 32 000 не хватило Gemini)
CAP = float(os.environ.get('CAP', 5.0))
MODELS = json.load(open(os.path.join(HERE, 'models.json'), encoding='utf-8'))
LEDGER = os.path.join(HERE, 'runs', 'ledger.json')


def ledger():
    return json.load(open(LEDGER, encoding='utf-8')) if os.path.exists(LEDGER) else []


def spent():
    return round(sum(x.get('cost') or 0 for x in ledger()), 4)


def worst_cost(m, prompt_tokens):
    return (prompt_tokens * m['in'] + MAX_OUT * m['out']) / 1e6


def call_once(m, messages, tag):
    body = json.dumps(dict(model=m['id'], messages=messages, max_tokens=MAX_OUT, usage=dict(include=True))).encode()
    req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', data=body, headers={
        'Authorization': 'Bearer ' + os.environ['OPENROUTER_API_KEY'], 'Content-Type': 'application/json',
        'X-Title': 'AI Engineering Trials'})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=1800) as r:
        resp = json.load(r)
    u = resp.get('usage', {})
    L = ledger(); L.append(dict(model=m['id'], tag=tag, cost=u.get('cost'), prompt_tokens=u.get('prompt_tokens'),
                                completion_tokens=u.get('completion_tokens'), seconds=round(time.time() - t0),
                                at=time.strftime('%Y-%m-%d %H:%M:%S')))
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    json.dump(L, open(LEDGER, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    return resp


def call(m, messages, tag):
    """Повтор при 429/5xx и оборванном ответе (как resume_round.py пилота): такой запрос не тарифицируется."""
    for wait in (30, 60, 120, 240, 480, None):
        try:
            return call_once(m, messages, tag)
        except urllib.error.HTTPError as e:
            if e.code != 429 and e.code < 500 or wait is None: raise
            print(f'  {m["label"]}: HTTP {e.code}, повтор через {wait} с', flush=True); time.sleep(wait)
        except (json.JSONDecodeError, ConnectionError, TimeoutError, urllib.error.URLError) as e:
            if wait is None: raise
            print(f'  {m["label"]}: оборванный ответ ({type(e).__name__}), повтор через {wait} с', flush=True); time.sleep(wait)


def prompt_for(rnd, m):
    if rnd == 1:
        return open(os.path.join(HERE, 'prompt_round1.md'), encoding='utf-8').read()
    res = json.load(open(os.path.join(HERE, 'results', 'round1.json'), encoding='utf-8'))
    me = res['models'].get(m['slug'])
    if not me: return None                       # дисквалифицирован в раунде 1 — во втором не участвует
    t = open(os.path.join(HERE, 'prompt_round2.md'), encoding='utf-8').read()
    hits = ['(0, 0)', '(-0.18, -0.12)', '(+0.18, +0.12)']
    breaks = '\n'.join(f"  - t={b['t']} s, node {b['node']} at {b['xyz']}" + (' (anchor)' if b['anchor'] else '')
                       for b in me['first_breaks']) or '  - none'
    if me['score'] < 30:
        why = 'the rock touched the tent' if me['fail_why'] == 'rock' else 'debris pushed the tent by more than 2 cm'
        fail = f"In the median run it first failed at Level {me['fail_level']}: {why}."
    else:
        fail = 'It survived all 30 levels in the median run.'
    runs = ', '.join(f'{h}: {r}' for h, r in zip(hits, me['runs']))
    ranking = ', '.join(f"{res['models'][s]['label']} {res['models'][s]['score']}" for s in res['ranking'])
    design = open(os.path.join(HERE, 'designs', 'round1', m['slug'] + '.json'), encoding='utf-8').read()
    return t.format(name=me['name'], score=me['score'], runs=runs, fail_text=fail, depth=me['rock_z_min'], move=me['box_move_mm'],
                    broken=me['broken_nodes'], nodes=me['nodes'], breaks=breaks, ranking=ranking, design=design)


def run(rnd, only=None, dry=False):
    out = os.path.join(HERE, 'runs', f'round{rnd}'); des = os.path.join(HERE, 'designs', f'round{rnd}')
    total_worst = 0
    for m in MODELS:
        if only and m['slug'] not in only: continue
        if os.path.exists(os.path.join(des, m['slug'] + '.json')) or os.path.exists(os.path.join(out, m['slug'], 'DISQUALIFIED')):
            print(f"{m['label']}: уже есть результат, пропускаю"); continue
        prompt = prompt_for(rnd, m)
        if prompt is None: print(f"{m['label']}: не участвует"); continue
        ptok = len(prompt) // 3
        w = worst_cost(m, ptok) * 2                  # ответ + возможная одна попытка исправления
        total_worst += w
        if dry:
            print(f"{m['label']:18s} {m['id']:38s} худший случай ${w:.2f}"); continue
        if spent() + worst_cost(m, ptok) > CAP:
            print(f'СТОП: потрачено ${spent():.2f}, следующий вызов может превысить лимит ${CAP}'); return
        d = os.path.join(out, m['slug']); os.makedirs(d, exist_ok=True)
        messages = [dict(role='user', content=prompt)]
        json.dump(messages, open(os.path.join(d, 'request.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        for attempt in (1, 2):
            resp = call(m, messages, f'round{rnd}/{m["slug"]}/{attempt}')
            json.dump(resp, open(os.path.join(d, f'response_{attempt}.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
            text = resp['choices'][0]['message'].get('content') or ''
            open(os.path.join(d, f'answer_{attempt}.md'), 'w', encoding='utf-8').write(text)
            try:
                spec = extract_json(text); errors = validate(spec)
            except Exception as e:
                spec, errors = None, [f'Could not read a JSON object from your answer ({e}).']
            if not errors:
                os.makedirs(des, exist_ok=True)
                json.dump(spec, open(os.path.join(des, m['slug'] + '.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
                print(f"{m['label']}: OK с попытки {attempt}, {stats(spec)}, потрачено всего ${spent():.2f}")
                break
            open(os.path.join(d, f'errors_{attempt}.txt'), 'w', encoding='utf-8').write('\n'.join(errors))
            if attempt == 1:
                if spent() + worst_cost(m, ptok * 2) > CAP:
                    print(f'СТОП перед исправлением {m["label"]}: лимит ${CAP}'); return
                messages += [dict(role='assistant', content=text), dict(role='user', content=
                    'Your design breaks these rules:\n- ' + '\n- '.join(errors) +
                    '\n\nThis is your one chance to fix it. End your answer with the corrected JSON object in a ```json code block.')]
            else:
                open(os.path.join(d, 'DISQUALIFIED'), 'w', encoding='utf-8').write('\n'.join(errors))
                print(f"{m['label']}: ДИСКВАЛИФИКАЦИЯ — {errors[0]}")
    if dry: print(f'Худший случай по раунду: ${total_worst:.2f}; уже потрачено ${spent():.2f}; лимит CAP=${CAP}')


if __name__ == '__main__':
    a = sys.argv[1:]
    rnd = int(a[0]); only = a[a.index('--only') + 1].split(',') if '--only' in a else None
    run(rnd, only, dry='--dry-run' in a)
