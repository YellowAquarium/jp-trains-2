"""JR East E131-0 (Boso area), 2-car set -> one .glb per car plus formation.json.   usage: python e131_0_lowpoly.py OUTDIR [car names ...]"""
import e131_lowpoly as E
S = E.E131(E.DIAGONAL, thin=(240, 220, 32), thick=(40, 170, 232), dot1=(240, 220, 32), dot2=(44, 156, 224), seat=(52, 92, 168))
FORMATION = [("car01_kumoha_e131", lambda: S.cab("head", "Mc", pant=[(17.03, True)], mast=True), False, 0.0, E.CAB), ("car02_kuha_e130", lambda: S.cab("tail", "Tc", toilet=-1), True, 0.0, E.CAB)]
if __name__ == "__main__": E.run(FORMATION)
