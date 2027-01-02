// The words on the station sign over the picture: the strip with the line and the train, and the rows of lights under it.
// Everything comes from trains.json and liveries.json, besides the tables here. No drawing: that is board.js.

/** One end of each railway line, [Japanese, English], for the announcement. Loop lines, and names that several cities share, have none. */
const ENDS = {
  keiyo: ['蘇我', 'Soga'], musashino: ['府中本町', 'Fuchuhommachi'], 'keihin-tohoku': ['大宮', 'Omiya'], negishi: ['大船', 'Ofuna'],
  'chuo-sobu': ['三鷹', 'Mitaka'], 'chuo-rapid': ['高尾', 'Takao'], 'chuo-main': ['塩尻', 'Shiojiri'], ome: ['奥多摩', 'Okutama'],
  'joban-local': ['取手', 'Toride'], joban: ['上野', 'Ueno'], 'joban-rapid': ['取手', 'Toride'], chiyoda: ['代々木上原', 'Yoyogi-Uehara'],
  tozai: ['西船橋', 'Nishi-Funabashi'], uchibo: ['安房鴨川', 'Awa-Kamogawa'], sotobo: ['安房鴨川', 'Awa-Kamogawa'], 'sobu-main': ['銚子', 'Choshi'],
  'sobu-rapid': ['千葉', 'Chiba'], yokosuka: ['久里浜', 'Kurihama'], tokaido: ['熱海', 'Atami'], utsunomiya: ['黒磯', 'Kuroiso'],
  takasaki: ['高崎', 'Takasaki'], hachiko: ['八王子', 'Hachioji'], sagami: ['橋本', 'Hashimoto'], nikko: ['日光', 'Nikko'],
  senseki: ['石巻', 'Ishinomaki'], tsurumi: ['扇町', 'Ogimachi'], yokohama: ['八王子', 'Hachioji'], saikyo: ['大宮', 'Omiya'],
  nambu: ['立川', 'Tachikawa'], odawara: ['小田原', 'Odawara'], keikyu: ['浦賀', 'Uraga'], hanwa: ['和歌山', 'Wakayama'],
  'jr-kobe': ['姫路', 'Himeji'], fukuchiyama: ['福知山', 'Fukuchiyama'],
  'tokaido-shinkansen': ['新大阪', 'Shin-Osaka'], 'sanyo-shinkansen': ['博多', 'Hakata'], 'tohoku-shinkansen': ['新青森', 'Shin-Aomori'],
  'joetsu-shinkansen': ['新潟', 'Niigata'], 'yamagata-shinkansen': ['新庄', 'Shinjo'], 'kyushu-shinkansen': ['鹿児島中央', 'Kagoshima-Chuo'],
  'hokkaido-shinkansen': ['新函館北斗', 'Shin-Hakodate-Hokuto'], 'akita-shinkansen': ['秋田', 'Akita'], 'hokuriku-shinkansen': ['敦賀', 'Tsuruga'],
  'nishi-kyushu-shinkansen': ['長崎', 'Nagasaki'],
  'airport-line': ['福岡空港', 'Fukuoka Airport'], 'nanakuma-line': ['博多', 'Hakata'], 'chikuhi-line': ['唐津', 'Karatsu'],
  'tenjin-omuta-line': ['大牟田', 'Omuta'], 'astram-line': ['広域公園前', 'Koiki-koen-mae'], 'toyamako-line': ['岩瀬浜', 'Iwasehama'],
  'hankyu-kyoto-line': ['京都河原町', 'Kyoto-Kawaramachi'], 'seishin-yamate-line': ['西神中央', 'Seishin-Chuo'], 'kaigan-line': ['新長田', 'Shin-Nagata'],
  'hokushin-line': ['谷上', 'Tanigami'], 'hankyu-kobe-line': ['神戸三宮', 'Kobe-Sannomiya'], 'port-liner': ['神戸空港', 'Kobe Airport'],
  'rokko-liner': ['住吉', 'Sumiyoshi'], 'karasuma-line': ['国際会館', 'Kokusaikaikan'], 'keishin-line': ['びわ湖浜大津', 'Biwako-Hamaotsu'],
  'midosuji-line': ['なかもず', 'Nakamozu'], 'tanimachi-line': ['八尾南', 'Yaominami'], 'yotsubashi-line': ['住之江公園', 'Suminoekoen'],
  'sennichimae-line': ['南巽', 'Minami-Tatsumi'], 'sakaisuji-line': ['天下茶屋', 'Tengachaya'], 'nagahori-tsurumi-ryokuchi-line': ['門真南', 'Kadoma-Minami'],
  'imazatosuji-line': ['今里', 'Imazato'], 'osaka-monorail-main-line': ['門真市', 'Kadoma-shi'], 'nankai-main-line': ['和歌山市', 'Wakayamashi'],
  'nanko-port-town-line': ['住之江公園', 'Suminoekoen'], 'sakura-dori-line': ['徳重', 'Tokushige'], linimo: ['八草', 'Yakusa'],
  'higashiyama-line': ['藤が丘', 'Fujigaoka'], 'tsurumai-line': ['赤池', 'Akaike'], 'kisuki-line': ['宍道', 'Shinji'], 'yui-rail': ['てだこ浦西', 'Tedako-Uranishi'],
  'toho-line': ['福住', 'Fukuzumi'], 'keio-inokashira-line': ['吉祥寺', 'Kichijoji'], 'keio-line': ['京王八王子', 'Keio-Hachioji'],
  'shinjuku-line': ['本八幡', 'Motoyawata'], 'joso-line': ['下館', 'Shimodate'], 'odakyu-odawara-line': ['小田原', 'Odawara'], 'ikegami-line': ['蒲田', 'Kamata'],
  'den-en-toshi-line': ['中央林間', 'Chuo-Rinkan'], 'toyoko-line': ['横浜', 'Yokohama'], 'oimachi-line': ['溝の口', 'Mizonokuchi'], 'meguro-line': ['日吉', 'Hiyoshi'],
  'marunouchi-line': ['荻窪', 'Ogikubo'], 'chiyoda-line': ['代々木上原', 'Yoyogi-Uehara'], 'ginza-line': ['浅草', 'Asakusa'], 'oedo-line': ['光が丘', 'Hikarigaoka'],
  'hibiya-line': ['北千住', 'Kita-Senju'], 'yurakucho-line': ['新木場', 'Shin-Kiba'], 'hanzomon-line': ['押上', 'Oshiage'], 'asakusa-line': ['西馬込', 'Nishi-Magome'],
  'mita-line': ['西高島平', 'Nishi-Takashimadaira'], 'chiba-monorail-line-1': ['県庁前', 'Kenchomae'], 'enoden-line': ['鎌倉', 'Kamakura'],
  'keisei-main-line': ['成田空港', 'Narita Airport'], 'keisei-main-line-2': ['成田空港', 'Narita Airport'], 'narita-sky-access-line': ['成田空港', 'Narita Airport'],
  'hokuso-line': ['印旛日本医大', 'Imba-Nihon-Idai'], 'tokyo-monorail-haneda-airport-line': ['浜松町', 'Hamamatsucho'], 'ina-line': ['内宿', 'Uchijuku'],
  'nippori-toneri-liner': ['日暮里', 'Nippori'], 'saitama-rapid-railway-line': ['浦和美園', 'Urawa-Misono'], 'seibu-ikebukuro-line': ['池袋', 'Ikebukuro'],
  'seibu-kokubunji-line': ['国分寺', 'Kokubunji'], 'seibu-yamaguchi-line': ['西武球場前', 'Seibukyujo-mae'], 'shonan-monorail-enoshima-line': ['湘南江の島', 'Shonan-Enoshima'],
  'sotetsu-tokyu-through-line': ['新横浜', 'Shin-Yokohama'], 'sotetsu-main-line': ['海老名', 'Ebina'], 'tobu-tojo-line': ['寄居', 'Yorii'], 'tobu-isesaki-line': ['伊勢崎', 'Isesaki'],
  'tobu-skytree-line': ['東武動物公園', 'Tobu-Dobutsu-Koen'], 'tobu-noda-line': ['船橋', 'Funabashi'], 'tobu-nikko-line': ['東武日光', 'Tobu-Nikko'],
  'tobu-utsunomiya-line': ['東武宇都宮', 'Tobu-Utsunomiya'], 'tokyo-sakura-tram': ['早稲田', 'Waseda'], 'tsukuba-express': ['つくば', 'Tsukuba'],
  'yokohama-green-line': ['中山', 'Nakayama'], 'yokohama-blue-line': ['湘南台', 'Shonandai'], yurikamome: ['豊洲', 'Toyosu'], 'seibu-shinjuku-line': ['本川越', 'Hon-Kawagoe'],
};

