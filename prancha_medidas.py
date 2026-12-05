#!/usr/bin/env python3
"""Prancha técnica de medidas do Balanço Mini Jesus v3 (sem alterar a geometria)."""
import os, sys, math
os.environ["PYOPENGL_PLATFORM"] = "egl"
import numpy as np
import trimesh, pyrender
from PIL import Image
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle, Circle, Polygon, Arc, FancyArrow
from matplotlib.lines import Line2D
from matplotlib.table import Table
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.patches as mpatches
from matplotlib.font_manager import FontProperties, fontManager

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import balanco_cad as B
import render_previews as R

OUT, PREV = B.OUT, R.PREV
PNG1 = os.path.join(PREV, "08a_prancha_conjunto.png")
PNG2 = os.path.join(PREV, "08b_prancha_pecas.png")
PNG  = os.path.join(PREV, "08_prancha_medidas.png")
PDF  = os.path.join(OUT, "prancha_medidas.pdf")

# --- visual
PAPER = "#F6F3EC"
INK   = "#1A1A1A"
MUTED = "#5A5A5A"
DIM   = "#1B4F92"
DIM2  = "#1B4F92"
RULE  = "#C8C2B8"
ACC   = "#8A3A14"
FILL  = "#2A2A2C"
FONT_PATH = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
FONTB_PATH = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
fontManager.addfont(FONT_PATH)
fontManager.addfont(FONTB_PATH)
mpl.rcParams.update({
    "font.family": "Liberation Sans",
    "font.size": 8,
    "text.color": INK,
    "axes.edgecolor": INK,
    "figure.facecolor": PAPER,
    "savefig.facecolor": PAPER,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "axes.linewidth": 0.4,
})
FP = FontProperties(fname=FONT_PATH)
FPB = FontProperties(fname=FONTB_PATH)

# --- measured values (from solids / parameters, not invented)
W_TOT = 2 * (B.X_SIDE_OUT + B.PIN_STAND_REAR + B.PIN_GROOVE + B.PIN_HEAD_CONE + 0.8)   # ponta a ponta dos pinos traseiros
W_YOKE = 2 * (B.YOKE_X + B.PIN_STAND_FRONT + 2 * (B.PIN_GROOVE + B.PIN_FLANGE))
W_SIDES = 38.6        # faces externas das laterais
W_SEAT = 40.0
D_SEAT = B.SEAT_D                       # 19,0 (v4)
Y_SEAT0, Y_SEAT1 = -B.SEAT_D / 2, B.SEAT_D / 2
Y_PF, Y_PR = B.PIN_YC - B.PIN_Y, B.PIN_YC + B.PIN_Y     # pinos da frente / trás (-8,1 / 5,9)
Y_TOT0 = Y_PF - B.RING_R                # anel da alça da frente (-10,7)
D_TOT = Y_SEAT1 - Y_TOT0                # 20,2
EYE_YC, EYE_R = B.eye_geom()
H_HOOK = B.TOP_Z + EYE_YC + EYE_R + B.EYE_WALL   # fundo do assento → topo da argola
H_BACK = 38.0
H_BACK_TOP = 41.3     # Z do topo do encosto
H_SIDE = 17.0
H_SIDE_TOP = 20.3
H_SEAT = 3.3
L_ALCA = B.STRAP_CC   # eixo a eixo (56,8)
L_ALCA_TOT = B.STRAP_TOTAL_L   # 62,0 ponta a ponta
Z_PIN_TOP = B.TOP_Z   # eixo dos pinos do cabide (75,5)
Z_PIN_SIDE = B.TOTAL_H + B.PIN_Z_IN
YOKE_T = B.YOKE_T
BAR_L = 38.6
STRAP_W, STRAP_T = B.STRAP_W, B.STRAP_T
RING_OD, RING_BORE_D, RING_MOUTH = 2 * B.RING_R, 2 * B.RING_BORE, B.RING_MOUTH
PIN_D = 2 * B.PIN_R
TAB_BODY, TAB_BARB, TAB_TIP = 3.2, 4.0, 2.0
TAB_RAMP, TAB_SLIT = 1.0, 0.8
SLOT_W, SLOT_T = 3.5, 2.2
BACK_TAB_L, SIDE_TAB_L = 3.25, 4.5   # incl. rampa
T_PANEL = 2.0
FOLGA = 0.20
PETG_D = 1.24   # v5: massas em PLA (nome da variável mantido)
# masses PLA
import json as _json
_INFO = _json.load(open(os.path.join(B.OUT, "parts_info.json")))
QTY = _INFO["qty"]
MASSES = {k: round(v["volume_mm3"] / 1000 * PETG_D, 2) for k, v in _INFO["infos"].items()}
TOTAL_PETG = round(sum(MASSES[k] * QTY[k] for k in QTY), 2)
TOTAL_PLA = round(_INFO["total_pla_g"], 2)
def g(k, q=1):
    return f"{MASSES[k] * q:.2f}".replace(".", ",")


def fmt(v, nd=1):
    if isinstance(v, str):
        return v
    if abs(v - round(v)) < 1e-6 and nd <= 1:
        return f"{int(round(v))}"
    return f"{v:.{nd}f}".replace(".", ",")


def look_at(eye, target, up=(0, 0, 1)):
    return R.look_at(eye, target, up)


