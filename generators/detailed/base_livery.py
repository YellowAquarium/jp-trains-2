"""Turns full colour JP Trains cars into base models.

Liveries are coloured onto a base model afterwards, so the base models carry no line colours. On these sets
the livery colours are repainted in flat greys, kept only as a guide to where each colour goes:
  E231-500: green stripe -> dark grey "livery_stripe"
  E231-0 (Joban): teal ("green") -> dark grey "livery_stripe", yellow-green line ("ygreen") -> mid grey "livery_stripe_2"
  E233-3000: Shonan green -> dark grey "livery_stripe", Shonan orange -> mid grey "livery_stripe_2"
  E233-1000 (Keihin-Tohoku): the sky blue is one colour on two materials ("sgreen" and "orange"), both -> dark grey "livery_stripe"
  E217 (Yokosuka): Yokosuka blue ("blue") -> dark grey "livery_stripe", cream ("cream") -> mid grey "livery_stripe_2"
  E233-2000 (Joban / Chiyoda): emerald ("emerald") -> dark grey "livery_stripe"
  E233-5000 (Keiyo): the Keiyo red is one colour on two materials ("sgreen" and "orange"), both -> dark grey "livery_stripe"
  E233-7000 (Saikyo): the Saikyo green is one colour on two materials ("sgreen" and "orange"), both -> dark grey "livery_stripe"
  E233-0 (Chuo): the orange vermilion is one colour on two materials ("sgreen" and "orange"), both -> dark grey "livery_stripe"
  E257-2000 (Odoriko): blue on the body ("blue") and on the blue door leaves ("leafb") -> dark grey "livery_stripe"
  E233-6000 (Yokohama): deep green ("sgreen") -> dark grey "livery_stripe", yellow-green ("ygreen") -> mid grey "livery_stripe_2"
  E231-800 (Tozai through service): sky blue ("sky") -> dark grey "livery_stripe", blue line ("navy") -> mid grey "livery_stripe_2"
  E233-8000 (Nambu): yellow ("nyellow") -> dark grey "livery_stripe", orange ("norange") -> mid grey "livery_stripe_2",
    brown ("nbrown") -> grey "livery_stripe_3"; the cab side emblem's rings and sun ("nlogo_*") -> light grey "livery_emblem"
  E257-500 (Boso): blue below the windows ("blue") -> dark grey "livery_stripe"; yellow on the cab ends ("yellow"), the
    yellow door leaves ("leafy") and the yellow squares on the sides ("logo") -> mid grey "livery_stripe_2"
  E233-8500 (Nambu, set N36): as the E233-8000
  Keikyu New 1000 (stainless cars, red film): the red film ("kqred") and the red crew door leaves ("leaf") -> dark grey
    "livery_stripe"; the white line on the sides and the white band on the front ("kqwhite") -> mid grey "livery_stripe_2"
  209-500 (Keiyo): the Keiyo red ("green", on the front band, the bands below and above the windows) -> dark grey "livery_stripe"
  209-3000 (Hachiko and Kawagoe): yellow-green ("hgreen") -> dark grey "livery_stripe", orange ("horange") -> mid grey
    "livery_stripe_2"
  209-1000 (Chuo Line rapid): the orange vermilion ("chuo") -> dark grey "livery_stripe"
  209-2100 (Boso): the yellow ("byellow", on the front band and the bands along the sides) -> dark grey "livery_stripe",
    the blue ("bblue") -> mid grey "livery_stripe_2"
  E131-0, E131-500, E131-600 and E131-200: the deeper band ("e131_thick") -> dark grey "livery_stripe", the thin band
    ("e131_thin") -> mid grey "livery_stripe_2"; the two dot colours on the front ("e131_dot1", "e131_dot2") -> light
    grey "livery_dot" and grey "livery_dot_2"
  E131-800 (Senseki): sky blue ("sky") -> dark grey "livery_stripe", the blue line ("navy") -> mid grey "livery_stripe_2";
    the light blue and darker blue dots on the front ("dotsky", "dotblue") -> light grey "livery_dot" and grey "livery_dot_2",
    as on the other E131 sets
  E131-1000 (Tsurumi): the yellow ("tyellow", the deeper band under the windows and the line along the top of the side)
    -> dark grey "livery_stripe", the sky blue ("tblue", the thin band over it, the line under the top yellow line and
    the frame round the cab front) -> mid grey "livery_stripe_2"; the yellow and brown dots on the front ("tdot",
    "tbrown") -> light grey "livery_dot" and grey "livery_dot_2"
  JR West 223-0 and 223-2500 (Hanwa): the deep blue of the band under the windows ("w223_blue") -> dark grey
    "livery_stripe", the lighter blue above it ("w223_blue2") -> mid grey "livery_stripe_2"; on the 223-0 the three
    steps of the band's fade near the cab ("_f1" to "_f3") -> "livery_stripe_3" to "livery_stripe_5", lighter each step ("_f0", next to the full band, keeps the band's grey)
  JR West 223-2000 (Kyoto and Kobe lines): the brown round the windows ("w223_window") -> dark grey "livery_stripe",
    the beige ("w223_beige") -> mid grey "livery_stripe_2", the brown line ("w223_brown") -> grey "livery_stripe_3",
    the blue line ("w223_blue") -> grey "livery_stripe_4", the white line ("w223_white") -> light grey "livery_stripe_5"
  JR West 223-1000, 223-5000 and 223-5500: the same colours on the same materials as the 223-2000, so the same greys;
    on the 223-5500 the orange lines on the through door and crew doors ("w223_orange") -> grey "livery_stripe_6"
Geometry is left untouched; only the livery materials change. The full colour cars (for previews) come straight
from the generators. The E235 sets are built grey by their own generator (mono option), not by this script.
usage: python base_livery.py SET_DIR [SET_DIR ...]   (each a folder of .glb files; the folder name picks the set)
"""
import json, struct, sys, glob, os

