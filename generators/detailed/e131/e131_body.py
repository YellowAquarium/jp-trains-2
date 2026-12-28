"""Sizes of the two E131 bodies: "wide" (2.95 m, all sets but the -1000) and "narrow" (2.778 m with upright sides, for the Tsurumi line). A set's own script picks one
before it loads e131_lowpoly:    import e131_body; e131_body.pick = "narrow"
section: half of the body's section (y, z), eight points up to the end of the upright wall, then round to the roof; xp: wall behind the cab; ce: end of a cab car, cab: its length in the formation;
crew: middle, half width and jamb of the crew door; jamb, corner: of the passenger doors and of their windows; cabwin, crewwin: windows as (x0, x1, z0, z1); win: heights of the side windows; bar: where the upright in a wide window stands, as a part of its width from the left;
wins: windows between the doorways as (x0, x1); disp: middle of the side display; plates: small plates in the upper band; pods: cameras on the roof edge; pod_gap: half width of the gap in the band there;
strip: gutters on the roof; under: boxes under the floor (from, to, height of the bottom, material)"""
pick = "wide"
Z = (.909, 1.08, 1.178, 1.30, 1.433, 1.495, 1.55)
WIDE = dict(section=list(zip((1.347, 1.389, 1.410, 1.434, 1.461, 1.471, 1.475), Z)) + [(1.475, 3.20), (1.462, 3.275), (1.437, 3.335), (1.395, 3.387), (1.325, 3.427), (1.20, 3.470), (1.0, 3.517), (.70, 3.564), (.35, 3.591), (0.0, 3.600)],
    kit={}, ce=19.50, cab=19.75, crew=(1.724, .313, .067), xp=2.15, jamb=.067, cabwin=(.43, 1.21, 2.08, 2.70), crewwin=(1.525, 1.925, 2.03, 2.83), win=(1.865, 2.868), bar=.37, cab_doors=[3.727, 7.32, 12.26, 17.20], doors=[2.59, 7.53, 12.47, 17.41],
    cab_wins=[[], [(5.142, 5.895)], [(8.72, 10.77)], [(13.69, 15.69)], [(18.64, 19.36)]], wins=[[(.42, 1.15)], [(4.035, 6.085)], [(8.975, 11.025)], [(13.915, 15.965)], [(18.85, 19.58)]],
    ac=dict(cab=(8.50, 12.62), mid=(7.13, 11.25)), disp=(9.745, 10.03), plates=((5.51, 14.66), (5.08, 14.97)), pods=((1.89, 19.24), (.55, 19.45)), pod_gap=0., strip=((10.65, 13.65), (6.10, 9.10)), bogies=((2.89, 16.60), (3.1, 16.9)),
    under={"Tc": [(4.63, 5.17, .20, "equip2"), (5.26, 5.46, .57, "equip2"), (5.52, 7.20, .175, "equip"), (7.33, 8.80, .22, "equip2"), (9.11, 9.67, .26, "equip"), (9.67, 10.10, .24, "equip2"), (10.22, 11.41, .28, "equip"), (11.63, 13.13, "tank"), (13.43, 14.22, .24, "equip"), (14.22, 14.54, .35, "equip2")],
           "Mc": [(4.65, 5.35, .28, "equip"), (5.35, 5.54, .59, "equip2"), (5.72, 7.17, .22, "equip"), (7.17, 7.70, .33, "equip2"), (7.70, 8.54, .20, "equip2"), (8.54, 9.17, .33, "equip"), (9.17, 10.35, .28, "equip"), (10.46, 11.09, .28, "equip2"), (11.89, 12.74, .28, "equip2"), (12.87, 14.37, .26, "equip"), (14.59, 15.02, .26, "equip2")],
           "M": [(5.11, 5.36, .45, "equip2"), (5.36, 7.55, .30, "equip"), (7.66, 9.02, "tank"), (9.02, 9.90, .26, "equip2"), (9.90, 11.70, .33, "equip"), (11.80, 12.34, .30, "equip2"), (14.87, 15.28, .30, "equip2")],
           "T": [(4.95, 5.55, .30, "equip2"), (5.95, 7.35, .26, "equip"), (8.65, 9.95, "tank"), (11.45, 12.55, .28, "equip2")]})
S, LIN = 1.389, 1.31; _ceil = [(LIN, 2.965), (1.15, 3.22), (.80, 3.34), (0.0, 3.40)]
NARROW = dict(section=[(S, z) for z in Z] + [(S, 3.17), (1.377, 3.245), (1.352, 3.310), (1.312, 3.372), (1.243, 3.437), (1.137, 3.492), (.958, 3.540), (.690, 3.577), (.394, 3.595), (0.0, 3.600)],
    kit=dict(FLAT=S, LIN=LIN, CEIL=_ceil, XSECT=[(-LIN, 1.13), (LIN, 1.13), *_ceil, *((-y, z) for y, z in _ceil[2::-1])]), ce=19.55, cab=19.80, crew=(1.726, .318, .040), xp=2.15, jamb=.040, cabwin=(.41, 1.23, 2.06, 2.68), crewwin=(1.53, 1.895, 2.05, 2.78), win=(1.885, 2.845), bar=.315,
    cab_doors=[3.719, 7.383, 12.195, 17.006], doors=[2.777, 7.594, 12.406, 17.223], cab_wins=[[], [(5.185, 5.923)], [(8.837, 10.735)], [(13.655, 15.547)], [(18.440, 19.150)]], wins=[[(.605, 1.317)], [(4.234, 6.133)], [(9.050, 10.945)], [(13.865, 15.765)], [(18.683, 19.395)]],
    ac=dict(cab=(8.55, 12.64), mid=(7.15, 11.24)), disp=(9.795, 10.0), plates=((5.553, 14.604), (5.18, 14.86)), pods=((1.84, 18.96), (.82, 19.18)), pod_gap=.113, strip=((10.70, 13.70), (6.10, 9.10)), bogies=((2.907, 16.667), (3.1, 16.9)),
    under={"Tc": [(4.78, 5.32, .20, "equip2"), (5.78, 7.20, .19, "equip"), (7.55, 8.66, .24, "equip2"), (9.32, 10.17, .26, "equip"), (10.28, 11.51, .24, "equip"), (11.71, 12.48, "tank"), (12.48, 13.10, .30, "equip2"), (13.48, 14.20, .22, "equip")],
           "Mc": [(4.70, 5.06, .30, "equip2"), (5.79, 6.37, .22, "equip2"), (7.21, 7.97, .19, "equip"), (8.07, 9.26, .19, "equip2"), (9.26, 10.00, .19, "equip"), (10.02, 11.05, .20, "equip2"), (11.91, 12.81, .22, "equip"), (12.81, 14.37, .20, "equip2"), (14.60, 15.02, .26, "equip2")],
           "M": [(5.31, 7.59, .20, "equip"), (7.77, 8.16, .30, "equip2"), (8.34, 9.13, .26, "equip2"), (9.18, 10.67, .22, "equip"), (11.47, 12.36, .20, "equip2"), (12.78, 13.28, .22, "equip2"), (14.45, 14.75, .55, "equip2")]})
now = lambda: dict(wide=WIDE, narrow=NARROW)[pick]
