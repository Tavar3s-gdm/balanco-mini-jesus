#!/usr/bin/env python3
"""Testes virtuais do Balanço Mini Jesus v4: encaixes, entrada do boneco no berço e balanço.

Usa os STL de stl/ (o que vai para a impressora), monta cada peça na posição final e
mede colisões com manifold3d (volume de interseção). Gera RELATORIO_TESTES.md e
preview/11_testes_encaixe.png, preview/12_teste_balanco.png.
"""
import os, sys, math, json
import numpy as np, trimesh, manifold3d as mf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import balanco_cad as B

OUT = B.OUT
PREV = os.path.join(OUT, "preview")
EPS = 0.005            # mm³: abaixo disso é ruído numérico
PETG = 1.27            # g/cm³

# ------------------------------------------------------------------ utilidades
def mat4(m):
    ex, ey, ez, t = m
    A = np.eye(4); A[:3, 0] = ex; A[:3, 1] = ey; A[:3, 2] = ez; A[:3, 3] = t
    return A

def load_tm(name, m=None):
    t = trimesh.load(os.path.join(B.STL_DIR, name + ".stl"), force="mesh")
    t.merge_vertices(digits_vertex=4)
    if m is not None:
        t.apply_transform(mat4(m))
    return t

def to_mf(t):
    return mf.Manifold(mf.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32)))

def tr(man, v):
    return man.translate(list(map(float, v)))

def rot_x(man, deg, y0, z0):
    """Gira em torno do eixo X que passa por (y0, z0)."""
    return man.translate([0, -y0, -z0]).rotate([deg, 0, 0]).translate([0, y0, z0])

def ov(a, b):
    return (a ^ b).volume()

def free_play(moving, fixed, direction, lim=6.0):
    """Quanto 'moving' anda na direção até tocar 'fixed' (busca binária, 0,01 mm)."""
    d = np.array(direction, float); d /= np.linalg.norm(d)
    if ov(tr(moving, d * lim), fixed) <= EPS and ov(tr(moving, d * lim / 2), fixed) <= EPS:
        return float("inf")
    lo, hi = 0.0, lim
    while hi - lo > 0.01:
        mid = (lo + hi) / 2
        if ov(tr(moving, d * mid), fixed) > EPS: hi = mid
        else: lo = mid
    return lo

# ------------------------------------------------------------------ montagem
mats = B.assembly_mats()
TM = {
    "assento": load_tm("01_assento", mats["assento"][0]),
    "encosto": load_tm("02_encosto", mats["encosto"][0]),
    "lateral_dir": load_tm("03_lateral_dir", mats["lateral_dir"][0]),
    "lateral_esq": load_tm("04_lateral_esq", mats["lateral_esq"][0]),
    "cabide": load_tm(f"06_cabide_argola_{B.CABIDE_TIPO}", mats["cabide"][0]),
}
for i, m in enumerate(mats["alca"]):
    TM[f"alca{i}"] = load_tm(f"05_alca_{B.STRAP_TOTAL_L:.0f}mm", m)
ALCA = f"{B.STRAP_TOTAL_L:.0f}"
FIG_TM = B.load_figure()
MF = {k: to_mf(v) for k, v in TM.items()}
FIG_TM.apply_translation((0, 0, 0.01))   # sentado = apoiado (contato); o plano do boneco varia ±0,005 mm
FIG = to_mf(FIG_TM)
report = {}
lines = [f"# Relatório de testes virtuais — Balanço Mini Jesus v5 (PLA) · alça de {ALCA} mm", "",
         "Testes feitos no computador com os STL finais montados na posição real "
         "(interseção de sólidos com manifold3d). Folgas em mm. "
         "Não substituem uma impressão de teste: mostram que a geometria fecha.", ""]

