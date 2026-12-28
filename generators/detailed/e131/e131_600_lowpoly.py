"""JR East E131-600 (Utsunomiya and Nikko lines), 3-car set -> one .glb per car plus formation.json.   usage: python e131_600_lowpoly.py OUTDIR [car names ...]
A second pantograph over the cab of car 1 scrapes the ice off the wire in winter; it is shown lowered. Cars 2 and 3 carry brake resistors on the roof.
The gangway between two coupled sets is put on last, after coupler.py: e131_gangway.py for car 1, e131_gangway.py --bellows for car 3."""
import e131_lowpoly as E
S = E.E131(E.DIAGONAL, thin=(240, 196, 30), thick=(130, 66, 38), dot1=(242, 206, 36), dot2=(186, 92, 58), seat=(52, 92, 168))
FORMATION = [("car01_kumoha_e131_600", lambda: S.cab("head", "Mc", pant=[(17.03, True), (2.65, False)], conduit=True), False, 0.0, E.CAB), ("car02_moha_e131_600", lambda: S.mid("M", True, pant=[(17.21, True)], box=[(2.0, 4.5)]), False), ("car03_kuha_e130_600", lambda: S.cab("tail", "Tc", toilet=-1, box=[(12.76, 15.27), (15.31, 17.82)]), True, 0.0, E.CAB)]
if __name__ == "__main__": E.run(FORMATION)