def render_ortho(items, eye_dir, target, xlim, ylim, up=(0, 0, 1), px_per_mm=10, bg=None):
    """Render an ortho view whose image maps exactly to xlim × ylim in the projected plane."""
    bg = bg or (0.965, 0.953, 0.925, 1.0)
    tw = xlim[1] - xlim[0]
    th = ylim[1] - ylim[0]
    px_w = int(round(tw * px_per_mm))
    px_h = int(round(th * px_per_mm))
    xmag, ymag = tw / 2, th / 2
    cx, cy = (xlim[0] + xlim[1]) / 2, (ylim[0] + ylim[1]) / 2
    d = np.array(eye_dir, float); d /= np.linalg.norm(d)
    # Recover 3D target so that its projection is (cx, cy)
    # front (0,-1,0), up Z: proj=(x,z) → target=(cx, 0, cy) if target_y is 0... we pass 3D target and
    # require that its projection equals (cx,cy). We'll compute 3D target from view.
    tgt = np.array(target, float)
    pose = look_at(tgt + d * 3000, tgt, up)
    # Verify / shift: projected target should be origin of camera; we want (cx,cy) at image center,
    # so the 3D target must be the point that projects to (cx,cy). We SET target so its proj is center
    # by placing target at the 3D point whose projection is (cx,cy).
    # Camera axes from pose: X, Y, Z columns, eye at pose[:3,3]
    # Easier: set tgt so that (tgt - some origin) maps correctly.
    # We'll construct tgt from the view convention:
    ed = tuple(np.round(d, 5))
    upv = np.array(up, float)
    if abs(ed[0]) < 0.01 and ed[1] < 0 and abs(ed[2]) < 0.2:
        # front: image x=world x, image y=world z
        tgt = np.array([cx, float(target[1]), cy])
    elif ed[0] > 0.8 and abs(ed[1]) < 0.2 and abs(ed[2]) < 0.2:
        # right side: image x=world y, image y=world z
        tgt = np.array([float(target[0]), cx, cy])
    elif abs(ed[0]) < 0.2 and abs(ed[1]) < 0.2 and ed[2] > 0.8:
        # top, up=+Y: image x=world x, image y=world y
        tgt = np.array([cx, cy, float(target[2])])
    else:
        tgt = np.array(target, float)

    cam = pyrender.OrthographicCamera(xmag=xmag, ymag=ymag, znear=1, zfar=20000)
    pose = look_at(tgt + d * 3000, tgt, up)
    sc = pyrender.Scene(bg_color=bg, ambient_light=(0.50, 0.50, 0.51))
    for m, c, *_ in items:
        mat = pyrender.MetallicRoughnessMaterial(
            baseColorFactor=(*c, 1.0), metallicFactor=0.0, roughnessFactor=0.48)
        sc.add(pyrender.Mesh.from_trimesh(m, material=mat, smooth=False))
    sc.add(cam, pose=pose)
    for dd, i in (((0.35, -0.8, 0.7), 3.0), ((-0.8, -0.2, 0.4), 1.5),
                  ((0.5, 0.8, 0.5), 1.3), ((0, 0, 1), 0.7)):
        dd = np.array(dd, float); dd /= np.linalg.norm(dd)
        sc.add(pyrender.DirectionalLight(color=np.ones(3), intensity=i),
               pose=look_at(dd * 1000, (0, 0, 0)))
    r = pyrender.OffscreenRenderer(px_w, px_h)
    col, _ = r.render(sc)
    r.delete()
    img = np.flipud(col)  # origin lower for matplotlib
    return img, (xlim[0], xlim[1], ylim[0], ylim[1])


def place_img(ax, img, extent):
    ax.imshow(img, extent=extent, origin="lower", interpolation="bilinear", zorder=0)
    ax.set_xlim(extent[0], extent[1])
    ax.set_ylim(extent[2], extent[3])
    ax.set_aspect("equal")
    ax.axis("off")


# -------------------- dimension helpers (data coords = mm)
AH = 1.15  # arrow length in mm (data)


def _arrowhead(ax, tip, direction, color=DIM, size=AH):
    d = np.array(direction, float)
    nrm = np.linalg.norm(d)
    if nrm < 1e-9:
        return
    d = d / nrm
    # perpendicular
    p = np.array([-d[1], d[0]])
    w = size * 0.38
    pts = np.array([tip, tip - d * size + p * w, tip - d * size - p * w])
    ax.add_patch(Polygon(pts, closed=True, fc=color, ec=color, lw=0, zorder=6, clip_on=True))


def dim_line(ax, p0, p1, text, offset, side="left", color=DIM, fs=7.5, text_off=0.0, outer=False):
    """Linear dimension.
    p0, p1: two feature points (2D).
    offset: signed distance of the dimension line from the segment, in the perpendicular
            direction rotate(p1-p0) 90° CCW (to the left of p0→p1).
    side is unused except as a reminder; offset sign controls placement.
    outer: if the segment is shorter than text, use outside arrows (arrows point in).
    """
    p0, p1 = np.array(p0, float), np.array(p1, float)
    v = p1 - p0
    L = np.linalg.norm(v)
    if L < 1e-9:
        return
    u = v / L
    n = np.array([-u[1], u[0]])  # left normal
    # extension lines: small gap from feature, go past the dim line a bit
    gap, ext = 0.7, 1.1
    a0 = p0 + n * (np.sign(offset) * gap if offset != 0 else gap)
    b0 = p0 + n * offset + n * np.sign(offset if offset != 0 else 1) * ext
    a1 = p1 + n * (np.sign(offset) * gap if offset != 0 else gap)
    b1 = p1 + n * offset + n * np.sign(offset if offset != 0 else 1) * ext
    ax.plot([a0[0], b0[0]], [a0[1], b0[1]], color=color, lw=0.45, zorder=5, clip_on=True, solid_capstyle="butt")
    ax.plot([a1[0], b1[0]], [a1[1], b1[1]], color=color, lw=0.45, zorder=5, clip_on=True, solid_capstyle="butt")
    q0 = p0 + n * offset
    q1 = p1 + n * offset
    ax.plot([q0[0], q1[0]], [q0[1], q1[1]], color=color, lw=0.55, zorder=5, clip_on=True, solid_capstyle="butt")
    # arrows: default inside (from mid toward ends, head at ends)
    use_outer = outer or L < 8.5
    if use_outer:
        # arrows outside, pointing inward toward the extension
        _arrowhead(ax, q0, u, color)
        _arrowhead(ax, q1, -u, color)
        # short outside tails
        ax.plot([q0[0] - u[0] * 3.2, q0[0]], [q0[1] - u[1] * 3.2, q0[1]], color=color, lw=0.55, zorder=5, clip_on=True)
        ax.plot([q1[0] + u[0] * 3.2, q1[0]], [q1[1] + u[1] * 3.2, q1[1]], color=color, lw=0.55, zorder=5, clip_on=True)
    else:
        _arrowhead(ax, q0, -u, color)
        _arrowhead(ax, q1,  u, color)
    mid = (q0 + q1) / 2 + n * (1.55 * np.sign(offset if offset != 0 else 1) + text_off)
    # if outer and short, put text to the side along the line
    if use_outer and L < 8.5:
        mid = q1 + u * (4.6) + n * (0.2)
        ha, va = "left", "center"
        if abs(u[0]) < 0.3:
            ha, va = "left", "center"
        ax.text(mid[0], mid[1], text, color=color, fontsize=fs, fontproperties=FPB,
                ha=ha, va="center", zorder=7, clip_on=True)
    else:
        ax.text(mid[0], mid[1], text, color=color, fontsize=fs, fontproperties=FPB,
                ha="center", va="center", zorder=7, clip_on=True,
                bbox=dict(boxstyle="square,pad=0.15", fc=PAPER, ec="none", alpha=0.92))