DARK = (48, 48, 48)
MID = (128, 128, 128)
RECOLOUR = {"green": ("livery_stripe", DARK), "sgreen": ("livery_stripe", DARK), "orange": ("livery_stripe_2", MID),
            "ygreen": ("livery_stripe_2", MID), "emerald": ("livery_stripe", DARK)}
# sets whose livery is one colour spread over materials that the other sets use for two colours
E131 = {"e131_thick": ("livery_stripe", DARK), "e131_thin": ("livery_stripe_2", MID),
        "e131_dot1": ("livery_dot", (200, 200, 200)), "e131_dot2": ("livery_dot_2", (110, 110, 110))}
SET_RECOLOUR = {"e131-0": E131, "e131-500": E131, "e131-600": E131, "e131-200": E131,
                "e131-800": {"sky": ("livery_stripe", DARK), "navy": ("livery_stripe_2", MID),
                             "dotsky": ("livery_dot", (200, 200, 200)), "dotblue": ("livery_dot_2", (110, 110, 110))},
                "e231-800": {"sky": ("livery_stripe", DARK), "navy": ("livery_stripe_2", MID)},
                "e257-500": {"blue": ("livery_stripe", DARK), "yellow": ("livery_stripe_2", MID), "leafy": ("livery_stripe_2", MID),
                             "logo": ("livery_stripe_2", MID)},
                "e257-2000": {"blue": ("livery_stripe", DARK), "leafb": ("livery_stripe", DARK)},
                "e233-1000": {"orange": ("livery_stripe", DARK)},
                "e233-5000": {"orange": ("livery_stripe", DARK)},
                "e233-7000": {"orange": ("livery_stripe", DARK)},
                "e233-0": {"orange": ("livery_stripe", DARK)},
                "e217": {"blue": ("livery_stripe", DARK), "cream": ("livery_stripe_2", MID)},
                "e233-8000": {"nyellow": ("livery_stripe", DARK), "norange": ("livery_stripe_2", MID),
                              "nbrown": ("livery_stripe_3", (88, 88, 88)), "nlogo_ray": ("livery_emblem", (170, 170, 170)),
                              "nlogo_green": ("livery_emblem", (170, 170, 170)), "nlogo_sun": ("livery_emblem", (170, 170, 170))}}

