#!/usr/bin/env python3
"""Junta todas as peças do balanço em UMA mesa (Bambu Lab A1, 256 × 256 mm) e salva
balanco_mesa_unica.3mf (cada peça é um objeto separado, já na posição de impressão)
e preview/13_mesa_unica.png.

Na mesa: assento, encosto, lateral dir., lateral esq., cabide,
4 alças de 62 mm e 4 alças de 82 mm (a cliente testa as duas e escolhe).
"""
import os, sys, zipfile, datetime
import numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import balanco_cad as B

BED = 256.0
GAP = 6.0
OUT3MF = os.path.join(B.OUT, "balanco_mesa_unica_v5_PLA.3mf")

ITEMS = [  # (arquivo, nome na mesa)
    ("02_encosto", "02 Encosto"),
    ("01_assento", "01 Assento (berço para cima)"),
    ("06_cabide_argola_frente", "06 Cabide argola frente"),
    ("06_cabide_argola_lateral", "06 Cabide argola lateral"),
    ("03_lateral_dir", "03 Lateral direita"),
    ("04_lateral_esq", "04 Lateral esquerda"),
] + [("05_alca_82mm", f"05 Alça 82 mm #{i + 1}") for i in range(4)] \
  + [("05_alca_62mm", f"05 Alça 62 mm #{i + 1}") for i in range(4)]


def load(name):
    m = trimesh.load(os.path.join(B.STL_DIR, name + ".stl"), force="mesh")
    m.merge_vertices(digits_vertex=4)
    lo, hi = m.bounds
    m.apply_translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))   # centro XY na origem, base em z=0
    return m


def layout(meshes):
    """Posições fixas (centro de cada peça), depois centraliza na mesa.
    Fileira de baixo: encosto | assento sobre cabide | lateral dir. sobre lateral esq.
    Fileira de cima: 4 alças de 82 mm | 4 alças de 62 mm."""
    E = {n: m.extents[:2] for (n, _), m in zip(ITEMS, meshes)}
    enc, ass, cab, lat = E["02_encosto"], E["01_assento"], E["06_cabide_argola_frente"], E["03_lateral_dir"]
    a82, a62 = E["05_alca_82mm"], E["05_alca_62mm"]
    h_row = max(enc[1], ass[1] + GAP + cab[1], 2 * lat[1] + GAP)
    x1 = enc[0] + GAP; x2 = x1 + max(ass[0], cab[0]) + GAP
    pos = {
        "02_encosto": [(enc[0] / 2, h_row / 2)],
        "01_assento": [(x1 + max(ass[0], cab[0]) / 2, h_row - ass[1] / 2)],
        "06_cabide_argola_frente": [(x1 + max(ass[0], cab[0]) / 2, cab[1] / 2)],
        "06_cabide_argola_lateral": [(x2 + lat[0] + GAP + E["06_cabide_argola_lateral"][0] / 2, E["06_cabide_argola_lateral"][1] / 2)],
        "03_lateral_dir": [(x2 + lat[0] / 2, h_row - lat[1] / 2)],
        "04_lateral_esq": [(x2 + lat[0] / 2, lat[1] / 2)],
        "05_alca_82mm": [(a82[0] / 2, h_row + GAP + a82[1] / 2 + i * (a82[1] + GAP)) for i in range(4)],
        "05_alca_62mm": [(a82[0] + GAP + a62[0] / 2, h_row + GAP + a62[1] / 2 + i * (a62[1] + GAP)) for i in range(4)],
    }
    used = {k: 0 for k in pos}; out = []
    for (n, _), m in zip(ITEMS, meshes):
        out.append(pos[n][used[n]]); used[n] += 1
    out = np.array(out)
    lo = np.min([p - m.extents[:2] / 2 for p, m in zip(out, meshes)], axis=0)
    hi = np.max([p + m.extents[:2] / 2 for p, m in zip(out, meshes)], axis=0)
    return out + (BED / 2 - (lo + hi) / 2), hi - lo