def dim_h(ax, x0, x1, y, text, dy, **k):
    dim_line(ax, (x0, y), (x1, y), text, offset=dy, **k)


def dim_v(ax, x, z0, z1, text, dx, **k):
    # p0 at lower, p1 at upper, left normal of up-vector is (-1,0) wait:
    # p0=(x,z0), p1=(x,z1), u=(0,1), n=(-1,0). offset>0 goes left.
    dim_line(ax, (x, z0), (x, z1), text, offset=dx, **k)


def leader(ax, p_feat, p_text, text, fs=7, color=DIM, ha="left", va="bottom"):
    p0, p1 = np.array(p_feat, float), np.array(p_text, float)
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=color, lw=0.45, zorder=5, clip_on=True)
    # small shoulder
    direction = 1 if ha == "left" else -1
    ax.plot([p1[0], p1[0] + direction * 2.4], [p1[1], p1[1]], color=color, lw=0.45, zorder=5, clip_on=True)
    tx = p1[0] + direction * 2.7
    ax.text(tx, p1[1] + 0.15, text, color=color, fontsize=fs, fontproperties=FP,
            ha=ha, va="center", zorder=7, clip_on=True)
    ax.scatter([p0[0]], [p0[1]], s=6, c=color, zorder=6, clip_on=True, linewidths=0)


def view_label(ax, title, subtitle=None, loc="top left"):
    xmin, xmax = ax.get_xlim(); ymin, ymax = ax.get_ylim()
    ax.text(xmin + 1.0, ymax - 1.2, title, fontsize=8.5, fontproperties=FPB,
            color=INK, ha="left", va="top", zorder=8, clip_on=False)
    if subtitle:
        ax.text(xmin + 1.0, ymax - 5.0, subtitle, fontsize=6.7, fontproperties=FP,
                color=MUTED, ha="left", va="top", zorder=8, clip_on=False)


def header(fig, title, sheet, sheets=2):
    fig.patches.extend([
        mpatches.FancyBboxPatch((0, 0), 1, 1, boxstyle="square,pad=0",
                                facecolor=PAPER, edgecolor="none", transform=fig.transFigure, zorder=-1)
    ])
    # top rule
    fig.lines.append(Line2D([0.025, 0.975], [0.965, 0.965], transform=fig.transFigure,
                             color=INK, lw=1.1, clip_on=False))
    fig.lines.append(Line2D([0.025, 0.975], [0.962, 0.962], transform=fig.transFigure,
                             color=INK, lw=0.3, clip_on=False))
    fig.text(0.025, 0.978, "BALANÇO MINI JESUS", fontsize=13.5, fontproperties=FPB,
             color=INK, ha="left", va="top", transform=fig.transFigure)
    fig.text(0.025, 0.952, title, fontsize=8.5, fontproperties=FP,
             color=MUTED, ha="left", va="top", transform=fig.transFigure)
    fig.text(0.975, 0.978, "PRANCHA DE MEDIDAS  ·  v5 PLA", fontsize=9.5, fontproperties=FPB,
             color=INK, ha="right", va="top", transform=fig.transFigure)
    fig.text(0.975, 0.952, f"Folha {sheet}/{sheets}    Unidades em milímetros    02/12/2026",
             fontsize=7.2, fontproperties=FP, color=MUTED, ha="right", va="top",
             transform=fig.transFigure)
    # bottom rule + title block
    fig.lines.append(Line2D([0.025, 0.975], [0.042, 0.042], transform=fig.transFigure,
                             color=INK, lw=0.8, clip_on=False))
    fig.text(0.025, 0.028, "Design original  ·  não é remix  ·  cotas medidas no sólido CadQuery / STL",
             fontsize=6.6, fontproperties=FP, color=MUTED, ha="left", va="center",
             transform=fig.transFigure)
    fig.text(0.025, 0.015, f"Impressão em PLA preto: massas com densidade 1,24 g/cm³, 100% sólido  ·  total ≈ {fmt(TOTAL_PETG,2)} g.  PLA amolece a ~55 °C: evite deixar no sol.",
             fontsize=6.6, fontproperties=FP, color=MUTED, ha="left", va="center",
             transform=fig.transFigure)
    fig.text(0.975, 0.022, "Impressão deitada, sem suporte e sem cola.",
             fontsize=6.6, fontproperties=FP, color=MUTED, ha="right", va="center",
             transform=fig.transFigure)


