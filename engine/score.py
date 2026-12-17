"""Испытание проектов раунда (выпуск 03, камнепад).
Для каждой из трёх точек удара (HIT 0/1/2: (0, 0), (−0.18, −0.12), (+0.18, +0.12)) ступени 1, 2, 3… идут подряд до первого провала;
каждая ступень — новый удар по целому навесу. Счёт точки = ступеней до первого провала (0–30), итог — медиана трёх.
python score.py 1            → results/round1.json (+ sim/round1/<slug>/res_LNN_hH.json)
python score.py --dir ПАПКА  → то же для любой папки с проектами (эталоны), итог печатается"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.environ.get('BLENDER', r'C:\Tools\blender-5.3.0-windows-x64\blender.exe')
LEVELS = 30
MODELS = {m['slug']: m for m in json.load(open(os.path.join(HERE, 'models.json'), encoding='utf-8'))}


def sim(design, out, level, hit):
    f = os.path.join(out, f'res_L{level:02d}_h{hit}.json')
    if not os.path.exists(f):
        env = dict(os.environ, DESIGN=design, LEVEL=str(level), HIT=str(hit))
        subprocess.run([BLENDER, '-b', '--factory-startup', '-P', os.path.join(HERE, 'rockfall.py'), '--', out],
                       env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    return json.load(open(f, encoding='utf-8'))


def ladder(design, out, hit):
    """Ступени подряд до первого провала. Возвращает (счёт, результат ступени провала или None, последняя пройденная)."""
    last = None
    for lv in range(1, LEVELS + 1):
        r = sim(design, out, lv, hit)
        if r['fail']: return lv - 1, r, last
        last = r
    return LEVELS, None, last


def score_dir(dd, sd):
    slugs = sorted(f[:-5] for f in os.listdir(dd) if f.endswith('.json'))
    jobs = [(s, h) for s in slugs for h in range(3)]
    with ThreadPoolExecutor(int(os.environ.get('JOBS', 6))) as ex:
        got = dict(zip(jobs, ex.map(lambda j: ladder(os.path.join(dd, j[0] + '.json'), os.path.join(sd, j[0]), j[1]), jobs)))
    res = {}
    for s in slugs:
        runs = [got[(s, h)] for h in range(3)]
        order = sorted(range(3), key=lambda h: (runs[h][0], h)); mh = order[1]   # медианная точка удара
        sc, fr, last = runs[mh]
        spec = json.load(open(os.path.join(dd, s + '.json'), encoding='utf-8'))
        ref = fr or last
        res[s] = dict(label=MODELS[s]['label'] if s in MODELS else s, name=spec['name'], score=sc,
                      runs=[r[0] for r in runs], median_hit=[[0.0, 0.0], [-0.18, -0.12], [0.18, 0.12]][mh],
                      fail_level=fr['level'] if fr else None, fail_why=fr['fail']['why'] if fr else None,
                      rock_z_min=ref['rock_z_min'] if ref else None, box_move_mm=ref['box_move_mm'] if ref else None,
                      broken_nodes=ref['broken_nodes'] if ref else None, nodes=len(spec['nodes']),
                      first_breaks=ref['first_breaks'] if ref else [],
                      length_m=ref['length_m'] if ref else None, members=len(spec['members']))
    return res


def main():
    a = sys.argv[1:]
    if a[0] == '--dir':
        dd = os.path.abspath(a[1]); res = score_dir(dd, os.path.join(dd, 'sim'))
        rnd = None
    else:
        rnd = int(a[0])
        res = score_dir(os.path.join(HERE, 'designs', f'round{rnd}'), os.path.join(HERE, 'sim', f'round{rnd}'))
    ranking = sorted(res, key=lambda s: (-res[s]['score'], res[s]['length_m']))
    if rnd:
        os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
        json.dump(dict(round=rnd, models=res, ranking=ranking),
                  open(os.path.join(HERE, 'results', f'round{rnd}.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    for s in ranking:
        m = res[s]; print(f"{m['label']:18s} {m['score']:2d}/30  удары {m['runs']}  {m['length_m']} м  провал: {m['fail_why']}")


if __name__ == '__main__':
    main()