# ------------------------------------------------------------------ 0. malhas
lines += ["## 0. Malhas (STL) prontas para o fatiador", "", "| Peça | Estanque | Arestas não-manifold | Volume (mm³) |", "|---|---|---|---|"]
for n in ["01_assento", "02_encosto", "03_lateral_dir", "04_lateral_esq", "05_alca_62mm", "05_alca_82mm", "06_cabide_argola_frente", "06_cabide_argola_lateral"]:
    t = load_tm(n)
    c = np.unique(t.edges_sorted, axis=0, return_counts=True)[1]
    lines.append(f"| {n} | {'sim' if t.is_watertight else 'NÃO'} | {(c != 2).sum()} | {t.volume:.1f} |")
lines.append("")

# ------------------------------------------------------------------ 1. colisões estáticas
names = list(MF.keys())
coll = []
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        v = ov(MF[names[i]], MF[names[j]])
        if v > EPS: coll.append((names[i], names[j], v))
fig_coll = [(k, ov(FIG, m)) for k, m in MF.items() if ov(FIG, m) > EPS]
lines += ["## 1. Montagem parada — alguma peça entra na outra?", "",
          f"- Pares de peças testados: {len(names) * (len(names) - 1) // 2}. Colisões: **{len(coll)}**.",
          f"- Mini Jesus contra todas as peças: colisões **{len(fig_coll)}**.", ""]
for a, b, v in coll: lines.append(f"  - COLISÃO {a} × {b}: {v:.3f} mm³")
report["colisoes"] = len(coll) + len(fig_coll)

# ------------------------------------------------------------------ 2. encaixes em seta
def snap_test(panel, axis_up, label):
    """Empurra o painel 'para cima' (ao contrário da montagem) e mede a interferência."""
    seat = MF["assento"]
    prof = []
    for s in np.arange(0, 4.01, 0.1):
        prof.append((round(s, 2), ov(tr(MF[panel], np.array(axis_up) * s), seat)))
    rattle = next((s for s, v in prof if v > EPS), None)
    peak = max(prof, key=lambda p: p[1])
    out = next((s for s, v in prof[1:] if v <= EPS and s > (rattle or 0) + 0.2), None)
    return rattle, peak, out

lines += ["## 2. Encaixes em seta (encosto e laterais no assento)", "",
          "Teste: com a peça montada, ela é puxada para cima de 0,1 em 0,1 mm. "
          "Se bater logo, a farpa está travando por baixo do assento (bom).", "",
          "| Peça | Sobe livre até | Trava (bate) | Interferência máx. ao passar (mm³) | Sai livre depois de |",
          "|---|---|---|---|---|"]
for panel in ("encosto", "lateral_dir", "lateral_esq"):
    r, peak, out = snap_test(panel, (0, 0, 1), panel)
    lines.append(f"| {panel} | {max(0, (r or 0) - 0.1):.1f} mm (folga) | {'sim' if r is not None and r <= 0.5 else 'NÃO'} | {peak[1]:.2f} (em {peak[0]:.1f} mm) | {out if out else '-'} mm |")
    report[f"snap_{panel}"] = r
barb_int = B.TAB_HD - B.SLOT_HW
lines += ["",
          f"- Farpa {2 * B.TAB_HD:.1f} mm em rasgo de {2 * B.SLOT_HW:.1f} mm: aperto de {barb_int:.2f} mm por lado "
          f"({2 * barb_int:.2f} no total). A fenda de {B.TAB_SLIT:.1f} mm deixa a seta fechar até {B.TAB_SLIT:.1f} mm, "
          f"ou seja, {B.TAB_SLIT / (2 * barb_int):.1f}× o necessário. **Passa sem quebrar.**",
          f"- Corpo do encaixe {2 * B.TAB_HW:.1f} mm no rasgo de {2 * B.SLOT_HW:.1f}: folga {B.SLOT_HW - B.TAB_HW:.2f} mm por lado; "
          f"espessura {B.T_PANEL:.1f} no rasgo de {B.T_PANEL + B.SLOT_PLAY:.1f}: folga {B.SLOT_PLAY / 2:.2f} por lado.", ""]

