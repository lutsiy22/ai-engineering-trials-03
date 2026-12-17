# Выпуск 03: камень падает на навес из реек, под навесом — ящик («палатка»). Параметры — по prompt_round1.md, менять только новой фиксацией.
# DESIGN=файл.json LEVEL=N HIT=0|1|2 blender -b --factory-startup -P rockfall.py -- <out_dir>
# Проект: {"name", "nodes": [[x,y,z],...], "members": [[i,j],...]}; узлы на z = 0 — анкеры (в 3 раза прочнее узла, разрушимы).
# Зона навеса: |x| ≤ 0.60, |y| ≤ 0.60, 0 ≤ z ≤ 1.00. Ящик 0.6 × 0.6 × 0.4 м по центру, на земле; реек в нём нет (validate.py).
# Ступень N: камень Ø 0.24 м, 3 кг отпускают с высоты z = 1.0 + 0.10·N м над землёй; каждая ступень — новый прогон по целому навесу.
# Провал: камень коснулся ящика или ящик сдвинуло больше чем на 2 см (обломками).
# Узлы в 4 раза прочнее, чем в выпусках 01 и 02 («на болтах»): с прежними удар сверху продавливает любую крышу (прототип, 17.12.2026).
import bpy, json, math, os, sys
from mathutils import Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(ARGS[0] if ARGS else 'out'); os.makedirs(OUT, exist_ok=True)
E = os.environ
P = dict(fps=60, substeps=20, iters=60, stick=0.03, density=500.0,
         thr=0.60, thr_m=0.04, anchor=3.0,           # узлы ×4 к выпускам 01–02
         rock_r=0.12, rock_m=3.0, z0=1.0, dz=0.10,
         hits=[(0.0, 0.0), (-0.18, -0.12), (0.18, 0.12)],
         box=dict(size=(0.6, 0.6, 0.4), at=(0.0, 0.0, 0.2), mass=30.0), after=1.5, move=0.02)
LEVEL = int(E.get('LEVEL', 1)); HIT = int(E.get('HIT', 0))
z_rel = P['z0'] + P['dz'] * LEVEL

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = P['fps']; bpy.ops.rigidbody.world_add()

def box(name, size, loc):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return o

def rb(o, kind='ACTIVE', mass=1.0, shape='BOX'):
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.rigidbody.object_add(type=kind)
    r = o.rigid_body; r.collision_shape = shape; r.use_margin = True; r.collision_margin = 0.001
    r.friction = 0.6; r.restitution = 0.0; r.linear_damping = 0.0; r.angular_damping = 0.05
    if kind == 'ACTIVE': r.mass = mass
    o.select_set(False); return r

def con(a, b, at, kind, thr, tag):
    e = bpy.data.objects.new(f'{tag}_{a.name}_{b.name}', None); bpy.context.collection.objects.link(e); e.location = at
    bpy.context.view_layer.objects.active = e; e.select_set(True); bpy.ops.rigidbody.constraint_add(type=kind)
    c = e.rigid_body_constraint; c.object1, c.object2 = a, b; c.disable_collisions = True
    c.use_override_solver_iterations = True; c.solver_iterations = 80
    if thr is not None: c.use_breaking = True; c.breaking_threshold = thr
    e.select_set(False); return e

def joint(a, b, at, thr):
    con(a, b, at, 'FIXED', P['thr_m'], 'JM'); return con(a, b, at, 'POINT', thr, 'JP')