/** Trains whose sign names another line than the first one of their list, and those that run on past the end of it. */
const SIGN = { '223-1000': 'jr-kobe', '223-2000': 'jr-kobe', '255': 'uchibo', 'e257-500': 'uchibo' };
const RUNS_TO = { e259: ['成田空港', 'Narita Airport'], 'e257-2000': ['伊豆急下田', 'Izukyu-Shimoda'], 'jnr-381': ['出雲市', 'Izumoshi'], '223-5000': ['高松', 'Takamatsu'] };

const LOCAL = ['普通', 'LOCAL', 'orange'], RAPID = ['快速', 'RAPID', 'red'], LIMITED = ['特急', 'LTD. EXP.', 'red'];
const KINDS = {
  '255': LIMITED, 'e257-500': LIMITED, 'e257-2000': LIMITED, e259: LIMITED, 'jnr-381': LIMITED,
  'e233-0': RAPID, 'e231-0@joban': RAPID, '223-0': RAPID, '223-2500': RAPID, '223-5000': RAPID, '209-1000@chuo': RAPID,
  '223-1000': ['新快速', 'SPECIAL RAPID', 'red'], '223-2000': ['新快速', 'SPECIAL RAPID', 'red'],
};

/** Local, rapid and so on, or nothing where it is not known. */
function kindOf(train, livery) {
  const own = KINDS[`${train.id}@${livery?.lines.length ? livery.id : train.liveries[0]?.id}`] ?? KINDS[train.id];
  if (own) return own;
  if (linesOf(train, livery).some((id) => id.endsWith('-shinkansen'))) return ['新幹線', 'SHINKANSEN', 'orange'];
  if (train.kind === 'detailed') return LOCAL;
  return /limited express/i.test(train.name) ? LIMITED : null;
}