def write_3mf(path, objs):
    """3MF básico (núcleo da especificação) + nomes das peças; o Bambu Studio abre direto."""
    res, build = [], []
    for i, (m, name, (px, py)) in enumerate(objs, start=1):
        v = "".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in m.vertices)
        t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
        res.append(f'<object id="{i}" name="{name}" type="model"><mesh><vertices>{v}</vertices>'
                   f'<triangles>{t}</triangles></mesh></object>')
        build.append(f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 {px:.3f} {py:.3f} 0" printable="1"/>')
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<model unit="millimeter" xml:lang="pt-BR" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             '<metadata name="Title">Balanço Mini Jesus v5 PLA — mesa única</metadata>'
             f'<metadata name="CreationDate">{datetime.date.today().isoformat()}</metadata>'
             f'<resources>{"".join(res)}</resources><build>{"".join(build)}</build></model>')
    ct = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct); z.writestr("_rels/.rels", rels); z.writestr("3D/3dmodel.model", model)


def main():
    meshes = [load(f) for f, _ in ITEMS]
    pos, size = layout(meshes)
    objs = [(m, n, p) for m, (_, n), p in zip(meshes, ITEMS, pos)]
    # checagens: dentro da mesa e sem sobreposição (caixas 2D)
    boxes = [(p - m.extents[:2] / 2, p + m.extents[:2] / 2) for m, _, p in objs]
    for lo, hi in boxes:
        assert lo.min() >= 5 and hi.max() <= BED - 5, "fora da mesa"
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            (a0, a1), (b0, b1) = boxes[i], boxes[j]
            gap = max(b0[0] - a1[0], a0[0] - b1[0], b0[1] - a1[1], a0[1] - b1[1])
            assert gap >= GAP - 1e-6, (ITEMS[i], ITEMS[j], gap)
    write_3mf(OUT3MF, objs)
    vol = sum(m.volume for m in meshes)
    print(f"{len(objs)} peças · área usada {size[0]:.0f} × {size[1]:.0f} mm · altura máx {max(m.extents[2] for m in meshes):.1f} mm")
    print(f"PETG ≈ {vol / 1000 * 1.27:.2f} g · PLA ≈ {vol / 1000 * 1.24:.2f} g (100% sólido) -> {OUT3MF}")
    # conferência: reabrir o 3MF
    sc = trimesh.load(OUT3MF)
    print("reaberto:", len(sc.geometry), "objetos, bounds", np.round(sc.bounds, 1).tolist())
    # imagem da mesa
    if "--sem-imagem" not in sys.argv:
        import render_previews as R
        from PIL import ImageDraw
        BL = (0.05, 0.05, 0.055); A62 = (0.05, 0.05, 0.055); A82 = (0.05, 0.05, 0.055)
        items = []
        bed = trimesh.creation.box((BED, BED, 0.4)); bed.apply_translation((BED / 2, BED / 2, -0.25)); items.append((bed, (0.30, 0.31, 0.33)))
        for m, n, (px, py) in objs:
            t = m.copy(); t.apply_translation((px, py, 0))
            items.append((t, A82 if "82" in n else A62 if "62" in n else BL))
        img = R.render(items, (0, 0, 1), size=(1400, 1400), ortho=True, up=(0, 1, 0), margin=1.02)
        dr = ImageDraw.Draw(img)
        def px(x, y):   # mm da mesa -> pixel (ortho, margem 1.02)
            sc = 1400 / (BED * 1.02 * 1.0); return (700 + (x - BED / 2) * sc, 700 - (y - BED / 2) * sc)
        for m, n, (x, y) in objs:
            if n.endswith("#4") or not n.startswith("05"):
                lab = n.split(" #")[0].replace("05 Alça ", "Alças ") + (" ×4" if n.startswith("05") else "")
                u, v = px(x - m.extents[0] / 2, y + m.extents[1] / 2)
                dr.text((u, v - 26), lab.replace(" (berço para cima)", "").replace("Cabide argola ", "Cabide "), fill=(245, 245, 240), font=R.FONT(19))
        img = R.caption(img, "Mesa única — Bambu Lab A1 (256 × 256 mm)", f"{len(objs)} peças: banco + 2 cabides (argola de frente / argola lateral) + 4 alças de 62 mm + 4 de 82 mm · PLA")
        img.save(os.path.join(B.OUT, "preview", "13_mesa_unica.png"))


if __name__ == "__main__":
    main()
