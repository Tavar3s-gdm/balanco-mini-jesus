#!/usr/bin/env python3
"""Previews do banco completo com pyrender (EGL). Use: /workspace/cqenv/bin/python render_previews.py"""
import os, sys, math
os.environ["PYOPENGL_PLATFORM"] = "egl"
import numpy as np, trimesh, pyrender
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import balanco_cad as B

OUT = B.OUT; PREV = os.path.join(OUT, "preview"); os.makedirs(PREV, exist_ok=True)
BG = (0.955, 0.945, 0.92, 1.0)
BLACK = (0.045, 0.045, 0.05); BLACK2 = (0.07, 0.07, 0.075); STONE = (0.85, 0.80, 0.72); HOOKC = (0.045, 0.045, 0.05)
FONT = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)
FONTB = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)

def load(n):
    return trimesh.load(os.path.join(B.STL_DIR, n + ".stl"), force="mesh")

def mat4(m):
    ex, ey, ez, t = m
    A = np.eye(4); A[:3, 0] = ex; A[:3, 1] = ey; A[:3, 2] = ez; A[:3, 3] = t
    return A

def placed(name, m):
    x = load(name); x.apply_transform(mat4(m)); return x

def figure():
    """Mini Jesus real (malha do 3MF do usuário) sentado no berço. Só referência, não é impresso aqui."""
    return B.load_figure()

def assembled(with_fig=True):
    mats = B.assembly_mats(); items = []
    items.append((placed("01_assento", mats["assento"][0]), BLACK))
    items.append((placed("02_encosto", mats["encosto"][0]), BLACK))
    items.append((placed("03_lateral_dir", mats["lateral_dir"][0]), BLACK))
    items.append((placed("04_lateral_esq", mats["lateral_esq"][0]), BLACK))
    for m in mats["alca"]: items.append((placed("05_alca", m), BLACK2))
    items.append((placed("06_cabide", mats["cabide"][0]), HOOKC))
    if with_fig: items.append((figure(), STONE))
    return items

def look_at(eye, target, up=(0, 0, 1)):
    eye = np.array(eye, float); target = np.array(target, float)
    z = eye - target; z /= np.linalg.norm(z); up = np.array(up, float)
    if abs(np.dot(up, z)) > .98: up = np.array([0, 1., 0])
    x = np.cross(up, z); x /= np.linalg.norm(x); y = np.cross(z, x)
    P = np.eye(4); P[:3, 0] = x; P[:3, 1] = y; P[:3, 2] = z; P[:3, 3] = eye; return P

def render(items, eye_dir, size=(1400, 1400), ortho=False, yfov=24, margin=1.08, up=(0, 0, 1), target=None, extra=None):
    allv = np.vstack([m.vertices for m, *_ in items])
    tgt = (allv.min(0) + allv.max(0)) / 2 if target is None else np.array(target, float)
    d = np.array(eye_dir, float); d /= np.linalg.norm(d)
    R = look_at(tgt + d, tgt, up)[:3, :3]; loc = (allv - tgt) @ R
    asp = size[0] / size[1]
    if ortho:
        ym = max(np.abs(loc[:, 0]).max() / asp, np.abs(loc[:, 1]).max()) * margin
        cam = pyrender.OrthographicCamera(xmag=ym * asp, ymag=ym, znear=1, zfar=20000); dist = 3000
    else:
        t = math.tan(math.radians(yfov) / 2)
        dist = max(pz + max(abs(px) / (t * asp), abs(py) / t) * margin for px, py, pz in loc)
        cam = pyrender.PerspectiveCamera(yfov=math.radians(yfov), aspectRatio=asp, znear=5, zfar=20000)
    pose = look_at(tgt + d * dist, tgt, up)
    sc = pyrender.Scene(bg_color=BG, ambient_light=(0.45, 0.45, 0.46))
    for m, c, *_ in items:
        mat = pyrender.MetallicRoughnessMaterial(baseColorFactor=(*c, 1.0), metallicFactor=0.0, roughnessFactor=0.5)
        sc.add(pyrender.Mesh.from_trimesh(m, material=mat, smooth=False))
    sc.add(cam, pose=pose)
    for dd, i in (((0.4, -0.7, 1.0), 3.4), ((-0.9, -0.3, 0.3), 1.6), ((0.6, 0.9, 0.4), 1.4), ((0, 0, 1), 0.8), ((-0.3, 0.8, -0.6), 0.7)):
        dd = np.array(dd, float); dd /= np.linalg.norm(dd)
        sc.add(pyrender.DirectionalLight(color=np.ones(3), intensity=i), pose=look_at(dd * 1000, (0, 0, 0)))
    r = pyrender.OffscreenRenderer(*size); col, _ = r.render(sc); r.delete()
    return Image.fromarray(col)

def caption(img, title, sub=None):
    im = img.copy(); dr = ImageDraw.Draw(im)
    dr.text((24, 18), title, fill=(25, 25, 25), font=FONTB(30))
    if sub: dr.text((24, 58), sub, fill=(90, 90, 90), font=FONT(19))
    return im

def label(img, xy, text, size=20):
    dr = ImageDraw.Draw(img); dr.text(xy, text, fill=(40, 40, 40), font=FONT(size))