/** The colours of the trains that keep the colours of their files, as in liveries.json for the others. */
const OWN = { 255: ['#2848b4', '#f2be32'], e259: ['#d01c2c', '#1a1a1c'], e531: ['#0458a8'], n700s: ['#123a94'], e5: ['#00968d', '#e82c8f'], e6: ['#d61a42', '#b9bdc2'], 'jnr-381': ['#aa2028', '#ead2ac'], 'odakyu-4000': ['#1e7dc3'] };

/** The colours that stand for a train and its livery, or nothing for a placeholder. */
export const coloursOf = (train, livery) => livery?.swatch ?? (livery ? ['#303030', '#808080'] : OWN[train.id] ?? train.swatch);

const CITIES = {
  Fukuoka: '福岡', Hiroshima: '広島', Hokkaido: '北海道', Hokuriku: '北陸', 'Japan National': '全国', Kansai: '関西', Nagoya: '名古屋', Nakaumi: '中海',
  Okinawa: '沖縄', Sapporo: '札幌', Takamatsu: '高松', Tohoku: '東北', Tokyo: '東京',
};

// The headings for the detailed sets, by railway and region, in the order of the list: [Japanese, English, the ids that go under it]
const SETS = [
  ['房総', 'JR East: Boso area', /^(209-2100|255|e131-0|e257-500)$/],
  ['地方', 'JR East: Nagano, Tochigi, Sendai', /^e131-(200|600|800)$/],
  ['首都圏', 'JR East: Tokyo area', /^(209|e\d{3})(-|$)/],
  ['新幹線', 'Shinkansen', /^$/], // by their lines, see below
  ['近畿', 'JR West: Kansai', /^223-(?!5000)/],
  ['岡山', 'JR West: Okayama', /^(223-5000|jnr-381)$/],
  ['私鉄', 'Private railways: Tokyo area', /^(keikyu|odakyu)-/],
];
const ORDER = [2, 0, 1, 3, 4, 5, 6]; // the list opens with the biggest group, but an id counts for the first one above that fits
const OTHER = ['完成車両', 'Other detailed sets'];

// The Shinkansen of every railway share one heading, and their placeholders another
const SHINKANSEN = 3;
const isShinkansen = (train) => [...(train.lines ?? []), ...train.liveries.flatMap((l) => l.lines)].some((id) => id.endsWith('-shinkansen'));

