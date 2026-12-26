"""Writes the map behind the button "Route map": viewer/routes.json, the coast of Japan and every railway line of liveries.json, and
viewer/routes-close.json, which the page fetches once somebody zooms in: the same lines in full detail, and their stations.

    python viewer/make_routes.py <folder of station_database> <japan.topojson>

- Lines: https://github.com/Seo-4d696b75/station_database (CC BY-SA 4.0), whose tracks come from the National Land Numerical Information of Japan (MLIT)
- Coast and prefectures: https://github.com/dataofjapan/land, from the Global Map Japan (GSI)

Needs shapely. Coordinates are in 1/10000 degree, each point as its distance from the one before.
"""
import csv, json, os, re, sys
from shapely.geometry import LineString, MultiLineString, box, shape
from shapely.ops import linemerge, unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
BASE, LAND = sys.argv[1:3]
ALL = (120, 20, 150, 50)

# Lines whose name there differs, or that are made of several: codes of station_database, each alone or with the part of it that counts (west, south, east, north)
CODES = {
    'chuo-sobu': [11313], 'chuo-rapid': [11312], 'chuo-main': [11311, 11411], 'joban': [11320, 11229, 11230], 'joban-rapid': [11320], 'joban-local': [(11320, (139.82, 35, 141, 36))],
    'tozai': [('東京メトロ東西線')], 'kashima': [('JR鹿島線')], 'sobu-rapid': [(11314, (139, 35, 140.12, 36))], 'tokaido': [11301], 'utsunomiya': [('JR東北本線(宇都宮線)')],
    'hachiko': [('JR八高線(八王子～高麗川)'), ('JR八高線(高麗川～高崎)')], 'shinetsu': [('JR信越本線(篠ノ井～長野)')], 'nikko': [('JR日光線')], 'yamanote': [('JR山手線')], 'yokohama': [('JR横浜線')],
    'rinkai': [99337], 'sotetsu': [29001, 29003], 'sanin': [11614, 11615, 11616, 11701, 11702], 'sanyo': [11608, 11609, 11610, 11611, 11612], 'hanwa': [('JR阪和線(天王寺～和歌山)')],
    'kisei': [11639], 'jr-kyoto': [11602], 'jr-kobe': [11603, 11608], 'biwako': [11601], 'hokuriku': [11415], 'seto-ohashi': [('JR本四備讃線(瀬戸大橋線)')], 'fukuchiyama': [11629, 11630],
    'airport-line': [('福岡市地下鉄空港線'), ('福岡市地下鉄箱崎線')], 'chikuhi-line': [('JR筑肥線(姪浜～西唐津)')], 'toyamako-line': [('富山地鉄富山港線')], 'joetsu-shinkansen': [('上越新幹線')],
    'yamagata-shinkansen': [(1004, (139, 35, 141.2, 37.756)), 11216], 'akita-shinkansen': [(1004, (139, 35, 141.3, 39.703)), 11211, (11202, (140, 39.45, 140.5, 39.72))], 'kyushu-shinkansen': [('九州新幹線')],
    'hankyu-kyoto-line': [34003], 'hankyu-kobe-line': [34001], 'seishin-yamate-line': [99645, ('神戸市営地下鉄山手線')], 'kaigan-line': [('神戸市営地下鉄海岸線(夢かもめ)')], 'port-liner': [99648], 'rokko-liner': [99649],
    'tozai-line': [('京都市営地下鉄東西線')], 'chuo-line': [('OsakaMetro中央線')], 'osaka-monorail-main-line': [99626, 99627], 'nankai-main-line': [('南海本線'), ('南海空港線'), 32007],
    'meijo-line': [('名古屋市営地下鉄名城線'), 99515], 'namboku-line': [('東京メトロ南北線')], 'toho-line': [('札幌市営地下鉄東豊線')], 'keio-line': [('京王京王線')], 'shinjuku-line': [('都営新宿線')],
    'ikegami-line': [26005, 26006], 'yurakucho-line': [('東京メトロ有楽町線'), 28010], 'mita-line': [('都営三田線')], 'chiba-monorail-line-1': [99331, 99332], 'keisei-main-line': [23001, 23006, 99340],
    'hokuso-line': [99340], 'narita-sky-access-line': [23006], 'keisei-main-line-2': [23001, 23006], 'tokyo-monorail-haneda-airport-line': [99336], 'saitama-rapid-railway-line': [99307],
    'seibu-kokubunji-line': [('西武国分寺線'), 22002], 'enoden-line': [99320], 'shonan-monorail-enoshima-line': [99326], 'sotetsu-tokyu-through-line': [29003, 26009], 'sotetsu-main-line': [29001, 29002],
    'tobu-skytree-line': [(21002, (139, 35, 140, 35.98))], 'tobu-nikko-line': [('東武日光線')], 'yokohama-green-line': [('横浜市営地下鉄グリーンライン')], 'yokohama-blue-line': [('横浜市営地下鉄ブルーライン')],
    'tobu-noda-line': [21004], 'linimo': [('東部丘陵線(リニモ)')],
}
# What a train covers of a line that runs on without it, or the line of that name in another city
WEST_TOKAIDO = [(11503, ALL), 11502]
TRAINS = {
    **{t: {'tokaido': WEST_TOKAIDO, 'sanyo': [(11609, (134.36, 34, 134.99, 35))], 'jr-kobe': [11603, 11608]} for t in ('223-1000', '223-2000')},
    'osa-jr-223-kansai': {'tokaido': [11601, 11602, 11603]},
    'jp-jnr-153-express': {'tokaido': [11301, 11501, 11502, 11503, 11601, 11602]},
    '223-5500': {'sanin': [(11614, (135, 35, 136, 35.2)), (11615, (134.8, 35, 136, 36))], 'fukuchiyama': [11630]},
    '223-5000': {'yosan': [(('JR予讃線'), (133.86, 34, 135, 35))], 'uno': [(('JR宇野線'), (133, 34.565, 134, 35))]},
    'jnr-381': {'sanyo': [(11610, (133.76, 34, 134, 35))], 'sanin': [(11701, (132.75, 35, 134, 36)), (11616, (133.35, 35, 133.42, 36))]},
    '223-0': {'kisei': [(11639, (135, 33.7, 135.6, 35))]}, '223-2500': {'kisei': [(11639, (135, 33.7, 135.6, 35))]},
    'e231-0': {'joban': [11320]}, 'e531': {'joban': [11320, 11229]},
    'e259': {'yokosuka': [(11308, (139, 35.352, 140, 36))]},
    'e131-200': {'chuo-main': [(11311, (137.9, 35.8, 138.4, 37)), 11411]},
    'e131-600': {'utsunomiya': [(('JR東北本線(宇都宮線)'), (139, 36.31, 141, 38))]},
    '209-3000': {'hachiko': [('JR八高線(八王子～高麗川)')]}, 'tyo-209-suburban': {'hachiko': [('JR八高線(八王子～高麗川)')]},
    **{t: {'uchibo': [(('JR内房線'), (139.9, 35.336, 141, 36))], 'sotobo': [(('JR外房線'), (139, 35.373, 141, 36))]} for t in ('e217', 'e235-1000')},
    'sen-1000-namboku': {'namboku-line': [('仙台市営地下鉄南北線')]}, 'sen-3000-namboku': {'namboku-line': [('仙台市営地下鉄南北線')]},
    'spk-sapporo-5000-subway': {'namboku-line': [('札幌市営地下鉄南北線')]},
}
COLOURS = {'tokaido-shinkansen': '#0072bc', 'sanyo-shinkansen': '#0072bc', 'ako': '#f5b200', 'narita': '#00b261', 'joban': '#3333ff', 'hokuriku': '#0072bc', 'sanyo': '#0072bc', 'kisei': '#00b1c2', 'yamagata-shinkansen': '#ee7b1a', 'akita-shinkansen': '#d6004a', 'chuo-shinkansen': '#0068b7', 'sotetsu': '#2288cc'}
# Under construction, so in no list of tracks: straight from one planned station to the next
MAGLEV = [(139.739, 35.629), (139.345, 35.595), (138.565, 35.605), (137.853, 35.523), (137.454, 35.503), (136.882, 35.171)]