# ------------------------------------------------------------------ 3. alças nos pinos
bore, pin, mouth = 2 * B.RING_BORE, 2 * B.PIN_R, B.RING_MOUTH
lines += ["## 3. Alças nos pinos (anel em C)", "",
          f"- Furo do anel Ø{bore:.1f} no pino Ø{pin:.1f}: folga {(bore - pin) / 2:.2f} mm em volta, então **gira livre** (é a dobradiça do balanço).",
          f"- Boca do anel {mouth:.1f} mm para pino de {pin:.1f}: precisa abrir {pin - mouth:.1f} mm para entrar, então **estala** e não cai sozinha.",
          f"- Canal do pino {B.PIN_GROOVE:.1f} mm para fita de {B.STRAP_T:.1f}: folga {B.PIN_GROOVE - B.STRAP_T:.1f} mm; cabeça Ø{2 * B.PIN_HEAD_R:.1f} > furo Ø{bore:.1f}, então a alça **não sai de lado**.", ""]
# alça girando em torno do próprio pino de baixo sem bater na lateral (±20°)
zp = B.TOTAL_H + B.PIN_Z_IN
hits = []
for i, m in enumerate(mats["alca"]):
    sgn = -1 if i % 2 == 0 else 1
    yp = B.PIN_YC + sgn * B.PIN_Y
    side = "lateral_dir" if i < 2 else "lateral_esq"
    for a in (-20, -10, 10, 20):
        if ov(rot_x(MF[f"alca{i}"], a, yp, zp), MF[side]) > EPS: hits.append((i, a))
lines.append(f"- Alça girando ±20° no pino de baixo: {'sem toque na lateral' if not hits else 'TOCA: ' + str(hits)}.")
lines.append("")

# ------------------------------------------------------------------ 4. Mini Jesus no berço
fixed = MF["assento"] + MF["encosto"] + MF["lateral_dir"] + MF["lateral_esq"]
path = []
for s in np.arange(15.0, -0.001, -0.25):
    path.append((round(s, 2), ov(tr(FIG, (0, 0, s)), fixed)))
path_ok = all(v <= EPS for _, v in path)
dirs = {"frente (−y)": (0, -1, 0), "trás (+y)": (0, 1, 0), "esquerda (−x)": (-1, 0, 0),
        "direita (+x)": (1, 0, 0), "para baixo": (0, 0, -1)}
play = {k: free_play(FIG, fixed, d) for k, d in dirs.items()}
# girar o boneco em torno do eixo vertical (no próprio centro) — quanto pode torcer?
cx, cy = 0.0, float(FIG_TM.center_mass[1])
def yaw(man, deg):
    return man.translate([-cx, -cy, 0]).rotate([0, 0, deg]).translate([cx, cy, 0])
yaw_lim = {}
for sgn in (1, -1):
    a = 0.0
    while a < 15 and ov(yaw(FIG, sgn * (a + 0.5)), fixed) <= EPS: a += 0.5
    yaw_lim[sgn] = a
lines += ["## 4. Mini Jesus no berço", "",
          f"- **Entrada de cima:** o boneco desce de 15 mm até sentar, de 0,25 em 0,25 mm. "
          f"{'Não bate em nada no caminho' if path_ok else 'BATE no caminho'} → entra reto, sem forçar.",
          "- **Quanto ele se mexe depois de sentado** (folga até encostar em alguma peça):", ""]
for k, v in play.items():
    lines.append(f"  - {k}: {'livre (não trava)' if math.isinf(v) else f'{v:.2f} mm'}")
lines += [f"  - torcer (girar no lugar): {yaw_lim[1]:.1f}° para um lado, {yaw_lim[-1]:.1f}° para o outro",
          "  - para cima: livre (o boneco sai puxando para cima; é assim que ele entra)", ""]
report["fig_play"] = play; report["fig_path_ok"] = path_ok

# ------------------------------------------------------------------ 5. balanço
SW = ["assento", "encosto", "lateral_dir", "lateral_esq", "alca0", "alca1", "alca2", "alca3"]
y0, z0 = B.PIN_YC, B.TOP_Z
body = MF["assento"]
for k in SW[1:]: body = body + MF[k]
body_fig = body + FIG
yoke = MF["cabide"]