/** The headings of the list with their trains, [Japanese, English, trains]: the detailed sets, then the placeholders, the Shinkansen first and the others by region, and at the end the line-ups of the showcase. */
export function groups(trains) {
  const detailed = SETS.map(() => []), rest = [], regions = new Map();
  const later = []; // the placeholders of the Shinkansen
  for (const t of trains) {
    if (t.kind === 'showcase') continue;
    if (isShinkansen(t)) { (t.kind === 'placeholder' ? later : detailed[SHINKANSEN]).push(t); continue; }
    if (t.kind === 'placeholder') { if (!regions.has(t.group)) regions.set(t.group, []); regions.get(t.group).push(t); continue; }
    (detailed[SETS.findIndex(([, , ids]) => ids.test(t.id))] ?? rest).push(t);
  }
  const bare = (t) => t.name.replace(/^JP /, '');
  for (const all of [detailed[SHINKANSEN], later]) all.sort((a, b) => bare(a).localeCompare(bare(b), 'en', { numeric: true }));
  return [...ORDER.map((i) => [SETS[i][0], SETS[i][1], detailed[i]]), [...OTHER, rest], ['新幹線', 'Placeholders: Shinkansen', later],
    ...[...regions].map(([name, all]) => [CITIES[name] ?? '', `Placeholders: ${name}`, all]), ['展示', 'Showcase', trains.filter((t) => t.kind === 'showcase')]].filter(([, , all]) => all.length);
}

const linesOf = (train, livery) => (livery?.lines.length ? livery.lines : train.liveries[0]?.lines ?? train.lines ?? []);
const plainName = (name) => name.replace(/ \d{4}[A-Z]{2}(\/[A-Z]{2})*$/, ''); // the mod's codes for tracks, behind the names of placeholders

/** "E231-1000" is called "E231系1000番台" on the railway. Nothing where that way of naming does not fit. */
export function seriesOf(train) {
  if (train.series) return train.series;
  const own = { 'keikyu-1000': '京急新1000形', 'odakyu-4000': '小田急4000形' }[train.id];
  if (own) return own;
  const m = (train.kind === 'detailed' ? /^(?:JR West |JNR )?(E?\d{3}|E\d)(?:-(\d+))?$/ : /^J(?:P|NR|R[A-Z]) ((?!E956)[A-Z]?\d{1,3}|HB-E\d{3}|\d{4})(?:-(\d+))?(?= )/).exec(train.name);
  return m ? `${m[1]}系${m[2] ? `${m[2]}番台` : ''}` : '';
}

/** Two coupled trains under one name, for the station sign. The first one gives the rest: its lines and its kind. */
export function together(train, front, rear) {
  if (front === rear) return train;
  const [a, b] = [front, rear].map(seriesOf), same = a.split('系')[0] === b.split('系')[0]; // 223系0・2500番台
  return { ...train, name: `${front.name} + ${rear.name.replace(/^JR West /, '')}`, series: same ? `${a.replace(/番台$/, '')}・${b.split('系')[1]}` : `${a}・${b}` };
}

const KANA = { Ku: 'ク', Mo: 'モ', Sa: 'サ', Ki: 'キ', Ha: 'ハ', Ro: 'ロ', De: 'デ', To: 'ト' };
export const carName = (name) => name.replace(/^((?:Ku|Mo|Sa|Ki|Ha|Ro|De|To)+) /, (_, s) => s.replace(/../g, (k) => KANA[k]));

const capitals = (s) => s.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').normalize('NFC').toUpperCase();

/** The strip on top: the line and the train, both [Japanese, English], either Japanese part empty when there is none. */
export function strip(train, livery, lines) {
  if (train.kind === 'showcase') return { line: null, train: [seriesOf(train), train.name] };
  const ids = linesOf(train, livery), id = ids.includes(SIGN[train.id]) || !ids.length ? SIGN[train.id] : ids[0];
  const names = lines[id];
  return { line: names ? [names.find((n) => /[\u3040-\u9fff]/.test(n)) ?? '', names[0]] : null, train: [seriesOf(train), train.name] };
}

/**
 * The rows of lights, in Japanese and in English: [[row, row], [row, row]]. A row is a list of ways to write it, the fullest first;
 * the board takes the first one that fits. Each is a list of [text, colour].
 * car is [number, name, note] and its length, for a single car. trains: how many trains stand in a line-up.
 */