rows = list(csv.DictReader(open(f'{BASE}/out/main/line.csv', encoding='utf-8')))
by_code, by_name = {int(r['code']): r for r in rows}, {r['name']: r for r in rows}

with open(f'{BASE}/out/main/station.csv', encoding='utf-8') as f: places = {r['code']: r for r in csv.DictReader(f) if r['closed'] == '0'}
on_line = {}
with open(f'{BASE}/out/main/register.csv', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        if r['station_code'] in places: on_line.setdefault(r['line_code'], []).append(r['station_code'])

# Station names in Latin letters, the way the signs on the platforms spell them, without the strokes over long vowels
KANA = dict(zip('あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをがぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽゔ',
    'a i u e o ka ki ku ke ko sa shi su se so ta chi tsu te to na ni nu ne no ha hi fu he ho ma mi mu me mo ya yu yo ra ri ru re ro wa o ga gi gu ge go za ji zu ze zo da ji zu de do ba bi bu be bo pa pi pu pe po vu'.split()))
SMALL = {'ゃ': 'ya', 'ゅ': 'yu', 'ょ': 'yo', 'ぁ': 'a', 'ぃ': 'i', 'ぅ': 'u', 'ぇ': 'e', 'ぉ': 'o'}
FIRST = {'新': 'しん', '東': 'ひがし', '西': 'にし', '南': 'みなみ', '北': 'きた', '武蔵': 'むさし', '相模': 'さがみ', '京王': 'けいおう', '京成': 'けいせい', '京急': 'けいきゅう', '小田急': 'おだきゅう', '西武': 'せいぶ', '東武': 'とうぶ', '湘南': 'しょうなん', '千葉': 'ちば', '上総': 'かずさ', '下総': 'しもうさ', '安房': 'あわ', '伊豆': 'いず', '近江': 'おうみ', '播磨': 'はりま', '備前': 'びぜん', '出雲': 'いずも'}
TOGETHER = {'新富町', '新発田', '新宿三丁目', '新宿御苑前', '新宿西口', '東京テレポート', '千葉寺', '南蛇井'} # not made of two parts

ENGLISH = {'越谷レイクタウン': 'Koshigaya-Laketown', '高輪ゲートウェイ': 'Takanawa Gateway', 'Jヴィレッジ': 'J-Village', '行川アイランド': 'Namegawa Island', '空港第２ビル': 'Narita Airport Terminal 2-3', '成田空港': 'Narita Airport Terminal 1',
    '鹿島サッカースタジアム': 'Kashima Soccer Stadium', '東京テレポート': 'Tokyo Teleport', '天王洲アイル': 'Tennozu Isle', '品川シーサイド': 'Shinagawa Seaside', '読売ランド前': 'Yomiuri-Land-mae', '小田急多摩センター': 'Odakyu-Tama-Center',
    '羽田空港第３ターミナル': 'Haneda Airport Terminal 3', '羽田空港第１・第２ターミナル': 'Haneda Airport Terminal 1-2', 'ＹＲＰ野比': 'YRP Nobi', '逗子・葉山': 'Zushi-Hayama', 'りんくうタウン': 'Rinku Town', '広川ビーチ': 'Hirokawa Beach', 'JR総持寺': 'JR-Sojiji',
    'オークスカナルパークホテル富山前': 'Oaks Canal Park Hotel Toyama-mae', 'インテック本社前': 'Intec Honsha-mae', 'ハーバーランド': 'Harborland', '旧居留地・大丸前': 'Kyukyoryuchi-Daimaru-mae', '三宮・花時計前': 'Sannomiya-Hanadokei-mae', '貿易センター': 'Boeki Center',
    'ポートターミナル': 'Port Terminal', '医療センター': 'Iryo Center', '計算科学センター': 'Keisan Kagaku Center', 'アイランド北口': 'Island Kitaguchi', 'アイランドセンター': 'Island Center', 'マリンパーク': 'Marine Park', 'コスモスクエア': 'Cosmosquare',
    'ドーム前千代崎': 'Dome-mae Chiyozaki', '大阪ビジネスパーク': 'Osaka Business Park', 'トレードセンター前': 'Trade Center-mae', 'ポートタウン西': 'Port Town-nishi', 'ポートタウン東': 'Port Town-higashi', 'フェリーターミナル': 'Ferry Terminal',
    'ナゴヤドーム前矢田': 'Nagoya Dome-mae Yada', '総合リハビリセンター': 'Sogo Rihabiri Center', '国際センター': 'Kokusai Center', '愛・地球博記念公園': 'Ai-Chikyuhaku Kinen Koen', 'たまプラーザ': 'Tama-Plaza', '南町田グランベリーパーク': 'Minami-machida Grandberry Park',
    '虎ノ門ヒルズ': 'Toranomon Hills', 'スポーツセンター': 'Sports Center', '千葉ニュータウン中央': 'Chiba New Town Chuo', '流通センター': 'Ryutsu Center', '羽田空港第１ターミナル': 'Haneda Airport Terminal 1', '羽田空港第２ターミナル': 'Haneda Airport Terminal 2',
    'とうきょうスカイツリー': 'Tokyo Skytree', '流山セントラルパーク': 'Nagareyama-centralpark', '柏の葉キャンパス': 'Kashiwanoha-campus', 'センター南': 'Center Minami', 'センター北': 'Center Kita', '東京国際クルーズターミナル': 'Tokyo International Cruise Terminal',
    'テレコムセンター': 'Telecom Center', '東京ビッグサイト': 'Tokyo Big Sight', '有明テニスの森': 'Ariake-tennis-no-mori', '地区センター': 'Chiku Center', '新大阪': 'Shin-Osaka', '聖マリア病院前': 'Seimaria-byoin-mae'}

def latin(kana):
    kana = ''.join(chr(ord(c) - 96) if 'ァ' <= c <= 'ヶ' else c for c in kana)
    out, i = '', 0
    while i < len(kana):
        c, after = kana[i], kana[i + 1:i + 2]
        if c == 'っ':
            nxt = KANA.get(after, ''); out += 't' if nxt.startswith('ch') else nxt[:1]
        elif c == 'ん': out += 'm' if KANA.get(after, '')[:1] in ('b', 'm', 'p') and after else 'n'
        elif after in SMALL:
            base, small = KANA.get(c, ''), SMALL[after]
            out += base[:-1] + (small[1:] if base in ('shi', 'chi', 'ji') else small) if base.endswith('i') and small[0] == 'y' else base[:-1] + small
            i += 1
        else: out += KANA.get(c, '' if c == 'ー' else c)
        i += 1
    return re.sub('oo|ou', 'o', out).replace('uu', 'u')

def spell(name, kana):
    name, kana = re.sub(r'[(（〈<].*', '', name).strip(), re.sub(r'[(（〈<].*', '', kana).strip()
    if name in ENGLISH: return ENGLISH[name]
    tail = ''
    for jp, k, en in (('空港', 'くうこう', ' Airport'), ('公園', 'こうえん', '-koen'), ('大学', 'だいがく', '-daigaku'), ('温泉', 'おんせん', '-onsen'), ('競馬場', 'けいばじょう', '-keibajo')):
        if name.endswith(jp) and kana.endswith(k) and len(name) > len(jp): name, kana, tail = name[:-len(jp)], kana[:-len(k)], en
    head = ''
    for jp in sorted(FIRST, key=len, reverse=True):
        if name.startswith(jp) and kana.startswith(FIRST[jp]) and len(name) - len(jp) >= 2 and name not in TOGETHER:
            head, kana = latin(FIRST[jp]).capitalize() + '-', kana[len(FIRST[jp]):]; break
    return head + latin(kana).capitalize() + tail

def track(code):
    with open(f'{BASE}/out/main/polyline/{code}.json', encoding='utf-8') as f: g = json.load(f)
    return unary_union([shape(x['geometry']) for x in g['features']])

def lay(parts):
    found, colour, stops = [], None, []
    for part in parts:
        which, area = part if isinstance(part, tuple) else (part, ALL)
        row = by_code[which] if isinstance(which, int) else by_name[which]
        if row['color'] != 'NULL': colour = colour or row['color'].lower()
        found.append(track(row['code']).intersection(box(*area)))
        stops += [s for s in on_line.get(row['code'], []) if area[0] <= float(places[s]['lng']) <= area[2] and area[1] <= float(places[s]['lat']) <= area[3]]
    return unary_union(found), colour, list(dict.fromkeys(stops))

def pack(points):
    out, last = [], (0, 0)
    for p in points:
        p = (round(p[0] * 1e4), round(p[1] * 1e4))
        if out and p == last: continue
        out += [p[0] - last[0], p[1] - last[1]]; last = p
    return out

def strokes(g, close=False):
    if g.geom_type != 'LineString': g = linemerge([x for x in g.geoms if x.geom_type == 'LineString'])
    w, s, e, n = g.bounds
    g = g.simplify(0.00025 if close else min(0.004, max(0.0002, max(e - w, n - s) / 900)))
    return [pack(x.coords) for x in (g.geoms if hasattr(g, 'geoms') else [g])]

with open(f'{HERE}/liveries.json', encoding='utf-8') as f: names = json.load(f)['lines']
lines, close = {}, {'stations': [], 'lines': {}, 'trains': {}}
numbers = {}
def number(code): # of a station in the list
    if code not in numbers:
        s = places[code]; numbers[code] = len(numbers)
        close['stations'].append([round(float(s['lng']) * 1e4), round(float(s['lat']) * 1e4), re.sub(r'[(（〈<].*', '', s['original_name']), spell(s['original_name'], s['name_kana'])])
    return numbers[code]

for key, words in names.items():
    if key == 'chuo-shinkansen': lines[key] = [COLOURS[key], [pack(MAGLEV)], 1]; continue
    parts = CODES.get(key)
    if not parts:
        japanese = [w for w in words if not w.isascii()]
        parts = [n for w in japanese for n in (w, f'JR{w}', *(r['name'] for r in rows if r['name'].endswith(w))) if n in by_name][:1]
        if not parts: sys.exit(f'{key} {words}: no such line')
    g, colour, stops = lay(parts)
    close['lines'][key] = [strokes(g, True), [number(s) for s in stops]]
    lines[key] = [COLOURS.get(key, colour or '#6f7f8f'), strokes(g)]
trains = {}
for t, own in TRAINS.items():
    for key, parts in own.items():
        g, colour, stops = lay(parts)
        trains.setdefault(t, {})[key] = strokes(g)
        close['trains'].setdefault(t, {})[key] = [strokes(g, True), [number(s) for s in stops]]

topo = json.load(open(LAND, encoding='utf-8'))
(sx, sy), (tx, ty) = topo['transform']['scale'], topo['transform']['translate']
arcs = []
for a in topo['arcs']:
    x = y = 0; out = []
    for dx, dy in a: x += dx; y += dy; out.append((x * sx + tx, y * sy + ty))
    arcs.append(out)
use = {}
for g in topo['objects']['japan']['geometries']:
    for poly in ([g['arcs']] if g['type'] == 'Polygon' else g['arcs']):
        for ring in poly:
            for i in ring: use[i if i >= 0 else ~i] = use.get(i if i >= 0 else ~i, 0) + 1
from shapely.geometry import Polygon
from shapely.ops import polygonize
coast = [LineString(arcs[i]) for i, n in use.items() if n == 1 and len(arcs[i]) > 1]
land = [Polygon(p.exterior) for p in polygonize(unary_union(coast))]
land = [p for p in land if p.area > 0.0006]
borders = linemerge([LineString(arcs[i]).simplify(0.004) for i, n in use.items() if n > 1 and len(arcs[i]) > 1])
data = {'land': [pack(p.simplify(0.0022).exterior.coords) for p in land], 'borders': [pack(x.coords) for x in borders.geoms], 'lines': lines, 'trains': trains}
with open(f'{HERE}/routes.json', 'w', encoding='utf-8', newline='\n') as f: json.dump(data, f, separators=(',', ':'))
with open(f'{HERE}/routes-close.json', 'w', encoding='utf-8', newline='\n') as f: json.dump(close, f, separators=(',', ':'), ensure_ascii=False)
print(f"routes-close.json: {len(numbers)} stations, {os.path.getsize(f'{HERE}/routes-close.json') / 1e3:.0f} kB")
print(f"routes.json: {len(lines)} lines, {os.path.getsize(f'{HERE}/routes.json') / 1e3:.0f} kB; land {len(json.dumps(data['land'])) / 1e3:.0f}, borders {len(json.dumps(data['borders'])) / 1e3:.0f}, lines {len(json.dumps(lines)) / 1e3:.0f}")
for k, (c, p, *_) in lines.items():
    if len(p) > 14: print('  many pieces:', k, len(p))