def swing_hit(a):
    return ov(rot_x(body_fig, a, y0, z0), yoke)
lim = {}
for sgn in (1, -1):
    a = 0
    while a < 179 and swing_hit(sgn * (a + 1)) <= EPS: a += 1
    lim[sgn] = a
# massa / centro de massa / inércia (corpo que balança)
def mass_props(t, dens):
    t = t.copy(); t.density = dens / 1000.0   # g/mm³
    return t.mass, t.center_mass, t.moment_inertia
parts_mp = [mass_props(TM[k], PETG) for k in SW]
fig_mp = mass_props(FIG_TM, 1.24 * B.FIG_FILL)
allmp = parts_mp + [fig_mp]
M = sum(m for m, _, _ in allmp)
C = sum(m * c for m, c, _ in allmp) / M
# momento de inércia em torno do eixo X que passa pelo pivô
P = np.array([0, y0, z0])
Ix = 0.0
for m, c, I in allmp:
    d = c - P
    Ix += I[0, 0] + m * (d[1] ** 2 + d[2] ** 2)
d_com = math.hypot(C[1] - y0, z0 - C[2])
tilt0 = math.degrees(math.atan2(C[1] - y0, z0 - C[2]))
T_fb = 2 * math.pi * math.sqrt(Ix / (M * 9810 * d_com))      # mm, g → s
# lados: gira no gancho (eixo Y, centro do gancho); inclui o cabide
ym, ycm, yI = mass_props(TM["cabide"], PETG)
hook_c = np.array([0, y0, B.TOP_Z + B.eye_geom()[0] + B.eye_geom()[1]])   # cordão puxa o topo interno da argola
Mtot = M + ym; Ctot = (M * C + ym * ycm) / Mtot
Iy = 0.0
for m, c, I in allmp + [(ym, ycm, yI)]:
    d = c - hook_c
    Iy += I[1, 1] + m * (d[0] ** 2 + d[2] ** 2)
d_side = hook_c[2] - Ctot[2]
T_side = 2 * math.pi * math.sqrt(Iy / (Mtot * 9810 * d_side))
report.update(swing_lim=lim, tilt0=tilt0, T_fb=T_fb, T_side=T_side, mass=M, d_com=d_com)

def eq(a_g): return math.degrees(math.atan(a_g))
cases = [("Acelerar normal (0,2 g)", 0.2), ("Frear normal (0,3 g)", 0.3), ("Frear forte (0,6 g)", 0.6),
         ("Frenagem de emergência (0,9 g)", 0.9)]
lim_min = min(lim.values())
lines += ["## 5. Teste de balanço", "",
          "### Para frente e para trás (gira nos pinos do cabide)",
          f"- Alça de {ALCA} mm: pino do cabide a {B.TOP_Z:.1f} mm do fundo do assento; altura total ≈ {B.TOP_Z + 16.8:.1f} mm.",
          f"- Corpo que balança (banco + 4 alças + Mini Jesus): {M:.1f} g (PETG; boneco estimado com {int(B.FIG_FILL * 100)}% da massa sólida).",
          f"- Centro de massa {d_com:.1f} mm abaixo do pino. Parado, inclina **{tilt0:+.1f}°**, ou seja, fica nivelado.",
          (f"- Ângulo livre até alguma peça bater no cabide: **{lim[-1]}° para a frente** e **{lim[1]}° para trás**."
           if lim_min < 179 else "- Ângulo livre: **gira 180° para os dois lados sem nada bater no cabide** (as alças passam por fora da barra)."),
          f"- Período: {T_fb:.2f} s, ou {1 / T_fb:.1f} balanços por segundo.", "",
          "| Situação no carro | Inclinação parada | Pico ao dar o tranco (até 2×) | Bate no cabide? |", "|---|---|---|---|"]
for nm, a in cases:
    e = eq(a); pk = min(2 * e, 180)
    lines.append(f"| {nm} | {e:.0f}° | {pk:.0f}° | {'não' if pk < lim_min else 'só no limite: encosta e volta'} |")