export function rows(train, livery, lines, about, { cars, length, car, trains, to }) {
  if (trains) {
    const name = [capitals(train.name), 'green'], [series] = seriesOf(train).split(' ');
    return [
      [[[name, [`${trains}本`, 'orange'], [`${cars}両`, 'green']], [name, [`${trains}本`, 'orange']], [[series, 'green'], [`${trains}本`, 'orange']], [[`${trains}本`, 'orange'], [`${cars}両`, 'green']]], [[[`${series}が${trains}本ならんでいます`, 'green']], [[`${trains}本ならび`, 'green']]]],
      [[[name, [`${trains} TRAINS`, 'orange'], [`${cars} CARS`, 'green']], [name, [`${trains} TRAINS`, 'orange']], [name], [[`${trains} TRAINS`, 'orange'], [`${cars} CARS`, 'green']]], [[[capitals(about), 'green']], [['SIDE BY SIDE', 'green']]]],
    ];
  }
  const kind = kindOf(train, livery), name = capitals(plainName(train.name).replace(/^JR West /, ''));
  const jp = linesOf(train, livery).map((id) => lines[id]?.find((n) => /[\u3040-\u9fff]/.test(n))).filter(Boolean);
  const m = `${Math.round(length)}m`;
  const row = (k, what, size) => [
    [...(k ? [[k, kind[2]]] : []), [name, 'green'], [what, 'green'], ...size],
    [...(k ? [[k, kind[2]]] : []), [what, 'green'], ...size],
    [[what, 'green'], ...size],
  ];
  const first = car
    ? [
      [[[car[0] ? `${car[0]}号車` : '1両', 'orange'], [capitals(carName(car[1])), 'green'], [m, 'green']], [[capitals(carName(car[1])), 'green']]],
      [[[car[0] ? `CAR ${car[0].replace('増', '+')}` : '1 CAR', 'orange'], [capitals(car[1]), 'green'], [m, 'green']], [[capitals(car[1]), 'green']]],
    ]
    : [row(kind?.[0], `${cars}両`, [['全長', 'orange'], [m, 'green']]), row(kind?.[1], `${cars} CAR${cars === 1 ? '' : 'S'}`, [[m, 'green']])];
  const line = lines[linesOf(train, livery)[0]]?.[0], more = about.replace(/,? ?(\d+-car )?([A-Z]{1,2} )?set( \w+)?$|^\d+ cars?$/, '');
  const second = to && !car ? [[`${to[0]}行き`], [`For ${to[1]}`]] : jp.length || train.kind === 'detailed'
    ? [[...[3, 2, 1].filter((n) => n <= jp.length).map((n) => `${jp.slice(0, n).join('・')}の車両です`), jp[0]], [more, line && `${line} train`, line, line?.split(' ').slice(-3).join(' '), line?.replace(/ Shinkansen$/, '')]]
    : [['仮モデル'], ['PLACEHOLDER MODEL']];
  return first.map((row, i) => [row, second[i].filter(Boolean).map((s) => [[capitals(s), 'green']])]);
}

/** The lights while the cars of a line-up come in, instead of an announcement: how many are here. */
export const coming = (train, done, all) => [[[[[capitals(train.name), 'green'], [`${done} / ${all}`, 'orange']], [[`${done} / ${all}`, 'orange']]], []]];

/** The announcement of JR East for a train that comes in, in Japanese and English. `to`: where it goes, [Japanese, English], if not where it goes by itself. The track is made up: 1 to 10, always the same for a train. */
export function announcement(train, livery, to) {
  const track = [...train.id].reduce((n, c) => (n * 31 + c.charCodeAt(0)) % 9973, 7) % 10 + 1;
  const first = SIGN[train.id] ?? linesOf(train, livery)[0], end = to ?? RUNS_TO[train.id] ?? ENDS[first];
  const texts = [
    `まもなく、${track}番線に、${end ? `${end[0]}行き` : '電車'}がまいります。危ないですから、黄色い線までお下がりください。`,
    `${end ? `The train bound for ${end[1]}` : 'A train'} is arriving on track ${track}. Please stand behind the yellow line.`.toUpperCase(),
  ];
  return { texts, brief: [`${track}番線に${end ? `${end[0]}行き` : '電車'}がまいります`, `TRACK ${track}: ${end ? `TO ${end[1].toUpperCase()}` : 'TRAIN ARRIVING'}`] };
}