def new_page():
    fig = plt.figure(figsize=(16.535, 11.693), dpi=120)  # A3 landscape inches
    fig.patch.set_facecolor(PAPER)
    return fig


# ----------------------------------------------------------------- PAGE 1
def page_conjunto(items, iso_img):
    fig = new_page()
    header(fig, "Conjunto montado — vistas ortográficas e medidas gerais", 1)

    # layout in figure coordinates
    # iso    front
    # top    side
    # table  (full width)
    gs = GridSpec(2, 3, figure=fig, left=0.03, right=0.975, top=0.925, bottom=0.115,
                  wspace=0.08, hspace=0.10,
                  width_ratios=[1.05, 1.25, 1.15], height_ratios=[1.35, 1.0])

    # --- ISO
    ax_iso = fig.add_subplot(gs[0, 0])
    ax_iso.imshow(iso_img, origin="upper")
    ax_iso.set_xticks([]); ax_iso.set_yticks([]); ax_iso.axis("off")
    ax_iso.set_title("Vista isométrica  (referência, sem escala)", loc="left",
                     fontsize=8.5, fontproperties=FPB, color=INK, pad=4)

    # --- FRONT  image x=X, y=Z
    # model X -25.6..25.6, Z 0..82.2  (tabs -1.2 ignored for height datum Z=0)
    fx = (-62, 50)
    fz = (-28, 112)
    img_f, ext_f = render_ortho(items, (0, -1, 0), (0, 0, 40), fx, fz, up=(0, 0, 1), px_per_mm=12)
    ax_f = fig.add_subplot(gs[0, 1])
    place_img(ax_f, img_f, ext_f)
    # widths below the seat
    dim_h(ax_f, -20, 20, 0, f"{fmt(W_SEAT)}  assento", dy=-6.5, fs=7.2)
    dim_h(ax_f, -19.3, 19.3, 0, f"{fmt(W_SIDES,1)}  faces das laterais", dy=-12.5, fs=7.2)
    dim_h(ax_f, -W_TOT / 2, W_TOT / 2, 0, f"{fmt(W_TOT,1)}  largura total", dy=-18.5, fs=7.6)
    # heights on the left (from Z=0 seat bottom)
    dim_v(ax_f, -W_TOT / 2, 0, H_SEAT, f"{fmt(H_SEAT,1)}", dx=7.5, fs=7.0)
    dim_v(ax_f, -W_TOT / 2, H_SEAT, H_SIDE_TOP, f"{fmt(H_SIDE)}  lateral", dx=7.5, fs=7.0)
    dim_v(ax_f, -W_TOT / 2, H_SEAT, H_BACK_TOP, f"{fmt(H_BACK)}  encosto", dx=15.5, fs=7.0)
    dim_v(ax_f, -W_TOT / 2, 0, H_HOOK, f"{fmt(H_HOOK,1)}  total", dx=23.5, fs=7.6)
    # pin axis and strap on the right
    dim_v(ax_f, W_TOT / 2, H_SEAT, Z_PIN_TOP, f"{fmt(Z_PIN_TOP - H_SEAT,1)}  eixo do cabide", dx=-8.5, fs=7.0)
    # hook callouts
    leader(ax_f, (0, Z_PIN_TOP + EYE_YC + EYE_R + 1.0), (14, Z_PIN_TOP + 22), f"argola  furo {fmt(B.EYE_W)} × {fmt(B.EYE_H)}\n(cordão ou fita)", fs=7.0, ha="left")
    view_label(ax_f, "Vista frontal", "escala na folha  ≈  1,4 : 1")
    ax_f.set_xlim(fx); ax_f.set_ylim(fz)

    # --- SIDE  image x=Y, y=Z   (looking from +X, front is -Y = left)
    sx = (-36, 42)
    sz = (-26, 112)
    img_s, ext_s = render_ortho(items, (1, 0, 0), (20, 0, 40), sx, sz, up=(0, 0, 1), px_per_mm=12)
    ax_s = fig.add_subplot(gs[0, 2])
    place_img(ax_s, img_s, ext_s)
    dim_h(ax_s, Y_SEAT0, Y_SEAT1, 0, f"{fmt(D_SEAT)}  assento", dy=-7.0, fs=7.2)
    dim_h(ax_s, Y_TOT0, Y_SEAT1, 0, f"{fmt(D_TOT,1)}  total", dy=-13.5, fs=7.6)
    dim_v(ax_s, Y_TOT0, 0, H_HOOK, f"{fmt(H_HOOK,1)}", dx=10.5, fs=7.6)
    # alça length along the strap: from pin side (y=±10.7, z=19.1) to yoke (y=0, z=65.3)
    # In side view, front strap: y from -10.7 to 0, z 19.1 to 65.3
    # I'll put a dimension nearly parallel... our dim_line is axis-aligned helpers plus general dim_line.
    dim_line(ax_s, (Y_PF, Z_PIN_SIDE), (B.PIN_YC, Z_PIN_TOP), f"{fmt(L_ALCA,1)} eixo a eixo  ·  {fmt(L_ALCA_TOT,1)} total", offset=-7.5, fs=7.0)
    leader(ax_s, (Y_PR, Z_PIN_SIDE), (20, 32), f"pino  Z = {fmt(Z_PIN_SIDE,1)}", fs=6.8, ha="left")
    view_label(ax_s, "Vista lateral  (direita)", "escala na folha  ≈  1,4 : 1")
    ax_s.set_xlim(sx); ax_s.set_ylim(sz)

    # --- TOP  image x=X, y=Y  (front = -Y = down)
    tx = (-54, 64)
    ty = (-26, 34)
    img_t, ext_t = render_ortho(items, (0, 0, 1), (0, 0, 40), tx, ty, up=(0, 1, 0), px_per_mm=12)
    ax_t = fig.add_subplot(gs[1, 0:2])
    place_img(ax_t, img_t, ext_t)
    dim_h(ax_t, -20, 20, Y_SEAT1, f"{fmt(W_SEAT)}  assento", dy=5.5, fs=7.2)
    dim_h(ax_t, -W_TOT / 2, W_TOT / 2, Y_SEAT1, f"{fmt(W_TOT,1)}  largura total", dy=10.0, fs=7.6)
    dim_v(ax_t, -W_TOT / 2, Y_SEAT0, Y_SEAT1, f"{fmt(D_SEAT)}", dx=8.0, fs=7.2)
    dim_v(ax_t, -W_TOT / 2, Y_TOT0, Y_SEAT1, f"{fmt(D_TOT,1)}", dx=15.0, fs=7.6)
    leader(ax_t, (B.X_SIDE_OUT + B.PIN_STAND_FRONT + B.PIN_GROOVE / 2, Y_PF), (36, -18), "alça da frente\n(canal interno do cabide)", fs=6.6, ha="left")
    leader(ax_t, (B.X_SIDE_OUT + B.PIN_STAND_REAR + B.PIN_GROOVE / 2, Y_PR), (36, 16), "alça de trás\n(canal externo)", fs=6.6, ha="left")
    ax_t.text(0, -22.5, "frente", fontsize=6.5, fontproperties=FP, color=MUTED, ha="center", va="center")
    ax_t.text(tx[0] + 1.0, ty[0] + 8.5, "Vista superior", fontsize=8.5, fontproperties=FPB, color=INK, ha="left", va="bottom")
    ax_t.text(tx[0] + 1.0, ty[0] + 5.5, "escala na folha  ≈  1,5 : 1", fontsize=6.7, fontproperties=FP, color=MUTED, ha="left", va="bottom")
    ax_t.set_xlim(tx); ax_t.set_ylim(ty)

    # --- table + summary
    ax_tab = fig.add_subplot(gs[1, 2])
    ax_tab.axis("off")
    ax_tab.set_xlim(0, 10)
    ax_tab.set_ylim(0, 10)
    ax_tab.set_title("Lista de peças  ·  PLA preto", loc="left",
                     fontsize=8.5, fontproperties=FPB, color=INK, pad=4)

    rows = [
        ["Peça", "Qtd.", "Dimensões (mm)", "g"],
        ["01  assento + berço", "1", "40 × 19 × 3,3 (+3,0)", g("01_assento")],
        ["02  encosto", "1", "34,2 × 38 × 2,0", g("02_encosto")],
        ["03  lateral dir.", "1", "19 × 17 × 2,0  + pinos", g("03_lateral_dir")],
        ["04  lateral esq.", "1", "idem, espelhada", g("04_lateral_esq")],
        ["05  alça (62 ou 82)", "4", f"62 total · {fmt(B.STRAP_CC,1)} c/c", g("05_alca", 4)],
        ["06  cabide", "1", f"{fmt(W_YOKE,1)} × {fmt(EYE_YC + EYE_R + B.EYE_WALL + B.YOKE_T / 2,1)} × {fmt(B.YOKE_T,1)}  argola", g("06_cabide")],
        ["Total  (9 peças)", "", "", f"{TOTAL_PETG:.2f}".replace(".", ",")],
    ]
    # 05 alça 0.20*4=0.80 yes
    col_x = [0.15, 3.15, 4.15, 8.55]
    y0, dy = 9.15, 0.85
    # header bar
    ax_tab.add_patch(Rectangle((0.05, y0 - 0.55), 9.8, 0.85, fc=INK, ec="none", zorder=1, clip_on=False))
    for i, r in enumerate(rows):
        y = y0 - i * dy
        if i == 0:
            color, fp, fs = "#F6F3EC", FPB, 7.0
        elif i == len(rows) - 1:
            ax_tab.add_patch(Rectangle((0.05, y - 0.55), 9.8, 0.85, fc="#E8E0D4", ec="none", zorder=1, clip_on=False))
            color, fp, fs = INK, FPB, 7.2
        else:
            if i % 2 == 0:
                ax_tab.add_patch(Rectangle((0.05, y - 0.55), 9.8, 0.85, fc="#EFEBE3", ec="none", zorder=1, clip_on=False))
            color, fp, fs = INK, FP, 7.0
        has = ["left", "center", "left", "right"]
        xs = col_x[:]
        for j, (val, ha, x) in enumerate(zip(r, has, xs)):
            ax_tab.text(x, y, val, fontsize=fs, fontproperties=fp, color=color,
                        ha=ha, va="center", zorder=2)
    ax_tab.text(0.15, 1.55, "Medidas gerais do conjunto", fontsize=8.0, fontproperties=FPB, color=INK, ha="left")
    summary = (
        f"Largura total          {fmt(W_TOT,1)} mm\n"
        f"Profundidade total     {fmt(D_TOT,1)} mm\n"
        f"Altura total *         {fmt(H_HOOK,1)} mm\n"
        f"Altura do encosto      {fmt(H_BACK)} mm\n"
        f"Alças  {fmt(L_ALCA_TOT,1)} mm total  ·  {fmt(L_ALCA,1)} eixo a eixo"
    )
    summary = summary + "\n* do fundo do assento ao topo da argola."
    ax_tab.text(0.15, 1.35, summary, fontsize=7.0, fontproperties=FP, color=INK,
                ha="left", va="top", linespacing=1.55)

    # thin frames around view axes (except table)
    for ax in (ax_iso, ax_f, ax_s, ax_t):
        for sp in ax.spines.values():
            sp.set_visible(True)
            sp.set_color(RULE)
            sp.set_linewidth(0.5)
    return fig