spec = json.load(open(E['DESIGN'], encoding='utf-8'))
N = [Vector(n) for n in spec['nodes']]
GZ = P['stick'] / 2 + 0.0005
ground = box('Ground', (20, 20, 1), (0, 0, -0.5 - GZ)); rb(ground, 'PASSIVE')
base = box('AnchorBase', (0.1, 0.1, 0.1), (0, 0, -3)); rb(base, 'PASSIVE')
base.rigid_body.collision_collections = [k == 19 for k in range(20)]
box_at = Vector(P['box']['at']) - Vector((0, 0, GZ))
tent = box('Tent', P['box']['size'], box_at); rb(tent, 'ACTIVE', P['box']['mass'])
s = P['stick']; at = {i: [] for i in range(len(N))}; sticks = []; total = 0
for k, (i, j) in enumerate(spec['members']):
    p, q = N[i], N[j]; d = q - p; L = d.length; total += L
    o = box(f'm{k:03d}', (s, s, max(L - s, 0.01)), (p + q) / 2)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    rb(o, 'ACTIVE', P['density'] * s * s * L); sticks.append(o); at[i].append(o); at[j].append(o)
for i, objs in at.items():
    for a in range(len(objs)):
        for b in range(a + 1, len(objs)): joint(objs[a], objs[b], N[i], P['thr'])
    if N[i].z < 1e-6:
        for o in objs: joint(base, o, N[i], P['thr'] * P['anchor'])

hx, hy = P['hits'][HIT]
bpy.ops.mesh.primitive_uv_sphere_add(radius=P['rock_r'], location=(hx, hy, z_rel), segments=24, ring_count=12)
rock = bpy.context.active_object; rock.name = 'Rock'; rb(rock, 'ACTIVE', P['rock_m'], 'SPHERE')

t_fall = math.sqrt(2 * z_rel / 9.81)
frames = int((t_fall + P['after']) * P['fps'])
sc.frame_start, sc.frame_end = 1, frames
S0 = [o.matrix_world.translation.copy() for o in sticks]
w = sc.rigidbody_world; w.substeps_per_frame = P['substeps']; w.solver_iterations = P['iters']
w.point_cache.frame_start, w.point_cache.frame_end = 1, frames
tent0 = tent.matrix_world.translation.copy()
ends = {i: [(o, o.matrix_world.inverted() @ N[i]) for o in objs] for i, objs in at.items()}
broken = {}
def check_breaks(t):
    for i, lst in ends.items():
        if i in broken: continue
        pts = [o.matrix_world @ loc for o, loc in lst]
        spread = max(((a - b).length for a in pts for b in pts), default=0)
        if spread > 0.01 or (N[i].z < 1e-6 and max((p - N[i]).length for p in pts) > 0.01):
            broken[i] = dict(t=round(t, 2), node=i, xyz=[round(v, 3) for v in N[i]], anchor=N[i].z < 1e-6)
fail = None; vmax = 0; prev = rock.matrix_world.translation.copy(); maxmove = 0; rock_z_min = 9
for f in range(1, frames + 1):
    sc.frame_set(f)
    b = rock.matrix_world.translation.copy(); v = (b - prev).length * P['fps']
    prev = b; vmax = max(vmax, v); rock_z_min = min(rock_z_min, b.z)
    c = tent.matrix_world.translation; half = Vector(P['box']['size']) / 2
    q = Vector([max(c[k] - half[k], min(c[k] + half[k], b[k])) for k in range(3)])
    touch = (b - q).length <= P['rock_r'] + 0.005
    mv = (c - tent0).length; maxmove = max(maxmove, mv)
    check_breaks((f - 1) / P['fps'])
    if fail is None and (touch or mv > P['move']):
        fail = dict(t=round((f - 1) / P['fps'], 3), why='rock' if touch else 'debris')
res = dict(name=spec['name'], level=LEVEL, z_release=round(z_rel, 2), hit=[hx, hy], v_max=round(vmax, 2),
           energy_max_J=round(P['rock_m'] * vmax * vmax / 2, 1),
           fail=fail, box_move_mm=round(maxmove * 1000, 1), rock_z_min=round(rock_z_min, 3), broken_nodes=len(broken), nodes=len(N),
           first_breaks=sorted(broken.values(), key=lambda b: b['t'])[:8],
           members=len(spec['members']), length_m=round(total, 2), params={k: v for k, v in P.items()})
json.dump(res, open(os.path.join(OUT, f"res_L{LEVEL:02d}_h{HIT}.json"), 'w'), indent=1)
print('RES', json.dumps(res))
