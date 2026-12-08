#!/usr/bin/env python3
"""Insert board stackup (from STK-50577_C4.pdf) into the .kicad_pcb (text edit; pcbnew python has no stackup API).
Idempotent: replaces an existing (stackup ...) block. Thickness in mil from the PDF."""
import re, sys, os
PCB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "MIMXRT1180-EVK.kicad_pcb")
MIL = 0.0254
CU_OUT, CU_IN = 0.035, 0.035   # 0.5oz+plating ~35um; 1oz = 35um
# (kind, name, thickness_mm, material, er)
rows = [
 ("mask","F.Mask",0.01,"Solder Mask",3.3),
 ("cu","F.Cu",CU_OUT,None,None),
 ("diel","dielectric 1",3.48*MIL,"TU768 PP 3313",4.15),
 ("cu","In1.Cu",CU_IN,None,None),
 ("diel","dielectric 2",3.94*MIL,"TU768 Core 0.1mm",4.3),
 ("cu","In2.Cu",CU_IN,None,None),
 ("diel","dielectric 3",(5.19+43.3+5.19)*MIL,"TU768 PP 1080x2 / Core / PP 1080x2",4.3),
 ("cu","In3.Cu",CU_IN,None,None),
 ("diel","dielectric 4",3.94*MIL,"TU768 Core 0.1mm",4.3),
 ("cu","In4.Cu",CU_IN,None,None),
 ("diel","dielectric 5",3.48*MIL,"TU768 PP 3313",4.15),
 ("cu","B.Cu",CU_OUT,None,None),
 ("mask","B.Mask",0.01,"Solder Mask",3.3),
]
def build():
    L=["\t\t(stackup"]
    d=0
    for k,name,t,mat,er in rows:
        if k=="mask":
            ty="Top Solder Mask" if name.startswith("F") else "Bottom Solder Mask"
            L.append(f'\t\t\t(layer "{name}"\n\t\t\t\t(type "{ty}")\n\t\t\t\t(thickness {t:.4f})\n\t\t\t\t(material "{mat}")\n\t\t\t\t(epsilon_r {er})\n\t\t\t\t(loss_tangent 0)\n\t\t\t)')
        elif k=="cu":
            L.append(f'\t\t\t(layer "{name}"\n\t\t\t\t(type "copper")\n\t\t\t\t(thickness {t:.4f})\n\t\t\t)')
        else:
            d+=1
            L.append(f'\t\t\t(layer "dielectric {d}"\n\t\t\t\t(type "{"core" if "Core" in mat and "PP" not in mat else "prepreg"}")\n\t\t\t\t(thickness {t:.4f})\n\t\t\t\t(material "{mat}")\n\t\t\t\t(epsilon_r {er})\n\t\t\t\t(loss_tangent 0.02)\n\t\t\t)')
    L.append('\t\t\t(copper_finish "ENIG")\n\t\t\t(dielectric_constraints no)\n\t\t)')
    return "\n".join(L)+"\n"
if __name__=="__main__":
    total=sum(r[2] for r in rows if r[0]!="mask")
    assert abs(total-1.96)<0.03, total   # finished 1.96 mm
    s=open(PCB).read()
    s=re.sub(r"\t\t\(stackup\n.*?\n\t\t\)\n","",s,count=1,flags=re.S) if "\t\t(stackup\n" in s else s
    s=s.replace("\t(setup\n","\t(setup\n"+build(),1)
    s=re.sub(r"\(general\n\t\t\(thickness [0-9.]+\)",f"(general\n\t\t(thickness {total:.2f})",s,count=1)
    open(PCB,"w").write(s)
    print("stackup set, board thickness %.3f mm"%total)