SET_RECOLOUR["keikyu-1000"] = {"kqred": ("livery_stripe", DARK), "leaf": ("livery_stripe", DARK), "kqwhite": ("livery_stripe_2", MID)}
SET_RECOLOUR["e233-8500"] = SET_RECOLOUR["e233-8000"]   # N36 wears the E233-8000 Nambu livery
SET_RECOLOUR["209-3000"] = {"hgreen": ("livery_stripe", DARK), "horange": ("livery_stripe_2", MID)}
SET_RECOLOUR["209-1000"] = {"chuo": ("livery_stripe", DARK)}
SET_RECOLOUR["209-2100"] = {"byellow": ("livery_stripe", DARK), "bblue": ("livery_stripe_2", MID)}
SET_RECOLOUR["e131-1000"] = {"tyellow": ("livery_stripe", DARK), "tblue": ("livery_stripe_2", MID),
                             "tdot": ("livery_dot", (200, 200, 200)), "tbrown": ("livery_dot_2", (110, 110, 110))}

HANWA = {"w223_blue": ("livery_stripe", DARK), "w223_blue2": ("livery_stripe_2", MID)}
# 223-0 original band fade (three steps towards the silver body): lighter greys, so the guide still shows the fade
HANWA_ORIG = dict(HANWA, **{"w223_blue_f0": ("livery_stripe", (64, 64, 64)), "w223_blue2_f0": ("livery_stripe_2", (128, 128, 128)),
                            "w223_blue_f1": ("livery_stripe_3", (80, 80, 80)), "w223_blue2_f1": ("livery_stripe_3", (80, 80, 80)),
                            "w223_blue_f2": ("livery_stripe_4", (120, 120, 120)), "w223_blue2_f2": ("livery_stripe_4", (120, 120, 120)),
                            "w223_blue_f3": ("livery_stripe_5", (160, 160, 160)), "w223_blue2_f3": ("livery_stripe_5", (160, 160, 160))})
SET_RECOLOUR["223-0"] = HANWA_ORIG
SET_RECOLOUR["223-2500"] = HANWA
SET_RECOLOUR["223-2000"] = {"w223_window": ("livery_stripe", DARK), "w223_beige": ("livery_stripe_2", MID),
                            "w223_brown": ("livery_stripe_3", (88, 88, 88)), "w223_blue": ("livery_stripe_4", (68, 68, 68)),
                            "w223_white": ("livery_stripe_5", (196, 196, 196))}
for _v in ("223-1000", "223-5000"):     # the same Kobe livery colours as the 223-2000
    SET_RECOLOUR[_v] = SET_RECOLOUR["223-2000"]
SET_RECOLOUR["223-5500"] = dict(SET_RECOLOUR["223-2000"], w223_orange=("livery_stripe_6", (160, 160, 160)))

def lin(v):
    v = v / 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

def convert(path, recolour):
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    rest = b[20 + n:]
    changed = []
    for m in j["materials"]:
        if m["name"] in recolour:
            name, c = recolour[m["name"]]
            changed.append(m["name"])
            m["name"] = name
            m["pbrMetallicRoughness"]["baseColorFactor"] = [lin(x) for x in c] + [1.0]
    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    out = struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + len(rest)) + struct.pack("<I4s", len(js), b"JSON") + js + rest
    open(path, "wb").write(out)
    return changed

if __name__ == "__main__":
    for d in sys.argv[1:]:
        rc = dict(RECOLOUR, **SET_RECOLOUR.get(os.path.basename(os.path.normpath(d)), {}))
        for f in sorted(glob.glob(os.path.join(d, "*.glb"))):
            print(os.path.basename(f), convert(f, rc))
