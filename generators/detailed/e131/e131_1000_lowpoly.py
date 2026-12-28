"""JR East E131-1000 (Tsurumi line), 3-car set -> one .glb per car plus formation.json.   usage: python e131_1000_lowpoly.py OUTDIR [car names ...]
The narrow body with upright sides, a blue front, a dark grey skirt in one piece, and no electric coupler."""
import e131_body; e131_body.pick = "narrow"
import e131_lowpoly as E, e131_1000_cab as C
DOTS = [(1.222, 1.658, 1), (1.074, 1.658, 1), (.925, 1.658, 1), (.775, 1.658, 1), (1.160, 1.565, 1), (.998, 1.565, 1), (.849, 1.565, 1), (.699, 1.565, 1),
        (1.085, 1.472, 2), (.922, 1.472, 2), (.772, 1.472, 1), (.623, 1.472, 1), (1.003, 1.380, 2), (.846, 1.380, 2), (.697, 1.380, 1), (.548, 1.380, 1)]          # 1 yellow, 2 red brown
SKIRT = C.Skirt(inner=((.150, .50), (.434, .517), (.620, .695)), outer=((.150, 1.090), (.225, 1.235), (.335, 1.280), (.620, 1.287)), lean=((.150, .006), (.185, -.012), (.225, -.014), (.434, .056), (.620, .130)), rear=((.150, .60), (.620, .93)), bar=.434, corner=(.50, .45))
S = E.E131(DOTS, thin=(20, 146, 226), thick=(240, 190, 22), dot1=(246, 200, 24), dot2=(172, 48, 60), seat=(40, 112, 176), frame="e131_thin", skirt=SKIRT, r=.0384, post="dark", shape=C, leaf_r=.08, horn=False)
E.MAT["skirt"] = dict(c=(58, 62, 69), metal=0.1, rough=0.45)
FORMATION = [("car01_kumoha_e131_1000", lambda: S.cab("head", "Mc", pant=[(17.08, True)], mast=True), False, 0.0, E.CAB), ("car02_moha_e131_1000", lambda: S.mid("M", True, pant=[(17.25, True)]), False), ("car03_kuha_e130_1000", lambda: S.cab("tail", "Tc", dome=18.92), True, 0.0, E.CAB)]
if __name__ == "__main__": E.run(FORMATION)
