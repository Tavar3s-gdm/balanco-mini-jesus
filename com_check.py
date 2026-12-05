import numpy as np, balanco_cad as B, math
mats=B.assembly_mats()
parts={"assento":B.make_seat(),"encosto":B.make_back(),"lateral_dir":B.make_side(True),"lateral_esq":B.make_side(False),"alca":B.make_strap()}
tot_m=0; mom=np.zeros(3)
for k,w in parts.items():
    for m in mats[k]:
        s=B.place(w.val(),m); v=s.Volume(); c=s.Center()  # Center = center of mass for solids
        c=np.array([c.x,c.y,c.z]); g=v/1000*1.27; tot_m+=g; mom+=g*c
bench=mom/tot_m; print("banco g",round(tot_m,2),"COM",bench.round(2))
f=B.load_figure(); fg=f.volume/1000*1.24*B.FIG_FILL; fc=f.center_mass
print("boneco g",round(fg,2),"COM",fc.round(2), "bounds", f.bounds.round(2))
for fill in (0.4,0.65,1.0):
    g=f.volume/1000*1.24*fill; c=(mom+g*fc)/(tot_m+g)
    ang=math.degrees(math.atan2(c[1]-B.PIN_YC, B.TOP_Z-c[2]))
    print(f"fill {fill}: COM {c.round(2)}  inclinação com PIN_YC={B.PIN_YC}: {ang:.1f}°")
print("TOP_Z",round(B.TOP_Z,2))
