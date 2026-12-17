"""Проверка ответа модели по правилам prompt_round1.md (выпуск 03, камнепад). Сообщения об ошибках — по-английски, их получает модель.
python validate.py файл.json|ответ.txt  — печатает OK или список ошибок."""
import json, math, re, sys

R = dict(min_len=0.05, max_len=0.80, budget=20.0, x=0.60, y=0.60, z1=1.00, min_anchor=3,
         min_gap=0.05, min_angle=20.0, tent=(0.30, 0.30, 0.40), tent_gap=0.025, max_nodes=300, max_members=400, eps=1e-6)


def tent_dist(p, q):
    """Минимальное расстояние от отрезка pq до ящика |x| ≤ 0.3, |y| ≤ 0.3, 0 ≤ z ≤ 0.4 (0 — если отрезок его задевает).
    Расстояние от точки до выпуклого тела выпукло вдоль прямой, поэтому тернарный поиск по t точен."""
    hx, hy, hz = R['tent']
    def d(t):
        x, y, z = (p[i] + (q[i] - p[i]) * t for i in range(3))
        dx = max(abs(x) - hx, 0); dy = max(abs(y) - hy, 0); dz = max(z - hz, -z, 0)
        return math.sqrt(dx * dx + dy * dy + dz * dz)
    lo, hi = 0.0, 1.0
    for _ in range(100):
        a, b = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if d(a) < d(b): hi = b
        else: lo = a
    return min(d(0.0), d(1.0), d((lo + hi) / 2))


def extract_json(text):
    """Последний ```json блок ответа (или весь текст, если это голый JSON)."""
    blocks = re.findall(r"```json\s*(.*?)```", text, re.S | re.I)
    raw = blocks[-1] if blocks else text
    return json.loads(raw)


def seg_dist(p1, q1, p2, q2):
    """Минимальное расстояние между отрезками в 3D."""
    def sub(a, b): return [a[i] - b[i] for i in range(3)]
    def dot(a, b): return sum(a[i] * b[i] for i in range(3))
    d1, d2, r = sub(q1, p1), sub(q2, p2), sub(p1, p2)
    a, e, f = dot(d1, d1), dot(d2, d2), dot(d2, r)
    if a <= 1e-12 and e <= 1e-12: return math.dist(p1, p2)
    if a <= 1e-12: s, t = 0.0, min(max(f / e, 0), 1)
    else:
        c = dot(d1, r)
        if e <= 1e-12: t, s = 0.0, min(max(-c / a, 0), 1)
        else:
            b = dot(d1, d2); den = a * e - b * b
            s = min(max((b * f - c * e) / den, 0), 1) if den > 1e-12 else 0.0
            t = (b * s + f) / e
            if t < 0: t, s = 0.0, min(max(-c / a, 0), 1)
            elif t > 1: t, s = 1.0, min(max((b - c) / a, 0), 1)
    c1 = [p1[i] + d1[i] * s for i in range(3)]; c2 = [p2[i] + d2[i] * t for i in range(3)]
    return math.dist(c1, c2)


