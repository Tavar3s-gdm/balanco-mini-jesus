#!/usr/bin/env python3
"""Balanço Mini Jesus — banco completo, design original (CadQuery).

Banco do vídeo: base de ripas, 2 laterais vazadas (grade), encosto alto vazado,
4 alças impressas e cabide do retrovisor.

v5 PLA (02/12/2026):
  - pinos das laterais reforçados: núcleo Ø3,2 (era Ø2,0; ~4× mais rígido), colar Ø4,4
    com base alargada e uma placa maciça na lateral em volta de cada pino;
  - alças e pinos do cabide acompanham o pino novo (anel Ø6,8, furo Ø3,5, fita 2,6 × 1,6);
  - cabide com ARGOLA (furo oblongo 10 × 5 mm) no lugar do gancho: prende no retrovisor
    com cordão ou fita, serve em qualquer carro.
v4 (02/12/2026): banco desenhado em volta do Mini Jesus já impresso (5 cm):
  - assento com BERÇO de encaixe gerado a partir da malha real do boneco
    (lido de "stl/Base do banco com o Mini Jesus.3mf"), folga 0,25 mm;
  - profundidade do assento 19 mm: a borda da frente fica logo atrás das canelas
    e o encosto logo atrás das costas;
  - alça (peça 05) com 62 mm de comprimento total;
  - pinos das alças centrados no centro de massa (banco + boneco) para o
    balanço ficar nivelado no retrovisor. Tudo imprime deitado, sem suporte e
sem cola: encaixes por pressão (setas com fenda) e alças em C que estalam em pinos.

Convenção de montagem (mm): X largura, Y profundidade (frente = -Y), Z para cima;
Z=0 é a face de baixo do assento. Cada peça é modelada na posição de IMPRESSÃO
(face de baixo em Z=0); ASSEMBLY_* leva a peça para a posição montada.
"""
from __future__ import annotations
import json, math, os
import cadquery as cq
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
STL_DIR = os.path.join(OUT, "stl"); STEP_DIR = os.path.join(OUT, "step")
os.makedirs(STL_DIR, exist_ok=True); os.makedirs(STEP_DIR, exist_ok=True)

# ----------------------------------------------------------------- parâmetros
# Assento
SEAT_W, SEAT_D = 40.0, 19.0
N_SLATS, GAP, END_SLAT = 4, 1.15, 5.50
SLAT_H, BATTEN_H = 2.05, 1.25
TOTAL_H = SLAT_H + BATTEN_H          # 3.30
BATTEN_W = 5.20
CORNER_R = 1.60
HOLE_D = 1.80                          # furo opcional p/ linha de fio
HOLE_X = 15.0                          # |x| do furo (v4: entre o rasgo do encosto e o da lateral)
HOLE_Y = SEAT_D / 2 - END_SLAT / 2     # 9.25
POCKET_D, POCKET_H = 3.40, 1.15

# Mini Jesus (boneco já impresso) — lido do 3MF do usuário, só para gerar o berço
FIG_3MF = os.path.join(OUT, "stl", "Base do banco com o Mini Jesus.3mf")
if not os.path.exists(FIG_3MF):   # pasta v5 dentro do projeto: usa o 3MF da pasta de cima
    FIG_3MF = os.path.join(OUT, "..", "stl", "Base do banco com o Mini Jesus.3mf")
FIG_SIT_Z = 11.59     # plano do "bumbum" acima da sola (medido na malha)
FIG_LEG_Y = 7.56      # plano de trás das canelas, medido da frente do boneco
FIG_COM_X = 10.90     # centro de massa em x (medido a partir do lado esquerdo)
LEG_GAP = 0.30        # canelas ficam 0,3 mm à frente da borda do assento
# Berço (encaixe) sobre o assento
CRADLE_H = 3.0        # altura da borda do berço
CRADLE_CLR = 0.25     # folga entre boneco e berço (por lado)
CRADLE_WALL = 1.6     # espessura da parede do berço
CRADLE_STEP = 0.5     # degraus da cavidade (abre para cima: entra de cima, sem suporte)
FIG_FILL = 0.65       # fração de massa do boneco impresso vs. sólido (só p/ centro de massa)
GRAIN_DEPTH, GRAIN_W, GRAIN_N = 0.16, 0.28, 3

