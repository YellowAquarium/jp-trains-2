"""JR East E131-800 (Senseki line), 4-car set -> one .glb per car plus formation.json.   usage: python e131_800_lowpoly.py OUTDIR [car names ...]
A front without a gangway door, a black skirt in one piece, no electric coupler, door windows with rounder corners, and a toilet in the KuMoHa."""
import e131_lowpoly as E, e131_800_cab as C
Z = (1.666, 1.575, 1.482, 1.390); _Y = (0, .076, .150, .225, .299, .373, .447, .521, .595, .668, .742, .816, .890, .964, 1.040, 1.118, 1.199, 1.282); U = lambda u: _Y[int(2 * u)]
DOTS = [(U(4.5 + i), Z[0], 2) for i in range(4)] + [(1.262, 1.682, 2)] + [(U(4 + i), Z[1], 1 if i else 2) for i in range(5)] + [(U(.5 + i), Z[2], 2 if i == 3 else 1) for i in range(9)] + [(U(i), Z[3], 2 if i < 4 else 1) for i in range(8)] + [(1.221, 1.400, 1)]          # 1 sky blue, 2 violet
SKIRT = C.Skirt(inner=((.150, .50), (.41, .51), (.61, .68)), outer=((.150, 1.060), (.41, 1.287), (.61, 1.287)), lean=((.150, .006), (.185, -.012), (.225, -.014), (.41, .054), (.61, .128)), rear=((.150, .60), (.61, .93)), bar=.41, corner=(.50, .45))
S = E.E131(DOTS, thin=(84, 84, 188), thick=(28, 150, 222), dot1=(40, 162, 228), dot2=(84, 88, 200), seat=(40, 112, 176), skirt=SKIRT, post="dark", shape=C, leaf_r=.09)
FORMATION = [("car01_kuha_e130_800", lambda: S.cab("head", "Tc", atacs=True), False, 0.0, E.CAB), ("car02_moha_e130_800", lambda: S.mid("M", True, pant=[(17.21, True)]), False), ("car03_saha_e131_800", lambda: S.mid("T"), False),
             ("car04_kumoha_e131_800", lambda: S.cab("tail", "Mc", toilet=-1, pant=[(17.03, True)]), True, 0.0, E.CAB)]
if __name__ == "__main__": E.run(FORMATION)
