#!/usr/bin/env python3
"""Corte lateral (plano x = const) do balanço com o Mini Jesus: mostra onde o boneco encosta."""
import os, sys, numpy as np, trimesh, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import balanco_cad as B, render_previews as R

mats = B.assembly_mats()
parts = [("01_assento", mats["assento"][0], "#2b2b2e"), ("02_encosto", mats["encosto"][0], "#2b2b2e"),
         ("03_lateral_dir", mats["lateral_dir"][0], "#9a9aa0")]
fig_m = B.load_figure()

def section_polys(mesh, x):
    s = mesh.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
    if s is None: return []
    out = []
    for e in s.discrete:
        out.append(e[:, 1:3])
    return out

def draw(ax, x, title):
    for name, m, c in parts:
        mm = R.placed(name, m)
        if name.startswith("03"):   # lateral: só silhueta ao fundo (projeção)
            continue
        for p in section_polys(mm, x):
            ax.add_patch(MPoly(p, closed=True, fc=c, ec="k", lw=0.4, zorder=3))
    # lateral em projeção (fundo)
    side = R.placed("03_lateral_dir", mats["lateral_dir"][0])
    for p in section_polys(side, B.X_SIDE_IN + 1.0):
        ax.add_patch(MPoly(p, closed=True, fc="#d4d2cc", ec="#b0aea8", lw=0.4, zorder=1))
    for p in section_polys(fig_m, x):
        ax.add_patch(MPoly(p, closed=True, fc="#efe6d2", ec="#8a7d63", lw=0.6, zorder=4, alpha=0.95))
    ax.set_title(title, fontsize=10, loc="left")
    ax.set_aspect("equal"); ax.set_xlim(-22, 14); ax.set_ylim(-10, 44); ax.grid(alpha=0.25)
    ax.set_xlabel("profundidade y (mm)  ← frente"); ax.set_ylabel("altura z (mm)")

def note(ax, xy, txt, xyt, c="#c0392b"):
    ax.annotate(txt, xy=xy, xytext=xyt, fontsize=8, color=c, zorder=9,
                arrowprops=dict(arrowstyle="->", color=c, lw=0.9),
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=c, lw=0.6))

fig, axs = plt.subplots(1, 2, figsize=(15, 9.5))
yf, yb = -B.SEAT_D / 2, B.BACK_Y_CENTER - B.T_PANEL / 2
fb = fig_m.bounds
draw(axs[0], 0.0, "Corte no meio do boneco (x = 0)")
draw(axs[1], 6.0, "Corte pelo quadril (x = 6 mm)")
for ax in axs:
    ax.axhline(B.TOTAL_H, color="#c0392b", lw=0.5, ls=":", zorder=2)
note(axs[0], (-3, B.TOTAL_H), "APOIO 1: bumbum apoiado\nno assento (contato, z = 3,3)", (-21, 13))
note(axs[0], (yf, 1.5), f"APOIO 2: canelas\n{B.LEG_GAP:.1f} mm à frente da quina".replace(".", ","), (-21, -7))
note(axs[0], (yb - 0.5, 22), f"costas: {yb - fb[1][1]:.1f} mm até o encosto\n(não encosta; aqui o corte\npassa entre as ripas)".replace(".", ","), (6, 33), "#1f5fa8")
note(axs[1], (2.5, B.TOTAL_H + 1.5), "berço: borda 3 mm\nfolga 0,25 mm em volta\n(trava frente/trás/lados)", (3, 13), "#1f5fa8")
note(axs[1], (yf, B.TOTAL_H + 4), "pernas penduradas\nna frente (como no vídeo)", (-21, 30), "#555")
fig.suptitle("Balanço Mini Jesus v4 — até onde o Mini Jesus encosta  (vista lateral em corte, mm)", fontsize=13, x=0.02, ha="left")
fig.text(0.02, 0.02, "Preto = assento e encosto cortados  ·  bege = Mini Jesus cortado  ·  cinza claro = lateral (atrás do corte).  "
         "O peso fica no assento; o berço segura o quadril; o encosto fica 1 mm atrás das costas.", fontsize=8.5, color="#444")
plt.tight_layout(rect=(0, 0.04, 1, 0.95))
out = os.path.join(B.OUT, "preview", "10_corte_lateral_encosto.png"); plt.savefig(out, dpi=140); print(out)