# Painéis (encosto e laterais): espessura comum e encaixe em seta com fenda
T_PANEL = 2.0
TAB_HW = 1.6          # meia-largura do corpo do encaixe
TAB_HD = 2.0          # meia-largura da farpa
TAB_HT = 1.0          # meia-largura da ponta
TAB_RAMP = 1.0
TAB_SLIT = 0.8
SLOT_PLAY = 0.20      # folga do rasgo na espessura
SLOT_HW = 1.75        # meia-largura do rasgo (farpa 2.0 > 1.75: estala)
SEAT_PLAY = 0.20      # folga sob a farpa

# Encosto (alto, grade)
BACK_H = 38.0
BACK_POST, BACK_SLAT, BACK_N = 3.0, 2.0, 8
SIDE_CLEAR = 0.20
TAB_X = 11.0          # |x| dos encaixes do encosto
BACK_Y_CENTER = HOLE_Y   # centro do encosto em Y (9.25)

# Laterais (moldura retangular com grade)
X_SIDE_IN = 17.3                      # face interna da lateral (|x|)
X_SIDE_OUT = X_SIDE_IN + T_PANEL      # 19.3
SIDE_H = 17.0
SIDE_RAIL = 2.0
SIDE_POST = 2.6
SIDE_SLAT, SIDE_N = 1.6, 5
SIDE_TAB_Y = 5.5

BACK_W = 2 * (X_SIDE_IN - SIDE_CLEAR)   # 34.2

# Pinos das alças (ficam na face externa das laterais)
PIN_R = 1.6           # núcleo Ø3,2 (v5, era Ø2,0)
PIN_GROOVE = 2.0      # largura do canal (fita 1,6 + folga 0,4)
PIN_FLANGE = 1.0      # flange entre os canais A e B do cabide
PIN_HEAD_R = 2.4      # cabeça Ø4,8
PIN_HEAD_CONE = 0.9
PIN_STAND_FRONT = 0.5
PIN_STAND_REAR = PIN_STAND_FRONT + PIN_GROOVE + PIN_FLANGE   # 3,5: alinha com o canal B do cabide
PIN_STAND_R = 2.2     # colar Ø4,4
PIN_FLARE = 0.6       # base alargada (+0,6 no raio) na face da lateral
PIN_PAD_R = 3.4       # placa maciça na lateral em volta do pino
PIN_Y = 5.4           # meia-distância entre os pinos (v5: base mais larga precisa ficar dentro da lateral)
PIN_YC = -1.1         # centro dos pinos = centro de massa (banco + boneco) em y
PIN_Z_IN = SIDE_H - 3.2   # altura do pino medida a partir do topo do assento (v5: desceu p/ caber a placa)

# Alças (fitas impressas)
STRAP_W = 2.6
STRAP_T = 1.6
RING_R, RING_BORE, RING_MOUTH = 3.4, 1.75, 2.7   # anel em C (v5: furo Ø3,5 p/ pino Ø3,2; boca 2,7)
STRAP_OPTIONS = (62.0, 82.0)                      # opções de alça (comprimento total, ponta a ponta)
# alça usada na montagem/testes: 62 (padrão) ou 82 -> variável de ambiente BALANCO_ALCA=82
STRAP_TOTAL_L = float(os.environ.get("BALANCO_ALCA", STRAP_OPTIONS[0]))
STRAP_CC = STRAP_TOTAL_L - 2 * RING_R             # 56,8 eixo a eixo

# Cabide (barra + pinos + gancho do retrovisor)
YOKE_T = 2 * PIN_HEAD_R + 0.2              # 5,0 (cabeça do pino deitado cabe na espessura)
YOKE_X = X_SIDE_OUT                    # fim da barra
TOP_Z = TOTAL_H + PIN_Z_IN + math.sqrt(STRAP_CC ** 2 - PIN_Y ** 2)   # eixo dos pinos do cabide
EYE_W, EYE_H = 10.0, 5.0                   # furo da argola (oblongo): passa cordão ou fita de até 10 mm
EYE_WALL = 2.6                             # parede da argola
# versão "lateral": argola girada 90°, furo no mesmo sentido da barra (cordão passa da esquerda p/ direita)
CABIDE_TIPO = os.environ.get("BALANCO_CABIDE", "frente")   # "frente" (furo de frente p/ trás) ou "lateral"
EYE2_L, EYE2_S = 9.0, 5.0                  # furo oblongo: 9 de altura × 5 de profundidade
EYE2_WALL = 2.4
EYE2_LEN = 6.0                             # comprimento do túnel (ao longo da barra)