def main():
    mats = B.assembly_mats()
    # 1 hero
    hero = render(assembled(True), (0.9, -1.15, 0.55), size=(1500, 1500), yfov=22)
    caption(hero, "Balanço Mini Jesus — banco completo (3/4)", "Mini Jesus (já impresso, 5 cm) encaixado no berço do assento").save(f"{PREV}/01_hero.png")
    # 1b vistas
    caption(render(assembled(True), (1, 0, 0.12), size=(1300, 1500), ortho=True), "Vista lateral").save(f"{PREV}/05_lateral.png")
    caption(render(assembled(True), (0, -1, 0.1), size=(1300, 1500), ortho=True), "Vista de frente").save(f"{PREV}/06_frente.png")
    render(assembled(False), (-0.9, -1.0, 0.7), size=(1500, 1500), yfov=22).save(f"{PREV}/_hero_sem_boneco.png")
    # 2 exploded
    off = {"assento": (0, 0, 0), "encosto": (0, 24, 6), "lateral_dir": (24, 0, 0), "lateral_esq": (-24, 0, 0), "cabide": (0, 0, 16)}
    ex = [(placed("01_assento", mats["assento"][0]), BLACK)]
    def sh(m, o): m.apply_translation(o); return m
    ex.append((sh(placed("02_encosto", mats["encosto"][0]), off["encosto"]), BLACK))
    ex.append((sh(placed("03_lateral_dir", mats["lateral_dir"][0]), off["lateral_dir"]), BLACK))
    ex.append((sh(placed("04_lateral_esq", mats["lateral_esq"][0]), off["lateral_esq"]), BLACK))
    ex.append((sh(placed("06_cabide", mats["cabide"][0]), off["cabide"]), HOOKC))
    for i, m in enumerate(mats["alca"]):
        o = (36 if m[2][0] > 0 else -36, 0, 8); ex.append((sh(placed("05_alca", m), o), BLACK2))
    img = render(ex, (0.8, -1.2, 0.6), size=(1700, 1500), yfov=24)
    caption(img, "Vista explodida — 6 modelos, 9 peças", "assento · encosto · 2 laterais · 4 alças (mesmo arquivo) · cabide").save(f"{PREV}/02_explodida.png")
    # 3 print layout (posição de impressão = STL), vista de cima
    layout = []
    def at(name, x, y, col=BLACK):
        m = load(name); bb = m.bounds; m.apply_translation((x - (bb[0][0] + bb[1][0]) / 2, y - (bb[0][1] + bb[1][1]) / 2, 0)); layout.append((m, col)); return m
    at("01_assento", -30, 22); at("02_encosto", 20, 24); at("03_lateral_dir", -36, -8); at("04_lateral_esq", -6, -8)
    at("06_cabide", 32, -14, HOOKC)
    for i in range(4): at("05_alca", -2, -26 + i * 0 - 0, BLACK2) if False else at("05_alca", -3, -26 - i * 7, BLACK2)
    img = render(layout, (0, 0, 1), size=(1700, 1400), ortho=True, up=(0, 1, 0), margin=1.06)
    caption(img, "Layout de impressão — tudo deitado, sem suporte", "visto de cima · alça ×4 · lateral esq. é espelho da dir.").save(f"{PREV}/03_layout_impressao.png")
    # 4 topo
    top = render(assembled(False), (0, -0.02, 1), size=(1500, 1000), ortho=True, up=(0, 1, 0))
    caption(top, "Vista de cima (montado)").save(f"{PREV}/04_topo.png")
    # comparação com o vídeo (só se a imagem de referência estiver na pasta; ela não vai no repositório)
    if os.path.exists(os.path.join(OUT, "video_ref_comparacao_antiga.png")):
        fr = Image.open(os.path.join(OUT, "video_ref_comparacao_antiga.png")).convert("RGB").crop((10, 90, 860, 1007))
        itm = [it for it in assembled(True) if it[1] != HOOKC or it[0].bounds[0][2] < 50]
        itm = [it for it in itm if it[0].bounds[0][2] < 60]
        ours = render(itm, (-1.0, -0.45, 0.14), size=(fr.width, fr.height), yfov=18, margin=1.02)
        W = fr.width * 2 + 30; Hh = fr.height + 110
        canvas = Image.new("RGB", (W, Hh), (245, 241, 234)); dr = ImageDraw.Draw(canvas)
        canvas.paste(fr, (10, 90)); canvas.paste(ours, (fr.width + 20, 90))
        dr.text((14, 20), "Vídeo (0:00) — referência", fill=(25, 25, 25), font=FONTB(30))
        dr.text((fr.width + 24, 20), "Nosso modelo (mesmo ponto de vista)", fill=(25, 25, 25), font=FONTB(30))
        dr.text((14, 58), "v4: banco sob medida para o Mini Jesus, berço de encaixe, alças de 62 mm", fill=(90, 90, 90), font=FONT(20))
        canvas.save(f"{PREV}/00_comparacao.png")
    # 7 berço (assento sozinho, de perto) + boneco fantasma ao lado
    seat_only = [(placed("01_assento", mats["assento"][0]), BLACK)]
    img = render(seat_only, (0.35, -0.9, 1.0), size=(1500, 1100), yfov=22)
    caption(img, "Berço de encaixe no assento", "formato do quadril do Mini Jesus · borda 3 mm · folga 0,25 mm · entra de cima").save(f"{PREV}/09_berco_encaixe.png")
    render(assembled(False), (0.9, -1.15, 0.55), size=(1500, 1500), yfov=22).save(f"{PREV}/07_sem_boneco.png")
    print("ok")

if __name__ == "__main__":
    main()