# ----------------------------------------------------------------- PAGE 2
def _part_items(name, color=None):
    return [(R.load(name), color or R.BLACK)]


def part_head(ax, title, sub=None):
    """Title in a reserved top band of the axes (data coords)."""
    xmin, xmax = ax.get_xlim(); ymin, ymax = ax.get_ylim()
    ax.text(xmin + 0.8, ymax - 0.6, title, fontsize=8.4, fontproperties=FPB,
            color=INK, ha="left", va="top", zorder=8, clip_on=True)
    if sub:
        ax.text(xmin + 0.8, ymax - 4.0, sub, fontsize=6.3, fontproperties=FP,
                color=MUTED, ha="left", va="top", zorder=8, clip_on=True)


def page_pecas():
    fig = new_page()
    header(fig, "Peças — dimensões principais, encaixes e folgas  (cada peça na posição de impressão, vista de cima)", 2)

    gs = GridSpec(2, 3, figure=fig, left=0.03, right=0.975, top=0.925, bottom=0.07,
                  wspace=0.06, hspace=0.14, width_ratios=[1, 1, 1], height_ratios=[1.15, 1])

    # ---------------- 01 assento
    ax = fig.add_subplot(gs[0, 0])
    xlim, ylim = (-34, 56), (-24, 38)
    img, ext = render_ortho(_part_items("01_assento"), (0, 0, 1), (0, 0, 2),
                            xlim, ylim, up=(0, 1, 0), px_per_mm=14)
    place_img(ax, img, ext)
    dim_h(ax, -20, 20, Y_SEAT1, f"{fmt(W_SEAT)}", dy=4.8, fs=8)
    dim_v(ax, -20, Y_SEAT0, Y_SEAT1, f"{fmt(D_SEAT)}", dx=7.0, fs=8)
    leader(ax, (B.HOLE_X, B.HOLE_Y), (28, 22), "Ø 1,8  (opcional)\nbolsão Ø 3,4 × 1,15", fs=6.3)
    leader(ax, (11.0, B.HOLE_Y), (28, 8), "rasgo do encosto\n3,5 × 2,2", fs=6.3)
    leader(ax, (-4.0, 2.5), (-31, -19), "berço do Mini Jesus (centro)\nborda 3,0 · parede 1,6 · folga 0,25", fs=6.3, ha="left")
    leader(ax, (18.3, 5.5), (28, -1), "rasgo da lateral\n2,2 × 3,5", fs=6.3)
    leader(ax, (20, -6), (30, -14), f"espessura  {fmt(H_SEAT,1)}   (2,05 + 1,25)", fs=6.3)
    part_head(ax, f"01   Assento + berço    ·    qtd. 1    ·    {g('01_assento')} g",
              "4 ripas (extremas 5,5  ·  centrais 2,3  ·  vão 1,15)    R de canto 1,6    altura total 6,3")
    ax.set_xlim(xlim); ax.set_ylim(ylim)

    # ---------------- 02 encosto
    ax = fig.add_subplot(gs[0, 1])
    xlim, ylim = (-30, 44), (-14, 54)
    img, ext = render_ortho(_part_items("02_encosto"), (0, 0, 1), (0, 19, 1),
                            xlim, ylim, up=(0, 1, 0), px_per_mm=14)
    place_img(ax, img, ext)
    dim_h(ax, -17.1, 17.1, 38, f"{fmt(34.2,1)}", dy=4.6, fs=8)
    dim_v(ax, -17.1, 0, 38, f"{fmt(H_BACK)}", dx=8.5, fs=8)
    dim_v(ax, 11.0, -3.25, 0, f"{fmt(BACK_TAB_L,2)}", dx=-6.0, fs=6.6)
    leader(ax, (15.6, 36.5), (26, 48), "Ø 1,8  (opcional)", fs=6.3)
    leader(ax, (-11.0, -1.5), (24, 14), f"encaixe em seta\nfarpa {fmt(TAB_BARB,1)}  corpo {fmt(TAB_BODY,1)}  fenda {fmt(TAB_SLIT,1)}\n2 encaixes em x = ±11", fs=6.2)
    leader(ax, (17.1, 20), (26, -6), f"espessura  {fmt(T_PANEL,1)}", fs=6.3)
    part_head(ax, f"02   Encosto    ·    qtd. 1    ·    {g('02_encosto')} g",
              "8 ripas de 2,0  ·  montantes 3,0  ·  2 encaixes")
    ax.set_xlim(xlim); ax.set_ylim(ylim)

    # ---------------- 03/04 laterais
    ax = fig.add_subplot(gs[0, 2])
    xlim, ylim = (-42, 46), (-16, 34)
    img, ext = render_ortho(_part_items("03_lateral_dir"), (0, 0, 1), (0, 6, 4),
                            xlim, ylim, up=(0, 1, 0), px_per_mm=14)
    place_img(ax, img, ext)
    dim_h(ax, Y_SEAT0, Y_SEAT1, 17, f"{fmt(D_SEAT)}", dy=4.6, fs=8)
    dim_v(ax, Y_SEAT0, 0, 17, f"{fmt(H_SIDE)}", dx=11.5, fs=8)
    dim_v(ax, 5.5, -4.5, 0, f"{fmt(SIDE_TAB_L,1)}", dx=-5.8, fs=6.6)
    dim_h(ax, Y_PF, Y_PR, B.PIN_Z_IN, f"{fmt(2 * B.PIN_Y,1)}  entre pinos", dy=-5.2, fs=6.6)
    leader(ax, (Y_PF, B.PIN_Z_IN), (-31, -12), "pino da frente (reforçado)\ncolar Ø 4,4 × 0,5  ·  pino Ø 3,2\nbase alargada + placa maciça", fs=6.2, ha="left")
    leader(ax, (Y_PR, B.PIN_Z_IN), (22, 28), "pino traseiro\ncolar Ø 4,4 × 3,5  ·  pino Ø 3,2", fs=6.2, ha="left")
    leader(ax, (2, 1), (18, -10), "espessura do painel  2,0\n5 ripas de 1,6  ·  moldura 2,0–2,6", fs=6.2)
    part_head(ax, f"03 / 04   Laterais    ·    qtd. 1+1    ·    {g('03_lateral_dir')} g cada",
              "esquerda = espelho da direita  ·  pinos fora do centro: ficam sobre o centro de massa")
    ax.set_xlim(xlim); ax.set_ylim(ylim)

    # ---------------- 05 alça
    ax = fig.add_subplot(gs[1, 0])
    L = B.STRAP_CC
    xlim, ylim = (-10, 72), (-14, 22)
    img, ext = render_ortho(_part_items("05_alca"), (0, 0, 1), (L/2, 0, 0.7),
                            xlim, ylim, up=(0, 1, 0), px_per_mm=14)
    place_img(ax, img, ext)
    dim_h(ax, 0, L, B.RING_R, f"{fmt(L_ALCA,1)}  eixo a eixo", dy=4.4, fs=8)
    dim_h(ax, -B.RING_R, L + B.RING_R, B.RING_R, f"{fmt(L_ALCA_TOT,1)}  comprimento total", dy=9.0, fs=7.2)
    dim_v(ax, L/2, -STRAP_W / 2, STRAP_W / 2, f"{fmt(STRAP_W,1)}", dx=-4.8, fs=7.0)
    leader(ax, (0, -0.4), (10, -8.5),
           f"anel em C    Ø ext. {fmt(RING_OD,1)}    Ø furo {fmt(RING_BORE_D,1)}\nboca  {fmt(RING_MOUTH,1)}    espessura da fita  {fmt(STRAP_T,1)}",
           fs=6.3)
    part_head(ax, f"05   Alça 62 mm  (ou 82 mm)    ·    qtd. 4    ·    {g('05_alca')} g cada")
    ax.set_xlim(xlim); ax.set_ylim(ylim)

    # ---------------- 06 cabide
    ax = fig.add_subplot(gs[1, 1])
    xlim, ylim = (-36, 52), (-18, 32)
    img, ext = render_ortho(_part_items("06_cabide"), (0, 0, 1), (0, 5, B.YOKE_T / 2),
                            xlim, ylim, up=(0, 1, 0), px_per_mm=14)
    place_img(ax, img, ext)
    hy = -B.YOKE_T / 2
    dim_h(ax, -W_YOKE / 2, W_YOKE / 2, hy, f"{fmt(W_YOKE,1)}  ponta a ponta", dy=-5.2, fs=7.6)
    dim_h(ax, -B.YOKE_X, B.YOKE_X, hy, f"{fmt(2 * B.YOKE_X,1)}  barra", dy=-10.0, fs=7.0)
    dim_h(ax, -B.EYE_W / 2, B.EYE_W / 2, EYE_YC + EYE_R + B.EYE_WALL, f"furo {fmt(B.EYE_W)} × {fmt(B.EYE_H)}", dy=4.0, fs=7.0)
    leader(ax, (B.EYE_W / 2 + 1.0, EYE_YC + 1.5), (16, 20), f"argola  parede {fmt(B.EYE_WALL,1)}\ncordão ou fita até o retrovisor", fs=6.4)
    leader(ax, (B.YOKE_X + 3.0, 0), (30, 12), f"2 pinos por lado\ncanais A e B  ({fmt(B.PIN_GROOVE,1)})\nØ {fmt(PIN_D,1)}  ·  esp. {fmt(B.YOKE_T,1)}", fs=6.2)
    part_head(ax, f"06   Cabide    ·    qtd. 1    ·    {g('06_cabide')} g")
    ax.set_xlim(xlim); ax.set_ylim(ylim)

    # ---------------- detalhes (esquema)
    ax = fig.add_subplot(gs[1, 2])
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-4, 42)
    ax.set_ylim(-18, 30)
    ax.text(-3.2, 29.0, "Detalhes de encaixe  (esquema  ~  4 : 1)", fontsize=8.4,
            fontproperties=FPB, color=INK, ha="left", va="top")

    # snap tab, scale 3.6, shoulder at (1.5, 16)
    S = 3.6
    ox, oy = 1.2, 16.2

    def P(x, y):
        return (ox + x * S, oy + y * S)

    body_h, barb_h, tip_h = 1.6, 2.0, 1.0
    ls, ramp, slit = 2.25, 1.0, 0.8
    pts = [P(0, body_h), P(ls, body_h), P(ls, barb_h), P(ls + ramp, tip_h),
           P(ls + ramp, -tip_h), P(ls, -barb_h), P(ls, -body_h), P(0, -body_h)]
    ax.add_patch(Polygon(pts, closed=True, fc="#D9D4CB", ec=INK, lw=0.7, zorder=3, clip_on=True))
    ax.add_patch(Rectangle(P(0.3, slit/2), (ls + ramp - 0.25) * S, -slit * S,
                           fc=PAPER, ec=INK, lw=0.4, zorder=4, clip_on=True))
    dim_line(ax, P(0, body_h), P(0, -body_h), "3,2", offset=-2.1, fs=6.5)
    dim_line(ax, P(ls, barb_h), P(ls, -barb_h), "4,0  farpa", offset=2.4, fs=6.5)
    dim_line(ax, P(0, -barb_h), P(ls + ramp, -barb_h), "3,25  (encosto)", offset=-2.3, fs=6.4)
    ax.text(ox, oy + 2.45 * S, "Encaixe em seta  (vista de face)", fontsize=6.5,
            fontproperties=FPB, color=INK, ha="left", va="bottom")

    # C-ring to the right, not overlapping the tab
    cx, cy, sc = 28.0, 15.0, 2.5
    ax.text(cx, cy + B.RING_R * sc + 4.0, "Anel em C  da alça", fontsize=6.5,
            fontproperties=FPB, color=INK, ha="center", va="bottom")
    ro, ri = B.RING_R * sc, B.RING_BORE * sc
    a = math.degrees(math.asin(B.RING_MOUTH / 2 / B.RING_R))
    ax.add_patch(Arc((cx, cy), 2*ro, 2*ro, angle=0, theta1=90+a, theta2=90-a+360, lw=2.2, color=INK, zorder=3))
    ax.add_patch(Arc((cx, cy), 2*ri, 2*ri, angle=0, theta1=90+a, theta2=90-a+360, lw=1.1, color=INK, zorder=3))

    def pt(rad, ang):
        t = math.radians(ang)
        return cx + rad * math.cos(t), cy + rad * math.sin(t)

    ax.plot(*zip(pt(ri, 90+a), pt(ro, 90+a)), color=INK, lw=0.8, zorder=3)
    ax.plot(*zip(pt(ri, 90-a), pt(ro, 90-a)), color=INK, lw=0.8, zorder=3)
    ax.add_patch(Circle((cx, cy), B.PIN_R * sc, fc="#B9B3A8", ec=INK, lw=0.5, zorder=2, clip_on=True))
    # mouth 1,6 above the gap
    dim_line(ax, (cx - B.RING_MOUTH / 2 * sc, cy + ro + 0.15), (cx + B.RING_MOUTH / 2 * sc, cy + ro + 0.15), fmt(B.RING_MOUTH,1), offset=2.2, fs=6.5)
    # inner bore diameter to the RIGHT of the ring, kept inside xlim=40
    dim_line(ax, (cx, cy - ri), (cx, cy + ri), f"Ø {fmt(RING_BORE_D,1)}", offset=(ro - ri + 2.0), fs=6.5)
    ax.text(cx, cy - ro - 1.5, f"pino Ø {fmt(PIN_D,1)} no canal de {fmt(B.PIN_GROOVE,1)}\nboca {fmt(B.RING_MOUTH,1)} estala no pino {fmt(PIN_D,1)}",
            fontsize=6.1, fontproperties=FP, color=MUTED, ha="center", va="top")

    note = (
        "Folgas  (valores do modelo, ainda sem teste de impressão)\n"
        "• rasgo do assento: 2,20 para painel de 2,00  (folga 0,20)\n"
        "• ombro do encaixe: folga 0,20 sob a farpa   ·   aperto da farpa: 0,25 por lado\n"
        "• encosto entre laterais: folga 0,20 por lado\n"
        "• berço do Mini Jesus: folga 0,25 por lado  ·  costas a 1,0 do encosto\n"
        f"• furo do anel Ø {fmt(RING_BORE_D,1)} para pino Ø {fmt(PIN_D,1)}    ·    fenda do encaixe 0,8\n"
        "Se o encaixe ficar solto, aumente TAB_HD em 0,1 em balanco_cad.py; se não entrar, reduza 0,1.\n"
        "Alça da frente no canal interno do cabide; alça de trás no canal externo."
    )
    ax.text(-3.0, -4.8, note, fontsize=6.1, fontproperties=FP, color=INK,
            ha="left", va="top", linespacing=1.38,
            bbox=dict(boxstyle="square,pad=0.45", fc="#EFEBE3", ec=RULE, lw=0.4))

    for a in fig.axes:
        for sp in a.spines.values():
            sp.set_visible(True)
            sp.set_color(RULE)
            sp.set_linewidth(0.5)
    return fig


