"""JR East E131-500 (Sagami line), 4-car set -> one .glb per car plus formation.json.   usage: python e131_500_lowpoly.py OUTDIR [car names ...]
Blue front, a skirt in one piece, and no electric coupler."""
import e131_lowpoly as E
SKIRT = E.C.Skirt(inner=((.150, .53), (.37, .53), (.62, .69)), bar=.37, corner=(.50, .45))
S = E.E131(E.SAGAMI, thin=(132, 202, 236), thick=(62, 140, 208), dot1=(240, 242, 240), dot2=(120, 190, 232), seat=(40, 112, 176), frame="e131_thick", skirt=SKIRT, r=.035, post="low")
FORMATION = [("car01_kuha_e130_500", lambda: S.cab("head", "Tc"), False, 0.0, E.CAB), ("car02_moha_e130_500", lambda: S.mid("M", True, pant=[(2.79, True)]), False), ("car03_saha_e131_500", lambda: S.mid("T"), False), ("car04_kumoha_e131_500", lambda: S.cab("tail", "Mc", pant=[(17.03, True)]), True, 0.0, E.CAB)]
if __name__ == "__main__": E.run(FORMATION)