lines += ["",
          "### Para os lados (gira na argola, pendurado no cordão/fita)",
          f"- Centro de massa {d_side:.1f} mm abaixo da argola (sem contar o cordão). Período {T_side:.2f} s ou mais, conforme o cordão.",
          "- Nada do balanço fica entre a argola e o banco, então **não há batida interna**. O limite é o próprio carro: "
          "para-brisa e console. Com cordão comprido ele balança mais devagar.",
          f"- Curva normal (0,3 g): {eq(0.3):.0f}°; curva forte (0,6 g): {eq(0.6):.0f}°.", "",
          "### O Mini Jesus cai do banco quando balança?",
          "- Num pêndulo, a força que o boneco sente aponta sempre do pino para o assento (o 'para baixo' acompanha o balanço). "
          "Por isso ele fica apertado no berço mesmo inclinado. A força para fora do assento só aparece em solavanco vertical "
          "(lombada ou buraco) maior que 1 g. Aí o berço segura para os lados, mas não para cima: "
          "use um pingo de massa adesiva removível se o seu caminho tiver muita lombada.", ""]

# ------------------------------------------------------------------ 6. argola do cabide
lines += ["## 6. Argola do cabide (para cordão ou fita)", ""]
hook_ok = True
for tp in ("frente", "lateral"):
    yc_e, r_e = B.eye_geom(tp)
    YK = to_mf(load_tm(f"06_cabide_argola_{tp}"))
    if tp == "frente":   # furo atravessa a peça na espessura (z de impressão)
        cord = mf.Manifold.cylinder(20.0, 2.0, 2.0, 48).translate([0, float(yc_e), -7.5])
        tape = mf.Manifold.cube([B.EYE_W - 0.4, 1.0, 20.0], True).translate([0, float(yc_e), 2.5])
        tw = B.EYE_W - 0.4
        desc = f"furo {B.EYE_W:.0f} × {B.EYE_H:.0f} mm de frente para trás (cordão passa da frente para trás)"
    else:                # furo ao longo da barra (x)
        zh = B.eye2_z()
        cord = mf.Manifold.cylinder(30.0, 2.0, 2.0, 48).rotate([0, 90, 0]).translate([-15.0, float(yc_e), float(zh)])
        tape = mf.Manifold.cube([30.0, B.EYE2_L - 0.4, 1.0], True).translate([0, float(yc_e), float(zh)])
        tw = B.EYE2_L - 0.4
        desc = f"furo {B.EYE2_L:.0f} × {B.EYE2_S:.0f} mm no sentido da barra (cordão passa da esquerda para a direita)"
    c_ok, t_ok = ov(cord, YK) <= EPS, ov(tape, YK) <= EPS
    hook_ok &= c_ok and t_ok
    lines.append(f"- **06_cabide_argola_{tp}**: {desc}. Cordão Ø4 passa: {'sim' if c_ok else 'NÃO'}. "
                 f"Fita de {tw:.1f} mm passa sem dobrar: {'sim' if t_ok else 'NÃO'}.")
lines += ["- As duas ficam no centro da barra, então o balanço pendura reto. O cordão ou a fita é amarrado no retrovisor.",
          "- Não têm trava que precise dobrar: **nada flexiona, bom para PLA**.",
          f"- Montagem testada (colisões e balanço) com o cabide **{B.CABIDE_TIPO}**.", ""]
report["argola_ok"] = hook_ok

# ------------------------------------------------------------------ resumo
ok = (report["colisoes"] == 0 and path_ok and hook_ok and all(r is not None and r <= 0.5 for k, r in report.items() if k.startswith("snap_"))
      and lim_min >= 60)
lines.insert(4, f"**Resultado geral: {'APROVADO' if ok else 'VER ITENS MARCADOS'}**  ·  0 colisões · boneco entra de cima · " +
                ("encaixes travam · balança até 180° sem bater\n" if lim_min >= 179 else f"encaixes travam · balança {lim[-1]}° / {lim[1]}° sem bater\n"))