PLA_DENSITY = 1.24


# ------------------------------------------------------------------ utilidades
def mid_slat():
    return (SEAT_D - 2 * END_SLAT - (N_SLATS - 1) * GAP) / (N_SLATS - 2)


def slat_layout():
    mid = mid_slat()
    widths = [END_SLAT] + [mid] * (N_SLATS - 2) + [END_SLAT]
    y, out = -SEAT_D / 2, []
    for i, w in enumerate(widths):
        out.append((y, y + w)); y += w + (GAP if i < N_SLATS - 1 else 0)
    return out


def box(x0, x1, y0, y1, z0, z1):
    return (cq.Workplane("XY").workplane(offset=z0).center((x0 + x1) / 2, (y0 + y1) / 2)
            .rect(x1 - x0, y1 - y0).extrude(z1 - z0))


def cyl_z(cx, cy, r, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(cx, cy).circle(r).extrude(z1 - z0)


def cone_z(cx, cy, r0, r1, z0, h):
    return cq.Workplane("XY").add(cq.Solid.makeCone(r0, r1, h, cq.Vector(cx, cy, z0), cq.Vector(0, 0, 1)))


def snap_tab(cx, ls, thick):
    """Encaixe em seta com fenda. Ombro em y=0 (borda do painel), cresce para -y."""
    pts = [(cx - TAB_HW, 0.4), (cx - TAB_HW, -ls), (cx - TAB_HD, -ls),
           (cx - TAB_HT, -ls - TAB_RAMP), (cx + TAB_HT, -ls - TAB_RAMP),
           (cx + TAB_HD, -ls), (cx + TAB_HW, -ls), (cx + TAB_HW, 0.4)]
    t = cq.Workplane("XY").polyline(pts).close().extrude(thick)
    slit = box(cx - TAB_SLIT / 2, cx + TAB_SLIT / 2, -ls - TAB_RAMP - 0.2, -1.0, -0.1, thick + 0.1)
    return t.cut(slit)


def try_fillet_z(wp, r):
    try:
        return wp.edges("|Z").fillet(r)
    except Exception:
        return wp


# ------------------------------------------------------------- boneco / berço
_FIG = None


def load_figure():
    """Malha do Mini Jesus na posição montada (sentado no assento). Só referência."""
    global _FIG
    if _FIG is None:
        import trimesh
        if not os.path.exists(FIG_3MF):
            raise FileNotFoundError(
                "Modelo do Mini Jesus não encontrado. Ele NÃO vem neste repositório (é de outro autor). "
                "Coloque o seu 3MF com o boneco de 5 cm em stl/Base do banco com o Mini Jesus.3mf "
                "(veja o README, seção 'Regenerar').")
        sc = trimesh.load(FIG_3MF)
        best = None
        for node in sc.graph.nodes_geometry:
            T, g = sc.graph[node]
            if best is None or len(sc.geometry[g].faces) > len(best.faces):
                best = sc.geometry[g].copy(); best.apply_transform(T)
        lo = best.bounds[0]
        y_front_seat = -SEAT_D / 2
        best.apply_translation((-(lo[0] + FIG_COM_X),
                                y_front_seat - LEG_GAP - (lo[1] + FIG_LEG_Y),
                                TOTAL_H - (lo[2] + FIG_SIT_Z)))
        _FIG = best
    return _FIG.copy()


def _figure_slices(z0, z1, dz=0.1):
    """União das seções do boneco entre z0 e z1 (polígono shapely no plano XY)."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    fig = load_figure(); polys = []
    for z in np.arange(z0, z1 + 1e-6, dz):
        sec = fig.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if sec is None:
            continue
        p2, T = sec.to_2D()
        for pg in p2.polygons_full:
            c = np.array(pg.exterior.coords)
            c3 = (T @ np.c_[c, np.zeros(len(c)), np.ones(len(c))].T).T
            polys.append(Polygon(c3[:, :2]).buffer(0))
    return unary_union(polys)


def _wp_from_poly(poly, z0, h):
    """Extruda polígono(s) shapely (só contorno externo) de z0 a z0+h."""
    geoms = getattr(poly, "geoms", [poly])
    out = None
    for g in geoms:
        if g.is_empty or g.area < 0.05:
            continue
        pts = list(g.exterior.coords)[:-1]
        w = cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(h)
        out = w if out is None else out.union(w)
    return out


def make_cradle():
    """Berço: borda com o formato do quadril do boneco; a cavidade só alarga para
    cima (degraus), então o boneco entra de cima e a peça imprime sem suporte."""
    from shapely.geometry import box as sbox
    zs = TOTAL_H + 0.05
    back_face = BACK_Y_CENTER - T_PANEL / 2 - SLOT_PLAY / 2
    area = sbox(-X_SIDE_IN + 0.6, -SEAT_D / 2, X_SIDE_IN - 0.6, back_face - 0.25)
    full = _figure_slices(zs, TOTAL_H + CRADLE_H)
    outer = full.buffer(CRADLE_CLR + CRADLE_WALL, join_style=1).intersection(area)
    outer = outer.buffer(-0.4).buffer(0.4).simplify(0.03)
    cradle = _wp_from_poly(outer, TOTAL_H - 0.2, CRADLE_H + 0.2)
    n = int(round(CRADLE_H / CRADLE_STEP))
    for k in range(n):
        za = TOTAL_H + k * CRADLE_STEP
        cav = _figure_slices(zs, za + CRADLE_STEP).buffer(CRADLE_CLR, join_style=1).simplify(0.03)
        cut = _wp_from_poly(cav, za, CRADLE_STEP + (0.3 if k == n - 1 else 0.001))
        cradle = cradle.cut(cut)
    return cradle


# ---------------------------------------------------------------------- peças
def make_seat():
    layouts = slat_layout()
    slats = None
    for y0, y1 in layouts:
        s = box(-SEAT_W / 2, SEAT_W / 2, y0, y1, BATTEN_H, TOTAL_H)
        slats = s if slats is None else slats.union(s)
    seat = slats
    for sx in (-1, 1):
        cx = sx * (SEAT_W / 2 - BATTEN_W / 2)
        seat = seat.union(box(cx - BATTEN_W / 2, cx + BATTEN_W / 2, -SEAT_D / 2, SEAT_D / 2, 0, BATTEN_H))
    outline = (cq.Workplane("XY").rect(SEAT_W, SEAT_D).extrude(TOTAL_H + 0.2)
               .edges("|Z").fillet(CORNER_R).translate((0, 0, -0.1)))
    seat = seat.intersect(outline)
    # veios
    inner = SEAT_W - 2 * BATTEN_W + 1.0
    for y0, y1 in layouts:
        for k in range(GRAIN_N):
            ty = y0 + (y1 - y0) * (k + 1) / (GRAIN_N + 1)
            seat = seat.cut(box(-inner / 2, inner / 2, ty - GRAIN_W / 2, ty + GRAIN_W / 2,
                                TOTAL_H - GRAIN_DEPTH, TOTAL_H + 0.2))
    # berço de encaixe do Mini Jesus
    seat = seat.union(make_cradle())
    # furos opcionais de linha + bolsão do nó
    for sx in (-1, 1):
        for sy in (-1, 1):
            hx, hy = sx * HOLE_X, sy * HOLE_Y
            seat = seat.cut(cyl_z(hx, hy, HOLE_D / 2, -0.4, TOTAL_H + 0.4))
            seat = seat.cut(cyl_z(hx, hy, POCKET_D / 2, -0.2, POCKET_H))
    # rasgos: encosto (2) e laterais (4)
    for sx in (-1, 1):
        seat = seat.cut(box(sx * TAB_X - SLOT_HW, sx * TAB_X + SLOT_HW,
                            BACK_Y_CENTER - (T_PANEL + SLOT_PLAY) / 2, BACK_Y_CENTER + (T_PANEL + SLOT_PLAY) / 2,
                            -0.4, TOTAL_H + 0.4))
        xc = sx * (X_SIDE_IN + T_PANEL / 2)
        for sy in (-1, 1):
            seat = seat.cut(box(xc - (T_PANEL + SLOT_PLAY) / 2, xc + (T_PANEL + SLOT_PLAY) / 2,
                                sy * SIDE_TAB_Y - SLOT_HW, sy * SIDE_TAB_Y + SLOT_HW, -0.4, TOTAL_H + 0.4))
    return seat


def make_back():
    """Impresso deitado; y = altura (0 = borda de baixo), z = espessura."""
    W, H, T = BACK_W, BACK_H, T_PANEL
    br = None
    for sx in (-1, 1):
        p = box(sx * (W / 2 - BACK_POST / 2) - BACK_POST / 2, sx * (W / 2 - BACK_POST / 2) + BACK_POST / 2, 0, H, 0, T)
        br = p if br is None else br.union(p)
    for y0, y1 in ((0, BACK_POST), (H - BACK_POST, H)):
        br = br.union(box(-W / 2, W / 2, y0, y1, 0, T))
    inner = W - 2 * BACK_POST
    gap = (inner - BACK_N * BACK_SLAT) / (BACK_N - 1)
    x = -W / 2 + BACK_POST
    for _ in range(BACK_N):
        br = br.union(box(x, x + BACK_SLAT, 0, H, 0, T)); x += BACK_SLAT + gap
    ls = SLAT_H + SEAT_PLAY
    for sx in (-1, 1):
        br = br.union(snap_tab(sx * TAB_X, ls, T))
    # furos opcionais p/ linha de fio nos cantos de cima
    for sx in (-1, 1):
        br = br.cut(cyl_z(sx * (W / 2 - BACK_POST / 2), H - BACK_POST / 2, 0.9, -0.3, T + 0.3))
    return br


def pin_vertical(cx, cy, z0, stand_h, stand_r):
    """Pino que nasce da face externa (z0): base alargada, colar, canal, cabeça cônica."""
    fh = min(stand_h, 0.8)
    p = cyl_z(cx, cy, stand_r, z0 - 0.3, z0 + stand_h)
    p = p.union(cone_z(cx, cy, stand_r + PIN_FLARE, stand_r, z0 - 0.01, fh))
    zg = z0 + stand_h
    p = p.union(cyl_z(cx, cy, PIN_R, zg - 0.1, zg + PIN_GROOVE))
    zc = zg + PIN_GROOVE
    p = p.union(cone_z(cx, cy, PIN_R, PIN_HEAD_R, zc, PIN_HEAD_CONE))
    p = p.union(cyl_z(cx, cy, PIN_HEAD_R, zc + PIN_HEAD_CONE, zc + PIN_HEAD_CONE + 0.5))
    p = p.union(cone_z(cx, cy, PIN_HEAD_R, PIN_HEAD_R - 0.4, zc + PIN_HEAD_CONE + 0.5, 0.3))
    return p


def make_side(right=True):
    """Lateral impressa com a face externa para cima; x = profundidade, y = altura."""
    D, H, T = SEAT_D, SIDE_H, T_PANEL
    p = box(-D / 2, D / 2, 0, SIDE_RAIL, 0, T)                      # trilho de baixo
    p = p.union(box(-D / 2, D / 2, H - SIDE_RAIL, H, 0, T))         # trilho de cima
    p = p.union(box(-D / 2, -D / 2 + SIDE_POST, 0, H, 0, T))        # montante da frente
    p = p.union(box(D / 2 - SIDE_POST, D / 2, 0, H, 0, T))          # montante de trás
    x0, x1 = -D / 2 + SIDE_POST, D / 2 - SIDE_POST
    gap = ((x1 - x0) - SIDE_N * SIDE_SLAT) / (SIDE_N + 1)
    x = x0 + gap
    for _ in range(SIDE_N):
        p = p.union(box(x, x + SIDE_SLAT, 0, H, 0, T)); x += SIDE_SLAT + gap
    ls = TOTAL_H + SEAT_PLAY
    for sy in (-1, 1):
        p = p.union(snap_tab(sy * SIDE_TAB_Y, ls, T))
    # v5: placa maciça em volta de cada pino (dentro do contorno da lateral)
    for py in (PIN_YC - PIN_Y, PIN_YC + PIN_Y):
        pad = cyl_z(py, PIN_Z_IN, PIN_PAD_R, 0, T).intersect(box(-D / 2, D / 2, 0, H, -0.1, T + 0.1))
        p = p.union(pad)
    p = p.union(pin_vertical(PIN_YC - PIN_Y, PIN_Z_IN, T, PIN_STAND_FRONT, PIN_STAND_R))
    p = p.union(pin_vertical(PIN_YC + PIN_Y, PIN_Z_IN, T, PIN_STAND_REAR, PIN_STAND_R))
    if not right:
        p = p.mirror("YZ")
    return p


def strap_length():
    """Distância eixo a eixo (= STRAP_CC)."""
    return math.hypot(PIN_Y, TOP_Z - (TOTAL_H + PIN_Z_IN))


def make_strap(total=None):
    """Alça: fita com anel em C nas duas pontas, bocas do mesmo lado (+y)."""
    L = (total - 2 * RING_R) if total else strap_length()
    s = box(0, L, -STRAP_W / 2, STRAP_W / 2, 0, STRAP_T)
    for cx in (0.0, L):
        s = s.union(cyl_z(cx, 0, RING_R, 0, STRAP_T))
    for cx in (0.0, L):
        s = s.cut(cyl_z(cx, 0, RING_BORE, -0.2, STRAP_T + 0.2))
        s = s.cut(box(cx - RING_MOUTH / 2, cx + RING_MOUTH / 2, 0, RING_R + 0.5, -0.2, STRAP_T + 0.2))
    return s


def eye_geom(tipo=None):
    """Argola: centro (y) e meia-altura do furo, nas coordenadas de impressão do cabide."""
    if (tipo or CABIDE_TIPO) == "lateral":
        return YOKE_T / 2 - 1.0 + EYE2_WALL + EYE2_L / 2, EYE2_L / 2
    r = EYE_H / 2
    yc = YOKE_T / 2 - 1.0 + r + EYE_WALL       # a argola entra 1 mm na barra
    return yc, r


def eye2_z():
    """Altura (z de impressão) do centro do furo da argola lateral."""
    return EYE2_WALL + EYE2_S / 2


def make_yoke(tipo=None):
    """Barra com 2 pinos horizontais (eixo X) e uma ARGOLA no meio, impresso deitado.
    tipo "lateral": argola em pé, furo ao longo da barra (túnel de 6 mm, ponte de 4 mm, sem suporte).
    v5: a pessoa passa um cordão ou fita pela argola e amarra no retrovisor (serve em qualquer carro).
    O furo é oblongo (10 × 5 mm) para a fita passar sem dobrar."""
    from shapely.geometry import LineString, box as sbox
    from shapely.ops import unary_union
    T = YOKE_T; zc = T / 2
    tipo = tipo or CABIDE_TIPO
    yc, r = eye_geom(tipo)
    if tipo == "lateral":
        prof = sbox(-YOKE_X, -T / 2, YOKE_X, T / 2)
    else:
        half = (EYE_W - EYE_H) / 2
        core = LineString([(-half, yc), (half, yc)])
        ring = core.buffer(r + EYE_WALL, quad_segs=24).difference(core.buffer(r, quad_segs=24))
        prof = unary_union([ring, sbox(-YOKE_X, -T / 2, YOKE_X, T / 2)])
    prof = prof.buffer(0.8, join_style=1).buffer(-0.8, join_style=1)      # concordância argola/barra
    yoke = cq.Workplane("XY").polyline(list(prof.exterior.coords)[:-1]).close().extrude(T)
    for hole in prof.interiors:
        yoke = yoke.cut(cq.Workplane("XY").polyline(list(hole.coords)[:-1]).close().extrude(T + 0.2).translate((0, 0, -0.1)))
    if tipo == "lateral":
        # perfil no plano (y, z) de impressão, extrudado ao longo de x (= ao longo da barra)
        zh = eye2_z(); hl = (EYE2_L - EYE2_S) / 2; ro = EYE2_S / 2 + EYE2_WALL
        core = LineString([(yc - hl, zh), (yc + hl, zh)])
        outer = unary_union([core.buffer(ro, quad_segs=24), sbox(0.0, 0.0, yc, 2 * zh)])
        outer = outer.buffer(-1.8, join_style=1).buffer(1.8, join_style=1).intersection(sbox(-1, 0, 99, 2 * zh))
        loop = (cq.Workplane("YZ").polyline(list(outer.exterior.coords)[:-1]).close()
                .extrude(EYE2_LEN / 2, both=True))
        hole = (cq.Workplane("YZ").polyline(list(core.buffer(EYE2_S / 2, quad_segs=24).exterior.coords)[:-1]).close()
                .extrude(EYE2_LEN / 2 + 1, both=True))
        yoke = yoke.union(loop).cut(hole)
    def cx_(x0, x1, r):
        return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, x1 - x0, cq.Vector(x0, 0, zc), cq.Vector(1, 0, 0)))
    ga0 = YOKE_X + PIN_STAND_FRONT
    ga1 = ga0 + PIN_GROOVE
    fm1 = ga1 + PIN_FLANGE
    gb1 = fm1 + PIN_GROOVE
    fe1 = gb1 + PIN_FLANGE
    for sg in (1, -1):
        def X(a, b):
            return (min(sg * a, sg * b), max(sg * a, sg * b))
        parts = [(YOKE_X - 0.3, gb1, PIN_R), (YOKE_X - 0.3, ga0, PIN_STAND_R),
                 (ga1 - 0.05, fm1, PIN_HEAD_R), (gb1 - 0.05, fe1, PIN_HEAD_R)]
        for a, b, r in parts:
            lo, hi = X(a, b)
            yoke = yoke.union(cx_(lo, hi, r))
    return yoke


# ------------------------------------------------- montagem (matrizes 3x4)
def M(ex, ey, ez, t):
    """Transformação rígida: colunas = imagens dos eixos locais (x,y,z)."""
    return (ex, ey, ez, t)


def place(shape, m):
    """Aplica a transformação de M() a um cq.Shape."""
    from OCP.gp import gp_Trsf
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    ex, ey, ez, t = m
    tr = gp_Trsf()
    tr.SetValues(ex[0], ey[0], ez[0], t[0], ex[1], ey[1], ez[1], t[1], ex[2], ey[2], ez[2], t[2])
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, tr, True).Shape())


def assembly_mats():
    mats = {}
    mats["assento"] = [M((1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, 0))]
    # encosto: (x,y,z)->(x, -z+yr, y+H)
    yr = BACK_Y_CENTER + T_PANEL / 2
    mats["encosto"] = [M((1, 0, 0), (0, 0, 1), (0, -1, 0), (0, yr, TOTAL_H))]
    # lateral dir: (x,y,z)->(z+xi, x, y+H)
    mats["lateral_dir"] = [M((0, 1, 0), (0, 0, 1), (1, 0, 0), (X_SIDE_IN, 0, TOTAL_H))]
    # lateral esq (geometria espelhada): (x,y,z)->(-(z+xi), -x, y+H)
    mats["lateral_esq"] = [M((0, -1, 0), (0, 0, 1), (-1, 0, 0), (-X_SIDE_IN, 0, TOTAL_H))]
    # cabide: (x,y,z)->(x,-z+T/2,y+TOP_Z)
    mats["cabide"] = [M((1, 0, 0), (0, 0, 1), (0, -1, 0), (0, YOKE_T / 2 + PIN_YC, TOP_Z))]
    # alças: 4 posições. ring plane x centro: front=20.7 (A), rear=23.3 (B)
    zp = TOTAL_H + PIN_Z_IN
    xa = X_SIDE_OUT + PIN_STAND_FRONT + PIN_GROOVE / 2
    xb = X_SIDE_OUT + PIN_STAND_REAR + PIN_GROOVE / 2
    straps = []
    for side in (1, -1):
        for sgn, xc in ((-1, xa), (+1, xb)):          # sgn=-1 frente, +1 trás
            p0 = (PIN_YC + sgn * PIN_Y, zp)              # (y,z) do pino de baixo
            p1 = (PIN_YC, TOP_Z)
            dy, dz = p1[0] - p0[0], p1[1] - p0[1]
            L = math.hypot(dy, dz); dy, dz = dy / L, dz / L
            ex = (0, dy, dz); ey = (0, -dz, dy)
            ez = (side, 0, 0)
            if side == 1:
                t = (xc - STRAP_T / 2, p0[0], p0[1])
            else:
                # espelho em X: gira 180° em torno do eixo longo (peça é simétrica)
                ex = (0, dy, dz); ey = (0, dz, -dy); ez = (-1, 0, 0)
                t = (-xc + STRAP_T / 2, p0[0], p0[1])
            straps.append(M(ex, ey, ez, t))
    mats["alca"] = straps
    return mats


def export_part(wp, name):
    sol = wp.val()
    stl = os.path.join(STL_DIR, f"{name}.stl"); step = os.path.join(STEP_DIR, f"{name}.step")
    cq.exporters.export(wp, stl, tolerance=0.05, angularTolerance=0.15)
    cq.exporters.export(wp, step)
    bb = sol.BoundingBox(); vol = float(sol.Volume())
    info = dict(name=name, valid=bool(sol.isValid()), volume_mm3=round(vol, 1),
                mass_pla_g=round(vol / 1000 * PLA_DENSITY, 3),
                bbox_mm=[round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2)],
                bbox_min=[round(bb.xmin, 2), round(bb.ymin, 2), round(bb.zmin, 2)])
    print(f"{name}: {info['bbox_mm']} mm, {info['mass_pla_g']} g PLA, valid={info['valid']}")
    return info


def main():
    parts = {
        "01_assento": make_seat(),
        "02_encosto": make_back(),
        "03_lateral_dir": make_side(True),
        "04_lateral_esq": make_side(False),
        "05_alca": make_strap(),
        "06_cabide": make_yoke("frente"),
    }
    infos = {k: export_part(v, k) for k, v in parts.items()}
    # opções de alça (a cliente troca e escolhe): 05_alca_62mm.stl, 05_alca_82mm.stl
    for opt in STRAP_OPTIONS:
        infos[f"05_alca_{opt:.0f}mm"] = export_part(make_strap(opt), f"05_alca_{opt:.0f}mm")
    # duas versões do cabide (a cliente escolhe)
    for tp in ("frente", "lateral"):
        infos[f"06_cabide_argola_{tp}"] = export_part(make_yoke(tp), f"06_cabide_argola_{tp}")
    qty = {"01_assento": 1, "02_encosto": 1, "03_lateral_dir": 1, "04_lateral_esq": 1, "05_alca": 4, "06_cabide": 1}
    total = sum(infos[k]["mass_pla_g"] * qty[k] for k in qty)
    meta = dict(infos=infos, qty=qty, total_pla_g=round(total, 2), strap_len_mm=round(strap_length(), 2),
                seat=[SEAT_W, SEAT_D, TOTAL_H], back=[BACK_W, BACK_H, T_PANEL], side=[SEAT_D, SIDE_H, T_PANEL],
                top_z=TOP_Z, x_side_in=X_SIDE_IN, x_side_out=X_SIDE_OUT, pin_y=PIN_Y, pin_z=TOTAL_H + PIN_Z_IN,
                gap=GAP, hole_d=HOLE_D, pocket=[POCKET_D, POCKET_H], pin_yc=PIN_YC,
                strap_total_mm=STRAP_TOTAL_L, cradle=dict(h=CRADLE_H, clr=CRADLE_CLR, wall=CRADLE_WALL))
    json.dump(meta, open(os.path.join(OUT, "parts_info.json"), "w"), indent=2)
    print("total (qtd incluída) PLA g:", meta["total_pla_g"], "| alça total =", STRAP_TOTAL_L, "eixo a eixo =", meta["strap_len_mm"])


if __name__ == "__main__":
    main()
