import cadquery as cq, itertools, json
import balanco_cad as B
mats = B.assembly_mats()
base = {"assento":B.make_seat(),"encosto":B.make_back(),"lateral_dir":B.make_side(True),"lateral_esq":B.make_side(False),"cabide":B.make_yoke(),"alca":B.make_strap()}
inst=[]
for k,ms in mats.items():
    for i,m in enumerate(ms):
        s = B.place(base[k].val(), m)
        inst.append((f"{k}{i}" if k=="alca" else k, s))
for n,s in inst:
    bb=s.BoundingBox(); print(n, round(s.Volume(),1), [round(v,1) for v in (bb.xmin,bb.xmax,bb.ymin,bb.ymax,bb.zmin,bb.zmax)])
bad=0
for (a,sa),(b,sb) in itertools.combinations(inst,2):
    bba,bbb=sa.BoundingBox(),sb.BoundingBox()
    if bba.xmax<bbb.xmin or bbb.xmax<bba.xmin or bba.ymax<bbb.ymin or bbb.ymax<bba.ymin or bba.zmax<bbb.zmin or bbb.zmax<bba.zmin: continue
    v=sa.intersect(sb).Volume()
    if v>0.01: print("OVERLAP",a,b,round(v,3)); bad+=1
print("overlaps:",bad)

# --- v4: colisão das peças com o Mini Jesus real (malha do 3MF) e inclinação
import math, tempfile, os, numpy as np, trimesh
fig = B.load_figure()
def to_tm(shape):
    fn = tempfile.mktemp(suffix=".stl"); cq.exporters.export(cq.Workplane().add(shape), fn, tolerance=0.02, angularTolerance=0.1)
    m = trimesh.load(fn); os.remove(fn); m.merge_vertices(); return m
def sdist(q, pts, ch=1500):
    return np.concatenate([q.signed_distance(pts[i:i+ch]) for i in range(0, len(pts), ch)])
PQ = trimesh.proximity.ProximityQuery(fig)
bad_fig = 0
for n, s in inst:
    m = to_tm(s)
    if not (np.all(m.bounds[0] <= fig.bounds[1]) and np.all(fig.bounds[0] <= m.bounds[1])):
        continue
    d = sdist(PQ, m.sample(15000))  # >0 = dentro do boneco
    print(f"boneco x {n}: menor folga {-d.max():.2f} mm"); bad_fig += d.max() > 0.01
print("colisoes com o boneco:", bad_fig)
# folga mínima boneco x berço/encosto
seat = to_tm(inst[0][1]); back = [to_tm(s) for n, s in inst if n == "encosto"][0]
for nm, mm in (("assento+berço", seat), ("encosto", back)):
    pts = mm.sample(30000); d = sdist(PQ, pts)   # >0 = dentro do boneco
    print(f"folga mínima {nm}: {-d.max():.2f} mm")
