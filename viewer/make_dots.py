"""Writes dots.js, the letters of the station board as dots.

    python viewer/make_dots.py path/to/DotGothic16-Regular.ttf

Needs Pillow. Run it when signs.js, the Japanese names in liveries.json or the places in couples.json get a character they did not have before. Japanese comes from
DotGothic16 (see lib/dotgothic16), 16 dots square. Capitals, digits and signs are drawn here, 7 dots wide and 15 tall, as on the boards of
Japanese stations: a plain 0, a 1 without a foot.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
E, S = "#.....#", "..###.."  # both sides of a round letter, and its top or bottom
R = ".#...#."
# A row of dots, or (row, how many times). Each letter has 15 rows.
LATIN = {
    "0": [S, R, (E, 11), R, S],
    "1": [("...#...", 2), ".###...", ("...#...", 12)],
    "2": [S, R, (E, 2), ("......#", 2), (".....#.", 2), "....#..", "...#...", "..#....", ".#.....", ".#.....", "#......", "#######"],
    "3": [S, R, (E, 2), ("......#", 2), ".....#.", S, ".....#.", ("......#", 2), (E, 2), R, S],
    "4": [".....#.", ("....##.", 2), ("...#.#.", 2), ("..#..#.", 2), (".#...#.", 2), "#....#.", "#######", (".....#.", 4)],
    "5": ["#######", ("#......", 4), "#.###..", "##...#.", E, ("......#", 3), (E, 2), R, S],
    "6": [S, R, E, ("#......", 3), "#.###..", "##...#.", (E, 5), R, S],
    "7": ["#######", ("......#", 2), (".....#.", 3), ("....#..", 3), ("...#...", 6)],
    "8": [S, R, (E, 4), R, S, R, (E, 4), R, S],
    "9": [S, R, (E, 5), ".#...##", "..###.#", ("......#", 3), E, R, S],
    "A": [("...#...", 2), ("..#.#..", 3), (R, 4), ".#####.", (E, 5)],
    "B": ["#####..", "#....#.", (E, 4), "#....#.", "#####..", "#....#.", (E, 4), "#....#.", "#####.."],
    "C": [S, R, (E, 2), ("#......", 7), (E, 2), R, S],
    "D": ["#####..", "#....#.", (E, 11), "#....#.", "#####.."],
    "E": ["#######", ("#......", 6), "######.", ("#......", 6), "#######"],
    "F": ["#######", ("#......", 6), "######.", ("#......", 7)],
    "G": [S, R, (E, 2), ("#......", 4), "#...###", (E, 4), R, S],
    "H": [(E, 7), "#######", (E, 7)],
    "I": [S, ("...#...", 13), S],
    "J": [("......#", 11), (E, 2), R, S],
    "K": [E, ("#....#.", 2), "#...#..", ("#..#...", 2), "#.#....", "##.....", "#.#....", ("#..#...", 2), "#...#..", ("#....#.", 2), E],
    "L": [("#......", 14), "#######"],
    "M": [(E, 2), ("##...##", 2), ("#.#.#.#", 2), ("#..#..#", 2), (E, 7)],
    "N": [(E, 2), ("##....#", 2), ("#.#...#", 2), ("#..#..#", 3), ("#...#.#", 2), ("#....##", 2), (E, 2)],
    "O": [".#####.", (E, 13), ".#####."],
    "P": ["#####..", "#....#.", (E, 5), "#....#.", "#####..", ("#......", 6)],
    "Q": [".#####.", (E, 10), "#..#..#", "#...#.#", "#....#.", ".####.#"],
    "R": ["#####..", "#....#.", (E, 5), "#....#.", "#####..", "#..#...", ("#...#..", 2), ("#....#.", 2), E],
    "S": [S, R, (E, 2), ("#......", 2), ".#.....", S, ".....#.", ("......#", 2), (E, 2), R, S],
    "T": ["#######", ("...#...", 14)],
    "U": [(E, 13), R, S],
    "V": [(E, 5), (R, 5), ("..#.#..", 3), ("...#...", 2)],
    "W": [(E, 6), ("#..#..#", 4), ("#.#.#.#", 2), (R, 3)],
    "X": [(E, 3), (R, 2), ("..#.#..", 2), "...#...", ("..#.#..", 2), (R, 2), (E, 3)],
    "Y": [(E, 3), (R, 3), ("..#.#..", 2), ("...#...", 7)],
    "Z": ["#######", "......#", (".....#.", 2), ("....#..", 2), ("...#...", 3), ("..#....", 2), (".#.....", 2), "#......", "#######"],
    "m": [(".......", 6), "###.##.", ("#..#..#", 8)],
    " ": [(".......", 15)],
    "-": [(".......", 7), ".#####.", (".......", 7)],
    "+": [(".......", 4), ("...#...", 3), "#######", ("...#...", 3), (".......", 4)],
    "/": [("......#", 2), (".....#.", 3), ("....#..", 2), "...#...", ("..#....", 2), (".#.....", 3), ("#......", 2)],
    ".": [(".......", 13), ("..##...", 2)],
    ",": [(".......", 11), ("..##...", 2), "...#...", "..#...."],
    ":": [(".......", 3), ("..##...", 2), (".......", 5), ("..##...", 2), (".......", 3)],
    "(": ["....##.", "...#...", ("..#....", 11), "...#...", "....##."],
    ")": [".##....", "...#...", ("....#..", 11), "...#...", ".##...."],
    "'": [("...#...", 3), (".......", 12)],
    "&": [".###...", ("#...#..", 3), ".#.#...", "..#....", ".#.#...", "#...#.#", ("#....#.", 5), "#...#.#", ".###..."],
}

out = {}
for ch, shape in LATIN.items():
    r = [x for part in shape for x in ([part] if isinstance(part, str) else [part[0]] * part[1])]
    assert len(r) == 15 and {len(x) for x in r} == {7}, (ch, len(r))
    out[ch] = "".join("%02x" % int(x.replace("#", "1").replace(".", "0") + "0", 2) for x in r + ["......."])

text = open(os.path.join(HERE, "signs.js"), encoding="utf-8").read() + "".join(n for names in json.load(open(os.path.join(HERE, "liveries.json"), encoding="utf-8"))["lines"].values() for n in names)
text += "".join(p["to"][0] for p in json.load(open(os.path.join(HERE, "couples.json"), encoding="utf-8")) if p.get("to"))
# Characters that the font does not have, put together from the left 6 dots of one and the right 10 of another
MADE = {"仮": "住阪"}
font = ImageFont.truetype(sys.argv[1], 16)
for ch in sorted({c for c in text if ord(c) > 0x2fff or c == "・"} | {p for parts in MADE.values() for p in parts}):
    im = Image.new("L", (20, 24))
    ImageDraw.Draw(im).text((0, 0), ch, fill=255, font=font)
    box = im.point(lambda v: 255 * (v > 127)).getbbox()
    assert box and box[0] >= 0 and box[2] <= 16 and box[1] >= 5 and box[3] <= 21, (ch, box)
    out[ch] = "".join("%04x" % sum((im.getpixel((x, y)) > 127) << (15 - x) for x in range(16)) for y in range(5, 21))
for ch, (left, right) in MADE.items():
    out[ch] = "".join("%04x" % (int(out[left][i:i + 4], 16) & 0xfc00 | int(out[right][i:i + 4], 16) & 0x03ff) for i in range(0, 64, 4))
with open(os.path.join(HERE, "dots.js"), "w", encoding="utf-8", newline="\n") as f:
    f.write("// Written by make_dots.py: 16 rows of dots for each character, as hex digits, 8 or 16 dots wide.\n")
    f.write("// The Japanese ones come from DotGothic16, under the SIL Open Font License, see lib/dotgothic16/OFL.txt\n")
    f.write("export const DOTS = {\n" + "".join(f"  {json.dumps(c, ensure_ascii=False)}: '{h}',\n" for c, h in out.items()) + "};\n")
print(len(out), "characters")
