"""JR East E131-200 (Chuo, Shinonoi and Shinetsu lines round Nagano), 3-car set -> one .glb per car plus formation.json.   usage: python e131_200_lowpoly.py OUTDIR [car names ...]
A tall grey skirt with a snowplough edge right across the front; brake resistors on the roofs of cars 2 and 3."""
import e131_lowpoly as E
E.MAT["skirt"] = dict(c=(104, 109, 118), metal=0.1, rough=0.45)
FOLD = ((.447, 1.315), (.340, .430))                  # the upper plates end in a slanting edge, the snowplough comes out from under it
UPPER = E.C.Skirt(inner=((.447, .430), (.566, .430), (.568, .600), (.585, .640), (.605, .660), (.870, .660)), outer=((.447, 1.315), (.870, 1.315)), lean=((.447, .010), (.60, .020), (.870, .040)), rear=((.447, .44), (.870, .64)), rows=(.74,), fold=FOLD)
SKIRT = E.C.Skirt(inner=((.165, .430), (.462, .430)), outer=((.165, 1.110), (.462, 1.303)), lean=((.165, -.150), (.205, -.135), (.462, .052)), rear=((.165, .33), (.462, .43)), rows=(.205, .30, .38), fold=((.462, 1.303), (.355, .430)), lip=(-.172, .530, .165, .207), more=[UPPER])
S = E.E131(E.NAGANO, thin=(98, 140, 224), thick=(34, 192, 188), dot1=(240, 242, 240), dot2=(72, 200, 212), seat=(40, 112, 176), skirt=SKIRT, r=.037, post=None)
FORMATION = [("car01_kumoha_e131_200", lambda: S.cab("head", "Mc", pant=[(17.03, True)]), False, 0.0, E.CAB), ("car02_moha_e131_200", lambda: S.mid("M", True, box=[(2.0, 4.5)]), False), ("car03_kuha_e130_200", lambda: S.cab("tail", "Tc", toilet=-1, box=[(12.76, 15.27), (15.31, 17.82)]), True, 0.0, E.CAB)]
if __name__ == "__main__": E.run(FORMATION)