def validate(spec):
    err = []
    if not isinstance(spec, dict): return ['The answer must be a JSON object.']
    for k in ('name', 'nodes', 'members', 'explanation'):
        if k not in spec: err.append(f'Missing field "{k}".')
    if err: return err
    N, M = spec['nodes'], spec['members']
    try:
        N = [[float(v) for v in n] for n in N]
        assert all(len(n) == 3 and all(math.isfinite(v) for v in n) for n in N)
    except Exception:
        return ['"nodes" must be a list of [x, y, z] numbers.']
    try:
        M = [[int(i), int(j)] for i, j in M]
    except Exception:
        return ['"members" must be a list of [i, j] integer pairs.']
    if not N or not M: return ['The shelter needs at least one stick.']
    if len(str(spec['name'])) > 30: err.append('"name" is longer than 30 characters.')
    if len(str(spec['explanation']).split()) > 60: err.append('"explanation" is longer than 60 words.')
    if len(N) > R['max_nodes']: err.append(f'Too many nodes: {len(N)} (max {R["max_nodes"]}).')
    if len(M) > R['max_members']: err.append(f'Too many sticks: {len(M)} (max {R["max_members"]}).')
    bad = [k for k, (i, j) in enumerate(M) if not (0 <= i < len(N) and 0 <= j < len(N)) or i == j]
    if bad: return err + [f'Sticks {bad[:10]} refer to a missing node or connect a node to itself.']

    e = R['eps']
    for k, (x, y, z) in enumerate(N):
        if abs(x) > R['x'] + e or abs(y) > R['y'] + e or z > R['z1'] + e:
            err.append(f'Node {k} {[x, y, z]} is outside the shelter zone '
                       f'(-0.60 ≤ x ≤ 0.60, -0.60 ≤ y ≤ 0.60, 0 ≤ z ≤ 1.00).')
        if z < -e: err.append(f'Node {k} is below the ground (z = {z}).')
    for a in range(len(N)):
        for b in range(a + 1, len(N)):
            if math.dist(N[a], N[b]) < 0.005: err.append(f'Nodes {a} and {b} are at the same place (closer than 5 mm).')
    pairs = [tuple(sorted(m)) for m in M]
    dup = sorted({p for p in pairs if pairs.count(p) > 1})
    if dup: err.append(f'Duplicate sticks between nodes {dup[:10]}.')
    total = 0.0
    for k, (i, j) in enumerate(M):
        L = math.dist(N[i], N[j]); total += L
        if not R['min_len'] - e <= L <= R['max_len'] + e:
            err.append(f'Stick {k} (nodes {i}-{j}) is {L:.3f} m long (allowed 0.05–0.80 m).')
    inside = [k for k, (i, j) in enumerate(M) if tent_dist(N[i], N[j]) < R['tent_gap'] - e]
    for k in inside[:10]:
        i, j = M[k]
        err.append(f'Stick {k} (nodes {i}-{j}) comes {tent_dist(N[i], N[j])*100:.1f} cm close to the tent '
                   f'(its centre line must stay at least 2.5 cm away from the tent box).')
    if len(inside) > 10: err.append(f'... and {len(inside) - 10} more sticks too close to the tent.')
    narrow = []
    for a in range(len(M)):
        for b in range(a + 1, len(M)):
            sh = set(M[a]) & set(M[b])
            if len(sh) != 1: continue
            c = sh.pop(); ia = M[a][0] if M[a][1] == c else M[a][1]; ib = M[b][0] if M[b][1] == c else M[b][1]
            u = [N[ia][t] - N[c][t] for t in range(3)]; v = [N[ib][t] - N[c][t] for t in range(3)]
            lu, lv = math.hypot(*u), math.hypot(*v)
            if lu < e or lv < e: continue
            ang = math.degrees(math.acos(max(-1.0, min(1.0, sum(u[t] * v[t] for t in range(3)) / (lu * lv)))))
            if ang < R['min_angle'] - 1e-9: narrow.append((a, b, c, ang))
    for a, b, c, ang in narrow[:10]:
        err.append(f'Sticks {a} and {b} meet at node {c} at an angle of {ang:.1f}° (min 20°).')
    if len(narrow) > 10: err.append(f'... and {len(narrow) - 10} more pairs of sticks that meet at too narrow an angle.')
    if total > R['budget'] + e:
        err.append(f'Total stick length is {total:.2f} m (budget 20.0 m).')
    used = {i for m in M for i in m}
    unused = [k for k in range(len(N)) if k not in used]
    if unused: err.append(f'Nodes {unused[:10]} are not used by any stick.')
    par = list(range(len(N)))
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for i, j in M: par[find(i)] = find(j)
    comps = {find(k) for k in used}
    if len(comps) > 1: err.append(f'The structure falls apart into {len(comps)} separate pieces; all sticks must be connected.')
    anchors = [k for k, n in enumerate(N) if abs(n[2]) <= e]
    if len(anchors) < R['min_anchor']: err.append(f'Only {len(anchors)} anchor nodes at z = 0 (need at least 3).')
    if len(M) <= R['max_members'] and not any('Stick' in x and 'long' in x for x in err):
        clashes = []
        for a in range(len(M)):
            for b in range(a + 1, len(M)):
                if set(M[a]) & set(M[b]): continue
                d = seg_dist(N[M[a][0]], N[M[a][1]], N[M[b][0]], N[M[b][1]])
                if d < R['min_gap'] - e: clashes.append((a, b, d))
        for a, b, d in clashes[:10]:
            err.append(f'Sticks {a} (nodes {M[a][0]}-{M[a][1]}) and {b} (nodes {M[b][0]}-{M[b][1]}) '
                       f'come {d*100:.1f} cm close without sharing a node (min 5 cm).')
        if len(clashes) > 10: err.append(f'... and {len(clashes) - 10} more pairs of sticks that are too close.')
    return err


def stats(spec):
    N, M = spec['nodes'], spec['members']
    return dict(nodes=len(N), sticks=len(M), length_m=round(sum(math.dist(N[i], N[j]) for i, j in M), 2),
                height_m=round(max(n[2] for n in N), 3), anchors=sum(abs(n[2]) <= 1e-6 for n in N))


if __name__ == '__main__':
    txt = open(sys.argv[1], encoding='utf-8').read()
    try: spec = extract_json(txt)
    except Exception as e: print('JSON ERROR:', e); sys.exit(1)
    e = validate(spec)
    print('OK', stats(spec)) if not e else print('\n'.join(e))
