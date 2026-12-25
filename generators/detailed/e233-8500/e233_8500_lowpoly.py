"""JR East E233-8500 (Nambu Line, set N36), simplified low poly, 6-car set, car 1 leading -> one .glb per car plus formation.json.
usage: python e233_8500_lowpoly.py OUTDIR [car names ...]
The only E233-8500 set, converted in 2017 from E233-0 set Ao670 of the Ome and Itsukaichi lines. Liveries, body and formation are the E233-8000's. What it
kept from its first life: the train number is part of the display over the windscreen, and car 6 has an electric coupler under the coupler."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "e233-8000"))
import e233_8000_lowpoly as N
from e233_8000_lowpoly import E
from lowpoly_kit import rect
T = E.E233(N.B, [N.TOP], N.B, N.UNDER, displays=dict(number=rect(.395, .67, 3.180, 3.440), dest=rect(-.67, .375, 3.180, 3.440)))
FORMATION = N.cars("kuha_e233_8570 moha_e233_8570 moha_e232_8570 moha_e233_8770 moha_e232_8770 kuha_e232_8528".split(), T, box=True)
if __name__ == "__main__": E.run(FORMATION)