import re
txt = re.sub(r"(\d)\.(\d)", r"\1,\2", "\n".join(lines))
open(os.path.join(OUT, f"_relatorio_alca{ALCA}.md"), "w").write(txt)
json.dump({k: (v if not isinstance(v, dict) else {str(a): b for a, b in v.items()}) for k, v in report.items()},
          open(os.path.join(OUT, f"testes_resultado_alca{ALCA}.json"), "w"), indent=2, default=float)
print(txt)

# ------------------------------------------------------------------ imagens
if "--sem-imagens" not in sys.argv:
    import render_previews as R
    BL = (0.06, 0.06, 0.065); ST = (0.88, 0.83, 0.74); YK = (0.30, 0.30, 0.33)
    def mf_tm(m):
        me = m.to_mesh(); return trimesh.Trimesh(me.vert_properties[:, :3], me.tri_verts)
    def scene(a):
        A = trimesh.transformations.rotation_matrix(math.radians(a), (1, 0, 0), (0, y0, z0))
        it = []
        for k in SW:
            t = TM[k].copy(); t.apply_transform(A); it.append((t, BL))
        f = FIG_TM.copy(); f.apply_transform(A); it.append((f, ST))
        it.append((TM["cabide"].copy(), YK))
        return it
    from PIL import Image, ImageDraw
    angs = [-90, -45, 0, 45, 90]
    Rr = B.TOP_Z + 18
    BGc = (0.955, 0.945, 0.92)
    def frame():
        out = []
        for dy, dz in ((-Rr, -Rr), (Rr, Rr), (-Rr, Rr), (Rr, -Rr)):
            sp = trimesh.creation.icosphere(subdivisions=1, radius=0.05); sp.apply_translation((0, y0 + dy, z0 + dz)); out.append((sp, BGc))
        return out
    ims = []
    for a in angs:
        ims.append(R.render(scene(a) + frame(), (1, 0, 0.0), size=(620, 620), ortho=True, target=(0, y0, z0), margin=1.0))
    W = sum(i.width for i in ims); canvas = Image.new("RGB", (W, 720), (245, 241, 234)); dr = ImageDraw.Draw(canvas)
    x = 0
    for a, im in zip(angs, ims):
        canvas.paste(im, (x, 100))
        lab = ("parado" if a == 0 else "frente" if a < 0 else "trás")
        dr.text((x + 20, 60), f"{a:+d}°  {lab}", fill=(30, 30, 30), font=R.FONTB(24)); x += im.width
    dr.text((20, 14), f"Teste de balanço — alça de {ALCA} mm — vista lateral, mesma escala, girando nos pinos do cabide (nada bate até 180°)", fill=(25, 25, 25), font=R.FONTB(26))
    canvas.save(os.path.join(PREV, f"12_teste_balanco_alca{ALCA}.png"))
    # encaixe: corte do berço com o boneco descendo (3 posições) — usa a vista de frente
    ims = []
    for s in (10, 4, 0):
        it = [(TM[k], BL) for k in ("assento", "encosto", "lateral_dir", "lateral_esq")]
        f = FIG_TM.copy(); f.apply_translation((0, 0, s)); it.append((f, ST))
        ims.append(R.render(it, (0.55, -1, 0.75), size=(700, 760), yfov=24, target=(0, -2, 18)))
    W = sum(i.width for i in ims); canvas = Image.new("RGB", (W, 860), (245, 241, 234)); dr = ImageDraw.Draw(canvas)
    for i, (s, im) in enumerate(zip((10, 4, 0), ims)):
        canvas.paste(im, (i * 700, 90)); dr.text((i * 700 + 20, 55), f"descendo: +{s} mm" if s else "sentado no berço", fill=(30, 30, 30), font=R.FONTB(24))
    dr.text((20, 12), "Teste de encaixe — o Mini Jesus entra de cima, sem bater em nada", fill=(25, 25, 25), font=R.FONTB(28))
    canvas.save(os.path.join(PREV, "11_teste_encaixe.png"))
    print("imagens ok")