def main():
    items = R.assembled(False)
    print("rendering iso…")
    iso = R.render(items, (0.9, -1.15, 0.55), size=(1400, 1600), yfov=20, margin=1.06)
    # crop a bit of empty padding
    iso_img = np.array(iso)

    print("page 1…")
    f1 = page_conjunto(items, iso_img)
    f1.savefig(PNG1, dpi=300, facecolor=PAPER, edgecolor="none")
    print("saved", PNG1)

    print("page 2…")
    f2 = page_pecas()
    f2.savefig(PNG2, dpi=300, facecolor=PAPER, edgecolor="none")
    print("saved", PNG2)

    # combined long PNG (page1 over page2) for a single 08_ file, plus PDF
    im1 = Image.open(PNG1).convert("RGB")
    im2 = Image.open(PNG2).convert("RGB")
    # also write a stacked preview at slightly smaller width? Parent asked for 08_prancha_medidas.png
    # I'll stack the two A3 pages vertically for the single PNG.
    gap = 40
    comb = Image.new("RGB", (im1.width, im1.height + im2.height + gap), (246, 243, 236))
    comb.paste(im1, (0, 0)); comb.paste(im2, (0, im1.height + gap))
    comb.save(PNG, dpi=(300, 300))
    print("saved", PNG, comb.size)

    with PdfPages(PDF) as pdf:
        pdf.savefig(f1, dpi=300, facecolor=PAPER)
        pdf.savefig(f2, dpi=300, facecolor=PAPER)
        for f, title in ((f1, "Conjunto"), (f2, "Peças")):
            pass
        d = pdf.infodict()
        d["Title"] = "Balanço Mini Jesus v5 PLA — Prancha de medidas"
        d["Author"] = "T3D Artes 3D"
        d["Subject"] = "Cotas do conjunto e das peças, em milímetros"
    print("saved", PDF)
    plt.close(f1); plt.close(f2)


if __name__ == "__main__":
    main()
