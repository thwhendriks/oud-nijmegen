const floors = {
  overzicht: {
    short: 'Overzicht',
    name: 'Station en Stationsplein',
    description:
      'Kies een ruimte of gebouw om de foto’s en bronnen te bekijken. Wissel bovenaan van verdieping om te zien wat er boven of onder die plek ligt.',
  },
  ondergronds: {
    short: 'Kelders en tunnels',
    nr: '−1',
    name: 'Kelders en tunnels',
    views: {
      beneden: 'Alle kelders en tunnels',
      tunnels: 'Onder de perrons',
      kelders: 'Wachtkamer, loods en ketelhuis',
    },
    description:
      'De tunnels liggen onder de sporen. De kelder aan het plein is ingepast op de twee trappen bij de wachtkamer. Bij de loods en het ketelhuis markeren de stippellijnen de opgangen. De omvang van deze kelders en een onderlinge verbinding blijven onzeker.',
    sources: ['3202', '3219', '3220', 'N1', 'N2', '3215'],
    extra: ['B4-02'],
  },
  'begane-grond': {
    short: 'Begane grond',
    nr: '0',
    name: 'Begane grond en perrons',
    views: {
      all: 'Station en plein',
      ground: 'Hoofdgebouw',
      west: 'Wachtkamers en buffet',
      east: 'Dienst en post',
      customs: 'Douane en pakketpost',
      goods: 'Snelgoederenloods',
      engine: 'Ketelhuis en werkplaatsen',
      rail: 'Perrons en opgangen',
      plein: 'Bijgebouwen en Stationsplein',
    },
    description:
      'De reizigers komen vanaf het plein de hal binnen. De ondergrondse gangen zijn op dit blad weggelaten. De openingen op beide perrons bewijzen geen werkende liften.',
    sources: ['3201', '3203', '3210', '3217', 'N2'],
  },
  verdieping: {
    short: 'Eerste verdieping',
    nr: '+1',
    name: 'Eerste verdieping',
    views: {
      boven: 'Hele verdieping',
      zuid: 'Restaurateurswoning · zuid',
      galerij: 'Gaanderijen van de hal',
      noord: 'Beambtenwoning · noord',
      machinist: 'Machinistenwoning · loods',
    },
    description:
      'De gaanderijen lopen langs de open hal. De woningen liggen aan de uiteinden van het hoofdgebouw. De machinistenwoning is bij benadering boven de uitbouw van de goederenloods geplaatst volgens het plan uit 1892. De indeling na de brand van 1934 is onzeker.',
    sources: ['3208', '3211', '3213', 'N2'],
    extra: ['X-08'],
  },
  kap: {
    short: 'Daken en zolders',
    name: 'Daken en zolders',
    views: {
      daken: 'Alle kapruimtes',
      vleugels: 'Hoofdgebouw en vleugels',
      loodskap: 'Zolder van de loods',
    },
    description:
      'De zolders liggen op verschillende hoogten. De stippellijn toont de omtrek van de loods als zoekgebied. De hoge kappen boven de woningen en de ruimte bij de gevelklok zijn afzonderlijk aangegeven. Een kap of balklaag bewijst geen begaanbare vliering.',
    sources: ['3204', '3208', '3209', '3211', 'N1'],
    extra: ['M-07', 'M-08', 'M-09'],
  },
  torens: {
    short: 'Torens',
    name: 'De drie traptorens',
    views: {
      bovenbouw: 'Bovenbouw',
      voet: 'Voet en trap',
      bordes: 'Bovenbordes',
      spits: 'Spits',
      torenplan: 'Alle torens en hoogtes',
    },
    description:
      'Kies de voet, het bordes, de bovenbouw of de spits om dat deel van de drie torens te bekijken. De vorm is schematisch. Voor de bovenbouw en de spits zijn vloeren, ladders en doorgangen niet overal aangetoond.',
    sources: ['3204', '3205', '3208', '3211'],
  },
}
// Dezelfde trap mag aan twee uiteinden te vinden zijn. De eerste ingang is de voorkeurskaart.
function levelsFor(k) {
  if (!Object.hasOwn(facts, k)) return C[k]?.part === 'Bijgebouwen' ? ['begane-grond'] : []
  if (k === 'Z-01') return ['begane-grond', 'torens', 'verdieping']
  const tower = k.match(/^(N|Z|A4)-0([1-4])$/)
  if (tower)
    return [['begane-grond', 'torens'], ['verdieping', 'torens'], ['torens'], ['torens']][
      Number(tower[2]) - 1
    ]
  if (
    ['B3-04', 'B3-06', 'D2-19', 'D3-09', 'C4-01', 'C4-02', 'C4-03', 'C5-01', 'C4-06', 'C5-06'].includes(
      k,
    )
  )
    return ['begane-grond', 'ondergronds']
  if (
    ['B3-05', 'B3-07', 'B3-08', 'D2-20', 'D3-02', 'C4-04', 'C4-05', 'C4-07', 'C5-02', 'C5-03'].includes(
      k,
    )
  )
    return ['ondergronds']
  if (['B1-11', 'Z-19', 'N-15', 'M-06'].includes(k)) return ['kap']
  if (['Z-18', 'N-14'].includes(k)) return ['kap', 'verdieping']
  if (['B1-09', 'B1-10'].includes(k) || /^[ZNM]-/.test(k)) return ['verdieping']
  return ['begane-grond']
}
const cuts = {
  station: ['Hele station', 9, 30, 218, 101],
  hoofdgebouw: ['Hoofdgebouw', -1, 7, 125, 34],
  zuidvleugel: ['Zuidvleugel', -39, 7, 53, 28],
  hal: ['Hal en gaanderijen', 1, 7, 48, 27],
  noordvleugel: ['Noordvleugel', 36, 7, 52, 29],
  perrons: ['Perrons en tunnels', 4, 39, 133, 61],
  douanegebouw: ['Douanegebouw', -77, 19, 49, 32],
  dienstgebouwen: ['Loods en ketelhuis', 83, 18, 70, 34],
}
const stages = { voet: 'Voet', bordes: 'Bordes', bovenbouw: 'Bovenbouw', spits: 'Spits' }
const towerStage = (k) => Object.keys(stages)[Number(k.split('-')[1]) - 1] || 'bovenbouw'

const Reiskaart = (() => {
  const lib = {}
  lib.bouwmaten = (() => {
    const maten = {
      vleugels: [
        {
          links: -47.6,
          rechts: -15.3,
          voor: 1.8996,
          diep: 13.6004,
          goot: 7.3958,
          nok: 11.2661,
          assen: [-42.82, -39.55, -36.25, -32.9, -29.6, -26.4, -23.1, -19.9, -16.8],
          midden: -29.6,
          breed: 3.2,
          top: 10.8254,
          pin: 13.2204,
          huis: false,
          kapellen: [-42.8, -38.0, -32.9, -26.45, -21.45, -16.85],
          achter: [-39.4, -23.05],
          pijpen: [],
        },
        {
          links: 15.3,
          rechts: 44.3,
          voor: 1.8996,
          diep: 13.6004,
          goot: 7.3958,
          nok: 11.2661,
          assen: [19.84, 23.13, 26.42, 29.71, 33.0, 36.29, 39.58, 42.87],
          midden: 29.71,
          breed: 3.3,
          top: 11.017,
          pin: 13.1246,
          huis: false,
          kapellen: [21.45, 26.4, 33.2, 38.05, 42.8],
          achter: [23.2, 36.4],
          pijpen: [],
        },
        {
          links: -58.1,
          rechts: -47.6,
          voor: 0.898,
          diep: 14.602,
          goot: 11.496,
          nok: 17.508,
          assen: [-56.03, -52.74, -49.45],
          midden: -52.74,
          breed: 3.6,
          top: 18.5852,
          pin: 20.5012,
          huis: true,
          kapellen: [],
          achter: [],
          pijpen: [
            [-57.4, -12.0308, 0.58, 0.84, 18.087],
            [-52.74, -4.377, 0.54, 0.58, 19.3516],
          ],
        },
        {
          links: 44.3,
          rechts: 54.8,
          voor: 0.898,
          diep: 14.602,
          goot: 11.496,
          nok: 17.508,
          assen: [46.16, 49.45, 52.74],
          midden: 49.45,
          breed: 3.6,
          top: 18.3936,
          pin: 20.6928,
          huis: true,
          kapellen: [],
          achter: [],
          pijpen: [
            [45.0, -4.867, 0.58, 0.84, 18.087],
            [49.45, -10.796, 0.94, 1.03, 19.0642],
          ],
        },
      ],
      torens: [
        [15.9, 0.9994, 1.27, 16.765, 24.0458, 28.1652],
        [-46.3, 3.1814, 1.64, 15.1939, 22.7046, 25.6744],
        [54.52, 5.8862, 1.67, 15.2322, 22.8579, 25.6744],
      ],
      hal: {
        breed: 30.6,
        voor: 0.496,
        diep: 15.004,
        goot: 12.6456,
        nok: 18.92,
        nokX: 13.75,
        kappen: [3.5622, 11.5192],
        assen: [-13.3, -10.1, -7.0, 7.0, 10.1, 13.3],
        kapellen: [-10.4, 10.3],
      },
      top: {
        half: 5.38,
        uit: 2.254,
        goot: 14.7724,
        roos: 12.9809,
        straal: 1.0,
        ring: 0.15,
        nok: 21.4,
        top: 25.3829,
        schouder: 3.09,
        dwars: 22.1106,
        knik: [4.6, 14.1305],
      },
      luifel: {
        rechts: 14.95,
        hoog: 6.4665,
        laag: 4.8379,
        uit: 3.8,
        midden: 4.0,
        klok: 5.6522,
        straal: 0.435,
      },
      tram: {
        x: -22.35,
        y: -20.91,
        breed: 4.4,
        diep: 4.05,
        dak: 10.16,
        goot: 3.54,
        nok: 7.19,
        spits: 10.2,
        klok: 4.05,
        straal: 0.25,
        portaal: 4.65,
        luifel: 2.4,
        paal: 4.0,
      },
      pijp: [107.85, 27.28],
      spoor: {
        half: 5.5,
        goot: 13.6994,
        nok: 21.6508,
        top: 24.8122,
        schouder: 3.05,
        laag: 17.5314,
        hoog: 18.2978,
        pin: 20.0222,
        hoek: 15.807,
        kapellen: [-10.26, 10.13],
        stap: 3.33333,
        assen: [-13.27, -10.2, -7.06, 7.06, 10.2, 13.27],
        midden: [-3.28, 3.28],
      },
      bij: [
        {
          code: 'D1',
          x: -74.91443,
          z: -22.175,
          w: 33.86886,
          d: 12.93,
          goot: 7.47,
          nok: 13.31,
          aslijn: 'x',
          voor: [-83.34856, -76.52796, -73.25, -66.6839],
          achter: [-76.69084, -83.34856],
        },
        {
          code: 'strook',
          x: -93.69653,
          z: -22.175,
          w: 3.69534,
          d: 12.93,
          goot: 4.85,
          nok: 6.2,
          aslijn: 'zij',
        },
        {
          code: 'pakketpost',
          x: -88.4182,
          z: -12.24,
          w: 6.86132,
          d: 6.94,
          goot: 7.47,
          nok: 12.42,
          aslijn: 'z',
        },
        {
          code: 'aanbouw',
          x: -71.60593,
          z: -13.945,
          w: 13.73282,
          d: 3.53,
          goot: 4.88,
          nok: 7.1,
          aslijn: 'schild',
        },
        {
          code: 'D2',
          x: 71.92566,
          z: -22.175,
          w: 34.77132,
          d: 12.93,
          goot: 7.48,
          nok: 13.31,
          aslijn: 'x',
          voor: [59.47671, 67.35948, 74.52747],
          achter: [83.24532, 74.95512, 68.23197, 59.94177],
        },
        {
          code: 'woning',
          x: 85.0449,
          z: -12.22,
          w: 8.24976,
          d: 6.98,
          goot: 7.67,
          nok: 13.05,
          aslijn: 'z',
        },
        { code: 'laden', x: 70.9182, z: -14.23, w: 15.12456, d: 2.96, goot: 3.93, nok: 3.93 },
        { code: 'D3', x: 99.989, z: -18.705, w: 10.466, d: 19.87, goot: 5.765, nok: 9.47, aslijn: 'z' },
        { code: 'accu', x: 93.578, z: -13.68, w: 2.356, d: 9.6, goot: 4.47, nok: 5.54, aslijn: 'zij' },
        { code: 'kolen', x: 108.666, z: -23.505, w: 6.888, d: 10.05, goot: 5.08, nok: 5.08 },
        { code: 'PIJP', x: 107.85, z: -27.28, w: 2.986, d: 2.986, goot: 9.9, nok: 30.55 },
        { code: 'C5-04', x: -29.2675, z: -57.5, w: 9.075, d: 6.104, goot: 5.05, nok: 5.05, hoek: 0 },
        { code: 'C5-05', x: -12.7225, z: -57.5, w: 9.035, d: 6.104, goot: 5.05, nok: 5.05, hoek: 0 },
        { code: 'C5-09', x: 29.445, z: -57.5, w: 9.35, d: 6.104, goot: 5.05, nok: 5.05, hoek: 0 },
        { code: 'C5-08', x: 17.095, z: -57.5, w: 4.89, d: 7.78, goot: 5.05, nok: 5.05, hoek: 0.92 },
        { code: 'C5-07', x: 2.1, z: -54.92, w: 5.3, d: 1.84, goot: 3.14, nok: 3.14, hoek: 0 },
        { code: 'NOORD', x: 29.1, z: 23.85, w: 5.5, d: 20.3, goot: 2.6, nok: 4.2, aslijn: 'schild' },
        { code: 'achter', x: 35.125, z: 23.5, w: 6.55, d: 12.0, goot: 3.47, nok: 3.47 },
        { code: 'HOK', x: 43.7, z: 21.2, w: 3.0, d: 2.2, goot: 2.4, nok: 2.4, benader: [43.7, 22.85] },
        {
          code: 'MBS',
          x: -77.95,
          z: 40.175,
          w: 4.0,
          d: 3.05,
          goot: 2.73,
          nok: 3.42,
          aslijn: 'x',
          benader: [-78.7, 43.32],
        },
        { code: 'CEL', x: -0.4, z: 27.05, w: 0.9, d: 1.0, goot: 2.45, nok: 2.45 },
        {
          code: 'GTN',
          x: -22.35,
          z: 20.91,
          w: 8.1,
          d: 8.1,
          goot: 3.54,
          nok: 7.19,
          hoek: 1.85,
          draai: 33.3,
        },
      ],
      groen: [
        [34.3, 35.5, 4.0, 1.55],
        [45.1, 14.8, 2.1, 0.43],
        [45.6, 15.2, 2.1, 0.43],
        [47.1, 14.8, 2.5, 0.46],
        [47.8, 15.4, 2.5, 0.46],
        [48.0, 16.3, 2.5, 0.52],
        [49.0, 16.5, 2.5, 0.48],
        [48.8, 17.5, 2.3, 0.48],
        [49.1, 18.0, 2.3, 0.48],
        [48.7, 19.4, 2.3, 0.48],
        [48.3, 20.3, 2.3, 0.52],
        [47.2, 22.3, 2.1, 0.49],
        [47.0, 23.3, 2.0, 0.45],
        [45.5, 25.5, 2.0, 0.47],
        [44.0, 15.0, 1.6, 0.43],
        [44.0, 15.7, 1.8, 0.48],
        [43.6, 17.2, 2.1, 0.52],
        [45.0, 16.6, 2.0, 0.43],
        [45.7, 16.7, 1.9, 0.46],
        [44.3, 18.1, 2.0, 0.43],
        [46.4, 17.0, 2.1, 0.48],
        [47.0, 17.2, 2.1, 0.48],
        [46.4, 22.4, 2.0, 0.45],
        [46.6, 23.2, 2.0, 0.45],
        [44.1, 24.5, 1.4, 0.47],
        [43.7, 25.6, 1.9, 0.47],
        [46.0, 24.5, 1.9, 0.45],
        [44.1, 26.9, 1.6, 0.52],
        [45.1, 27.1, 2.0, 0.49],
      ],
      kappen: [
        [-58.003, 54.557, -28.82, -15.5, 0.7895, 9.16, 5.165, 7.54],
        [-155.0, 185.0, -63.8, -51.2, -0.4485, 9.104, 4.987, 6.532],
        [-165.0, 185.0, -35.7, -28.82, 1.787, 4.313, 0, 0],
      ],
    }

    return { maten }
  })()
  lib.terrein = (() => {
    // Dezelfde grondvorm voor het loopplan, de gedraaide maquette en de
    // herkenning in de kijker. Positieve z loopt hier het plein op.
    const { maten } = lib.bouwmaten

    const panden = maten.bij.map((g) => {
      const a = ((g.draai || 0) * Math.PI) / 180
      const co = Math.cos(a),
        si = Math.sin(a)
      return { ...g, co, si, r: Math.hypot(g.w, g.d) * 0.5 }
    })
    const plein = panden.filter((g) => g.z > 0)
    const plaats = (g, x, z) => [g.x + x * g.co - z * g.si, g.z + x * g.si + z * g.co]
    function omloop(w, d, k = 0) {
      return k
        ? [
            [-w + k, -d],
            [w - k, -d],
            [w, -d + k],
            [w, d - k],
            [w - k, d],
            [-w + k, d],
            [-w, d - k],
            [-w, -d + k],
          ]
        : [
            [-w, -d],
            [w, -d],
            [w, d],
            [-w, d],
          ]
    }
    function voetprint(g) {
      return omloop(g.w / 2, g.d / 2, g.hoek).map(([x, z]) => plaats(g, x, z))
    }
    function inPand(g, x, z, m = 0) {
      const u = Math.abs((x - g.x) * g.co + (z - g.z) * g.si)
      const v = Math.abs((z - g.z) * g.co - (x - g.x) * g.si)
      return (
        u <= g.w * 0.5 + m &&
        v <= g.d * 0.5 + m &&
        u + v <= (g.w + g.d) * 0.5 - (g.hoek || 0) + m * 1.414
      )
    }

    return { panden, plein, plaats, omloop, voetprint, inPand }
  })()
  lib.kaartpositie = (() => {
    // Coördinaten in meters van de webkijker. +x is de noordvleugel, +z het plein.
    // De kijker draait positief naar links, het kaartblad draait dus positief naar rechts.
    const { plein, inPand, voetprint } = lib.terrein
    const niveaus = ['Ondergronds', 'Begane grond', 'Verdieping', 'Hoge kap', 'Torenspitsen']
    const laagNaam = (i) => niveaus[i + 1]
    const grens = (n, a, b) => Math.min(b, Math.max(a, n))
    const draai = (x, z, hoek) => {
      const c = Math.cos(hoek),
        s = Math.sin(hoek)
      return [x * c - z * s, x * s + z * c]
    }

    const namen = {
      'B1-04': 'Stationshal',
      'B1-05': 'Plaatskaartenbureau',
      'B1-06': 'Kaartcontrole',
      'B1-08': 'Bagagebalie',
      'B2-01': 'Wachtkamer 3e klas',
      'B5-01': 'Wachtkamer 1e en 2e klas',
      'B7-01': 'Garderobe',
      'B7-02': 'Gang naar de chef',
      'B8-02': 'Dienstgang',
      'B8-05': 'Personeelskasten',
      'B9-05': 'Postkantoor',
      'C4-04': 'Reizigerstunnel',
      'C5-04': 'Wachthuis 1e en 2e klas',
      'C5-05': 'Wachthuis 3e klas',
      'C5-07': 'Plaatskaartenhokje',
      'C5-09': 'Toiletportaal',
      'C5-10': 'Privaten zuid',
      'C5-11': 'Privaten noord',
      'C5-12': 'Urinoirs',
      'B10-04': 'Woningentree',
      'B3-01': 'Buffetten',
      'B3-04': 'Wenteltrap',
      'B3-05': 'Wachtkamerkelder',
      'B3-07': 'Onderbouw perron',
      'B6-02': 'Herenkapsalon',
      'D1-03': 'Douaneontvanger',
      'D1-05': 'Lijfvisitatie',
      'D1-07': 'Bergplaats',
      'D1-12': 'Werkkast',
      'D1-13': 'Herentoiletten',
      'D1-14': 'Damestoiletten',
      'D1-16': 'Toiletportaal',
      'D2-01': 'Stationschef',
      'D2-02': 'Gang',
      'D2-05': 'Portaal',
      'D2-09': 'Verzendbalie',
      'D2-10': 'Tussenruimte',
      'D2-18': 'Zijportaal',
      'D2-19': 'Keldertrap',
      'D2-20': 'Goederenkelder',
      'D2-21': 'Trappenhuis',
      'D3-02': 'Ketelhuiskelder',
      'D3-07': 'Smederij',
      'D3-09': 'Spiltrap',
      'D3-10': 'Tussenportaal',
      'D3-12': 'Bankwerker',
      'M-01': 'Overloop',
      'M-02': 'Kinderkamer',
      'M-03': 'Alkoof',
      'M-04': 'Keuken',
      'M-05': 'Voorkamer',
      'M-06': 'Loodszolder',
      'N-01': 'Trapkamer',
      'N-02': 'Bordes',
      'N-03': 'Torenkamer',
      'N-04': 'Torenspits',
      'N-07': 'Ouderslaapkamer',
      'N-09': 'Doorgang naar zolder',
      'N-10': 'Woonkamer',
      'N-11': 'Slaapkamer',
      'N-14': 'Noordzolder',
      'N-15': 'Kap noordwoning',
      'Z-03': 'Torenkamer',
      'Z-04': 'Torenspits',
      'Z-05': 'Portaal',
      'Z-06': 'Keuken',
      'Z-11': 'Middenkamer',
      'Z-12': 'Grote voorkamer',
      'Z-13': 'Kleine voorkamer',
      'Z-15': 'Privaat',
      'Z-16': 'Bergplaats',
      'Z-18': 'Zuidzolder',
      'Z-19': 'Kap zuidwoning',
      'A4-01': 'Traptoren',
      'A4-04': 'Torenspits',
    }
    const vleugel = (vak) =>
      ({
        d1: 'Douanegebouw',
        d2: 'Goederenloods',
        d3: 'Ketelhuis',
        m: 'Machinistenwoning',
        c4: 'Hoofdperron',
        c5: 'Middenperron',
        a4: 'Traptoren',
        b1: 'Middenbouw',
        n: 'Noordvleugel',
        z: 'Zuidvleugel',
      })[vak] || (Number(vak.slice(1)) >= 7 ? 'Noordvleugel' : 'Zuidvleugel')

    // Buiten de kamerdozen vallen ook enkele belangrijke overgangen. De tunnel loopt
    // onder het eerste en het middenperron door, met aan beide kanten een helling.
    const aanvulling = [
      ['voorhal', 'Hoofdingang', 'Middenbouw', -5.6, -1.1, 5.6, 2.4, 0],
      ['passage', 'Doorgang', 'Zuidvleugel', -21.4, -8.93, -14.85, -6.25, 0],
      ['land', 'Helling naar de tunnel', 'Hoofdperron', -41.3, -28.1, 4.52, -24.04, -1],
      ['zij', 'Zijtrap', 'Hoofdperron', -28.2, -24.1, -25.15, -21.3, -1],
      ['over', 'Reizigerstunnel', 'Onder de sporen', -0.56, -56.35, 4.56, -49.49, -1],
      ['perron', 'Perrontunnel', 'Middenperron', -57.8, -59.76, 61.55, -56.24, -1],
      ['goederen', 'Bagagetunnel', 'Middenperron', 5.46, -55.95, 12.04, -49.49, -1],
      ['trap', 'Perrontrap', 'Middenperron', -12.56, -60.5, -0.94, -54.78, -1],
    ]

    function kamer(code, naam, deel, a, b, c, d, laag, onder, boven, volledig = naam) {
      return {
        code,
        naam,
        deel,
        a,
        b,
        c,
        d,
        laag,
        onder,
        boven,
        volledig,
        x: (a + c) / 2,
        z: (b + d) / 2,
        oppervlak: (c - a) * (d - b),
      }
    }

    function indeling(bron) {
      const kamers = Object.entries(bron).map(([code, { vak, naam, min, max, vloer }]) => {
        const laag = vloer < -1 ? -1 : vloer > 14 ? 3 : vloer > 7 ? 2 : vloer > 3 ? 1 : 0
        return kamer(
          code,
          namen[code] || naam,
          vleugel(vak),
          min[0],
          min[2],
          max[0],
          max[2],
          laag,
          min[1],
          max[1],
          naam,
        )
      })
      for (const [trap, bordes, overgang] of [
        ['D2-21', 'M-01', 5.04],
        ['N-01', 'N-02', 7.46],
      ]) {
        kamers.find((k) => k.code === trap).boven = overgang
        kamers.find((k) => k.code === bordes).onder = overgang
      }
      for (const code of ['C4-04', 'C4-05']) kamers.find((k) => k.code === code).deel = 'Onder de sporen'
      // De trap hoort bij beide doorsneden. De omhullende doos van de spiltrap
      // steekt beneden tot achter de ronde schacht (gedeeld_ketel.SCHACHT).
      const buffet = kamers.find((k) => k.code === 'B3-04'),
        ketel = kamers.find((k) => k.code === 'D3-09')
      kamers.push({ ...buffet, kopie: true, laag: 0, onder: 1.16 })
      kamers.push({
        ...ketel,
        kopie: true,
        laag: -1,
        boven: 1.16,
        a: 92.55,
        b: -18.35,
        c: 94.05,
        d: -16.85,
        x: 93.3,
        z: -17.6,
      })
      ketel.onder = 1.16
      // De camera bevindt zich 1,62 m boven de trede. Het tussenbordes
      // van de zuidtoren ligt op 5,876 m, de kapvloer op 10,56 m.
      const zuid = kamers.find((k) => k.code === 'Z-03')
      kamers.push({ ...zuid, kopie: true, naam: 'Zuidtorentrap', laag: 1, onder: 7.39, boven: 10.72 })
      zuid.onder = 10.72
      const toren = kamers.find((k) => k.code === 'A4-01')
      toren.boven += 1.62
      // Knip de dozen bij de kastfronten en de ingang van de alkoof.
      const kasten = kamers.find((k) => k.code === 'B8-05'),
        alkoof = kamers.find((k) => k.code === 'M-03')
      kasten.b = -9.39
      kasten.z = (kasten.b + kasten.d) / 2
      alkoof.d = -15.82
      alkoof.z = (alkoof.b + alkoof.d) / 2
      for (const rij of aanvulling)
        kamers.push(kamer(...rij, rij.at(-1) < 0 ? -5 : -0.3, rij.at(-1) < 0 ? 1.15 : 6))
      const naam = {
        GTN: 'Tramhuisje',
        MBS: 'Wachtlokaal MBS',
        NOORD: 'Rijwielbewaarplaats',
        achter: 'Rijwielbewaarplaats',
        HOK: 'Los hokje',
        CEL: 'Telefooncel',
      }
      for (const g of plein) {
        const p = voetprint(g),
          xx = p.map((v) => v[0]),
          zz = p.map((v) => v[1])
        const k = kamer(
          g.code,
          naam[g.code],
          'Stationsplein',
          Math.min(...xx),
          Math.min(...zz),
          Math.max(...xx),
          Math.max(...zz),
          0,
          -0.3,
          g.goot + 1.62,
        )
        k.pand = g
        kamers.push(k)
      }
      // Een loket in de hal, een kast in een kamer en een trap in de woning gaan voor.
      kamers.sort((a, b) => a.oppervlak - b.oppervlak)
      const lagen = new Map(
        niveaus.map((_, i) => [i - 1, kamers.filter((k) => k.laag === i - 1).reverse()]),
      )
      return { kamers, lagen }
    }

    function binnen(k, x, z, m = 0) {
      if (k.pand) return inPand(k.pand, x, z, m)
      return x >= k.a - m && x <= k.c + m && z >= k.b - m && z <= k.d + m
    }
    function bepaal(kaart, x, hoogte, z, vorige) {
      // Gebruik de positie vóór bukken en het deinen van de camera.
      // Een smalle marge in de dagkant voorkomt een flits 'buiten' in de muur.
      for (const marge of [0, 0.24]) {
        for (const k of kaart.kamers) {
          if (!binnen(k, x, z, marge) || hoogte < k.onder - 0.06 || hoogte > k.boven + 0.08) continue
          if (k.laag === -1 && hoogte > 1.16) continue
          if (k.code === 'D2-19' && hoogte > 1.4 && z > -14.15) continue
          if (k.code === 'B1-04' && z > -0.82 && Math.abs(x) < 5.6) continue
          if (k.code === 'D3-09' && k.laag === -1 && Math.hypot(x - 93.3, z + 17.6) > 0.76) continue
          if (k.code === 'Z-09' && hoogte < 5) continue
          if (k.code === 'Z-03' && hoogte < 10 && x > -45.15) continue
          if (
            marge &&
            vorige?.code &&
            binnen(vorige, x, z, marge) &&
            hoogte >= vorige.onder &&
            hoogte <= vorige.boven
          )
            return vorige
          return k
        }
      }
      let naam = 'Stationsplein',
        deel = 'Pleinzijde',
        laag = 0
      if (hoogte < 1.12 && z < -18 && z > -63 && x > -62 && x < 64) {
        naam = z < -50 ? 'Middenperron' : 'Reizigerstunnel'
        deel = 'Onder de sporen'
        laag = -1
      } else if (hoogte > 13) {
        naam = 'Station Nijmegen'
        deel = 'Vogelvlucht'
      } else if (z <= -49.53 && z >= -65.47) {
        naam = 'Middenperron'
        deel = 'Spoorzijde'
      } else if (z < -37.37 || (z < -27.15 && x < -101.3)) {
        naam = 'Spoorterrein'
        deel = 'Spoorzijde'
      } else if (z < -15.02) {
        naam = 'Hoofdperron'
        deel = 'Spoorzijde'
      } else if (z < -1.32 && x > -58.2 && x < 55.8) {
        naam = x < -15 ? 'Zuidvleugel' : x > 15 ? 'Noordvleugel' : 'Stationshal'
        deel = 'Hoofdgebouw'
      } else if (z < 6.7 && Math.abs(x) < 15.6) {
        naam = 'Onder de luifel'
        deel = 'Hoofdingang'
      }
      return { naam, deel, laag }
    }

    function diameter(plek, x, z) {
      // In kamers ten minste één of twee aangrenzende vertrekken. Buiten groeit
      // het bereik mee met de afstand tot de gevel, ook vanaf het verste standpunt.
      if (plek.code) return grens(16 + 0.66 * Math.max(plek.c - plek.a, plek.d - plek.b), 19, 38)
      if (plek.laag === -1) return 31
      if (z > 0) return grens(27 + Math.max(0, z - 2) * 2.65, 27, 370)
      return grens(38 + Math.abs(z + 21) * 0.58 + Math.max(0, Math.abs(x) - 98) * 1.5, 38, 250)
    }

    return { niveaus, laagNaam, grens, draai, indeling, binnen, bepaal, diameter }
  })()
  lib.binnenwerk = (() => {
    const { grens } = lib.kaartpositie

    const opkomst = (s, a, b) => {
      const t = grens((s - a) / (b - a), 0, 1)
      return t * t * (3 - 2 * t)
    }
    const hout = new Set([
      'B2-01',
      'B3-01',
      'B4-01',
      'B5-01',
      'B6-01',
      'C5-04',
      'C5-05',
      'N-07',
      'N-08',
      'N-10',
      'N-11',
      'Z-10',
      'Z-11',
      'Z-12',
      'Z-13',
      'M-02',
      'M-05',
    ])
    const steen = new Set(['B1-04', 'voorhal', 'N-06', 'Z-06', 'M-04', 'B9-01', 'D1-01', 'D3-01'])
    const dienst = new Set([
      'B1-05',
      'B1-06',
      'B1-08',
      'B3-02',
      'B7-01',
      'B8-01',
      'B8-03',
      'B8-04',
      'B8-06',
      'B8-07',
      'B9-05',
      'B9-06',
      'B10-01',
      'B10-02',
      'D2-01',
      'D2-11',
    ])

    function vloerTint(code) {
      return hout.has(code)
        ? '#e8c89b'
        : steen.has(code)
          ? '#e2dccb'
          : dienst.has(code)
            ? '#d5e0d9'
            : null
    }

    // De oude omtrekken van controle en bagage markeren op de plattegrond
    // een zone. In de ruimte staan daar losse meubelen, zonder hek of muur.
    function vasteBalies(laag, lijnen) {
      return laag === 0
        ? lijnen.filter(([x, z]) => !((x === -13.4 && z === -15.18) || (x === 5.4 && z === -12.6)))
        : lijnen
    }

    // Alleen bij het opnieuw drukken van de ondergrond, dus niet bij iedere draai.
    // De biezen volgen de zuilen, met een vrij middenveld tussen ingang en loketten.
    function afwerking(c, kamers, omtrek, { x, z, r, s, klein, actief, detail }) {
      c.save()
      c.clip(omtrek)
      const fijn = klein ? 0 : opkomst(s, 23, 39)
      for (const k of kamers) {
        const { a, b, c: u, d, code } = k
        if (a > x + r || b > z + r || u < x - r || d < z - r) continue
        const plank = hout.has(code),
          kleur = vloerTint(code)
        if (!kleur) continue
        const hier = code === actief,
          w = u - a,
          h = d - b
        c.globalAlpha = detail
        c.fillStyle = kleur
        c.fillRect(a, b, w, h)
        if (!klein && w > 1 && h > 1) {
          // Lichtverloop langs de plint, ook als het zonlicht uit staat.
          const rand = Math.min(0.48, w * 0.22, h * 0.22)
          for (const [u, v] of [
            [a, b],
            [a + w, b],
            [a, b + h],
            [a + w, b + h],
          ]) {
            const g = c.createRadialGradient(u, v, 0, u, v, rand * 2.7)
            g.addColorStop(0, '#61412144')
            g.addColorStop(1, '#61412100')
            c.fillStyle = g
            c.fillRect(u, v, (u === a ? 1 : -1) * rand * 2.7, (v === b ? 1 : -1) * rand * 2.7)
          }
        }
        if (hier && !klein) {
          const zon = c.createLinearGradient(a, b, u, d)
          zon.addColorStop(0, '#fffae252')
          zon.addColorStop(1, '#d796310d')
          c.fillStyle = zon
          c.fillRect(a, b, w, h)
        }
        if (code === 'B1-04') {
          c.globalAlpha = detail * (klein ? 0.44 : 1)
          c.fillStyle = hier ? '#946139ae' : '#85847a62'
          for (const i of [-1, 1]) {
            c.fillRect(i * 4.665, -9.54, i * 0.24, 8.48)
            c.fillRect(i * 5.325, -9.54, i * 0.245, 8.48)
          }
          c.fillRect(-4.665, -7.77, 9.33, 0.23)
          if (fijn) {
            c.beginPath()
            for (let i = -34; i <= 34; i++) {
              const X = i * 0.427
              c.moveTo(X, -14.95)
              c.lineTo(X, -1.06)
            }
            for (let i = 0; i < 30; i++) {
              const Z = -1.06 - i * 0.459
              c.moveTo(-14.86, Z)
              c.lineTo(14.86, Z)
            }
            c.globalAlpha *= fijn * (hier ? 0.25 : 0.12)
            c.lineWidth = 0.85 / s
            c.strokeStyle = '#866e4c'
            c.stroke()
          }
        } else if (
          !klein &&
          w > 3 &&
          h > 3 &&
          code !== 'B1-06' &&
          code !== 'B1-08' &&
          code !== 'voorhal'
        ) {
          const t = opkomst(s, 12, 22)
          c.globalAlpha = detail * t
          c.lineWidth = 0.105
          c.strokeStyle = plank ? '#a3673e44' : '#7e725e34'
          c.strokeRect(a + 0.34, b + 0.34, w - 0.68, h - 0.68)
          if (fijn && (dienst.has(code) || steen.has(code))) {
            c.beginPath()
            for (let i = a + 0.95; i < u - 0.4; i += 0.61) {
              c.moveTo(i, b + 0.4)
              c.lineTo(i, d - 0.4)
            }
            for (let j = b + 0.95; j < d - 0.4; j += 0.61) {
              c.moveTo(a + 0.4, j)
              c.lineTo(u - 0.4, j)
            }
            c.globalAlpha *= fijn * 0.13
            c.lineWidth = 0.85 / s
            c.strokeStyle = '#5e796f'
            c.stroke()
          }
          if (fijn && plank) {
            c.beginPath()
            // Op deze schaal lezen een paar brede banen beter dan elke plank.
            c.fillStyle = '#9560340d'
            for (let i = a + 0.7; i < u - 0.48; i += 1.05)
              c.fillRect(i, b + 0.4, Math.min(0.525, u - 0.4 - i), h - 0.8)
            for (let i = a + 0.7; i < u - 0.48; i += 0.525) {
              c.moveTo(i, b + 0.4)
              c.lineTo(i, d - 0.4)
            }
            c.globalAlpha *= fijn * 0.115
            c.lineWidth = 1 / s
            c.strokeStyle = '#885f3b'
            c.stroke()
          }
        }
      }
      c.restore()
    }

    // Niveau 0 geeft de grote vaste stukken ook op het kompas, 1 de kleinere
    // meubels op het blad en 2 de achtergrond bij inzoomen.
    const stukken = []
    function zet(code, soort, x, y, w, d, niveau = 0) {
      stukken.push({ code, laag: /^(N|M|Z)-/.test(code) ? 1 : 0, soort, x, z: -y, w, d, niveau })
    }
    function tafels(code, plaatsen) {
      for (const [x, y, n = 1, rond = false] of plaatsen)
        zet(code, rond ? 'rond' : 'tafel', x, y, rond ? 1.12 : 1.28, rond ? 1.12 : 0.9, n)
    }

    // De twee voorste zuilen staan vrij, de achterste vallen in het loketblok.
    for (const x of [-5.125, 5.125]) zet('B1-04', 'zuil', x, 4.986, 0.84, 0.84)
    zet('B1-05', 'bureau', -3.16, 14.4, 1.8, 0.82, 1)
    zet('B1-06', 'bureau', -8.52, 14.27, 0.78, 0.62, 1)
    zet('B1-08', 'weegschaal', 6.42, 10.63, 0.93, 0.9)
    zet('B1-08', 'werk', 7.93, 10.64, 2, 0.76)
    zet('B2-01', 'toog', -49.28, 8.32, 1.02, 5.24)
    for (const x of [-54.418, -51.162])
      for (const y of [5.351, 11.632]) zet('B2-01', 'zuil', x, y, 0.6, 0.6, 1)
    for (const y of [5.98, 10.44]) zet('B2-01', 'tafel', -56.76, y, 0.9, 1.28, 1)
    tafels('B2-01', [
      [-52.8, 3.42, 0],
      [-55.52, 12.78],
      [-51.62, 13.42, 2],
    ])
    for (const x of [-46.29, -42.66]) zet('B3-01', 'kast', x, 8.2, 0.64, 4.5, 1)
    zet('B4-01', 'toog', -39.465, 8.678, 0.93, 6.735)
    tafels('B4-01', [
      [-38.27, 3.83],
      [-35.42, 3.83, 0],
      [-32.68, 3.83],
      [-36.52, 6.21, 2],
      [-33.34, 6.21, 2],
      [-34.26, 10.48],
      [-33.34, 12.78],
    ])
    tafels('B5-01', [
      [-29.35, 3.83, 0, true],
      [-26.36, 3.83],
      [-23.19, 3.83, 0],
      [-29.35, 6.17, 2],
      [-23.19, 6.17, 2, true],
      [-29.24, 11.91],
      [-23.3, 11.91],
    ])
    zet('B6-01', 'bank', -17.3, 9.5, 2.08, 0.84)
    zet('B6-01', 'rond', -17.42, 10.55, 0.8, 0.8, 2)

    // Schrijfbladen, sorteertafels en het loket aan de postzijde.
    zet('B8-01', 'bureau', 18.36, 11.78, 1.1, 2.65)
    zet('B8-01', 'bureau', 21.74, 12.02, 1.1, 2.65)
    zet('B8-01', 'kast', 18.72, 8.62, 3.55, 0.51, 1)
    zet('B8-04', 'werk', 36.83, 11.7, 3.48, 1)
    zet('B8-07', 'bureau', 25.32, 5.36, 1.02, 1.82)
    zet('B8-07', 'kast', 24.22, 7.53, 2.02, 0.52, 1)
    zet('B9-06', 'toog', 35.32, 4.93, 0.77, 4.04)
    for (const x of [46.85, 49.05]) zet('B10-01', 'werk', x, 4.37, 1.26, 2.72)
    zet('B10-01', 'bureau', 46.72, 10.4, 1.22, 2.6, 1)
    tafels('C5-04', [
      [-29.45, 55.9, 0, true],
      [-26.565, 55.9],
      [-29.45, 59.1],
      [-26.565, 59.1, 0, true],
    ])
    zet('C5-05', 'werk', -14.05, 57.5, 2.3, 0.91)
    zet('C5-05', 'werk', -10.72, 57.34, 0.9, 1.9, 1)
    for (const y of [20.0775, 24.289]) zet('D1-01', 'visitatie', -78.57, y, 13.98, 0.85)
    zet('D3-01', 'ketel', 99.05, 26.25, 6.1, 1.9)

    // Woning en keuken. De eettafel, bedden en fornuizen geven de schaal aan.
    zet('N-06', 'fornuis', 53.48, 12.63, 0.88, 1.23)
    zet('N-07', 'bed', 49.84, 12.74, 1.98, 1.4)
    zet('N-07', 'bed', 47.72, 14.45, 1.41, 0.84, 1)
    zet('N-10', 'kleed', 47.83, 4.42, 1.45, 0.95)
    zet('N-10', 'haard', 45.52, 4.33, 0.79, 1.14, 1)
    zet('Z-06', 'fornuis', -57.06, 12.411, 0.98, 2.25)
    for (const x of [-55.06, -50.72]) zet('Z-06', 'werk', x, 12.12, 1.25, 2.4)
    zet('Z-12', 'haard', -52, 3.49, 0.77, 1.2)
    // Lichte bovenzijde, donkere kop, warme langszijde. Teken het blad in
    // zijn eigen horizontale vlak, zodat ook een ronde tafel rond blijft.
    const eik = ['#ce9b66', '#8e5c3c', '#af7548']
    const noten = ['#995f3e', '#724932', '#865234']
    const ivoor = ['#ffebc1', '#ad825a', '#ca9e70']
    const groen = ['#92a995', '#546d61', '#738c78']
    const ijzer = ['#677977', '#384e4c', '#526562']
    const zand = ['#f3d9aa', '#a5805d', '#c69b6b']
    function meubel(c, p, s, co, si, diepte, lift, klein, fijn) {
      const { soort } = p
      let { w, d } = p
      if (soort === 'tafel' && d > w) {
        ;[w, d] = [d, w]
        ;[co, si] = [-si, co]
      }
      const px = 1 / s,
        lijn = Math.min(0.09, 0.79 * px)
      function boven(h, teken) {
        c.save()
        c.transform(co, si * diepte, -si, co * diepte, 0, -h * lift)
        teken()
        c.restore()
      }
      function vlak(x, z, b, t, kleur, rand, r = 0) {
        c.beginPath()
        if (r) c.roundRect(x - b / 2, z - t / 2, b, t, r)
        else c.rect(x - b / 2, z - t / 2, b, t)
        c.fillStyle = kleur
        c.fill()
        if (rand) {
          c.lineWidth = lijn
          c.strokeStyle = rand
          c.stroke()
        }
      }
      function blok(x, z, b, t, voet, h, verf) {
        const a = (co * b) / 2,
          l = (si * diepte * b) / 2,
          v = (-si * t) / 2,
          m = (co * diepte * t) / 2
        const u = x * co - z * si,
          y = (x * si + z * co) * diepte - voet * lift,
          H = (h - voet) * lift
        function kant(i, j, k, o, kleur) {
          c.beginPath()
          c.moveTo(i, j)
          c.lineTo(k, o)
          c.lineTo(k, o - H)
          c.lineTo(i, j - H)
          c.closePath()
          c.fillStyle = kleur
          c.fill()
        }
        const i = si < 0 ? -1 : 1,
          j = co < 0 ? -1 : 1
        kant(u + i * a - v, y + i * l - m, u + i * a + v, y + i * l + m, verf[1])
        kant(u - a + j * v, y - l + j * m, u + a + j * v, y + l + j * m, verf[2])
        boven(h, () => vlak(x, z, b, t, verf[0], klein ? null : '#503a296b'))
      }
      function schijf(r, h, kleur) {
        c.beginPath()
        c.ellipse(0, -h * lift, r, r * diepte, 0, 0, 2 * Math.PI)
        c.fillStyle = kleur
        c.fill()
        c.lineWidth = lijn
        c.strokeStyle = '#55342080'
        c.stroke()
      }
      if (soort === 'visitatie') {
        // Twee kwartbogen met de poort open aan de kop (D1-01, bankpad).
        const teken = p.z < -22 ? -1 : 1,
          straal = teken > 0 ? 1.8025 : 1.814
        const arm = new Path2D()
        arm.moveTo(w / 2, 0)
        arm.lineTo(-w / 2, 0)
        arm.arc(-w / 2, -teken * straal, straal, (teken * Math.PI) / 2, teken * 2.99, teken < 0)
        c.lineCap = 'butt'
        function baan(h, d, kleur) {
          boven(h, () => {
            c.lineWidth = d
            c.strokeStyle = kleur
            c.stroke(arm)
          })
        }
        baan(0, 1.14, '#613c243b')
        for (let i = 0; i < 5; i++) baan(i * 0.16, 0.78, '#895634')
        baan(0.73, 0.92, '#deaa68')
        baan(0.73, 0.75, '#9b6642')
        return
      }
      boven(0, () => {
        if (!klein) {
          vlak(0.04, 0.04, w + 0.48, d + 0.44, '#43220f0b', null, 0.22)
          vlak(0.04, 0.05, w + 0.3, d + 0.26, '#48221215', null, 0.16)
        }
        vlak(0.09, 0.14, w + 0.1, d + 0.15, '#69482927', null, 0.16)
        vlak(0.05, 0.07, w, d, '#59331a35', null, 0.12)
        if (soort === 'kleed') {
          vlak(0.05, 0, 2.7, 2.05, '#b57255', '#87452e', 0.05)
          vlak(0.05, 0, 2.46, 1.81, '#aa6549', '#f6d798', 0.04)
        }
      })
      if (soort === 'zuil') {
        blok(0, 0, w, d, 0, 0.24, zand)
        const r = w * 0.34,
          h = 1.36
        const g = c.createLinearGradient(-r, 0, r, 0)
        g.addColorStop(0, '#84644e')
        g.addColorStop(0.31, '#dfbf91')
        g.addColorStop(1, '#755943')
        schijf(r, 0.24, g)
        c.fillStyle = g
        c.fillRect(-r, -h * lift, 2 * r, (h - 0.24) * lift)
        schijf(r * 1.14, h - 0.1, '#97674b')
        schijf(r * 1.3, h, '#ffe7be')
        return
      }
      if (soort === 'ketel') {
        blok(0, 0, w, d, 0, 0.5, noten)
        boven(0.94, () => {
          const g = c.createLinearGradient(0, -d * 0.5, 0, d * 0.5)
          g.addColorStop(0, '#454e45')
          g.addColorStop(0.32, '#a8b2a1')
          g.addColorStop(1, '#36433f')
          vlak(0, 0, w, d, g, '#493f2d', 0.25)
          for (const x of [-0.4, -0.14, 0.14, 0.4]) vlak(x * w, 0, 0.115, d, '#3b4641')
        })
        return
      }
      if (soort === 'bank' || soort === 'bed') {
        blok(0, 0, w, d, 0, 0.29, noten)
        const bed = soort === 'bed'
        blok(0, 0, w, d, 0.29, 0.51, bed ? ivoor : groen)
        if (bed) {
          boven(0.52, () => {
            vlak(-w * 0.143, 0, w * 0.7, d * 0.95, '#9bafa3', '#738879', 0.07)
            vlak(w * 0.315, 0, w * 0.235, d * 0.79, '#fff5de', '#c7aa83', 0.12)
          })
          blok(w * 0.49, 0, 0.09, d, 0.29, 0.89, noten)
        } else blok(0, d * 0.4, w, 0.18, 0.51, 0.89, groen)
        return
      }
      const tafel = soort === 'tafel' || soort === 'rond' || soort === 'kleed'
      const toog = soort === 'toog',
        kast = soort === 'kast'
      const kachel = soort === 'fornuis' || soort === 'haard',
        schaal = soort === 'weegschaal'
      const h = toog ? 1.03 : kast ? 1.32 : kachel ? 0.97 : 0.76
      if (tafel && fijn > 0) {
        c.save()
        c.globalAlpha *= fijn
        for (const kant of [-1, 1]) {
          const x = kant * (w * 0.5 + 0.2)
          blok(x, 0, 0.35, 0.37, 0, 0.36, noten)
          blok(x, 0, 0.43, 0.46, 0.35, 0.46, groen)
          blok(x + kant * 0.17, 0, 0.09, 0.46, 0.45, 0.82, noten)
        }
        c.restore()
      }
      const voet = tafel ? 0.38 : toog ? 0.89 : 0.81
      blok(0, 0, w * voet, d * voet, 0, h - 0.105, kachel || schaal ? ijzer : noten)
      if (soort === 'rond') {
        schijf(w * 0.5, h - 0.1, '#956643')
        schijf(w * 0.5, h, ivoor[0])
      } else
        blok(0, 0, w, d, h - 0.13, h, kachel || schaal ? ijzer : tafel || soort === 'werk' ? ivoor : eik)
      if (klein) return
      boven(h, () => {
        if (tafel && fijn > 0) {
          c.save()
          c.globalAlpha *= fijn
          if (soort === 'rond') schijf(0.43 * w, 0, '#ffefcc')
          else vlak(0, 0, w - 0.12, d - 0.12, '#ffefcc', '#d3ac74', 0.045)
          c.restore()
        }
        if (soort === 'bureau') vlak(0, 0, w * 0.73, d * 0.7, '#6f8777', '#f7da95', 0.05)
        if (toog || kast) vlak(0, 0, w - 0.16, d - 0.16, toog ? '#865336' : '#a66e46', '#ffd98c', 0.06)
        if (schaal) vlak(0, 0, w * 0.82, d * 0.83, '#b9bca5', '#ffe6ab', 0.08)
        if (soort === 'fornuis')
          for (const i of [-1, 1]) {
            c.beginPath()
            c.arc(0, i * d * 0.24, Math.min(w, d) * 0.215, 0, Math.PI * 2)
            c.fillStyle = '#414c46'
            c.fill()
            c.lineWidth = lijn
            c.strokeStyle = '#edcf9f'
            c.stroke()
          }
        if (soort === 'kleed') vlak(0, 0, w - 0.04, d - 0.05, '#c38c69', '#e9c182')
      })
      if (schaal) {
        blok(-w * 0.38, 0, 0.12, 0.16, h, 1.31, ijzer)
        blok(-w * 0.38, 0, 0.24, 0.63, 1.28, 1.41, eik)
      }
    }

    // De zeven loketten delen één blad. De vijf recht vooruit krijgen glas op
    // het grote blad. De twee uiteinden volgen de afgeschuinde hoeken.
    function loketten(c, s, co, si, diepte, lift, klein) {
      const rand = [
        [-5.06, -1.05],
        [-4.01, 0],
        [4.01, 0],
        [5.06, -1.05],
      ]
      const h = 0.98
      c.save()
      c.transform(co, si * diepte, -si, co * diepte, 0, -h * lift)
      c.beginPath()
      for (const [a, b] of rand) c.lineTo(a, b)
      c.lineCap = 'butt'
      c.lineJoin = 'round'
      for (const [d, k] of [
        [0.93, '#754a30'],
        [0.76, '#edc586'],
        [0.58, '#99603a'],
      ]) {
        c.strokeStyle = k
        c.lineWidth = d
        c.stroke()
      }
      c.restore()
      if (klein || Math.abs(co) < 0.15) return
      function glas(x, z, hoek, aantal) {
        const u = Math.cos(hoek) * co - Math.sin(hoek) * si,
          v = Math.cos(hoek) * si + Math.sin(hoek) * co
        c.save()
        c.transform(u, v * diepte, 0, -lift, x * co - z * si, (x * si + z * co) * diepte - h * lift)
        c.globalAlpha *= opkomst(s, 11, 19) * opkomst(Math.abs(u), 0.1, 0.42)
        const breed = aantal * 1.46
        c.fillStyle = '#6d4931'
        c.fillRect(-breed / 2 - 0.08, 0, breed + 0.16, 1.05)
        for (let i = 0; i < aantal; i++) {
          const x = (i - (aantal - 1) / 2) * 1.46
          c.fillStyle = '#dca766'
          c.fillRect(x - 0.65, 0, 1.3, 0.99)
          c.fillStyle = '#49605a'
          c.fillRect(x - 0.55, 0.01, 1.1, 0.92)
          c.fillStyle = '#859b8f'
          c.fillRect(x - 0.54, 0.55, 1.08, 0.33)
          c.fillStyle = '#fff0c1'
          c.fillRect(x - 0.18, 0, 0.36, 0.25)
        }
        c.fillStyle = '#e7c18a'
        c.fillRect(-breed / 2 - 0.11, 1, breed + 0.22, 0.15)
        c.restore()
      }
      for (const i of [-1, 1]) glas(4.44 * i, -0.56, (-i * Math.PI) / 4, 1)
      glas(0, -0.08, 0, 5)
    }

    function inrichting(
      c,
      { w, h, s, x, z, laag, klein, voet, co, si, diepte, lift, snede, meubels, vaart = 0 },
    ) {
      if (laag !== 0 && laag !== 1) return
      const alfa = snede * (klein ? opkomst(s, 3.3, 5.8) : opkomst(s, 8, 14))
      if (!alfa) return
      const detail = klein
        ? [0.86 * (1 - 0.63 * vaart), 0, 0]
        : [1, opkomst(s, 12, 19), opkomst(s, 23, 33)]
      const fijn = klein ? 0 : opkomst(s, 25, 36)
      const groep = []
      for (const p of stukken) {
        if (p.laag !== laag || !detail[p.niveau]) continue
        const dx = p.x - x,
          dz = p.z - z
        const a = (dx * co - dz * si) * s,
          b = (dx * si + dz * co) * s * diepte
        const marge = (p.w + p.d + 2) * s * 0.5
        if (Math.abs(a) > w * 0.5 + marge || Math.abs(b + voet) > h * 0.5 + marge) continue
        groep.push({ a, b, p })
        if (meubels && detail[p.niveau] > 0.35 && p.code !== 'B1-05') {
          const u = w * 0.5 + a,
            v = h * 0.5 + b
          // Een lang blad onder een hoek laat vloer vrij aan beide kanten.
          const n = Math.ceil(p.w / 2)
          const breed = ((Math.abs(co) * p.w) / n + Math.abs(si) * p.d) * s * 0.5
          const diep = ((Math.abs(si) * p.w) / n + Math.abs(co) * p.d) * s * 0.5 * diepte
          for (let i = 0; i < n; i++) {
            const stap = ((i + 0.5) / n - 0.5) * p.w * s
            const l = u + stap * co,
              t = v + stap * si * diepte
            meubels.push([l - breed, t - diep - 0.84 * s * lift, l + breed, t + diep])
          }
        }
      }
      groep.sort((p, q) => p.b - q.b)
      c.save()
      c.lineJoin = 'round'
      c.lineCap = 'round'
      for (const { a, b, p } of groep) {
        c.save()
        c.globalAlpha = alfa * detail[p.niveau]
        c.translate(a, b)
        c.scale(s, s)
        meubel(c, p, s, co, si, diepte, lift, klein, fijn)
        c.restore()
      }
      c.restore()
    }

    function loketfront(c, { s, x, z, laag, klein, co, si, diepte, lift, snede, r }) {
      if (laag !== 0 || Math.abs(x) > r + 5.5 || Math.abs(z + 9.55) > r + 1) return
      const alfa = snede * (klein ? opkomst(s, 3, 5) : opkomst(s, 8, 14))
      if (!alfa) return
      const dx = -x,
        dz = -9.55 - z
      c.save()
      c.globalAlpha = alfa
      c.translate((dx * co - dz * si) * s, (dx * si + dz * co) * s * diepte)
      c.scale(s, s)
      loketten(c, s, co, si, diepte, lift, klein)
      c.restore()
    }

    return { vloerTint, vasteBalies, afwerking, stukken, inrichting, loketfront }
  })()
  lib.trapmaten = (() => {
    // Hart, loopvlak en stootborden uit het stationsmodel, in kijkermeters.
    // De z-as wijst naar het plein. Daardoor keert het teken van de hoek om.
    // De volgorde loopt vanaf de verdieping waarop de bron de maten opgeeft.
    const zuid = { x: -46.3, z: -3.1814, r: 1.124, gat: 1.19, spil: 0.105, rail: 1.064 }
    const reeks = (a, d, n) => Array.from({ length: n + 1 }, (_, i) => a + d * i)
    const spillen = [
      // dwarse greep aan het bordes, geen doorgaande leuning in deze schacht.
      {
        code: 'B3-04',
        x: -47.745,
        z: -5.351,
        r: 0.749,
        gat: 0.847458,
        spil: 0.052,
        van: 0,
        naar: -1,
        graden: reeks(-3.65, 26, 19),
      },
      // gedeeld_ketel.SCHACHT en k_d309
      {
        code: 'D3-09',
        x: 93.3,
        z: -17.6,
        r: 0.618,
        gat: 0.63,
        spil: 0.045,
        rail: 0.595,
        van: 0,
        naar: -1,
        graden: reeks(-217, 21.3, 16),
      },
      // torens/woningtrap en k_z03. Op het tussenbordes zet de trap zich
      // voort op dezelfde as. Er staat daar maar één spil in de doorsnede.
      { ...zuid, code: 'Z-01', van: 0, naar: 1, graden: reeks(-32, -395.5 / 27, 27) },
      { ...zuid, code: 'Z-03', van: 1, naar: 2, graden: reeks(-112.5, -14.648, 24) },
      // hoge_spil. De hoge traptoren heeft in de lokale kijker geen
      // doorgaande verbinding met de woningverdieping.
      {
        code: 'A4-01',
        x: 15.9,
        z: -1,
        r: 0.9,
        gat: 0.91,
        spil: 0.078,
        rail: 0.837,
        van: 0,
        naar: null,
        graden: [...reeks(23, 216 / 11, 10), ...reeks(239, 62 / 3, 2), ...reeks(301, 298 / 17, 17)],
      },
    ]

    const spilOp = (laag) =>
      spillen.filter(
        (t) =>
          t.van === laag ||
          (t.naar === laag && !spillen.some((u) => u.van === laag && u.x === t.x && u.z === t.z)),
      )

    // De rechte werkvloer loopt om de ronde wand naast het buffet heen.
    // Gebruik ook voor de onderdruk de vrije maat van het gat.
    function trapwanden(laag, blad) {
      if (laag !== 0) return blad
      const { x, z, gat } = spillen[0],
        r = gat + 0.133
      const eind = Math.acos((-48 - x) / r)
      const boog = Array.from({ length: 11 }, (_, i) => {
        const a = Math.PI + (Math.PI - eind) * (1 - i / 5)
        return [x + r * Math.cos(a), z + r * Math.sin(a)]
      })
      const wand = blad.wand.map((p) => {
        if (p[0] === -48 && p[1] === -6.73) return [-48, p[1], ...boog.flat(), -48, p[3]]
        if (p[0] === -48 && p[1] === -4.84) return [x + gat + 0.08, p[1], p[2], p[3]]
        return p
      })
      // Afgesloten achtkant rond de hoge spil tegen de gang naar de chef.
      wand.push([14.95, -0.95, 14.95, -1.43, 15.46, -1.99, 16.33, -1.99, 17.05, -1.38])
      return { ...blad, wand }
    }
    // Lijnen van de stootborden, van onder naar boven. Het eerste punt ligt
    // aan de leuning. Samenvallende punten vormen de spil van de waaiertreden.
    function noordtrap(laag) {
      const kap = laag > 0,
        begin = kap ? 52.47 : 52.2,
        eind = kap ? 53.957 : 52.63
      const a = [54.7, -6.14],
        b = [54.7, -5.68],
        voet = [52.15, -6.17]
      const lijnen = kap
        ? []
        : [
            [
              [52.2, -5.97],
              [51.304, -5.97],
            ],
            ...[
              [51.304, -6.28],
              [51.304, -6.65],
              [51.44, -7.16],
              [51.8, -7.16],
            ].map((p) => [voet, p]),
          ]
      for (const x of reeks(begin, (54.7 - begin) / 9, 9))
        lijnen.push([
          [x, -6.14],
          [x, -7.16],
        ])
      // De bovenste trap volgt de afgeschuinde hoeken van de toren.
      for (const punt of [
        [55.03, -7.16],
        [55.35, -6.94],
        [55.63, -6.7],
        [55.82, -6.43],
        [55.82, -6.14],
      ])
        lijnen.push([a, punt])
      for (const punt of [
        [55.82, -5.68],
        [55.82, -5.35],
        [55.6, -5.08],
        [55.32, -4.82],
        [55.03, -4.62],
      ])
        lijnen.push([b, punt])
      const n = kap ? 3 : 7
      for (const x of reeks(54.7, (eind - 54.7) / n, n))
        lijnen.push([
          [x, -5.68],
          [x, -4.62],
        ])
      return {
        lijnen,
        stijlen: kap ? [0, 4, 9, 14, 15, 20, 23] : [0, 5, 9, 14, 19, 20, 25, 29, 32],
        gat: [
          [eind, -6.14],
          [54.7, -6.14],
          [55.309, -6.978],
          [55.85, -6.437],
          [55.85, -5.335],
          [55.075, -4.56],
          [eind, -4.56],
        ],
      }
    }

    // D2-21. De twee trappen liggen recht boven elkaar tegen de muur.
    // Het portaal rechts ervan is de toegang en hoort vrij te blijven.
    function machinist(laag) {
      const kap = laag > 0,
        a = [87.235, -11.48],
        b = [87.235, -10.05],
        n = kap ? 8 : 6
      const lijnen = kap
        ? []
        : [
            [87.235, -12.36],
            [86.87, -12.36],
            [86.48, -12.235],
            [86.48, -11.79],
          ].map((p) => [a, p])
      const begin = kap ? -11.44 : -11.48
      for (const z of reeks(begin, (-10.05 - begin) / n, n))
        lijnen.push([
          [87.235, z],
          [86.48, z],
        ])
      const bocht = kap
        ? [
            [86.48, -9.848],
            [86.48, -9.614],
            [86.48, -9.295],
            [86.77, -9.24],
            [87.018, -9.24],
          ]
        : [
            [86.48, -9.737],
            [86.48, -9.295],
            [86.9, -9.24],
          ]
      for (const p of bocht) lijnen.push([b, p])
      lijnen.push([b, [87.28, -9.24]])
      return {
        lijnen,
        stijlen: kap ? [0, 4, 8] : [4, 7, 10],
        gat: [
          [86.44, -11.2],
          [87.28, -11.2],
          [87.28, -9.2],
          [86.44, -9.2],
        ],
      }
    }

    return { spillen, spilOp, trapwanden, noordtrap, machinist }
  })()
  lib.kaartdruk = (() => {
    // Kaartblad en kompas delen dezelfde druk. Alle lengtes zijn in modelmeters,
    // behalve de lijndiktes en de marges rond tekst (CSS-pixels).
    const { draai, grens } = lib.kaartpositie
    const { afwerking, vasteBalies, vloerTint } = lib.binnenwerk
    const { spilOp, trapwanden } = lib.trapmaten
    const inkt = '#493b2c',
      wand = '#705c44',
      papier = '#fdf3da',
      licht = '#f7e9ca'
    const overgang = (s, a, b) => grens((s - a) / (b - a), 0, 1)
    const deursterkte = (s, klein = false) => (klein ? overgang(s, 1.8, 2.4) : overgang(s, 7, 9))

    function pad(punten) {
      const p = new Path2D(),
        [x, z] = punten[0],
        [a, b] = punten.at(-1)
      p.moveTo((x + a) / 2, (z + b) / 2)
      punten.forEach(([x, z, r], i) => {
        const [u, v] = punten[(i + 1) % punten.length]
        if (r > 0) p.arcTo(x, z, u, v, r)
        else p.lineTo(x, z)
      })
      p.closePath()
      return p
    }
    function lijnen(rijen, dicht = false) {
      const p = new Path2D()
      for (const rij of rijen) {
        p.moveTo(rij[0], rij[1])
        for (let i = 2; i < rij.length; i += 2) p.lineTo(rij[i], rij[i + 1])
        if (dicht) p.closePath()
      }
      return p
    }
    function pen(c, p, kleur, dik) {
      c.strokeStyle = kleur
      c.lineWidth = dik
      c.stroke(p)
    }
    function vlak(c, p, kleur) {
      c.fillStyle = kleur
      c.fill(p)
    }
    function trap(x, z, w, h, dwars = false) {
      const p = new Path2D()
      p.rect(x, z, w, h)
      for (let i = 1; i < 5; i++) {
        if (dwars) {
          p.moveTo(x + (w * i) / 5, z)
          p.lineTo(x + (w * i) / 5, z + h)
        } else {
          p.moveTo(x, z + (h * i) / 5)
          p.lineTo(x + w, z + (h * i) / 5)
        }
      }
      return { x, z, w, h, dwars, p }
    }
    const treden = [
      trap(-5.4, 2.38, 10.8, 2.4),
      trap(-14.35, 0.04, 5.25, 1.64),
      trap(9.05, 0.04, 2.34, 1.64),
      trap(-7.3, -23.94, 6.35, 4.87, true),
      trap(-28.14, -24.12, 2.96, 2.74),
      trap(-3.85, -60.26, 2.9, 5.06),
    ]
    const boven = [trap(86.48, -11.48, 0.76, 2.24), trap(51.5, -7.16, 3.98, 2.6, true)]
    const trappen = {
      '-1': [
        ...treden.slice(3),
        trap(-53.45, -1.27, 3.8, 1.42, true),
        trap(83.25, -15.99, 3.9, 1.45, true),
      ],
      0: [...treden, ...boven],
      1: boven,
      2: [trap(86.48, -11.2, 0.76, 1.96), trap(53.96, -6.14, 1.69, 1.5, true)],
    }

    function drempels(laag) {
      return lijnen(
        laag.deuren.map(([x, z, dwars, w]) => {
          const r = w * 0.375
          return dwars ? [x, z - r, x, z + r] : [x - r, z, x + r, z]
        }),
      )
    }
    function drukker(data, kaart) {
      const druk = new Map()
      for (const [nr, blad] of Object.entries(data.lagen)) {
        const l = trapwanden(+nr, blad)
        const deuren = drempels(l)
        druk.set(+nr, {
          omtrek: lijnen(l.omtrek, true),
          gevel: lijnen(l.gevel),
          wand: lijnen(l.wand),
          balie: lijnen(l.balie),
          vast: lijnen(vasteBalies(+nr, l.balie)),
          deuren,
        })
      }
      const stoep = data.stoep.map(pad),
        gras = data.groen.map(pad)
      const straten = data.straten.map(pad),
        water = pad(data.water)
      const tram = lijnen(data.trams.map((p) => p.flat())),
        spoor = lijnen(data.sporen.map((p) => p.flat()))
      const bomen = new Path2D()
      for (const [x, z, r] of data.bomen) {
        bomen.moveTo(x + r * 0.68, z)
        bomen.arc(x, z, r * 0.68, 0, Math.PI * 2)
      }
      const perrons = lijnen(
        [
          [
            -185, -37.37, 197, -37.37, 197, -27.15, 183.7, -27.15, 183.7, -15.46, -101.3, -15.46, -101.3,
            -27.15, -185, -27.15,
          ],
          [-197, -65.47, 199, -65.47, 199, -49.53, -197, -49.53],
        ],
        true,
      )
      const helling = lijnen(
        [
          [-41.3, -28.08, 4.53, -28.08, 4.53, -18.97, -7.48, -18.97, -7.48, -24.05, -41.3, -24.05],
          [-57.75, -59.76, -33.5, -59.76, -33.5, -56.24, -57.75, -56.24],
          [33.9, -59.76, 61.47, -59.76, 61.47, -56.24, 33.9, -56.24],
        ],
        true,
      )
      function terrein(c, s, px, laag) {
        if (laag !== 0) {
          // De omtrek van de begane grond is het enige referentiepunt op de
          // andere bladen. Niets van het spoor schijnt door de kelder heen.
          vlak(c, druk.get(0).omtrek, '#d7c49955')
          if (laag === -1) vlak(c, perrons, '#f8eaca80')
          return
        }
        for (const p of straten) vlak(c, p, '#d6c6a6')
        for (const p of stoep) {
          vlak(c, p, licht)
          pen(c, p, '#b9a784', px * 0.72)
        }
        for (const p of gras) vlak(c, p, '#b5bd91')
        vlak(c, water, '#92b3a9')
        pen(c, tram, '#b5a586', px * 0.85 + 0.28)
        vlak(c, bomen, '#8fa575')
        c.fillStyle = '#cec0a3'
        c.fillRect(-240, -92, 480, 60)
        vlak(c, perrons, '#f1e4c4')
        pen(c, spoor, '#a3967d', px + Math.min(s * 0.58, 3.5) * px)
        if (s >= 4) pen(c, spoor, '#d4c8ae', Math.min(s * 0.58, 3.5) * px - 0.54 * px)
        vlak(c, helling, '#d8c9a9')
        pen(c, helling, '#bfac86', px * 0.7)
      }
      return function drukkaart(
        c,
        {
          x,
          z,
          hoek = 0,
          s,
          w,
          h,
          laag,
          actief,
          klein = false,
          diepte = 1,
          kap = 0,
          ruimtelijk = diepte !== 1,
        },
      ) {
        const px = 1 / s,
          r = Math.hypot(w, h / diepte) * 0.51 * px
        const k = kaart.lagen.get(laag).find((k) => k.code === actief),
          vel = druk.get(laag)
        const detail = klein ? overgang(s, 1.35, 2.3) : overgang(s, 7.65, 9.3) * (1 - kap)
        const deur = deursterkte(s, klein) * (1 - kap)
        c.save()
        c.translate(w / 2, h / 2)
        c.scale(1, diepte)
        c.rotate(hoek)
        c.scale(s, s)
        c.translate(-x, -z)
        c.lineJoin = 'round'
        c.fillStyle = laag === 0 ? '#e1d3b6' : '#eee1c4'
        c.fillRect(x - r, z - r, r * 2, r * 2)
        terrein(c, s, px, laag)
        vlak(c, vel.omtrek, papier)
        const ingericht = ruimtelijk && detail > 0 && (laag === 0 || laag === 1)
        if (ingericht)
          afwerking(c, kaart.lagen.get(laag), vel.omtrek, { x, z, r, s, klein, actief, detail })
        if (k) {
          c.save()
          c.clip(vel.omtrek)
          c.fillStyle = ingericht ? '#ffc25999' : '#f6cc82'
          if (k.code === 'B1-04') c.fillRect(-15.08, -15.18, 30.16, 14.23)
          else c.fillRect(k.a - 0.12, k.b - 0.12, k.c - k.a + 0.24, k.d - k.b + 0.24)
          if (detail) {
            c.globalAlpha = detail
            // De loketten zijn eilanden binnen de hal, ook bij een gekleurde hal.
            for (const a of kaart.lagen.get(laag)) {
              if (
                a === k ||
                a.oppervlak >= k.oppervlak ||
                a.x < k.a ||
                a.x > k.c ||
                a.z < k.b ||
                a.z > k.d
              )
                continue
              if (ingericht && k.code === 'B1-04' && (a.code === 'B1-06' || a.code === 'B1-08')) continue
              c.fillStyle = ingericht ? vloerTint(a.code) || papier : papier
              c.fillRect(a.a, a.b, a.c - a.a, a.d - a.b)
            }
          }
          c.restore()
        }
        if (detail > 0) {
          c.globalAlpha = detail
          if (!ruimtelijk)
            for (const { p } of trappen[laag] || [])
              pen(c, p, '#9b8666', px * grens(s * 0.045, 0.65, 1.3))
          if (!ruimtelijk)
            for (const { x: u, z: v, r: radius } of spilOp(laag)) {
              c.beginPath()
              c.arc(u, v, radius, 0, Math.PI * 2)
              for (let i = 0; i < 6; i++) {
                const hoek = (i * Math.PI) / 3
                c.moveTo(u, v)
                c.lineTo(u + radius * Math.cos(hoek), v + radius * Math.sin(hoek))
              }
              c.strokeStyle = '#9b8666'
              c.lineWidth = px * grens(s * 0.04, 0.65, 1.25)
              c.stroke()
            }
          c.lineCap = 'square'
          pen(c, ruimtelijk ? vel.vast : vel.balie, '#a08a66', px * grens(0.72 + s * 0.045, 1, 2.6))
          pen(c, vel.wand, wand, px * grens(1.05 + s * 0.063, 1.35, 4.1))
        }
        c.lineCap = 'square'
        const dik = px * grens(1.35 + s * 0.105, 1.45, 5.8)
        if (detail < 1) {
          c.globalAlpha = 1 - detail
          pen(c, vel.omtrek, '#64513a', dik)
        }
        if (detail > 0) {
          c.globalAlpha = detail
          pen(c, vel.gevel, inkt, dik)
        }
        if (deur > 0 && !ruimtelijk) {
          c.globalAlpha = deur
          c.lineCap = 'round'
          const d = px * grens(1.55 + s * 0.062, 1.8, 4.8)
          pen(c, vel.deuren, papier, d + 1.6 * px)
          pen(c, vel.deuren, '#207369', d)
        }
        c.restore()
      }
    }

    // In het overzicht dragen de gebouwen de naam. In een uitsnede moet een
    // kamernaam in zijn eigen vertrek passen, met vrije ruimte rondom de tekst.
    const overzicht = {
      0: [
        ['Stationshal', 0, -6.8, 27, 12],
        ['Zuidvleugel', -36.5, -8.6, 40, 11],
        ['Noordvleugel', 34, -8.6, 36, 11],
        ['Douane', -77, -22.3, 34, 11],
        ['Goederenloods', 72, -22.3, 32, 11],
        ['Ketelhuis', 103.4, -23.25, 17, 10],
      ],
      '-1': [
        ['Perrontunnel', 26, -58, 36, 3.52],
        ['Reizigerstunnel', 2, -40, 5.1, 22],
        ['Helling naar de tunnel', -19, -26, 40, 4],
        ['Bagagetunnel', 8.75, -37, 6.58, 31],
        ['Goederenkelder', 71.5, -18.9, 34, 6.2],
        ['Kelder', -52.86, -5.35, 9.7, 7.8],
      ],
      1: [
        ['Zuidvleugel', -36, -8, 40, 11],
        ['Noordvleugel', 34, -8, 36, 11],
        ['Woning', 85, -12.5, 7.5, 6.8],
      ],
      2: [
        ['Loodszolder', 72, -22, 32, 8.5],
        ['Kap', -52.8, -8, 9.9, 13],
        ['Kap', 49.45, -8, 9.9, 13],
      ],
    }
    const kort = {
      'B3-02': 'Buffetkamer',
      'B3-03': 'Kleine kamer',
      'B8-06': 'Arbeiders',
      'B9-02': 'Portaal',
      'B10-03': 'Dienstportaal',
      'D1-04': 'Visiteurs',
      'D1-15': 'Bewaarster',
      'D2-07': 'Verzending',
      'D2-11': 'Snelgoederen',
      'D2-16': 'Afgifte',
      'D2-15': 'Publiek',
      'D3-04': 'Privaat',
      'N-07': 'Slaapkamer',
      'Z-01': 'Woningentree',
      'B6-02': 'Kapsalon',
    }
    const onderdruk = new Set([
      'achter',
      'over',
      'goederen',
      'trap',
      'zij',
      'B3-04',
      'D3-09',
      'D2-19',
      'A4-01',
      'N-01',
      'B3-06',
      'N-02',
      'D2-21',
    ])
    function naamvak(k) {
      // Vermijd de trap, de loketten en de inliggende kamers bij het kiezen van het tekstvlak.
      switch (k.code) {
        case 'B1-04':
          return [0, -5.2, 28, 8]
        case 'C4-03':
          return [1.77, -21.6, 5.26, 4.7]
        case 'N-05':
          return [51.25, -8.86, 3.2, 2.7]
        case 'D2-11':
          return [74, -22.6, 13, 9]
        case 'B10-01':
          return [47.52, -8, 6.4, 12.4]
        case 'perron':
          return [27, -58, 38, 3.5]
        case 'Z-18':
          return [-23, -8, 14, 11]
        case 'B3-05':
          return [-52.85, -3.93, 9.5, 4.8]
        case 'B3-07':
          return [-52.85, -7.85, 9.5, 2.85]
        case 'M-06':
          return [72, -22.25, 32, 9]
        default:
          return [k.x, k.z, k.c - k.a, k.d - k.b]
      }
    }
    function opschriften(
      c,
      kaart,
      { x, z, s, hoek, w, h, laag, actief, diepte = 1, kap = 0, meubels, daken },
      bezet,
    ) {
      const rechtop = Math.abs(Math.sin(hoek)) > 0.7
      c.save()
      c.lineJoin = 'round'
      c.textAlign = 'center'
      c.textBaseline = 'middle'
      function schrijf(tekst, a, b, breed, hoog, soort, sterkte = 1) {
        if (sterkte <= 0) return
        const [dx, dz] = draai((a - x) * s, (b - z) * s, hoek)
        const ruimtelijk = diepte !== 1,
          opDak = ruimtelijk && soort === 'kop' && laag === 0
        const lift = opDak
          ? (tekst === 'Stationshal' ? 13.6 : 7.6) * s * kap
          : ruimtelijk && soort !== 'buiten'
            ? Math.min(s * 0.3, 8)
            : 0
        const u = w / 2 + dx,
          v = h / 2 + dz * diepte - lift
        const schuin = Math.min(Math.abs(Math.cos(hoek)), Math.abs(Math.sin(hoek)))
        // Houd horizontale opschriften vrij van de wand bij een schuine doorsnede.
        const marge = ruimtelijk && !opDak && soort !== 'buiten' ? 1 - 0.31 * schuin : 1
        const breedte = (rechtop ? hoog : breed) * s * marge,
          lengteVak = (rechtop ? breed : hoog) * s * diepte * marge
        if (u < 0 || v < 0 || u > w || v > h) return
        const buiten = soort === 'buiten',
          hoofd = soort === 'kop',
          hier = soort === 'hier'
        const px = hoofd
          ? grens(10 + s * 0.94, 12.5, 16)
          : buiten
            ? grens(9 + s * 0.7, 10.5, 12)
            : grens(11.5 + s * 0.14, 12.5, 15)
        const font = hoofd ? 'Georgia, serif' : '"Gill Sans", "Gill Sans Nova", sans-serif'
        c.font = (hier ? '600 ' : '500 ') + px + 'px ' + font
        if ('letterSpacing' in c) c.letterSpacing = (buiten ? 1.8 : hoofd ? 0 : 0.1) + 'px'
        const maat = (tekst) => c.measureText(tekst).width
        const regelhoogte = px * 1.14,
          rand = hoofd || buiten ? 4 : 6
        // Alleen lange assen op het overzicht mogen hun opschrift kantelen.
        // Een kamernaam op het loopplan blijft altijd horizontaal.
        const langs = (hoofd || buiten) && lengteVak > breedte * 1.6 && maat(tekst) + 2 * rand > breedte
        const ruimte = langs ? lengteVak : breedte,
          hoogte = langs ? breedte : lengteVak
        if (hoofd && maat(tekst) + 2 * rand > ruimte) {
          tekst =
            { Noordvleugel: 'Noord', Zuidvleugel: 'Zuid', Goederenloods: 'Loods', Stationshal: 'Hal' }[
              tekst
            ] || tekst
        }
        let regels = [tekst],
          lengte = maat(tekst)
        if (lengte + rand * 2 > ruimte && !buiten && !hoofd && tekst.includes(' ')) {
          const woorden = tekst.split(' ')
          for (let i = 1; i < woorden.length; i++) {
            const twee = [woorden.slice(0, i).join(' '), woorden.slice(i).join(' ')]
            const m = Math.max(...twee.map(maat))
            if (m < lengte) {
              regels = twee
              lengte = m
            }
          }
        }
        const half = lengte / 2,
          hoogteTekst = (regels.length * regelhoogte) / 2
        const vrij = hoofd || buiten ? 1.5 : ruimtelijk ? Math.min(s * 0.58 + 4, 18) : 3
        if (half + rand > ruimte / 2 || hoogteTekst + vrij > hoogte / 2) return
        // Een label mag om een pijl heen schuiven, nooit zijn kamer uit.
        const dw = langs ? hoogteTekst : half,
          dh = langs ? half : hoogteTekst
        const speelX = grens(breedte / 2 - dw - rand, 0, dw + 24),
          speelY = grens(lengteVak / 2 - dh - vrij, 0, dh + 26)
        const verschuivingen = [
          [0, 0],
          [0, -speelY],
          [0, speelY],
          [-speelX, 0],
          [speelX, 0],
        ]
        // Markeringen hebben altijd voorrang. Geef de voorkeur aan een vrij
        // stukje vloer en houd de naam ook in een kleine kamer leesbaar.
        const zoek = meubels?.length && !buiten && !hoofd
        if (zoek) {
          const dy = Math.min(lengteVak / 2 - dh - vrij, 2.1 * s * diepte)
          verschuivingen.splice(
            1,
            0,
            [0, -speelY * 0.5],
            [0, speelY * 0.5],
            [-speelX * 0.5, 0],
            [speelX * 0.5, 0],
          )
          verschuivingen.push(
            [0, -dy],
            [0, dy],
            [-speelX * 0.7, -speelY * 0.7],
            [speelX * 0.7, -speelY * 0.7],
            [-speelX * 0.7, speelY * 0.7],
            [speelX * 0.7, speelY * 0.7],
          )
        }
        let plek,
          kleinste = Infinity
        for (const [du, dv] of verschuivingen) {
          const links = u + du - dw - 5,
            rechts = u + du + dw + 5,
            top = v + dv - dh - 4,
            onder = v + dv + dh + 4
          if (links < 4 || rechts > w - 4 || top < 4 || onder > h - 4) continue
          if (bezet.some(([l, t, r, b]) => rechts > l && links < r && onder > t && top < b)) continue
          let overlap = 0
          if (zoek)
            for (const [l, t, r, b] of meubels)
              overlap +=
                Math.max(0, Math.min(rechts, r) - Math.max(links, l)) *
                Math.max(0, Math.min(onder, b) - Math.max(top, t))
          if (overlap < kleinste) {
            kleinste = overlap
            plek = { du, dv, vak: [links, top, rechts, onder] }
            if (!overlap) break
          }
        }
        if (plek) {
          const { du, dv, vak } = plek
          bezet.push(vak)
          c.save()
          c.translate(u + du, v + dv)
          if (langs) c.rotate(-Math.PI / 2)
          c.globalAlpha = sterkte
          c.fillStyle = opDak
            ? '#fff5d8'
            : buiten
              ? '#786344'
              : hier
                ? '#6a3616'
                : hoofd
                  ? inkt
                  : '#55442f'
          for (const [i, t] of regels.entries()) {
            const y = (i - (regels.length - 1) / 2) * regelhoogte
            if (buiten || ruimtelijk) {
              c.lineWidth = opDak ? 3.6 : kleinste ? 5 : 3
              c.strokeStyle = opDak ? '#35413cee' : '#f9ebceea'
              c.strokeText(t, 0, y)
            }
            c.fillText(t, 0, y)
          }
          c.restore()
          return true
        }
      }
      // Vanaf de spoorzijde neemt de hoge hal een deel van het plein in.
      const achter = overgang(-Math.cos(hoek), 0.05, 0.9)
      const pleinZ = 10 + 24 * kap * achter
      if (laag === 0)
        for (const l of [
          ['STATIONSPLEIN', 0, pleinZ, 40, 10],
          ['HOOFDPERRON', -19, -32.35, 54, 8.5],
          ['MIDDENPERRON', -6, -63.32, 54, 5.7],
        ]) {
          schrijf(...l, 'buiten', 1 - overgang(s, 24, 32))
        }
      if (daken && s > 4) {
        // Houd de namen onder de gevel, op vaste afstand van het huisje.
        // Laat ze weg bij overlap of zodra de schaal het detail zelf toont.
        const namen = {
          GTN: 'Tramhuisje',
          MBS: 'Wachtlokaal MBS',
          NOORD: 'Rijwielbewaarplaats',
          CEL: 'Telefooncel',
          HOK: 'Los hokje',
        }
        c.save()
        c.font = '500 13px "Gill Sans",sans-serif'
        c.lineWidth = 3.5
        if ('letterSpacing' in c) c.letterSpacing = '.2px'
        c.strokeStyle = '#fcf1d4'
        c.fillStyle = '#59452e'
        for (const d of daken) {
          const naam = namen[d.code]
          if (!naam) continue
          const klein = d.code === 'CEL' || d.code === 'HOK'
          const alfa = overgang(s, klein ? 10 : 4, klein ? 11.8 : 4.7) * (1 - overgang(s, 24, 32)) * kap
          if (!alfa) continue
          const u = w / 2 + d.x,
            v = h / 2 + (achter > 0.5 ? d.hoog - 15 : d.laag + 14),
            r = c.measureText(naam).width / 2 + 6
          if (
            u - r < 6 ||
            u + r > w - 6 ||
            v + 10 > h ||
            v < 10 ||
            bezet.some(([l, t, b, f]) => u + r > l && u - r < b && v + 10 > t && v - 10 < f) ||
            daken.some(
              (q) =>
                d !== q &&
                Math.abs(q.x - d.x) < r + 2 * s &&
                h / 2 + q.hoog < v + 10 &&
                h / 2 + q.laag > v - 10,
            )
          )
            continue
          bezet.push([u - r, v - 10, u + r, v + 10])
          c.globalAlpha = alfa
          c.strokeText(naam, u, v)
          c.fillText(naam, u, v)
        }
        c.restore()
      }
      if (s < 8.15 || kap > 0.48) {
        for (const [t, ...vak] of overzicht[laag] || []) {
          const zicht = kap ? 1 - overgang(s, 9.5, 11) : 1
          if (!schrijf(t, ...vak, 'kop', zicht) && t.endsWith('vleugel'))
            schrijf(t.slice(0, -7), ...vak, 'kop', zicht)
        }
      } else {
        for (const k of kaart.lagen.get(laag)) {
          if (onderdruk.has(k.code) || (k.oppervlak < 5 && s < 28)) continue
          // De vloer rondom de open weegschaal en kaartcontrole loopt door
          // in de hal. Zet het opschrift net voor de tafel, boven het looppad.
          const vak = meubels && k.code === 'B1-08' ? [8, -9.41, 5.2, 3.8] : naamvak(k)
          schrijf(kort[k.code] || k.naam, ...vak, k.code === actief ? 'hier' : 'kamer')
        }
      }
      c.restore()
    }

    return { deursterkte, lijnen, trappen, drempels, drukker, opschriften }
  })()
  lib.bijgebouwen = (() => {
    // Kleine architectuur van plein, flanken en middenperron. Hoogtes en

    // af met de ruimte op het scherm. Alle zijden draaien in de wereld mee.
    const { maten } = lib.bouwmaten
    const { grens } = lib.kaartpositie
    const { omloop } = lib.terrein

    const lei = ['#879ba0', '#4f676d', '#637e82', '#3b525a']
    const pan = ['#cf8b5e', '#8d4737', '#b55e3c', '#914835']
    const baksteen = ['#b57752', '#955337', '#c48258', '#ac6648']
    const pleister = ['#e3ce9f', '#ba9e72', '#f2dca8', '#d6ba88']
    const hout = ['#64847c', '#34514d', '#5e7b6e', '#46625c']
    const steen = '#f4d7a2',
      inkt = '#543e2e',
      ijzer = '#3d5354'
    const berging = maten.bij.find((g) => g.code === 'kolen')
    const zink = '#859895'

    function lijn(c, p, k, d) {
      c.beginPath()
      c.moveTo(...p[0])
      for (let i = 1; i < p.length; i++) c.lineTo(...p[i])
      c.strokeStyle = k
      c.lineWidth = d
      c.stroke()
    }
    function vlak(c, p, k, pen, d = 0.66) {
      c.beginPath()
      c.moveTo(...p[0])
      for (let i = 1; i < p.length; i++) c.lineTo(...p[i])
      c.closePath()
      c.fillStyle = k
      c.fill()
      if (pen) {
        c.strokeStyle = pen
        c.lineWidth = d
        c.stroke()
      }
    }
    function boog(c, x, h, b, t, licht = false) {
      const r = b * 0.5
      c.beginPath()
      c.moveTo(x - r, h)
      c.lineTo(x - r, t - r)
      c.arc(x, t - r, r, Math.PI, 0, true)
      c.lineTo(x + r, h)
      c.closePath()
      c.fillStyle = licht ? '#64746b' : '#363d37'
      c.fill()
      c.strokeStyle = steen
      c.lineWidth = 0.135
      c.stroke()
    }
    function glas(c, x, y, w, h, n) {
      c.fillStyle = '#496260'
      c.fillRect(x, y, w, h)
      c.fillStyle = '#94ada080'
      c.fillRect(x, y + h * 0.54, w, h * 0.4)
      c.strokeStyle = '#ffe2ab'
      c.lineWidth = 0.075
      c.strokeRect(x, y, w, h)
      c.fillStyle = '#eed1a1'
      for (let i = 1; i < n; i++) c.fillRect(x + (i * w) / n - 0.034, y, 0.068, h)
    }
    // Gevels in lokale meters. De kleinste details verdwijnen vóór ze een
    // onleesbaar patroon worden. De twee donkerste tinten houden dorpels vrij.
    function gevel(c, g, k, i, w, h, px, fijn) {
      const { code } = g
      const band = (y, t, k) => {
        c.fillStyle = k
        c.fillRect(0, y, w, t)
      }
      if (code === 'CEL') {
        glas(c, 0.085, 0.22, w - 0.17, h - 0.62, 2)
        band(h - 0.32, 0.205, '#f8eaca')
        band(0.16, 0.18, '#44605b')
        return
      }
      if (code === 'HOK') {
        if (i === 2) {
          c.fillStyle = '#575244'
          c.fillRect(0.96, 0, 0.37, h - 0.1)
          c.fillRect(2.2, 0, 0.66, h - 0.1)
        }
        return
      }
      band(0, Math.min(0.6, h * 0.17), '#664d3c')
      band(h - 0.22, 0.16, steen)
      if (px < 4 || k < 0.9) return
      if (code === 'GTN') {
        if (i % 2 === 0) {
          glas(c, 0.25, 1.14, w - 0.5, 1.61, 4)
          c.fillStyle = '#352a21'
          c.fillRect(w / 2 - 0.48, 0, 0.96, 2.4)
          c.fillStyle = '#a26a43'
          c.fillRect(w / 2 - 0.36, 0.19, 0.72, 0.69)
        } else {
          band(0.48, 0.16, '#86452c')
          band(0.93, 0.14, '#975339')
        }
        return
      }
      if (
        code === 'MBS' ||
        code === 'NOORD' ||
        code === 'achter' ||
        code === 'C5-07' ||
        code === 'C5-08'
      ) {
        const sein = code === 'C5-08',
          lang = code === 'NOORD' && w > 10
        const n = sein ? 1 : lang ? 6 : code === 'achter' ? (w > 8 ? 4 : 3) : code === 'MBS' ? 2 : 3
        const onder = sein ? 1.06 : code === 'C5-07' ? 1.32 : code === 'achter' ? 1.64 : 0.73
        const boven = sein ? 3.5 : code === 'achter' ? 2.54 : h - 0.43
        for (let j = 0; j < n; j++) {
          const b = w / n
          if (lang && i === 3 && (j === 2 || j === 3)) {
            c.fillStyle = '#443d32'
            c.fillRect(j * b + 0.15, 0.04, b - 0.3, boven)
          } else if (b > 0.5)
            glas(c, j * b + 0.13, onder, b - 0.26, boven - onder, fijn ? Math.ceil(b * 1.35) : 1)
        }
        if (code === 'achter') band(h - 0.74, 0.48, '#ecdbaf')
        return
      }
      if (code === 'kolen') {
        band(0.51, h - 0.75, '#765840')
        for (let j = 1.1; j < w; j += 1.35) {
          c.fillStyle = '#bb9166'
          c.fillRect(j, 0.48, 0.12, h - 0.7)
        }
        return
      }
      const privaat = code === 'C5-09',
        woning = code === 'woning'
      const laden = code === 'D2' && i === 2
      const n = privaat
        ? 5
        : code === 'pakketpost' && i === 2
          ? 1
          : code === 'D3' && i % 2 === 0
            ? 3
            : Math.max(1, Math.round(w / 3.34))
      band(h * 0.21, 0.13, '#ddbe8e')
      if (fijn) for (let y = 1.98; y < h - 0.55; y += 0.93) band(y, 0.105, '#f1ce948c')
      for (let j = 0; j < n; j++) {
        const b = w / n,
          x = (j + 0.5) * b
        const deur =
          (laden && j >= 3 && j <= 6) ||
          (code === 'pakketpost' && i === 2) ||
          (code === 'D1' && i === 2 && j === n - 2) ||
          (code === 'C5-04' && i === 1) ||
          (code === 'C5-05' && i === 3)
        const breed = Math.min(b * 0.68, privaat ? 0.85 : deur ? 2.45 : 1.75)
        if (breed * k < 1.2) continue
        const voet = deur ? 0.12 : privaat ? 2.3 : h * 0.235
        const top = woning ? h * 0.47 : h * 0.81
        boog(c, x, voet, breed, top, privaat)
        if (woning) boog(c, x, h * 0.6, breed * 0.93, h * 0.9)
        if (fijn) {
          c.fillStyle = steen
          c.fillRect(x - 0.04, voet, 0.08, top - voet)
          c.fillRect(x - breed * 0.5, top - breed * 0.5, breed, 0.09)
          if (deur) {
            c.fillStyle = '#8c5637'
            c.fillRect(x - breed * 0.45, voet + 0.08, breed * 0.9, 1.55)
          }
          if (j) {
            c.fillStyle = '#8a462e'
            c.fillRect(j * b - 0.135, 0.46, 0.24, h - 0.7)
          }
        }
      }
    }

    // Bewaar de zichtbare vlakken van de vrijstaande huisjes voor een tik
    // op de grote kaart. Een dakpunt valt vaak meters naast de grondvorm.
    function doelvlak(lijst, code, grond, boven) {
      if (!lijst || !grond.length) return
      const vorm = new Path2D()
      const doel = { vorm, code, x: 0, laag: -Infinity, hoog: Infinity }
      function voeg(p) {
        let zin = 0
        for (let i = 0; i < p.length; i++) {
          const [x, y] = p[i],
            [u, v] = p[(i + 1) % p.length]
          zin += x * v - u * y
          doel.laag = Math.max(doel.laag, y)
          doel.hoog = Math.min(doel.hoog, y)
        }
        // Alle deelvlakken krijgen dezelfde winding, ook over een nok heen.
        const rij = zin < 0 ? p.slice().reverse() : p
        vorm.moveTo(...rij[0])
        for (let i = 1; i < rij.length; i++) vorm.lineTo(...rij[i])
        vorm.closePath()
      }
      for (const [i, p] of grond.entries()) {
        const j = (i + 1) % grond.length
        doel.x += p[0] / grond.length
        voeg([p, grond[j], boven[j], boven[i]])
      }
      voeg(boven)
      lijst.push(doel)
      return voeg
    }

    // Een eigen tekenvlak per zichtbare gevel of dakvlak. Daarmee passen de
    // boognissen, glasstroken, dakkapellen en topgevels ook bij een schuine blik.
    function bijgebouw(c, p, veld, opbouw, minuut) {
      const { huis: g, x, z } = p,
        { s, diepte, lift, klein } = veld
      const { code, goot: h, nok, aslijn } = g
      const co = veld.co * g.co - veld.si * g.si,
        si = veld.si * g.co + veld.co * g.si
      const w = g.w * 0.5,
        d = g.d * 0.5,
        hoog = lift * s * opbouw
      const naar = (a, b, y = 0) => [
        x + (co * a - si * b) * s,
        (z + (si * a + co * b) * s) * diepte - y * hoog,
      ]
      const fijn = !klein && s > 5.8,
        detail = !klein && s > 2.45
      const pen = grens(s * 0.072, 0.5, 1.21)
      const metsel =
        code === 'GTN' || code === 'achter' || code === 'NOORD' || code === 'HOK' || code === 'MBS'
          ? pleister
          : code === 'C5-07' || code === 'CEL' || code === 'C5-08'
            ? hout
            : baksteen
      const dak = code === 'GTN' || code === 'MBS' || code === 'NOORD' ? pan : lei
      const om = omloop(w, d, g.hoek),
        grond = om.map((q) => naar(...q))
      function gevelvlak(a, b, teken) {
        const l = naar(...a),
          r = naar(...b),
          lengte = Math.hypot(a[0] - b[0], a[1] - b[1])
        const k = (l[0] - r[0]) / lengte
        if (k < 0.32 || hoog < 0.18) return
        c.save()
        c.transform(k, (l[1] - r[1]) / lengte, 0, -hoog, ...r)
        teken(lengte, k)
        c.restore()
      }
      function plaat(rij, y, mat = zink, dik = 0.155) {
        const laag = rij.map((q) => naar(...q, y - dik)),
          boven = rij.map((q) => naar(...q, y))
        for (let i = 0; i < rij.length; i++) {
          const j = (i + 1) % rij.length
          if (laag[i][0] > laag[j][0])
            vlak(c, [laag[i], laag[j], boven[j], boven[i]], '#4f4940', inkt, pen * 0.7)
        }
        vlak(c, boven, mat, '#414541', pen)
        if (detail) lijn(c, [...boven, boven[0]], '#ffe0a6ad', pen * 0.73)
      }
      function stam(a, b, voet, h, breed, k) {
        const l = naar(a, b, voet),
          r = naar(a, b, h)
        lijn(c, [l, r], k, Math.max(0.7, s * breed))
      }
      function schaduw(om, h) {
        const dr = grens(h * hoog * 0.23, 0.45, 14)
        vlak(
          c,
          om.map(([a, b]) => [a + dr * 0.72, b + dr]),
          '#59432a35',
        )
        vlak(
          c,
          om.map(([a, b]) => [a + 0.59, b + 1.23]),
          '#452b2047',
        )
      }
      if (code === 'PIJP') {
        // De achtkante voet verloopt naar een ronde, verjongende schacht.
        const vloer = berging.nok + 0.11,
          breed = 1.36 * s
        const [u, v] = naar(0, 0),
          voet = v - vloer * hoog
        c.beginPath()
        c.ellipse(u + breed * 0.18, voet + breed * 0.14, breed * 1.22, breed * diepte, 0, 0, 2 * Math.PI)
        c.fillStyle = '#41271365'
        c.fill()
        const profiel = [
          [vloer, 1.36],
          [9.16, 1.32],
          [9.9, 1.154],
          [16.42, 1],
          [17, 0.95],
          [27.36, 0.77],
          [29, 0.88],
          [nok, 0.93],
        ]
        const kleur = c.createLinearGradient(u - breed, v, u + breed, v)
        ;['#85492f', '#d89360', '#be7148', '#7d422d', '#512f25'].forEach((k, i) =>
          kleur.addColorStop(i / 4, k),
        )
        c.beginPath()
        c.ellipse(u, voet, breed, breed * diepte, 0, 0, Math.PI * 2)
        c.fillStyle = kleur
        c.fill()
        for (let i = 1; i < profiel.length; i++) {
          const [a, r] = profiel[i - 1],
            [b, q] = profiel[i]
          vlak(
            c,
            [
              [u - r * s, v - a * hoog + 0.15],
              [u + r * s, v - a * hoog + 0.15],
              [u + q * s, v - b * hoog - 0.15],
              [u - q * s, v - b * hoog - 0.15],
            ],
            kleur,
          )
          if (i % 2 === 0 || i === profiel.length - 1) {
            c.beginPath()
            c.ellipse(u, v - b * hoog, q * s, q * s * diepte, 0, 0, Math.PI)
            c.strokeStyle = i === 6 ? '#663521' : '#ebbd83'
            c.lineWidth = pen * 1.28
            c.stroke()
          }
        }
        c.beginPath()
        c.ellipse(u, v - nok * hoog, 0.93 * s, 0.93 * s * diepte, 0, 0, Math.PI * 2)
        c.fillStyle = '#412a20'
        c.fill()
        c.strokeStyle = '#e6ac76'
        c.lineWidth = pen
        c.stroke()
        return
      }
      if (code === 'laden') {
        const vloer = omloop(w, 0.48).map(([a, b]) => [a, b - d + 0.48])
        plaat(vloer, 0.52, '#d4a36c')
        for (let i = 0; i < 6; i++) stam((i / 5 - 0.5) * (g.w - 0.72), d - 0.23, 0, h, 0.14, ijzer)
        plaat(om, h, '#547175')
        if (detail)
          for (let i = 1; i < 6; i++)
            lijn(c, [naar((w * i) / 3 - w, -d, h), naar((w * i) / 3 - w, d, h)], '#dce0bb86', pen)
        return
      }
      schaduw(grond, h)
      const bovenzijde = om.map((q) => naar(...q, h))
      const tref =
        veld.daken && (g.z > 0 || code.startsWith('C5-'))
          ? doelvlak(veld.daken, code, grond, bovenzijde)
          : null
      for (let i = 0; i < om.length; i++) {
        const j = (i + 1) % om.length
        const a = grond[i],
          b = grond[j]
        if (a[0] <= b[0]) continue
        const u = bovenzijde[i],
          v = bovenzijde[j],
          kant = g.hoek ? Math.floor(i / 2) : i
        vlak(c, [a, b, v, u], metsel[kant], inkt, pen)
        if (a[0] - b[0] > 2.5 && h * hoog > 3.2) {
          gevelvlak(om[i], om[j], (breed, k) => gevel(c, g, k, i, breed, h, breed * k, fijn))
          lijn(c, [u, v], '#ffda9d', pen)
        }
      }
      if (h === nok) {
        const o = code === 'HOK' ? 0.35 : code === 'CEL' ? 0.067 : code === 'C5-07' ? 0.22 : 0.18
        const rand = omloop(w + o, d + o, g.hoek)
        if (tref) tref(rand.map((q) => naar(...q, h + 0.11)))
        plaat(
          rand,
          h + 0.11,
          code === 'HOK' || code === 'CEL' ? '#f0e2be' : code === 'kolen' ? '#534943' : zink,
        )
        if (detail && code !== 'CEL' && code !== 'HOK' && code !== 'kolen') {
          vlak(
            c,
            omloop(w - 0.15, d - 0.15, g.hoek).map((q) => naar(...q, h + 0.13)),
            '#667d7b',
            '#c1ccae',
            pen,
          )
          if (fijn)
            for (let i = -d + 0.9; i < d - 0.55; i += 1.36) {
              lijn(c, [naar(-w + 0.31, i, h + 0.13), naar(w - 0.31, i, h + 0.13)], '#ded9b64d', pen)
            }
        }
        return
      }
      if (aslijn === 'zij') {
        const a = naar(-w, -d, h),
          b = naar(w, -d, nok),
          e = naar(w, d, nok),
          f = naar(-w, d, h)
        if (co > 0) vlak(c, [f, e, naar(w, d, h)], baksteen[2])
        vlak(c, [a, b, e, f], lei[3], ijzer, pen)
        return
      }
      const tram = code === 'GTN',
        mbs = code === 'MBS',
        fiets = code === 'NOORD'
      const over = mbs ? 0.36 : fiets ? 0.3 : 0.12
      const l = tram ? maten.tram.dak * 0.5 : w + over,
        b = tram ? l : d + (mbs ? 0.63 : over)
      if (tram && s > 1) {
        const { paal, portaal, luifel } = maten.tram
        for (const a of [-paal, paal])
          for (const v of [-paal, paal]) {
            if (a * si + v * co < 0) continue
            stam(a, v, 0.07, h, 0.14, '#584134')
            stam(a, v, 0.07, 0.57, 0.29, steen)
          }
        if (detail)
          for (let i = 0; i < 4; i++) {
            const [a, t] = om[i * 2],
              [b, r] = om[(i * 2 + 1) % 8]
            const portiek = (j) => [
              (((a + b) / 2) * portaal) / d + (j * (a - b) * luifel) / (2 * maten.tram.breed),
              (((t + r) / 2) * portaal) / d + (j * (t - r) * luifel) / (2 * maten.tram.breed),
            ]
            gevelvlak(portiek(1), portiek(-1), (breed) => {
              c.fillStyle = '#b98155'
              c.fillRect(0, 0.1, breed, h - 0.1)
              c.fillStyle = steen
              c.fillRect(0.1, 0.14, breed - 0.2, h - 0.18)
              c.fillStyle = '#543c31'
              c.fillRect(breed / 2 - 0.49, 0.1, 0.98, 2.38)
              glas(c, breed / 2 - 0.39, 1.13, 0.78, 1.14, 2)
              if (fijn) c.fillRect(breed / 2 - 0.3, 0.38, 0.6, 0.54)
            })
          }
      }
      const rand = omloop(l, b)
      const xas = aslijn === 'x' || (aslijn === 'schild' && l > b)
      const m = tram ? 0 : aslijn === 'schild' ? Math.abs(l - b) : xas ? l : b
      const a = naar(xas ? -m : 0, xas ? 0 : -m, nok),
        e = naar(xas ? m : 0, xas ? 0 : m, nok)
      const noklijn = xas ? [a, e, e, a] : [a, a, e, e]
      const goot = rand.map((q) => naar(...q, h))
      const kanten = []
      for (let i = 0; i < 4; i++) {
        const j = (i + 1) % 4
        const p = goot[i],
          q = goot[j]
        const top = (aslijn === 'x' && i % 2 === 1) || (aslijn === 'z' && i % 2 === 0)
        if (top && p[0] <= q[0]) continue
        kanten.push({ i, j, p, q, top, volg: p[1] + q[1] })
      }
      for (const { i, j, p, q, top } of kanten.sort((k, l) => k.volg - l.volg)) {
        const u = noklijn[i],
          v = noklijn[j]
        const glans = c.createLinearGradient(
          (u[0] + v[0]) / 2,
          (u[1] + v[1]) / 2,
          (p[0] + q[0]) / 2,
          (p[1] + q[1]) / 2,
        )
        glans.addColorStop(0, '#ffffe131')
        glans.addColorStop(0.67, '#fff7dd00')
        glans.addColorStop(1, '#1e2d334c')
        const zijde = [p, q, v, u]
        if (tref) tref(zijde)
        vlak(c, zijde, top ? metsel[i] : dak[i], top ? inkt : '#363e3e', pen)
        if (!top) vlak(c, zijde, glans)
        if (p[0] <= q[0]) continue
        lijn(c, [p, q], '#ffe0ab', pen * 1.14)
        if (top) {
          gevelvlak(rand[i], rand[j], (breed, k) => {
            if (k * breed < 7) return
            if (!mbs) {
              const trap = code !== 'D3' && code !== 'woning',
                n = trap ? 5 : 1
              const dh = (nok - h) / n
              const punten = [[0, h]]
              for (let j = 0; j < n; j++) {
                const l = (j * breed) / (2 * n)
                if (trap) punten.push([l, h + dh * (j + 0.55)])
                punten.push([((j + 1) * breed) / (2 * n), h + dh * (j + (trap ? 0.55 : 1))])
              }
              const spiegel = punten
                .slice()
                .reverse()
                .map(([x, y]) => [breed - x, y])
              vlak(c, [...punten, ...spiegel], baksteen[i], steen, 0.135)
              if ((nok - h) * hoog > 6) {
                boog(c, breed / 2, h + 0.23, Math.min(1.47, breed * 0.2), h + (nok - h) * 0.76)
                if (breed > 8)
                  for (const x of [0.3, 0.7]) boog(c, breed * x, h + 0.24, 0.84, h + (nok - h) * 0.44)
              }
              lijn(
                c,
                [
                  [breed / 2, nok - 0.25],
                  [breed / 2, nok + 0.54],
                ],
                inkt,
                0.19,
              )
            }
          })
        } else if (detail && g.voor && i % 2 === 0) {
          const assen = i === 2 ? g.voor : g.achter
          gevelvlak(rand[i], rand[j], (breed, k) => {
            if (k < 1.6) return
            for (const as of assen) {
              const x = breed * 0.5 + (i === 2 ? 1 : -1) * (as - g.x)
              vlak(
                c,
                [
                  [x - 0.78, h + 0.12],
                  [x - 0.78, h + 1.6],
                  [x, h + 2.25],
                  [x + 0.78, h + 1.6],
                  [x + 0.78, h + 0.12],
                ],
                '#9c5e40',
                steen,
                0.13,
              )
              glas(c, x - 0.47, h + 0.17, 0.94, 1.26, 1)
            }
          })
        }
      }
      if (m > 0) lijn(c, [a, e], '#ffdda0c9', pen * 1.25)
      if (tram) {
        for (const [i, p] of rand.entries()) {
          const q = rand[(i + 1) % 4]
          gevelvlak(p, q, (breed, k) => {
            if (k * breed < 8) return
            const x = breed * 0.5
            vlak(
              c,
              [
                [x - 1.24, h - 0.16],
                [x - 0.87, h + 0.77],
                [x, h + 1.32],
                [x + 0.87, h + 0.77],
                [x + 1.24, h - 0.16],
              ],
              '#705039',
              '#ffdb95',
              0.14,
            )
            if (k * breed > 16) {
              const y = maten.tram.klok,
                r = Math.max(maten.tram.straal, Math.min(0.5, 5.1 / s))
              c.fillStyle = '#ffedbe'
              c.beginPath()
              c.arc(x, y, r, 0, Math.PI * 2)
              c.fill()
              c.strokeStyle = ijzer
              c.lineWidth = 0.095
              c.stroke()
              if (r * k > 3)
                for (const [tijd, l] of [
                  [720, 0.55],
                  [60, 0.86],
                ]) {
                  const t = (minuut * Math.PI * 2) / tijd
                  lijn(
                    c,
                    [
                      [x, y],
                      [x + Math.sin(t) * r * l, y + Math.cos(t) * r * l],
                    ],
                    ijzer,
                    0.19 * r,
                  )
                }
            }
          })
        }
        stam(0, 0, nok - 0.08, 8.75, 0.57, '#723b2a')
        stam(0, 0, 8.52, 8.83, 0.83, steen)
        stam(0, 0, 8.82, maten.tram.spits, 0.11, inkt)
        if (detail) lijn(c, [naar(-0.63, 0, 9.52), naar(0.66, 0, 9.52)], inkt, pen)
      }
      if (mbs) {
        stam(-1.75, 1, 3.04, 4.23, 0.16, inkt)
        const teken = (v) =>
          gevelvlak([v * 1.27, 0], [-v * 1.27, 0], (breed, k) => {
            c.fillStyle = '#f0daae'
            c.fillRect(0, nok, breed, 0.98)
            if (k * breed > 17 && hoog > 5) {
              c.fillStyle = ijzer
              c.scale(1, -1)
              c.textAlign = 'center'
              c.textBaseline = 'middle'
              c.font = 'bold .78px Georgia'
              c.fillText('MBS', breed / 2, -nok - 0.47)
            }
          })
        teken(1)
        teken(-1)
        if (co > 0)
          plaat(
            [
              [-1.88, d],
              [-0.65, d],
              [-0.65, d + 1.25],
              [-1.88, d + 1.25],
            ],
            2.33,
            ijzer,
          )
      }
      if (fiets) {
        if (si < 0)
          plaat(
            [
              [-3.5, -2],
              [-1.15, -2],
              [-1.15, 1.8],
              [-3.5, 1.8],
            ],
            3.4,
            ijzer,
          )
        stam(0, -5.75, nok - 0.17, nok + 1.2, 0.37, inkt)
      }
      if (code === 'aanbouw') stam(-1, 0, nok - 0.25, nok + 1.74, 0.64, baksteen[1])
      if (code === 'D3') {
        const z0 = -4.75
        const blok = omloop(1.62, 1.56).map(([a, b]) => [a, b + z0])
        for (let i = 0; i < 4; i++)
          gevelvlak(blok[i], blok[(i + 1) % 4], (breed) => {
            c.fillStyle = ijzer
            c.fillRect(0, 8.35, breed, 1.08)
            if (detail) glas(c, 0.11, 8.48, breed - 0.22, 0.79, 4)
          })
        for (const k of [-1, 1])
          vlak(
            c,
            [
              naar(k * 1.8, z0 - 1.7, 9.41),
              naar(k * 1.8, z0 + 1.7, 9.41),
              naar(0, z0 + 1.7, 10.75),
              naar(0, z0 - 1.7, 10.75),
            ],
            lei[k + 1],
            ijzer,
            pen,
          )
      }
    }

    return { bijgebouw }
  })()
  lib.perronkap = (() => {
    // De twee grote boogkappen en de lagere kap langs het hoofdperron.
    // Het dak blijft op de maquette doorzichtig boven de wachthuizen en
    // trappen. Eén boogprofiel per kap, ook bij het draaien van de kaart.
    const { maten } = lib.bouwmaten
    const { grens } = lib.kaartpositie

    const kappen = maten.kappen.map(([l, r, b, v, voet, straal, laag, hoog], i) => {
      const z = (v + b) * 0.5
      const h = (t) => voet + Math.sqrt(Math.max(0, straal ** 2 - t * t))
      const dwars = (n) =>
        Array.from({ length: n + 1 }, (_, i) => {
          const u = b - z + (i * (v - b)) / n
          return [u + z, h(u)]
        })
      const assen = []
      for (let a = 5 + 10 * Math.ceil((l - 5) / 10); a <= r; a += 10) assen.push(a)
      return {
        l,
        r,
        b,
        v,
        z,
        i,
        assen,
        laag: laag - 0.55,
        hoog: hoog - 0.55,
        boog: dwars(12),
        klein: dwars(4),
        top: h(0),
      }
    })

    function perronkap(c, kap, veld, factor) {
      const { s, x, z, co, si, diepte, lift, klein, r } = veld
      const { l: van, r: tot, assen, b, v, i } = kap
      const l = Math.max(van, x - r - 9),
        u = Math.min(tot, x + r + 9)
      if (l >= u) return
      const naar = (a, t, h) => [
        ((a - x) * co - (t - z) * si) * s,
        ((a - x) * si + (t - z) * co) * s * diepte - h * lift * factor * s,
      ]
      const boog = klein ? kap.klein : kap.boog
      const profiel = (a) => boog.map(([z, h]) => naar(a, z, h))
      const voor = co >= 0 ? v : b,
        achter = co >= 0 ? b : v
      function pad(p) {
        c.beginPath()
        c.moveTo(...p[0])
        for (let j = 1; j < p.length; j++) c.lineTo(...p[j])
      }
      function lijn(p, k, d) {
        pad(p)
        c.strokeStyle = k
        c.lineWidth = d
        c.stroke()
      }
      function vlak(p, k) {
        pad(p)
        c.closePath()
        c.fillStyle = k
        c.fill()
      }
      const pen = grens(s * 0.115, 0.58, 1.52)
      const steun = i === 2 ? 4.47 : kap.laag
      const stap = klein && s < 1.6 ? 3 : 1
      const xs = assen.filter((a, j) => j % stap === 0 && a >= l && a <= u)
      const kolommen = (t) => {
        // Aan de gevel en op de gemene goot heeft de kap geen tweede rij.
        if ((i === 0 && t === v) || (i === 2 && t === v)) return
        const g = i === 2 ? steun : kap.hoog
        c.beginPath()
        for (const a of xs) {
          const o = naar(a, t, 0),
            h = naar(a, t, g)
          c.moveTo(...o)
          c.lineTo(...h)
          if (!klein && s > 3.4)
            for (const d of [-1, 1]) {
              c.moveTo(...naar(a, t, steun - 1.6))
              c.lineTo(...naar(a + d * 1.52, t, steun))
            }
        }
        c.strokeStyle = '#405450b0'
        c.lineWidth = pen * 1.4
        c.stroke()
        if (i !== 2 && s > 1.85) {
          vlak([naar(l, t, steun), naar(u, t, steun), naar(u, t, g), naar(l, t, g)], '#63969836')
          lijn([naar(l, t, steun), naar(u, t, steun)], '#36504eb0', pen)
        }
        lijn([naar(l, t, g), naar(u, t, g)], '#3c5754bc', pen * 1.45)
      }
      c.save()
      c.lineCap = c.lineJoin = 'round'
      c.globalAlpha *= i === 2 ? 0.76 : i === 1 ? 0.79 : 1
      kolommen(achter)
      const links = profiel(l),
        rechts = profiel(u)
      const vulling = c.createLinearGradient(...naar(l, achter, kap.hoog), ...naar(l, voor, kap.hoog))
      vulling.addColorStop(0, '#42606385')
      vulling.addColorStop(0.42, '#9fb5a966')
      vulling.addColorStop(0.58, '#b4c7b66b')
      vulling.addColorStop(1, '#42676988')
      // Het aaneengesloten dakvlak krijgt één wassing, zonder donkere
      // stapeling van de transparante banen bij sterk verkorte aanzichten.
      vlak([...links, ...rechts.slice().reverse()], vulling)
      const n = boog.length - 1
      if (!klein && i !== 2) {
        for (const j of [3, 9]) lijn([links[j], rechts[j]], '#40656569', pen)
      }
      lijn([links[n / 2], rechts[n / 2]], '#f7f1cfbb', pen * 1.35)
      for (const a of xs) lijn(profiel(a), '#34535470', pen)
      if (l === van) lijn(links, '#344e4bb5', pen * 1.38)
      if (u === tot) lijn(rechts, '#344e4bb5', pen * 1.38)
      kolommen(voor)
      const j = voor === b ? 0 : n
      lijn([links[j], rechts[j]], '#f3e5bcb5', pen * 0.94)
      c.restore()
    }

    return { kappen, perronkap }
  })()
  lib.leuning = (() => {
    // Zichtbare delen van een leuning in de orthografische kaart. Op dezelfde
    // beeldpositie ligt het hoogste punt het dichtst bij het oog. Een vlak en
    // een lijnstuk hebben daar allebei een lineair verlopende hoogte. Zo kunnen
    // we achterliggende stukken exact weglaten zonder tweede renderbuffer.
    function dekvlak(p, h) {
      const [x, y] = p[0],
        a = p[1][0] - x,
        b = p[1][1] - y
      const u = p.at(-1)[0] - x,
        v = p.at(-1)[1] - y,
        det = a * v - b * u
      if (Math.abs(det) < 0.001) return
      const vlak = typeof h === 'number',
        hoog = vlak ? h : h[0]
      const dx = vlak ? 0 : ((h[1] - hoog) * v - (h.at(-1) - hoog) * b) / det
      const dy = vlak ? 0 : ((h.at(-1) - hoog) * a - (h[1] - hoog) * u) / det
      let l = x,
        r = x,
        t = y,
        d = y
      const randen = []
      const teken = Math.sign(det)
      for (let i = 0; i < p.length; i++) {
        const [x0, y0] = p[i],
          [x1, y1] = p[(i + 1) % p.length]
        const nx = (y0 - y1) * teken,
          ny = (x1 - x0) * teken
        randen.push([nx, ny, -nx * x0 - ny * y0, 0])
        l = Math.min(l, x0)
        r = Math.max(r, x0)
        t = Math.min(t, y0)
        d = Math.max(d, y0)
      }
      // Een stijl die op het vlak staat mag dat vlak raken.
      randen.push([dx, dy, hoog - dx * x - dy * y - 0.001, -1])
      return { l, r, t, d, randen }
    }

    function zichtbaar(a, b, vlakken) {
      const [x, y, h] = a,
        [u, v, k] = b
      const l = Math.min(x, u),
        r = Math.max(x, u),
        t = Math.min(y, v),
        d = Math.max(y, v)
      let delen = [[0, 1]]
      buiten: for (const vlak of vlakken) {
        if (!vlak || vlak.r < l || vlak.l > r || vlak.d < t || vlak.t > d) continue
        let van = 0,
          tot = 1
        for (const [nx, ny, c, nh] of vlak.randen) {
          const f = nx * x + ny * y + c + nh * h,
            g = nx * u + ny * v + c + nh * k
          if (f < 0 && g < 0) continue buiten
          if (f < 0) van = Math.max(van, f / (f - g))
          if (g < 0) tot = Math.min(tot, f / (f - g))
          if (van >= tot) continue buiten
        }
        const over = []
        for (const [i, j] of delen) {
          if (van > i) over.push([i, Math.min(van, j)])
          if (tot < j) over.push([Math.max(tot, i), j])
        }
        delen = over
        if (!delen.length) break
      }
      return delen
    }

    return { dekvlak, zichtbaar }
  })()
  lib.trapwerk = (() => {
    // Trappen zijn volumes met een bovenkant en stootborden. De plaats en de
    // looprichting zijn die van de kijker. De verticale maat is die van de
    // maquette. Hoge trappen blijven daardoor onder de snijrand van het gebouw.
    const { maten } = lib.bouwmaten
    const { grens } = lib.kaartpositie
    const { spilOp, noordtrap, machinist } = lib.trapmaten
    const { dekvlak, zichtbaar } = lib.leuning

    const steen = ['#e6d9bb', '#c6b499', '#a19179', '#735d46', '#584434', '#fff5dc']
    const hardsteen = ['#e0dbcb', '#b4b1a3', '#959486', '#69665b', '#45433c', '#fff7e2']
    const eiken = ['#efc788', '#c69057', '#a46d45', '#784731', '#532a1b', '#ffe4aa']
    const vlak = (x, z, u, v) => [
      [x, z],
      [u, z],
      [u, v],
      [x, v],
    ]
    const rond = (x, z, u, v, r) => [
      [x, z],
      [u, z],
      [u, v - r],
      [u - 0.3 * r, v - 0.29 * r],
      [u - r, v],
      [x + r, v],
      [x + 0.3 * r, v - 0.29 * r],
      [x, v - r],
    ]
    const toe = (x, z, hoek, r) => [x + r * Math.cos(hoek), z + r * Math.sin(hoek)]
    const draai = (p, q, t) => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]

    // Ook de zijkanten verspringen. De achterrand sluit aan op de plint.
    const stoepen = [
      [-4.64, 4.64, 2.38, 3.67, 0.36],
      [-14.65, -8.9, -0.95, 0.82, 0.29],
      [8.93, 11.53, -0.95, 0.82, 0.29],
    ].map(([l, r, z, v, d]) =>
      Array.from({ length: 4 }, (_, i) => rond(l - i * d, z, r + i * d, v + 0.36 * i, 0.14 + 0.02 * i)),
    )

    // Kortere stoepen van de woning, de kapsalon en de post. De gevels op
    // het overzicht en de wandassen op de doorsnede hebben elk een eigen dikte.
    const ingangen = [
      [-46.3, 0.72],
      [-16.8, 0.88],
      [29.71, 1.08],
    ]
    const zijstoepen = ingangen.map(([a, w]) =>
      Array.from({ length: 4 }, (_, i) =>
        rond(a - w - 0.048 * i, -2.16, a + w + 0.048 * i, -1.89 + 0.26 * i, 0.075),
      ),
    )
    const gevelstoep = ingangen.map(([a, w]) =>
      Array.from({ length: 4 }, (_, i) =>
        rond(
          a - w - 0.05 * i,
          -maten.vleugels[0].voor,
          a + w + 0.05 * i,
          -maten.vleugels[0].voor + 0.32 + 0.29 * i,
          0.07,
        ),
      ),
    )

    function opstappen(c, veld, metRoute, gevel = null) {
      const { s, x, z, laag, klein, snede, r, co, si, diepte, lift, vaart } = veld
      if (laag > 2 || (laag !== 0 && snede < 0.05) || s < 1.55 || (gevel && (co < 0.12 || s < 2.6)))
        return
      const teZien = (a, b, m) => Math.abs(a - x) < r + m && Math.abs(b - z) < r + m
      const fijn = klein ? 0 : grens((s - 12) / 12, 0, 1)
      const relief = metRoute ? 0.62 : 1
      const pas = grens(s * 0.036, 0.56, 1.35)
      const projecteer = ([a, b], hoog = 0) => {
        const dx = a - x,
          dz = b - z
        return [(dx * co - dz * si) * s, ((dx * si + dz * co) * diepte - hoog * lift * relief) * s]
      }
      function pad(p) {
        c.beginPath()
        c.moveTo(...p[0])
        for (let i = 1; i < p.length; i++) c.lineTo(...p[i])
        c.closePath()
      }
      function lijn(a, b, kleur, d) {
        c.beginPath()
        c.moveTo(...a)
        c.lineTo(...b)
        c.strokeStyle = kleur
        c.lineWidth = d
        c.stroke()
      }
      function verloop(p, q, ...kleuren) {
        const g = c.createLinearGradient(...p, ...q)
        kleuren.forEach((k, i) => g.addColorStop(i / (kleuren.length - 1), k))
        return g
      }
      // Gesloten, gestapelde platen. Bij een halve slag komen de zij- en
      // achterkant in beeld. Alleen de naar de camera gerichte vlakken tekenen.
      function blok(om, laag, hoog, kleur, neus = true) {
        const boven = om.map((p) => projecteer(p, hoog)),
          onder = om.map((p) => projecteer(p, laag))
        const a = onder[0],
          b = boven[0],
          h = a[1] - b[1]
        const warm = fijn ? verloop(b, a, kleur[4], kleur[3], kleur[2]) : kleur[3]
        for (let i = 0; i < om.length; i++) {
          const j = (i + 1) % om.length,
            p = boven[i],
            q = boven[j]
          if (q[0] >= p[0]) continue
          pad([p, q, onder[j], onder[i]])
          wand(p, q, onder[j], onder[i], hoog, laag)
          c.fillStyle = warm
          c.fill()
          if (h > 1) {
            lijn(onder[i], onder[j], '#3120148a', pas)
            if (h > 2) lijn(p, q, '#4529107a', pas * 1.6)
          }
        }
        pad(boven)
        dek(boven, hoog)
        c.fillStyle = klein
          ? kleur[1]
          : verloop(boven[0], boven[Math.floor(om.length / 2)], kleur[1], kleur[0])
        c.fill()
        c.strokeStyle = '#57402e8c'
        c.lineWidth = pas * 0.83
        c.stroke()
        if (neus)
          for (let i = 0; i < om.length; i++) {
            const p = boven[i],
              q = boven[(i + 1) % om.length]
            if (q[0] < p[0]) lijn(p, q, kleur[5], pas * 1.13)
          }
        return boven
      }
      function schaduw(om, h) {
        const vloer = om.map((p) => projecteer(p, h))
        pad(vloer)
        c.lineWidth = grens(0.48 * s, 1.7, 11)
        c.strokeStyle = '#43250d15'
        c.stroke()
        c.lineWidth = grens(0.22 * s, 1, 6)
        c.strokeStyle = '#462e1b31'
        c.stroke()
        c.fillStyle = '#5944315a'
        c.fill()
      }
      // Geef de stijlen hun werkelijke voet op een trede. Het handhout mag
      // boven het vloervlak uitsteken, het deel eronder blijft in het trapgat.
      const metHek = !klein && s > 9 && !metRoute
      const vlakken = []
      const dek = (p, h) => {
        if (metHek) vlakken.push(dekvlak(p, h))
      }
      const wand = (p, q, u, v, h, k) => dek([p, q, u, v], [h, h, k, k])
      function railing(punten, gat) {
        if (!metHek) return
        const dik = grens(s * 0.06, 0.92, 2.38)
        const rand = gat?.map((q) => projecteer(q))
        const punt = (plek, h) => [...projecteer(plek, h), h]
        const delen = []
        function staaf(a, b, regel) {
          for (const [i, j] of zichtbaar(a, b, vlakken)) {
            const snij = a[2] / (a[2] - b[2])
            const stuk = (i, j) =>
              delen.push({
                a: draai(a, b, i),
                b: draai(a, b, j),
                regel,
                diep: rand && a[2] + ((b[2] - a[2]) * (i + j)) / 2 < -0.00001,
              })
            if (rand && snij > i && snij < j) {
              stuk(i, snij)
              stuk(snij, j)
            } else stuk(i, j)
          }
        }
        const koppen = punten.map(([plek, h, top = h + 0.425, stijl = true]) => {
          const kop = punt(plek, top)
          if (stijl) staaf(punt(plek, h), kop, false)
          return kop
        })
        for (let i = 1; i < koppen.length; i++) staaf(koppen[i - 1], koppen[i], true)
        for (const onder of rand ? [true, false] : [false]) {
          c.save()
          c.globalAlpha *= grens((s - 9) / 7, 0, 1)
          if (onder) {
            pad(rand)
            c.clip()
          }
          for (const { a, b, regel, diep } of delen) {
            if (!!diep !== onder) continue
            if (regel) {
              lijn(a, b, '#492d1c', dik * 1.6)
              lijn([a[0], a[1] - 0.28 * dik], [b[0], b[1] - 0.28 * dik], '#e8c388', dik * 0.67)
            } else lijn(a, b, '#4e392b', dik * 0.78)
          }
          c.restore()
        }
      }
      function stijgend(a, b, r, teken) {
        const [x, z] = projecteer([a, b])
        veld.opgangen.push({ x, z, straal: r * s + 5, alfa: c.globalAlpha, teken })
      }
      function bordes(schijven) {
        const kleinste = schijven[0],
          l = kleinste[0][0],
          u = kleinste[1][0]
        const voorgevel = kleinste[0][1] < -2
        const stap = gevel
          ? 0.185 * gevel.hoogte
          : (voorgevel ? 0.22 : 0.28) + 0.11 * grens((13 - s) / 8, 0, 1)
        schaduw(schijven[3], 0)
        for (let i = 3; i >= 0; i--) {
          const h = stap * (4 - i),
            ring = schijven[i]
          const p = blok(ring, h - stap, h, hardsteen)
          // Een donkere voeg direct achter de neus houdt ook bij tegenlicht
          // de afzonderlijke treden en hun afgeronde uiteinden zichtbaar.
          if (i) {
            const onder = schijven[i - 1].map((q) => projecteer(q, h))
            pad(onder)
            c.strokeStyle = '#5949394f'
            c.lineWidth = grens(s * 0.14, 1.1, 4.6)
            c.stroke()
          }
          // Een lichte neus en echt donker stootbord moeten ook op
          // overzichtsschaal van de schaduw van de luifel te onderscheiden zijn.
          if (s < 14 && co > 0.08) {
            const d = grens(s * 0.165, 0.52, 1.55)
            lijn([p[4][0], p[4][1] + d], [p[5][0], p[5][1] + d], '#554537', d * 1.14)
            lijn(p[4], p[5], '#fff4d9', d)
          }
          if (fijn > 0) {
            c.save()
            c.globalAlpha *= fijn
            const z0 = i ? schijven[i - 1][4][1] : ring[0][1],
              z1 = ring[4][1]
            const n = Math.max(2, Math.round((u - l) / 1.69))
            for (let j = 1; j < n; j++) {
              const a = l + ((u - l) * (j + (i % 2 ? 0.28 : 0))) / n
              lijn(projecteer([a, z0], h), projecteer([a, z1], h), '#53463742', pas * 0.72)
            }
            // Slijtstrook op de voorrand van iedere trede.
            lijn(p[4], p[5], '#fffae7', pas * 1.25)
            c.restore()
          }
        }
      }

      // De lokale v-as wijst omlaag langs de trap. Bij een trapgat eindigt de
      // laatste trede onder het blad, met een zichtbaar bordes en beklede wangen.
      function schacht(om, hoog, laag, kleur) {
        const top = om.map((p) => projecteer(p, hoog)),
          bodem = om.map((p) => projecteer(p, laag))
        pad(top)
        c.strokeStyle = '#fff6df'
        c.lineWidth = pas * 4.6
        c.stroke()
        c.strokeStyle = '#65472f'
        c.lineWidth = pas * 2
        c.stroke()
        c.clip()
        c.fillStyle = kleur[3]
        c.fill()
        for (let i = 0; i < om.length; i++) {
          const j = (i + 1) % om.length
          if (top[j][0] <= top[i][0]) continue
          pad([top[i], top[j], bodem[j], bodem[i]])
          c.fillStyle = verloop(top[i], bodem[i], kleur[2], kleur[3], kleur[4])
          c.fill()
          lijn(top[i], top[j], '#533c28b0', pas * 2)
          lijn(top[i], bodem[i], '#39271c80', pas * 1.5)
        }
        pad(bodem)
        c.fillStyle = kleur[3]
        c.fill()
      }
      function vlucht(
        a,
        b,
        dx,
        dz,
        breed,
        lang,
        n,
        hoog,
        laag,
        kleur,
        diep = false,
        rust = 0,
        leuning = false,
        samen = false,
      ) {
        const punt = (u, v) => [a + dz * u + dx * v, b - dx * u + dz * v]
        const rand = breed / 2
        const omtrek = (v) => [punt(-rand, 0), punt(rand, 0), punt(rand, v), punt(-rand, v)]
        const om = omtrek(lang + rust)
        c.save()
        if (diep && !samen) schacht(om, hoog, laag, kleur)
        else if (!diep) schaduw(om, laag)
        const aantal = klein
          ? Math.max(3, Math.min(n, Math.round((lang * s) / 3.6)))
          : Math.max(3, Math.min(n, Math.round((lang * s) / 5.4)))
        const daal = (hoog - laag) / aantal,
          loop = lang / aantal
        const zij = (u, i, h) => projecteer(punt(u, i * loop), h)
        const naarVoren = dx * si + dz * co > 0
        // De wang is één dicht zaagprofiel. Geen horizontale lijnen door
        // de hele zijwand als de camera evenwijdig aan de trap staat.
        const kant = dx * co - dz * si > 0 ? -rand : rand
        const randlijn = [zij(kant, 0, laag)]
        for (let i = 0; i < aantal; i++) {
          const t = hoog - i * daal
          const p = zij(kant, i, t),
            q = zij(kant, i + 1, t)
          randlijn.push(p, q)
          if (metHek) wand(p, q, zij(kant, i + 1, laag), zij(kant, i, laag), t, laag)
        }
        randlijn.push(zij(kant, aantal, laag))
        pad(randlijn)
        c.fillStyle = verloop(zij(kant, 0, hoog), zij(kant, 0, laag), kleur[2], kleur[3], kleur[4])
        c.fill()
        c.lineWidth = pas
        c.strokeStyle = kleur[4]
        c.stroke()
        if (!naarVoren && !diep) {
          const p = zij(-rand, 0, hoog),
            q = zij(rand, 0, hoog),
            u = zij(rand, 0, laag),
            v = zij(-rand, 0, laag)
          pad([p, q, u, v])
          wand(p, q, u, v, hoog, laag)
          c.fillStyle = kleur[3]
          c.fill()
        }
        for (let j = 0; j < aantal; j++) {
          const i = naarVoren ? j : aantal - j - 1
          const h = hoog - i * daal
          const links = zij(-rand, i, h),
            rechts = zij(rand, i, h)
          const u = zij(-rand, i + 1, h),
            v = zij(rand, i + 1, h)
          const a = zij(-rand, i + 1, h - daal),
            b = zij(rand, i + 1, h - daal)
          pad([links, rechts, v, u])
          dek([links, rechts, v, u], h)
          c.fillStyle = klein ? kleur[0] : verloop(links, u, kleur[2], kleur[1], kleur[0], kleur[0])
          c.fill()
          if (diep || samen) {
            c.fillStyle = 'rgba(52,37,22,' + (0.43 * i) / aantal + ')'
            c.fill()
          }
          if (naarVoren) {
            pad([u, v, b, a])
            wand(u, v, b, a, h, h - daal)
            c.fillStyle = verloop(u, a, kleur[4], kleur[3], kleur[2])
            c.fill()
            lijn(a, b, '#25160e73', pas)
          }
          lijn(u, v, kleur[5], pas * (klein ? 0.78 : 0.95))
          lijn(links, rechts, '#412f1d60', pas * 0.86)
        }
        c.restore()
        if (leuning && metHek)
          for (const e of [-kant, kant]) {
            const stijlen = [0, Math.floor(aantal / 2), aantal - 1].map((i) => {
              const f = i === 0 ? 0.12 : i === aantal - 1 ? 0.88 : 0.5
              return [
                punt(e * 0.87, (i + f) * loop),
                hoog - i * daal,
                hoog - (i + f - 0.12) * daal + 0.425,
              ]
            })
            railing(stijlen, diep ? om : null)
          }
      }

      // Afzonderlijke waaiertreden in de toren en in de loods. De binnenste
      // stijl hoort bij de bocht, niet bij het midden van het portaal.
      function keertrap({ lijnen, stijlen, gat }, hoogte) {
        const af = laag === 2
        const stap = hoogte / lijnen.length
        const peil = (i) => (af ? -hoogte : 0) + (i + 1) * stap
        c.save()
        if (af) schacht(gat, 0, -hoogte, eiken)
        else schaduw([...lijnen.map((l) => l[0]), ...lijnen.map((l) => l[1]).reverse()], 0)
        for (let i = 0; i < lijnen.length - 1; i++) {
          const [a, b] = lijnen[i],
            [u, v] = lijnen[i + 1]
          const p = [a, b, v]
          if (Math.hypot(u[0] - a[0], u[1] - a[1]) > 0.001) p.push(u)
          if ((b[0] - a[0]) * (v[1] - a[1]) < (b[1] - a[1]) * (v[0] - a[0])) p.reverse()
          const h = peil(i),
            t = blok(p, h - stap - 0.11, h, eiken, false)
          lijn(projecteer(a, h), projecteer(b, h), '#ffdfaa', pas * 0.8)
          if (af) {
            pad(t)
            c.fillStyle = 'rgba(62,36,17,' + (-0.46 * h) / hoogte + ')'
            c.fill()
          }
        }
        c.restore()
        if (metHek) {
          const punten = stijlen.map((i) => [lijnen[i][0], peil(i), peil(i) + 0.46])
          railing(punten, af ? gat : null)
        }
      }

      function spil(t) {
        const { x: a, z: b, r, gat, graden, code, rail } = t
        const op = laag === t.van ? t.naar === null || t.naar > laag : t.van > laag
        const [u, v] = projecteer([a, b])
        veld.vrij?.push([
          veld.w / 2 + u - gat * s,
          veld.h / 2 + v - gat * s * 1.6,
          veld.w / 2 + u + gat * s,
          veld.h / 2 + v + gat * s * 0.73,
        ])
        const rond = (straal, n) =>
          Array.from({ length: n }, (_, i) => toe(a, b, (i * 2 * Math.PI) / n, straal))
        // Alleen de open sector is uitgespaard in het bovenste bordes.
        const sector = op
          ? null
          : code === 'D3-09'
            ? [-217, 17]
            : code === 'Z-03'
              ? [graden.at(-1) + 360, graden[12] + 360]
              : null
        const ring = sector
          ? [
              [a, b],
              ...Array.from({ length: 25 }, (_, i) =>
                toe(a, b, ((sector[0] + ((sector[1] - sector[0]) * i) / 24) * Math.PI) / 180, gat),
              ),
            ]
          : rond(gat, 32)
        const as = Math.max(0.067, t.spil),
          kolom = rond(as, 12)
        const rand = op ? null : ring,
          diep = op ? 0 : -r * 0.98
        // Lees vanaf het bordes op deze laag tot aan de snijhoogte.
        // Meerdere omwentelingen op elkaar zouden de opgang aan het oog onttrekken.
        const hoeken = laag === t.van ? graden : graden.slice().reverse()
        let m = 1
        while (m < hoeken.length - 1 && Math.abs(hoeken[m + 1] - hoeken[0]) < 304) m++
        const aantal = Math.min(m, klein ? 6 : Math.max(7, Math.round(r * s * 0.38)))
        const stap = (r * (op ? 1.12 : 0.98)) / aantal,
          teken = op ? 1 : -1
        const hoek = (i) => (hoeken[Math.round((i * m) / aantal)] * Math.PI) / 180
        const h = (i) => teken * stap * (i + 1)
        const top = op ? h(aantal - 1) + 0.36 : 0.4
        const hout = code === 'Z-01' || code === 'Z-03' ? eiken : hardsteen
        const stijlen = []
        c.save()
        if (!op) schacht(ring, 0, diep, eiken)
        blok(kolom, diep, op ? top : 0, hout, false)
        for (let j = 0; j < aantal; j++) {
          const i = op ? j : aantal - j - 1
          const l = Math.min(hoek(i), hoek(i + 1)),
            k = Math.max(hoek(i), hoek(i + 1)),
            midden = (l + k) / 2
          const y = h(i)
          const trede = [
            toe(a, b, l, as * 0.9),
            toe(a, b, l, r),
            toe(a, b, midden, r),
            toe(a, b, k, r),
            toe(a, b, k, as * 0.9),
          ]
          if (!klein) {
            // De spil boven het loopvlak blijft vóór achterliggende treden.
            const rand = as * s
            c.save()
            c.beginPath()
            c.rect(u - 2 * s, v - 3 * s, 4 * s, 6 * s)
            const yy = projecteer([a, b], y)[1]
            c.moveTo(u + rand, yy)
            c.ellipse(u, yy, rand, rand * diepte, 0, 0, Math.PI)
            c.lineTo(u - rand, v - 2 * s)
            c.lineTo(u + rand, v - 2 * s)
            c.closePath()
            c.clip('evenodd')
          }
          const blad = blok(trede, y - stap, y, eiken, false)
          if (!op) {
            pad(blad)
            c.fillStyle = 'rgba(53,30,17,' + (0.54 * (i + 1)) / aantal + ')'
            c.fill()
          }
          const naar = hoek(i) > hoek(i + 1) === op
          const p = blad[naar ? 4 : 0],
            q = blad[naar ? 3 : 1]
          lijn(p, q, '#5c3726aa', pas * 1.1)
          if (!klein) lijn([p[0], p[1] - 0.7], [q[0], q[1] - 0.7], '#ffe4b5', pas * 0.58)
          if (!klein) c.restore()
          if (rail && metHek) {
            stijlen.push([toe(a, b, midden, rail), y, y + 0.388, i % 2 === 0 || i === aantal - 1])
          }
        }
        c.restore()
        if (!op) {
          if (code === 'B3-04') {
            const l = -0.689
            const p = toe(a, b, l, 0.075),
              q = [-46.71, -6.202]
            blok([p, q, [-46.71, -5.417], toe(a, b, hoek(0), 0.075)], -0.074, 0, eiken)
            railing([
              [p, 0],
              [draai(p, q, 0.5), 0],
              [q, 0],
            ])
          }
          blok(kolom, 0, top, hout, false)
        }
        if (rail) railing(stijlen, rand)
        if (sector) {
          const p = toe(a, b, (sector[1] * Math.PI) / 180, as)
          const q = ring.at(-1)
          const steun = code === 'D3-09' ? [[[q[0], -18.24], 0]] : []
          railing([[p, 0], [draai(p, q, 0.5), 0], [q, 0], ...steun])
        }
        blok(rond(as * 1.18, 12), top - 0.052, top + 0.018, hout, false)
      }

      c.save()
      c.lineCap = c.lineJoin = 'round'
      c.globalAlpha = (laag === 0 ? 1 : snede) * (1 - 0.12 * vaart)
      if (gevel) {
        // De bovenste trede ligt net op de dorpel, vóór de verticale gevel.
        c.globalAlpha = gevel.alfa * grens((co - 0.12) / 0.25, 0, 1)
        for (const [i, [a]] of ingangen.entries()) {
          if (a > gevel.links && a < gevel.rechts && teZien(a, -maten.vleugels[0].voor, 3))
            bordes(gevelstoep[i])
        }
        c.restore()
        return
      }
      if (laag === 0)
        for (const stoep of stoepen) {
          const p = stoep[0]
          if (teZien((p[0][0] + p[1][0]) / 2, p[0][1], 6)) bordes(stoep)
        }
      if (laag === 0 && snede > 0.05) {
        c.save()
        c.globalAlpha *= snede
        for (const [i, [a]] of ingangen.entries()) if (teZien(a, -2.16, 3)) bordes(zijstoepen[i])
        c.restore()
      }
      if (laag <= 0) {
        const diep = laag === 0
        const peil = diep ? 0 : 1.88
        // Perrontrap C4-03. Twee steken in de lengte, tussenbordes,
        // een kwartslag op het onderste bordes en vier dwarstreden.
        if (teZien(-1.5, -21.5, 7)) {
          c.save()
          const uitsparing = vlak(-7.5, -23.19, 4.5, -18.99)
          if (diep) schacht(uitsparing, 0, -1.92, steen)
          const delen = [
            () =>
              vlucht(
                -7.5,
                -21.09,
                1,
                0,
                4.2,
                3.128,
                10,
                peil,
                peil - 1.01,
                hardsteen,
                diep,
                0,
                false,
                true,
              ),
            () => blok(vlak(-4.372, -23.19, -2.6775, -18.99), peil - 1.88, peil - 1.01, hardsteen),
            () =>
              vlucht(
                -2.6775,
                -21.09,
                1,
                0,
                4.2,
                2.6775,
                9,
                peil - 1.01,
                peil - 1.88,
                hardsteen,
                diep,
                0,
                false,
                true,
              ),
            () => blok(vlak(0, -23.19, 4.5, -18.99), peil - 2.37, peil - 1.88, hardsteen),
          ]
          if (si < 0) delen.reverse()
          for (const teken of delen) teken()
          if (diep) {
            pad(uitsparing.map((q) => projecteer(q)))
            c.fillStyle = verloop(
              projecteer([-7.35, -21]),
              projecteer([4.5, -21]),
              '#40240900',
              '#37251336',
              '#291b108f',
            )
            c.fill()
            c.strokeStyle = '#462f1b85'
            c.lineWidth = pas * 3.5
            c.stroke()
          }
          c.restore()
          // De leuning langs de twee tegelwanden loopt vlak door op het
          // tussenbordes. Alleen het balustradehek blijft op perronhoogte.
          if (metHek) {
            const zijden = co > 0 ? [-22.995, -19.185] : [-19.185, -22.995]
            for (const z0 of zijden) {
              const p = (a, h) => [[a, z0], peil - h]
              railing(
                [
                  p(-7.37, 0),
                  p(-5.79, 0.505),
                  p(-4.31, 1.01),
                  p(-2.71, 1.01),
                  p(-1.35, 1.01 + (0.87 * 4) / 9),
                  p(0.08, 1.88),
                  p(0.46, 1.88),
                ],
                diep ? uitsparing : null,
              )
            }
            if (diep)
              for (const z0 of [-23.26, -18.92])
                railing(
                  [-7.35, -5.85, -4.33, -2.61, -1.23, 0.08, 1.55, 3.04, 4.5].map((x0) => [
                    [x0, z0],
                    0,
                    0.56,
                  ]),
                )
          }
          if (!diep) vlucht(2.26, -23.19, 0, -1, 4.48, 1.19, 4, 0, -0.49, hardsteen, false)
        }
        if (teZien(-26.66, -22.7, 3))
          vlucht(
            -26.66,
            -21.4,
            0,
            -1,
            2.9,
            2.7,
            9,
            peil * 0.6,
            peil * 0.6 - 1.12,
            hardsteen,
            diep,
            0.35,
            true,
          )
        if (teZien(-3.9, -57.7, 6)) {
          const h = diep ? 0 : 1.21
          vlucht(-2.41, -60.44, 0, 1, 2.82, 1.15, 4, h, h - 0.52, hardsteen, diep, 0.45)
          vlucht(-2.41, -54.86, 0, -1, 2.82, 1.15, 4, h, h - 0.52, hardsteen, diep, 0.45)
          vlucht(-3.8, -57.66, -1, 0, 3.29, 1.75, 6, h - 0.52, h - 1.2, hardsteen, diep, 0.75, true)
          if (!diep) vlucht(-5.41, -53.12, 1, 0, 2.8, 1.62, 6, 0.87, 0.2, hardsteen)
        }
        if (teZien(-51.5, -0.4, 3))
          vlucht(
            -49.54,
            -0.48,
            -1,
            0,
            1.22,
            2.48,
            8,
            peil * 0.58,
            peil * 0.58 - 1.1,
            steen,
            diep,
            0.89,
            true,
          )
        if (snede < 0.05) {
          c.restore()
          return
        }
        c.globalAlpha *= snede
        if (teZien(85, -15, 3))
          vlucht(
            87.16,
            -14.98,
            -1,
            0,
            1.33,
            3,
            9,
            peil * 0.65,
            peil * 0.65 - 1.28,
            steen,
            diep,
            0.74,
            true,
          )
      }
      if (laag >= 0) {
        if (teZien(53.5, -5.9, 3)) {
          const [u, v] = projecteer([54.6, -5.8])
          veld.vrij?.push([
            veld.w / 2 + u - s * 1.54,
            veld.h / 2 + v - s * 1.52,
            veld.w / 2 + u + s * 1.6,
            veld.h / 2 + v + s,
          ])
          if (laag === 2) keertrap(noordtrap(laag), 1.35)
          else stijgend(53.6, -5.9, 3.8, () => keertrap(noordtrap(laag), laag === 0 ? 1.54 : 1.26))
        }
        if (teZien(86.86, -10.7, 3)) {
          if (laag === 2) keertrap(machinist(laag), 1.04)
          else stijgend(86.86, -10.7, 2.7, () => keertrap(machinist(laag), 1.04))
        }
      }
      for (const t of spilOp(laag))
        if (teZien(t.x, t.z, 2)) {
          const op = laag === t.van ? t.naar === null || t.naar > laag : t.van > laag
          if (op) {
            schaduw(
              Array.from({ length: 24 }, (_, i) => toe(t.x, t.z, (i * Math.PI) / 12, t.r * 0.9)),
              0,
            )
            stijgend(t.x, t.z, t.r * 2.7, () => spil(t))
          } else spil(t)
        }
      c.restore()
    }
    // Teken een opgang vóór de muren aan de overkant. Voor een wand tussen
    // trap en kijker knippen we alleen het profiel van die wand weg. De zijde
    // volgt uit de lijn ter hoogte van de trap, ook bij een lange schuine wand.
    function opgangen(c, veld, muren) {
      for (const { x, z, straal, alfa, teken } of veld.opgangen) {
        c.save()
        c.lineCap = c.lineJoin = 'round'
        c.globalAlpha = alfa
        for (const { a, b, u, v, hoog, breed } of muren) {
          const r = breed * 0.5 + 0.52
          if (
            Math.min(a, u) - r > x + straal ||
            Math.max(a, u) + r < x - straal ||
            Math.min(b, v) - hoog - r > z + straal ||
            Math.max(b, v) + r < z - straal
          )
            continue
          const t = grens((x - a) / (u - a || 1e-8), 0, 1)
          if (b + (v - b) * t < z) continue
          const l = Math.hypot(u - a, v - b) || 1,
            dx = (u - a) / l,
            dz = (v - b) / l
          const p = a - r * dx,
            q = b - r * dz,
            k = u + r * dx,
            m = v + r * dz
          const om = []
          for (const [w, h] of [
            [p, q],
            [k, m],
          ])
            for (const e of [-r, r]) {
              const xx = w - dz * e,
                yy = h + dx * e
              om.push([xx, yy], [xx, yy - hoog])
            }
          // De omhullende van de onder- en bovenkant van het paneel.
          om.sort(([x, y], [u, v]) => x - u || y - v)
          function helft(rij) {
            const pad = []
            for (const punt of rij) {
              while (pad.length > 1) {
                const [a, b] = pad.at(-2),
                  [u, v] = pad.at(-1)
                if ((u - a) * (punt[1] - b) > (v - b) * (punt[0] - a)) break
                pad.pop()
              }
              pad.push(punt)
            }
            pad.pop()
            return pad
          }
          const rand = [...helft(om), ...helft(om.reverse())]
          c.beginPath()
          c.rect(x - straal, z - straal, 2 * straal, 2 * straal)
          c.moveTo(...rand[0])
          for (const p of rand.slice(1)) c.lineTo(...p)
          c.closePath()
          c.clip('evenodd')
        }
        teken()
        c.restore()
      }
    }

    return { ingangen, opstappen, opgangen }
  })()
  lib.gevel = (() => {
    // Bouwdetail van de pleinzijde. De lokale as loopt horizontaal, de tweede
    // as omhoog. De maquette projecteert beide in hetzelfde vlak als de gevel.
    const { ingangen } = lib.trapwerk
    const { maten } = lib.bouwmaten
    const steen = '#ac6748',
      band = '#f3d09c',
      inkt = '#543f31',
      lei = '#42565a'
    function vlak(c, rij, kleur, rand, dik = 0.14) {
      c.beginPath()
      c.moveTo(...rij[0])
      for (let i = 1; i < rij.length; i++) c.lineTo(...rij[i])
      if (kleur) {
        c.closePath()
        c.fillStyle = kleur
        c.fill()
      }
      if (rand) {
        c.strokeStyle = rand
        c.lineWidth = dik
        c.stroke()
      }
    }
    function boog(c, x, y, w, h, licht = false) {
      const r = w * 0.5,
        voet = y + h - r
      c.beginPath()
      c.moveTo(x - r, y)
      c.lineTo(x - r, voet)
      c.arc(x, voet, r, Math.PI, 0, true)
      c.lineTo(x + r, y)
      c.closePath()
      c.fillStyle = licht ? '#745c40' : '#313e3e'
      c.fill()
      c.strokeStyle = band
      c.lineWidth = 0.21
      c.stroke()
      c.fillStyle = '#ffdaa243'
      c.fillRect(x - r + 0.12, y + 0.09, w - 0.24, h * 0.5)
    }

    function roos(c, fijn) {
      const { roos: y, straal: r, ring } = maten.top
      c.save()
      c.translate(0, y)
      c.fillStyle = '#46504b'
      c.strokeStyle = '#ffe2ad'
      c.lineWidth = ring * 1.6
      c.beginPath()
      c.arc(0, 0, r, 0, Math.PI * 2)
      c.fill()
      c.stroke()
      if (fijn) {
        c.beginPath()
        c.arc(0, 0, r * 0.68, 0, Math.PI * 2)
        for (let i = 0; i < 12; i++) {
          c.rotate(Math.PI / 6)
          c.moveTo(0, r * 0.24)
          c.lineTo(0, r * 0.93)
        }
        c.strokeStyle = '#d5bc8e'
        c.lineWidth = 0.072
        c.stroke()
        c.beginPath()
        c.arc(0, 0, r * 0.24, 0, Math.PI * 2)
        c.fillStyle = '#edcd95'
        c.fill()
      }
      c.restore()
    }
    // De witte schijf staat aan de voorrand van de middelste kap. Alleen de
    // diameter krijgt op afstand een ondergrens. Het hart blijft op zijn as.
    function uurwerk(c, z, s, co, si, diepte, lift, u, minuut) {
      const d = maten.luifel,
        y = d.klok,
        r = Math.max(d.straal, Math.min(0.78, 6.6 / s))
      const b = 1.72 * r,
        voet = d.laag - y
      // Halfcilindrische huif. De achterkant verdwijnt in het hellende leien dak.
      const naarAchter = d.midden / (d.hoog - d.laag)
      let a, p
      for (let i = 0; i <= 10; i++) {
        const t = (Math.PI * i) / 10,
          x = b * Math.cos(t),
          h = y + b * Math.sin(t)
        const q = z(x, u, h),
          v = z(x, u - (h - d.laag) * naarAchter, h)
        if (i) vlak(c, [a, p, v, q], i < 4 ? '#455256' : i < 7 ? '#899697' : '#5f7072', '#536263', 0.4)
        a = q
        p = v
      }
      // De assen van de wijzers liggen 0,123 m voor een kast die 0,10 m terugligt.
      c.save()
      c.transform(co * s, si * s * diepte, 0, -s * lift, ...z(0, u + 0.023, y))
      c.lineJoin = 'round'
      c.lineCap = 'round'
      c.beginPath()
      c.moveTo(-b, voet)
      c.lineTo(-b, 0)
      c.arc(0, 0, b, Math.PI, 0, true)
      c.lineTo(b, voet)
      c.closePath()
      c.fillStyle = '#233130'
      c.fill()
      c.strokeStyle = '#ada888'
      c.lineWidth = r * 0.12
      c.stroke()
      c.beginPath()
      c.arc(0, 0, r, 0, Math.PI * 2)
      c.fillStyle = '#fff9e7'
      c.fill()
      c.strokeStyle = '#d8ac68'
      c.lineWidth = r * 0.12
      c.stroke()
      if (s * r > 7) {
        c.beginPath()
        for (let i = 0; i < 12; i++) {
          c.rotate(Math.PI / 6)
          c.moveTo(0, 0.78 * r)
          c.lineTo(0, 0.91 * r)
        }
        c.strokeStyle = '#433828'
        c.lineWidth = 0.09 * r
        c.stroke()
      }
      for (const [periode, lengte, dik] of [
        [720, 0.54, 0.23],
        [60, 0.8, 0.17],
      ]) {
        const t = (minuut * Math.PI * 2) / periode
        c.beginPath()
        c.moveTo(0, 0)
        c.lineTo(r * lengte * Math.sin(t), r * lengte * Math.cos(t))
        c.strokeStyle = '#132323'
        c.lineWidth = r * dik
        c.stroke()
      }
      c.restore()
    }
    function spits(c, x, h, top, dik) {
      const r = dik * 0.5
      vlak(
        c,
        [
          [x - r, h],
          [x - r, h + 0.42],
          [x, top],
          [x + r, h + 0.42],
          [x + r, h],
        ],
        band,
        inkt,
        0.085,
      )
      c.fillStyle = '#8c613b'
      c.fillRect(x - r - 0.06, h + 0.27, dik + 0.12, 0.14)
    }
    function dakhuis(c, x, y, b, h, hoog, detail) {
      const r = b * 0.5
      vlak(
        c,
        [
          [x - r, y],
          [x - r, h - r],
          [x, h],
          [x + r, h - r],
          [x + r, y],
        ],
        steen,
        inkt,
        0.16,
      )
      vlak(
        c,
        [
          [x - r - 0.12, h - r - 0.1],
          [x, h],
          [x + r + 0.12, h - r - 0.1],
        ],
        null,
        band,
        0.31,
      )
      if (detail) {
        c.fillStyle = band
        c.fillRect(x - r, y + 0.25, b, 0.2)
        boog(c, x, y + 0.55, b * 0.43, Math.max(1.1, h - r * 0.6 - y - 0.55))
      }
      spits(c, x, h - 0.1, hoog, 0.41)
    }
    function dakkapel(c, x, y, b, h) {
      const r = b * 0.5
      vlak(
        c,
        [
          [x - r, y],
          [x - r, y + h * 0.63],
          [x, y + h],
          [x + r, y + h * 0.63],
          [x + r, y],
        ],
        '#c4aa7e',
        '#413a30',
        0.13,
      )
      c.fillStyle = '#263737'
      c.fillRect(x - b * 0.24, y + 0.12, b * 0.48, h * 0.49)
      vlak(
        c,
        [
          [x - r - 0.13, y + h * 0.53],
          [x, y + h],
          [x + r + 0.13, y + h * 0.53],
        ],
        null,
        '#f3d5a5',
        0.19,
      )
    }
    // De centrale top steekt boven de twee leien kappen uit.
    function risaliet(c, fijn, detail) {
      const { half: r, goot: y, nok: h, schouder: a, top } = maten.top
      const rand = [
        [-r, y - 0.1],
        [-a, 18.3],
        [-a, 19],
        [-0.83, h],
        [-0.83, h + 0.58],
        [0.83, h + 0.58],
        [0.83, h],
        [a, 19],
        [a, 18.3],
        [r, y - 0.1],
      ]
      vlak(c, rand, steen, inkt, 0.16)
      vlak(c, rand, null, band, 0.32)
      if (detail) {
        for (const z of [-1, 1]) {
          spits(c, z * r, y - 0.16, y + 2.55, 0.61)
          spits(c, z * a, 18.45, 21.03, 0.51)
          c.fillStyle = '#764431'
          c.fillRect(z * (r - 0.52) - 0.28, 0.6, 0.56, y - 0.53)
          c.fillStyle = band
          c.fillRect(z * (r - 0.52) - 0.28, 12.85, 0.56, 0.27)
        }
        for (const m of [-1, 0, 1]) boog(c, 2.95 * m, 6.95, 1.79, 4.67)
        for (const m of [-1, 0, 1]) boog(c, 1.45 * m, 15.77, 0.86, m ? 2.45 : 3.72)
        if (fijn) {
          c.fillStyle = '#f0cca4'
          c.fillRect(-a, 15.35, 2 * a, 0.18)
          for (const m of [-1, 0, 1]) c.fillRect(2.95 * m - 0.055, 6.97, 0.11, 4.36)
        }
      }
      spits(c, 0, h + 0.5, top, 1)
      roos(c, fijn)
    }
    function pleinzijde(c, g, projectie, s, co, si, diepte, lift) {
      const schaal = co * s,
        hoog = s * lift
      if (schaal < 0.55 || hoog < 0.42) return
      const { vorm, deel: f } = g,
        r = g.w / 2
      const fijn = schaal > 8,
        detail = schaal > 2.65
      const [x, y] = projectie
      c.save()
      c.transform(schaal, si * s * diepte, 0, -hoog, x, y)
      c.lineCap = 'round'
      c.lineJoin = 'round'
      c.globalAlpha *= Math.min(1, (schaal - 0.55) / 0.64, (hoog - 0.42) / 0.55)
      const kleur = c.createLinearGradient(0, 0, 0, g.goot)
      kleur.addColorStop(0, '#78412b')
      kleur.addColorStop(0.14, '#ae6a4d')
      kleur.addColorStop(0.82, '#c6825e')
      kleur.addColorStop(1, '#87482f')
      c.fillStyle = kleur
      c.fillRect(-r, 0, g.w, g.goot)
      c.fillStyle = '#73523d'
      c.fillRect(-r, 0, g.w, 0.85)
      c.fillStyle = '#f2d3a3'
      c.fillRect(-r, g.goot - 0.26, g.w, 0.28)
      if (detail) {
        c.fillStyle = '#f9cd987e'
        for (let i = 1.83; i < g.goot - 0.8; i += fijn ? 0.92 : 1.88)
          c.fillRect(-r, i, g.w, fijn ? 0.115 : 0.165)
        c.fillStyle = band
        c.fillRect(-r, 1.08, g.w, 0.17)
        if (g.goot >= 10) c.fillRect(-r, 6.12, g.w, 0.25)
      }
      if (vorm === 'top') risaliet(c, fijn, detail)
      else if (vorm === 'hal') {
        for (const x of maten.hal.assen) {
          boog(c, x, 6.95, 2.2, 4.25)
          if (fijn) {
            c.fillStyle = band
            c.fillRect(x - 0.07, 7.35, 0.14, 3.8)
            c.fillRect(x - 1, 9.43, 2, 0.105)
          }
        }
        if (detail) for (const x of maten.hal.kapellen) dakkapel(c, x, 14.1, 1.5, 2.24)
      } else if (f) {
        for (const a of f.assen) {
          const x = a - g.x
          // Een deur tot aan de hardstenen stoep, op de assen van de
          // kapsalon en van het postkantoor. De overige nissen zijn vensters.
          const deur = ingangen.some(([as]) => a === as)
          boog(c, x, deur ? 0.74 : f.huis ? 1.52 : 1.22, 1.82, deur ? 4.63 : f.huis ? 3.7 : 4.15)
          if (deur && detail) {
            c.fillStyle = '#594334'
            c.fillRect(x - 0.79, 0.76, 1.58, 0.95)
            c.fillStyle = band
            c.fillRect(x - 0.055, 0.75, 0.11, 3.8)
          }
          if (f.huis) boog(c, x, 7.12, 1.73, 3.51)
          if (fijn) {
            c.fillStyle = '#f4d395'
            c.fillRect(x - 0.06, 1.54, 0.12, 3.52)
            c.fillRect(x - 0.86, 3.76, 1.72, 0.13)
          }
        }
        if (!f.huis && f.links < -46.3) boog(c, -46.3 - g.x, 0.74, 1.32, 3.34)
        if (detail) {
          for (const a of f.kapellen) dakkapel(c, a - g.x, 8.35, 1.13, 1.91)
          if (f.huis) for (const a of [-3.35, 3.35]) dakkapel(c, a, 12.72, 1.42, 2.43)
        }
        dakhuis(c, f.midden - g.x, g.goot - 0.15, f.breed, f.top, f.pin, detail)
      }
      c.restore()
    }
    // Luifel in drie delen. Het middelste dak volgt de vooruitspringende ingang.
    function luifel(c, naar, s, co, si, diepte, lift, minuut) {
      const { top, luifel: d, hal } = maten
      const z = (x, v, h) => {
        const a = naar(x * s, v * s)
        a[1] -= h * s * lift
        return a
      }
      const hoek = top.half,
        f = -hal.voor
      for (const [a, b, v, u] of [
        [-d.rechts, -hoek, f, f + d.uit],
        [hoek, d.rechts, f, f + d.uit],
        [-hoek, hoek, top.uit, top.uit + d.midden],
      ]) {
        const l = z(a, u, d.laag),
          r = z(b, u, d.laag)
        if (co > 0.05) {
          vlak(c, [z(a, v, 0), z(b, v, 0), z(b, v, d.hoog), z(a, v, d.hoog)], '#513b2c', '#744628', 0.4)
          if (s > 2) {
            c.save()
            c.transform(s * co, si * s * diepte, 0, -s * lift, ...z(a, v, 0))
            c.fillStyle = '#b98155'
            for (let i = 0; i < 4; i++) c.fillRect((i * (b - a - 0.55)) / 3, 0, 0.55, 5.64)
            c.fillStyle = '#392d24'
            c.fillRect(0, d.laag - 0.7, b - a, 1)
            c.restore()
          }
        }
        vlak(c, [z(a, v, d.hoog), z(b, v, d.hoog), r, l], lei, '#3b3426', 0.72)
        vlak(c, [l, r], null, '#f1cb94', Math.min(2, s * 0.32))
        if (a === -hoek && co > 0.16 && s > 1.8) uurwerk(c, z, s, co, si, diepte, lift, u, minuut)
      }
    }
    // Spoorzijde. Onder de glazen kap blijft het ritme van de traveeën
    // leesbaar. De pinnakels en de middenas volgen de eigen achtergevel.
    function spoorzijde(c, g, projectie, s, co, si, diepte, lift) {
      const u = -co * s,
        h = s * lift
      if (u < 0.55 || h < 0.42) return
      const r = g.w / 2,
        f = maten.spoor,
        detail = u > 2.65
      c.save()
      c.transform(u, -si * s * diepte, 0, -h, ...projectie)
      c.lineCap = c.lineJoin = 'round'
      c.globalAlpha *= Math.min(1, (u - 0.55) / 0.64, (h - 0.42) / 0.55)
      c.fillStyle = '#af704f'
      c.fillRect(-r, 0, g.w, g.goot)
      c.fillStyle = '#614636'
      c.fillRect(-r, 0, g.w, 1.34)
      c.fillStyle = band
      c.fillRect(-r, g.goot - 0.26, g.w, 0.26)
      if (detail) {
        c.fillStyle = '#ffdca682'
        for (let i = 2.2; i < g.goot - 0.4; i += 0.87) c.fillRect(-r, i, g.w, 0.15)
      }
      const n = Math.round(g.w / f.stap)
      for (let i = 0; i < n; i++) {
        const a = -r + ((i + 0.5) * g.w) / n
        boog(c, a, 0.72, 2.4, 5.25)
        if (u > 6) {
          c.fillStyle = '#edcd97'
          c.fillRect(a - 1.18, 3.8, 2.36, 0.15)
          c.fillRect(a - 0.06, 0.72, 0.12, 3.1)
        }
      }
      if (detail && g.deel) for (const x of g.deel.achter) dakkapel(c, g.x - x, 8.35, 1.18, 1.96)
      if (g.vorm === 'paviljoen') {
        for (let i = -1; i <= 1; i++) boog(c, 3.32 * i, 7.76, i ? 1.32 : 1.72, i ? 2.57 : 3.3)
      }
      if (g.vorm === 'achterhal') {
        const b = f.half,
          a = f.schouder
        for (const x of f.assen) boog(c, -x, 7.76, 1.9, 3.23)
        const rand = [
          [-b, f.goot],
          [-a, f.laag],
          [-a, f.hoog],
          [-0.65, f.nok],
          [0.65, f.nok],
          [a, f.hoog],
          [a, f.laag],
          [b, f.goot],
        ]
        vlak(c, [[-b, 6.45], ...rand, [b, 6.45]], steen, inkt, 0.14)
        vlak(c, rand, null, band, 0.3)
        for (const x of f.midden) boog(c, -x, 7.76, 2.3, 4.27)
        boog(c, 0, 7.76, 2.36, 5.2)
        spits(c, 0, f.nok - 0.12, f.top, 0.88)
        if (detail) {
          for (const x of f.kapellen) dakkapel(c, -x, 13.8, 1.42, 2.14)
          for (const t of [-1, 1]) {
            spits(c, t * (b - 0.28), f.goot - 0.18, f.hoek, 0.52)
            spits(c, t * a, f.laag, f.pin, 0.42)
            boog(c, t * 1.12, 15.61, 0.71, 2.6)
          }
          boog(c, 0, 15.61, 0.94, 3.8)
          c.fillStyle = band
          c.fillRect(-b, 13.2, 2 * b, 0.24)
        }
      }
      c.restore()
    }
    // De dwarsnok kruist beide evenwijdige kappen van de hal. De kilgoten
    // volgen aan elke kant de hoogte van de twee langsnokken en de zakgoot.
    function dwarskap(c, naar, s, si) {
      const { hal, top } = maten
      const [a, b] = hal.kappen.map((y) => -hal.voor - y)
      const [w, h] = top.knik
      const knik = (w * (top.dwars - hal.nok)) / (top.dwars - h)
      // Beperk het zichtbare stuk van het dwarsdak tot de nok. De dieper
      // liggende uiteinden verdwijnen grotendeels achter de twee schilden.
      const rand = knik + 0.52,
        voet = top.dwars - (rand * (top.dwars - h)) / w
      const voor = -hal.voor,
        achter = voor - hal.diep
      const A = naar(0, voor, top.dwars),
        B = naar(0, achter, top.dwars)
      const kant = si < 0 ? 1 : -1
      for (const t of [kant, -kant]) {
        const rij = [
          A,
          B,
          naar(t * rand, achter, voet),
          naar(t * knik, b, hal.nok),
          naar(t * rand, (a + b) * 0.5, voet),
          naar(t * knik, a, hal.nok),
          naar(t * rand, voor, voet),
        ]
        const glans = c.createLinearGradient(...A, ...rij.at(-1))
        glans.addColorStop(0, t < 0 ? '#708387' : '#84979b')
        glans.addColorStop(1, t < 0 ? '#40565d' : '#5f757c')
        vlak(c, rij, glans, '#3e4c4a99', 0.67)
      }
      vlak(c, [A, B], null, '#e1d3a9', Math.min(1.6, 0.19 * s))
      if (s > 3) {
        const plein = B[1] < A[1]
        const v = plein ? achter : voor
        const punt = naar(0, v, plein ? maten.spoor.top : top.top)
        const voet = naar(0, v, top.dwars)
        vlak(c, [voet, punt], null, '#623c27', Math.min(2.8, 0.46 * s))
        vlak(c, [voet, punt], null, '#ffdea2', Math.min(1.45, 0.21 * s))
      }
    }

    function schoorstenen(c, g, naar, s) {
      if (s < 3.6) return
      for (const [x, z, b, d, h] of g.deel.pijpen) {
        const u = x - g.x,
          v = z - g.z
        // Snij de stam af bij het schild, ook op de verre dakhelft.
        const voet =
          g.nok -
          (g.nok - g.goot) *
            Math.max(Math.abs(u) / (g.w / 2), (Math.abs(v) - g.d / 2 + g.w * 0.335) / (g.w * 0.335))
        const rand = [
          [-1, -1],
          [1, -1],
          [1, 1],
          [-1, 1],
        ]
        const om = (y, t = 1) => rand.map(([a, l]) => naar(u + a * b * 0.5 * t, v + l * d * 0.5 * t, y))
        const stam = om(voet),
          kop = om(h - 0.22),
          plaat = om(h, 1.25)
        for (let i = 0; i < 4; i++) {
          const j = (i + 1) % 4
          if (stam[i][0] <= stam[j][0]) continue
          vlak(c, [stam[i], stam[j], kop[j], kop[i]], i % 2 ? '#81452e' : '#c37e52', inkt, 0.46)
          vlak(c, [kop[i], kop[j], plaat[j], plaat[i]], band, inkt, 0.35)
        }
        vlak(c, plaat, '#8f6347', '#483424', 0.5)
      }
    }

    return { pleinzijde, luifel, spoorzijde, dwarskap, schoorstenen }
  })()
  lib.omgeving = (() => {
    const { binnen, grens } = lib.kaartpositie
    const { spillen } = lib.trapmaten
    const { maten } = lib.bouwmaten

    function op(n) {
      const u = grens(n, 0, 1)
      return u * u * (3 - 2 * u)
    }

    // Eén drempel per keer. Alleen het vertrek aan de overkant van de
    // deuropening mag oplichten. De schaal reageert uitsluitend op afstand.
    function buurt(blad, kaart, hier, x, z, hoek) {
      let licht = null,
        invloed = 0,
        max = 0
      const co = Math.cos(hoek),
        si = Math.sin(hoek)
      for (const [a, b, dwars, w] of blad.deuren) {
        const dx = a - x,
          dz = b - z
        if (Math.abs(dx) > 4.5 || Math.abs(dz) > 4.5) continue
        const d = Math.hypot(dx, dz)
        if (d > 4.5) continue
        const nabij = op((4.5 - d) / 2.8)
        invloed += nabij
        max = Math.max(max, nabij)
        if (d > 3.5) continue
        const kant = Math.sign(dwars ? dx : dz)
        const u = dwars ? kant : 0,
          v = dwars ? 0 : kant
        const sterkte = op((3.5 - d) / 2.7) * op(0.4 - (si * dx + co * dz) / (d || 1))
        if (!kant || sterkte < 0.01 || sterkte <= (licht?.sterkte || 0)) continue
        const kamer = kaart.kamers.find(
          (k) => k.laag === hier.laag && binnen(k, a + u * 0.58, b + v * 0.58),
        )
        if (!kamer || kamer.code === hier.code) continue
        if (hier.code && !binnen(hier, a - u * 0.55, b - v * 0.55, 0.18)) continue
        licht = { a, b, u, v, w, sterkte, kamer }
      }
      return { licht, ruimte: 0.105 * op((invloed - max) / 1.44) }
    }

    const assen = [-13.28, -7.12, 7.12, 13.28, ...maten.vleugels.flatMap((v) => v.assen)]
    const gevelvlak = (z) => Math.abs(z + 15.18) < 0.05 || (z >= -2.2 && z <= -0.9)
    // Werk alleen op dichte stukken van de gevel. De open maat van een deur
    // heeft voorrang op het vensterritme, ook aan de kant van het perron.
    function ramen(vak, laag, blad) {
      const openingen = []
      if (laag !== 0 && laag !== 1) return openingen
      for (const l of vak) {
        if (l.breed !== 0.38 || l.z !== l.v || !gevelvlak(l.z)) continue
        for (const a of assen) {
          if (a < l.a + 0.82 || a > l.c - 0.82) continue
          const raam = { a, b: l.z, r: Math.abs(a) < 14 ? 0.68 : 0.61 }
          ;(l.ramen ??= []).push(raam)
          openingen.push(raam)
        }
      }
      for (const [a, b, dwars, w] of blad.deuren)
        if (!dwars && a > -58 && a < 55 && (gevelvlak(b) || b === 2.38))
          openingen.push({ a, b, r: w * 0.42 })
      return openingen
    }

    function venster(c, m, s, klein, vaart) {
      if (!m.lijn.ramen || s < 5 || m.hoog < 3) return
      const { a, b, u, v, hoog, breed, lijn } = m
      c.save()
      c.globalAlpha = op((s - 5) / 8) * (klein ? 0.67 * (1 - 0.5 * vaart) : 1)
      c.lineCap = 'butt'
      const stap = (u - a) / (lijn.u - lijn.x),
        val = (v - b) / (lijn.u - lijn.x)
      for (const raam of lijn.ramen) {
        const x = a + (raam.a - lijn.x) * stap,
          z = b + (raam.a - lijn.x) * val - hoog
        const dx = raam.r * stap,
          dz = raam.r * val
        if (!klein && Math.abs(dx) > 3) {
          const o = breed * 0.5,
            h = hoog * 0.63
          c.beginPath()
          c.moveTo(x - dx, z - dz + o)
          c.lineTo(x + dx, z + dz + o)
          c.lineTo(x + dx, z + dz + o + h)
          c.lineTo(x - dx, z - dz + o + h)
          c.closePath()
          c.fillStyle = '#77918c'
          c.fill()
          c.strokeStyle = '#71573d'
          c.lineWidth = 0.85
          c.stroke()
          c.beginPath()
          c.moveTo(x, z + o)
          c.lineTo(x, z + o + h)
          c.lineTo(x + dx, z + dz + o + h)
          c.moveTo(x, z + o + h)
          c.lineTo(x - dx, z - dz + o + h)
          c.lineWidth = 1.6
          c.strokeStyle = '#ffecc6'
          c.stroke()
        }
        c.beginPath()
        c.moveTo(x - dx, z - dz)
        c.lineTo(x + dx, z + dz)
        c.strokeStyle = '#856648'
        c.lineWidth = breed * 0.86
        c.stroke()
        c.strokeStyle = '#b8d5ca'
        c.lineWidth = breed * 0.57
        c.stroke()
      }
      c.restore()
    }

    // Dezelfde zonnestand en bewolking als de kijker. Schematische lichtval,
    // begrensd tot het loopvlak. De druk onder het kompas blijft herbruikbaar.
    function lichtval(c, veld, openingen, licht, nabij, omtrek) {
      const { s, x, z, r, co, si, diepte, klein, snede, vaart } = veld
      const sterkte = snede * op((s - 4) / 8) * (klein ? 0.72 : 1) * (1 - 0.55 * vaart)
      if (!sterkte) return
      c.save()
      c.transform(s * co, s * si * diepte, -s * si, s * co * diepte, 0, 0)
      c.translate(-x, -z)
      c.clip(omtrek)
      if (licht?.zon && licht.sterkte > 0) {
        const [u, h, v] = licht.zon
        const inval = sterkte * op(h * 8) * op(Math.abs(v) * 3) * grens(licht.sterkte, 0, 1)
        const afstand = Math.min(6.6, 2.25 / Math.max(0.15, h))
        const dx = -u * afstand,
          dz = -v * afstand
        if (inval > 0.01)
          for (const { a, b, r: breed } of openingen) {
            if (Math.abs(a - x) > r + 7 || Math.abs(b - z) > r + 7 || (b < -8 ? v > 0 : v < 0)) continue
            const zon = c.createLinearGradient(a, b, a + dx, b + dz)
            zon.addColorStop(0, '#fffae5')
            zon.addColorStop(0.58, '#fff1c1a8')
            zon.addColorStop(1, '#fff0c200')
            c.globalAlpha = 0.52 * inval
            c.fillStyle = zon
            c.beginPath()
            c.moveTo(a - breed, b)
            c.lineTo(a + breed, b)
            c.lineTo(a + dx + breed * 1.35, b + dz)
            c.lineTo(a + dx - breed * 1.35, b + dz)
            c.fill()
          }
      }
      if (nabij?.licht) {
        const { a, b, u, v, sterkte: k, kamer } = nabij.licht
        const g = c.createRadialGradient(a + u, b + v, 0, a + u, b + v, 5.5)
        g.addColorStop(0, '#e69b39')
        g.addColorStop(1, '#ffc45c00')
        c.fillStyle = g
        c.globalAlpha = snede * k * 0.55
        c.fillRect(kamer.a, kamer.b, kamer.c - kamer.a, kamer.d - kamer.b)
      }
      c.restore()
    }

    const portalen = [
      [53.56, -5.91, 0, 1],
      [54.6, -5.9, 1, 2],
      [86.86, -10.77, 0, 1],
      [86.86, -10.77, 1, 2],
      [-4.12, -21.5, -1, 0],
      [-26.65, -22.76, -1, 0],
      [-2.4, -57.73, -1, 0],
      [-51.56, -0.48, -1, 0],
      [85.16, -14.98, -1, 0],
      ...spillen.filter((t) => t.naar !== null).map(({ x, z, van, naar }) => [x, z, van, naar]),
    ]
    function trapBij(p) {
      const laag = p.plek.laag
      let trap,
        min = 5.8
      for (const [a, b, onder, boven] of portalen) {
        if (laag !== onder && laag !== boven) continue
        const d = Math.hypot(a - p.x, b - p.z)
        const naar = laag === onder ? boven : onder
        if (d < min || (d === min && naar > laag)) {
          min = d
          trap = { a, b, naar, afstand: d }
        }
      }
      return trap
    }
    // De onderdruk van de naastliggende verdieping ligt op dezelfde assen,
    // onder de traptreden. Alleen het richtingspijltje staat naast het trapgat.
    function doorkijk(c, veld, etages, p, pijl = false) {
      const { laag, s, x, z, co, si, diepte, snede, klein } = veld
      if (!p || p.plek.laag !== laag || s < 4 || snede < 0.7) return
      const trap = trapBij(p)
      if (!trap) return
      const { a, b, naar, afstand: min } = trap,
        d = naar > laag ? -1 : 1
      const t = op((5.8 - min) / 2.8) * op((s - 4) / 3)
      const u = (co * (a - x) - si * (b - z)) * s,
        v = (si * (a - x) + co * (b - z)) * s * diepte
      const r = grens(s * 2.35, 16, klein ? 31 : 65)
      c.save()
      if (!pijl) {
        c.globalAlpha = t * 0.28
        c.beginPath()
        c.ellipse(u, v, r, r * diepte, 0, 0, Math.PI * 2)
        c.clip()
        c.transform(s * co, s * si * diepte, -s * si, s * co * diepte, 0, 0)
        c.translate(-x, -z)
        c.strokeStyle = '#305855'
        c.lineWidth = grens(s * 0.095, 0.9, 2.4) / s
        c.setLineDash([0.21, 0.17])
        c.stroke(etages.get(naar).contour)
        c.restore()
        return
      }
      c.globalAlpha = t
      c.translate(u, v + d * (r + 7))
      c.beginPath()
      c.arc(0, 0, klein ? 6.7 : 9.5, 0, Math.PI * 2)
      c.fillStyle = '#5e503c'
      c.fill()
      c.lineWidth = 1.4
      c.strokeStyle = '#fff4d9'
      c.stroke()
      c.beginPath()
      c.moveTo(-3.3, 0)
      c.lineTo(0, d * 3.5)
      c.lineTo(3.3, 0)
      c.moveTo(0, d * 3.5)
      c.lineTo(0, -d * 3.5)
      c.stroke()
      c.restore()
    }

    return { buurt, ramen, venster, lichtval, trapBij, doorkijk }
  })()
  lib.maquette = (() => {
    // Orthografische maquette in kijkermeters. De doorsneden gebruiken dezelfde
    // wandassen als de kaart. Daken en gevelhoogtes zijn vereenvoudigde volumes
    // voor oriëntatie, geen nieuwe historische reconstructie.
    const { panden } = lib.terrein
    const { bijgebouw } = lib.bijgebouwen
    const { kappen, perronkap } = lib.perronkap
    const { maten } = lib.bouwmaten
    const { pleinzijde, spoorzijde, luifel, dwarskap, schoorstenen } = lib.gevel
    const { inrichting, loketfront, vasteBalies } = lib.binnenwerk
    const { grens, draai } = lib.kaartpositie
    const { ramen, venster, lichtval, doorkijk } = lib.omgeving
    const { trapwanden } = lib.trapmaten
    const { opstappen, opgangen } = lib.trapwerk
    const { deursterkte, drempels, lijnen } = lib.kaartdruk
    const samenpersing = 0.72
    const hoogte = Math.sqrt(1 - samenpersing ** 2)
    const meng = (t, a, b) => grens((t - a) / (b - a), 0, 1)
    function vloei(t, a, b) {
      const u = meng(t, a, b)
      return u * u * (3 - 2 * u)
    }
    // Op het overzicht kan de hele voorgevel eerst twee stappen dichterbij.
    // 'Mijn plek' en een kamervondst slaan deze fase over.
    const kapgrens = (volledig) => grens(volledig * 2.45, 6.45, 24)
    const kapstand = (s, volledig) => 1 - vloei(s, kapgrens(volledig), kapgrens(volledig) * 1.3)
    function richting(hoek, diepte = 1) {
      return Math.atan2(Math.sin(hoek) * diepte, Math.cos(hoek))
    }
    function projecteer(x, z, hoek, diepte) {
      const [u, v] = draai(x, z, hoek)
      return [u, v * diepte]
    }
    function opVloer(u, v, hoek, diepte) {
      return draai(u, v / diepte, -hoek)
    }

    const lei = ['#8a999d', '#465e65', '#647b80', '#394c52']
    const baksteen = ['#cb9361', '#926147', '#dfab74', '#b77a51']
    // De belichting draait geleidelijk mee, ook precies op de windstreken.
    const tint = Array.from(
      { length: 25 },
      (_, i) =>
        'rgb(' + [147 + (51 * i) / 24, 109 + (39 * i) / 24, 82 + i].map(Math.round).join(',') + ')',
    )

    // x, z, breedte, diepte, goot, nok. Losse delen houden de karakteristieke
    // sprongen in de gevellijn en de drie spitsen herkenbaar vanaf het plein.
    const gebouwen = []
    function huis(x, z, w, d, goot, nok, dak = lei, vorm = 'schild', deel = null) {
      gebouwen.push({ x, z, w, d, goot, nok, dak, vorm, deel, r: Math.hypot(w, d) * 0.5 })
    }
    const { hal, top } = maten
    // Orden aangrenzende volumes op de as van hun gemeenschappelijke
    // muur. De middelpunten van een lange loods en een korte aanbouw
    // wisselen anders al van volgorde terwijl je nog dezelfde gevel ziet.
    const buren = new Map()
    for (const [code, groep, as, zijde] of [
      ['pakketpost', 'D1', 'z', 1],
      ['aanbouw', 'D1', 'z', 1],
      ['strook', 'D1', 'x', -1],
      ['laden', 'D2', 'z', 1],
      ['woning', 'D2', 'z', 1],
      ['accu', 'D3', 'x', -1],
      ['kolen', 'D3', 'x', 1],
      ['PIJP', 'D3', 'x', 1],
      ['achter', 'NOORD', 'x', 1],
    ])
      buren.set(code, { anker: panden.find((g) => g.code === groep), as, zijde })
    for (const f of maten.vleugels)
      huis(
        (f.links + f.rechts) / 2,
        -f.voor - f.diep / 2,
        f.rechts - f.links,
        f.diep,
        f.goot,
        f.nok,
        lei,
        f.huis ? 'paviljoen' : 'vleugel',
        f,
      )
    const goot = (hal.kappen[0] + hal.kappen[1]) * 0.5
    huis(
      0,
      -hal.voor - (goot + hal.diep) / 2,
      hal.breed,
      hal.diep - goot,
      hal.goot,
      hal.nok,
      lei,
      'achterhal',
    )
    huis(0, -hal.voor - goot / 2, hal.breed, goot, hal.goot, hal.nok, lei, 'hal')
    const achterTop = hal.voor + hal.kappen[0]
    huis(0, (top.uit - achterTop) / 2, top.half * 2, top.uit + achterTop, top.goot, top.nok, lei, 'top')
    for (const [x, y, r, h, spits, pin] of maten.torens)
      huis(x, -y, r * 2, r * 2, h, spits, lei, 'toren', { pin })
    gebouwen.push(...panden)

    // Houd op kleine schaal de gevels effen. Daarboven een rij boognissen.
    function vensters(c, g, i, u, v, h) {
      const w = u[0] - v[0]
      if (w < 14 || h < 6 || g.vorm === 'toren') return
      const n = grens(Math.floor((i % 2 ? g.d : g.w) / 4), 2, 8)
      const afstand = w / (n + 0.65),
        b = Math.min(afstand * 0.47, h * 0.28)
      if (b < 1.3) return
      c.save()
      c.globalAlpha *= vloei(b, 1.3, 2.4) * vloei(h, 6, 9)
      c.transform(1, (u[1] - v[1]) / w, 0, 1, v[0], v[1])
      c.fillStyle = '#71463085'
      c.fillRect(0, h * 0.88, w, h * 0.12)
      c.fillStyle = '#ffe2ad'
      c.fillRect(0, h * 0.79, w, 0.85)
      if (h > 20 && w > 28) {
        c.fillStyle = '#ffe2ad9c'
        c.fillRect(0, h * 0.22, w, 0.95)
        c.fillRect(0, h * 0.52, w, 0.9)
        c.fillRect(0, h * 0.68, w, 0.8)
      }
      c.beginPath()
      for (let j = 0; j < n; j++) {
        const x = (j + 0.825) * afstand
        const voet = h * 0.74,
          toog = h * 0.26 + b / 2
        c.moveTo(x - b / 2, voet)
        c.arc(x, toog, b / 2, Math.PI, 2 * Math.PI)
        c.lineTo(x + b / 2, voet)
        c.closePath()
      }
      c.strokeStyle = '#ffe1a6'
      c.lineWidth = grens(w / 115, 0.75, 1.65)
      c.stroke()
      const glas = c.createLinearGradient(0, h * 0.27, 0, h * 0.78)
      glas.addColorStop(0, '#2c302f')
      glas.addColorStop(1, '#755b42')
      c.fillStyle = glas
      c.fill()
      c.restore()
    }
    function huisje(c, p, s, co, si, factor, minuut) {
      const { huis: g, x, z } = p
      const w = (g.w * s) / 2,
        d = (g.d * s) / 2,
        r = g.vorm === 'toren'
      const naar = (a, b) => [x + a * co - b * si, (z + a * si + b * co) * samenpersing]
      const rand = r
        ? Array.from({ length: 8 }, (_, i) =>
            naar(w * Math.cos((i * Math.PI) / 4), d * Math.sin((i * Math.PI) / 4)),
          )
        : [naar(-w, -d), naar(w, -d), naar(w, d), naar(-w, d)]
      const goot = g.goot * s * hoogte * factor,
        nok = g.nok * s * hoogte * factor
      const bovenzijde = rand.map(([a, b]) => [a, b - goot])
      const boven = bovenzijde
      const lang = w > d && g.vorm !== 'top',
        v =
          g.vorm === 'top'
            ? d
            : g.vorm === 'hal' || g.vorm === 'achterhal'
              ? hal.nokX * s
              : lang
                ? Math.max(0, w - d * 0.67)
                : Math.max(0, d - w * 0.67)
      const knik =
        g.vorm === 'hal' || g.vorm === 'achterhal'
          ? (g.z + hal.voor + hal.kappen[g.vorm === 'hal' ? 0 : 1]) * -s
          : 0
      const links = naar(lang ? -v : 0, lang ? knik : -v),
        rechts = naar(lang ? v : 0, lang ? knik : v)
      links[1] -= nok
      rechts[1] -= nok
      const noklijn = r
        ? rand.map(() => links)
        : lang
          ? [links, rechts, rechts, links]
          : [links, links, rechts, rechts]
      if (r) {
        links[0] = x
        links[1] = z * samenpersing - nok
      }
      function vlak(p, kleur, lijn, glans) {
        c.beginPath()
        c.moveTo(...p[0])
        for (let i = 1; i < p.length; i++) c.lineTo(...p[i])
        c.closePath()
        c.fillStyle = kleur
        c.fill()
        if (glans) {
          c.fillStyle = glans
          c.fill()
        }
        if (lijn) {
          c.strokeStyle = lijn
          c.lineWidth = 0.65
          c.stroke()
        }
      }
      const diepte = grens(goot * 0.21, 1, 16)
      vlak(
        rand.map(([a, b]) => [a + diepte * 0.85, b + diepte]),
        '#59391f25',
      )
      vlak(
        rand.map(([a, b]) => [a + diepte * 0.38, b + diepte * 0.52]),
        '#59391f30',
      )
      vlak(
        rand.map(([a, b]) => [a + 0.48, b + 1.25]),
        '#41291540',
      )
      const zijden = []
      for (let i = 0; i < rand.length; i++) {
        const j = (i + 1) % rand.length,
          a = rand[i],
          b = rand[j],
          u = bovenzijde[i],
          v = bovenzijde[j],
          t = r ? Math.floor(i / 2) : i
        if (a[0] > b[0]) {
          const pand = !r && (g.deel || g.vorm === 'hal' || g.vorm === 'top')
          const breed = a[0] - b[0],
            afloop = (a[1] - b[1]) / breed
          const dh = goot / (1 + afloop * afloop)
          const licht =
            goot > 5 && breed > 2
              ? c.createLinearGradient(u[0], u[1], u[0] - afloop * dh, u[1] + dh)
              : null
          if (licht) {
            licht.addColorStop(0, '#51271170')
            licht.addColorStop(0.24, '#fff5ce18')
            licht.addColorStop(0.74, '#ffecac18')
            licht.addColorStop(1, '#56271045')
          }
          vlak([a, b, v, u], r ? (t % 2 ? '#a35639' : '#b87250') : baksteen[t], '#744528', licht)
          if (r && goot > 13 && breed > 1.3) {
            const toren = g.vorm === 'toren'
            c.save()
            c.transform(1, afloop, 0, 1, v[0], v[1])
            c.fillStyle = '#ffdeaa'
            for (const y of toren ? [0.045, 0.24, 0.31, 0.72] : [0.02, 0.08, 0.92])
              c.fillRect(0, y * goot, breed, grens(s * 0.24, 0.65, 2.1))
            if (toren) {
              c.fillStyle = '#573a2d'
              c.fillRect(breed * 0.26, goot * 0.09, breed * 0.48, goot * 0.115)
              if (breed > 2.7) {
                c.fillStyle = '#82482e'
                c.fillRect(breed * 0.26, goot * 0.48, breed * 0.48, goot * 0.084)
              }
            }
            c.restore()
          }
          if (!r && i !== 0 && !(pand && i === 2)) vensters(c, g, i, u, v, goot)
          if (goot > 8) {
            c.beginPath()
            c.moveTo(u[0], u[1] + 1.5)
            c.lineTo(v[0], v[1] + 1.5)
            c.strokeStyle = '#fbe0ad'
            c.lineWidth = 1.35
            c.stroke()
          }
        }
        zijden.push({
          diepte: a[1] + b[1],
          p: [boven[i], boven[j], noklijn[j], noklijn[i]],
          kleur: g.vorm === 'top' && i % 2 === 0 ? baksteen[t] : g.dak[t],
        })
      }
      zijden.sort((a, b) => a.diepte - b.diepte)
      for (const zijde of zijden) {
        const [a, b, v, u] = zijde.p
        const leng = Math.hypot(a[0] - b[0], a[1] - b[1])
        const glans =
          nok > 7 && leng > 3
            ? c.createLinearGradient(
                (u[0] + v[0]) / 2,
                (u[1] + v[1]) / 2,
                (a[0] + b[0]) / 2,
                (a[1] + b[1]) / 2,
              )
            : null
        if (glans) {
          glans.addColorStop(0, '#fff6d842')
          glans.addColorStop(0.68, '#fff3d300')
          glans.addColorStop(1, '#142d3054')
        }
        vlak(zijde.p, zijde.kleur, '#3c3128a6', glans)
      }
      if (!r && nok > 9) {
        c.lineCap = 'round'
        c.beginPath()
        c.moveTo(...links)
        c.lineTo(...rechts)
        c.strokeStyle = '#f8edcd80'
        c.lineWidth = grens(s * 0.23, 0.6, 1.4)
        c.stroke()
      } else if (r && nok > 26) {
        const piek = links[1] - (g.deel.pin - g.nok) * s * hoogte * factor
        c.beginPath()
        c.moveTo(...links)
        c.lineTo(links[0], piek)
        c.strokeStyle = '#65472b'
        c.lineWidth = 1
        c.stroke()
        c.beginPath()
        c.arc(links[0], piek, grens(s * 0.23, 0.76, 2.2), 0, Math.PI * 2)
        c.fillStyle = '#edbc59'
        c.fill()
        c.stroke()
      }
      if (g.vorm === (co < 0 ? 'achterhal' : 'hal') || g.vorm === 'paviljoen') {
        const opDak = (a, b, h) => {
          const p = naar(a * s, b * s)
          p[1] -= h * s * hoogte * factor
          return p
        }
        if (g.vorm === 'paviljoen') schoorstenen(c, g, opDak, s)
        else dwarskap(c, (a, b, h) => opDak(a, b - g.z, h), s, si)
      }
      if (!r && co < -0.04 && g.vorm !== 'hal' && g.vorm !== 'top')
        spoorzijde(c, g, naar(0, -d), s, co, si, samenpersing, hoogte * factor)
      if (!r && (g.deel || g.vorm === 'hal' || g.vorm === 'top'))
        pleinzijde(c, g, naar(0, d), s, co, si, samenpersing, hoogte * factor)
      if (g.vorm === 'top' && co > 0.02)
        luifel(c, (a, b) => naar(a, b - g.z * s), s, co, si, samenpersing, hoogte * factor, minuut)
    }

    function paneel(lijst, rijen, breed, lang) {
      for (const p of rijen)
        for (let i = 2; i < p.length; i += 2) {
          const x = p[i - 2],
            z = p[i - 1],
            u = p[i],
            v = p[i + 1]
          lijst.push({
            x,
            z,
            u,
            v,
            breed,
            lang,
            a: Math.min(x, u),
            b: Math.min(z, v),
            c: Math.max(x, u),
            d: Math.max(z, v),
          })
        }
    }

    function maquette(data) {
      const etages = new Map()
      for (const [laag, bron] of Object.entries(data.lagen)) {
        const blad = trapwanden(+laag, bron),
          vak = []
        paneel(vak, blad.gevel, 0.38, 1.58)
        paneel(vak, blad.wand, 0.25, 1.19)
        paneel(vak, vasteBalies(+laag, blad.balie), 0.18, 0.76)
        etages.set(+laag, {
          vak,
          deuren: drempels(blad),
          openingen: ramen(vak, +laag, blad),
          omtrek: lijnen(blad.omtrek, true),
          contour: lijnen([...blad.gevel, ...blad.wand]),
        })
      }
      return function druk(
        c,
        {
          w,
          h,
          s,
          x,
          z,
          laag,
          hoek,
          klein = false,
          voet = 0,
          actief,
          kap = 0,
          minuut = 60,
          meubels,
          licht,
          nabij,
          vaart = 0,
          speler,
          pad = false,
          vrij,
          daken,
        },
      ) {
        const co = Math.cos(hoek),
          si = Math.sin(hoek)
        const r = (Math.hypot(w, (h + 2 * voet) / samenpersing) * 0.5) / s + 1
        const dozen = [],
          muren = []
        // Bij naderen zakt de kap weg. Binnen is de eigen verdieping altijd
        // opengesneden. Op het grote blad regelt de gebruiker dit door te zoomen.
        // De overgang hangt af van meters in beeld. Dat houdt hem gelijk op
        // telefoon en desktop, en voorkomt een dak bij sprinten in een zaal.
        const bereik = w / s
        const dak = laag === 0 && !pad ? (klein ? (actief ? 0 : vloei(bereik, 47, 83)) : kap) : 0
        c.save()
        c.translate(w / 2, h / 2 + voet)
        c.lineJoin = 'round'
        const opPlein = klein && laag === 0 && !pad && !actief && z > 0
        if (dak > 0 || opPlein)
          for (const huis of gebouwen) {
            const dx = huis.x - x,
              dz = huis.z - z
            if (Math.abs(dx) > r + huis.r + huis.nok || Math.abs(dz) > r + huis.r + huis.nok) continue
            const afstand = Math.hypot(
              Math.max(0, Math.abs(dx) - huis.w / 2),
              Math.max(0, Math.abs(dz) - huis.d / 2),
            )
            const factor =
              opPlein && huis.z > 0 ? vloei(afstand, 1, 5) : dak * (klein ? vloei(afstand, 5.5, 17) : 1)
            if (factor < 0.02) continue
            const buur = buren.get(huis.code)
            const anker = buur?.anker || huis
            const zSort = ((anker.x - x) * si + (anker.z - z) * co) * s
            const orde = buur
              ? buur.zijde * ((buur.as === 'x' ? si : co) < 0 ? -2 : 2) + (huis.code === 'PIJP' ? 1 : 0)
              : 0
            const zone = huis.z < -49 ? -3 : 0
            dozen.push({
              huis,
              x: (dx * co - dz * si) * s,
              z: (dx * si + dz * co) * s,
              zSort,
              orde,
              factor,
              zone,
            })
          }
        if (dak > 0) {
          for (const kap of kappen) {
            if (kap.r < x - r || kap.l > x + r || kap.v < z - r - 12 || kap.b > z + r + 12) continue
            const afstand = Math.hypot(grens(x, kap.l, kap.r) - x, grens(z, kap.b, kap.v) - z)
            const factor = dak * (klein ? vloei(afstand, 5, 21) : 1)
            if (factor < 0.02) continue
            // De kap overspant tot 350 m. Sorteren op haar middelpunt
            // doorsnijdt de verre loodsen. Elke kap krijgt haar eigen strook.
            // Alleen de transparante kap van het middenperron ligt altijd
            // over de bijbehorende wachthuizen heen.
            const zone = kap.i === 1 ? -3 : kap.i === 2 ? -2 : -1
            dozen.push({ kap, zone, z: 0, factor })
          }
          for (const [j, [a, b, h, rad]] of maten.groen.entries()) {
            if (Math.abs(a - x) > r + 3 || Math.abs(b - z) > r + 3 || (s < 4 && j % 3)) continue
            dozen.push({
              conifeer: h * s,
              boom: rad * s,
              x: ((a - x) * co - (b - z) * si) * s,
              z: ((a - x) * si + (b - z) * co) * s,
              factor: dak,
            })
          }
        }
        if (dak > 0)
          for (const [a, b, radius] of data.bomen) {
            const dx = a - x,
              dz = b - z
            if (Math.abs(dx) > r + 6 || Math.abs(dz) > r + 6) continue
            dozen.push({
              boom: radius * 0.66 * s,
              x: (dx * co - dz * si) * s,
              z: (dx * si + dz * co) * s,
              factor: dak,
            })
          }
        const snede = laag !== 0 || pad ? 1 : klein ? 1 - vloei(bereik, 63, 104) : 1 - dak
        const { vak, deuren, openingen, omtrek } = etages.get(laag)
        const binnen = {
          w,
          h,
          s,
          x,
          z,
          laag,
          klein,
          voet,
          co,
          si,
          daken,
          opgangen: [],
          diepte: samenpersing,
          lift: hoogte,
          snede,
          r,
          meubels,
          vaart,
          vrij,
        }
        if (snede > 0.02) lichtval(c, binnen, openingen, licht, nabij, omtrek)
        // De trappen op plein en perrons blijven liggen bij gesloten kap.
        doorkijk(c, binnen, etages, speler)
        opstappen(c, binnen, pad)
        if (snede > 0.02) {
          for (const lijn of vak) {
            if (lijn.a > x + r || lijn.b > z + r || lijn.c < x - r || lijn.d < z - r) continue
            const dx = lijn.x - x,
              dz = lijn.z - z,
              du = lijn.u - x,
              dv = lijn.v - z
            const a = (dx * co - dz * si) * s,
              b = (dx * si + dz * co) * s * samenpersing
            const u = (du * co - dv * si) * s,
              v = (du * si + dv * co) * s * samenpersing
            const dist = klein
              ? Math.hypot(grens(x, lijn.a, lijn.c) - x, grens(z, lijn.b, lijn.d) - z)
              : 9
            const hoogteNu = klein ? 0.46 + 0.54 * vloei(dist, 0.48, 2.2) : 1
            // Langs een looproute mag het bovenblad de gang achter een muur
            // niet verbergen. Verlaag de doorsnede tot net boven de plint.
            const hoog =
              snede *
              hoogteNu *
              (pad ? 0.32 : 1) *
              Math.min(hoogte * lijn.lang * s, klein ? h * 0.065 : 29)
            if (
              Math.min(a, u) > w * 0.5 + 3 ||
              Math.max(a, u) < -w * 0.5 - 3 ||
              Math.min(b, v) + voet - hoog > h * 0.5 + 3 ||
              Math.max(b, v) + voet < -h * 0.5 - 3
            )
              continue
            muren.push({
              a,
              b,
              u,
              v,
              hoog,
              lijn,
              breed: grens(lijn.breed * s, 1.3, klein ? 4 : 9),
              z: b + v,
            })
          }
          muren.sort((a, b) => a.z - b.z)
          c.lineCap = 'square'
          c.beginPath()
          for (const m of muren) {
            c.moveTo(m.a + m.hoog * 0.24, m.b + m.hoog * 0.24)
            c.lineTo(m.u + m.hoog * 0.24, m.v + m.hoog * 0.24)
          }
          c.lineWidth = grens(s * 0.75, 2, klein ? 5 : 16)
          c.strokeStyle = '#5430181e'
          c.stroke()
          c.lineWidth = grens(s * 0.42, 1.35, klein ? 3 : 10)
          c.strokeStyle = '#412a172b'
          c.stroke()
          // Diffuse voetschaduw in drie smalle banen, zonder blur per muur.
          c.beginPath()
          for (const m of muren) {
            c.moveTo(m.a, m.b)
            c.lineTo(m.u, m.v)
          }
          c.lineCap = 'round'
          c.lineWidth = grens(s * 0.97, 2, klein ? 7 : 29)
          c.strokeStyle = '#4b321311'
          c.stroke()
          c.lineWidth = grens(s * 0.66, 1.8, klein ? 5 : 19)
          c.strokeStyle = '#46291319'
          c.stroke()
          c.lineWidth = grens(s * 0.43, 1.4, klein ? 3 : 12)
          c.strokeStyle = '#37230f29'
          c.stroke()
          c.lineCap = 'square'
          inrichting(c, binnen)
          for (const m of muren) {
            const { a, b, u, v, hoog, breed } = m
            const lengte = Math.hypot(u - a, v - b) || 1
            const licht = Math.round(12 - (24 * (u - a) * (v - b)) / (lengte * lengte))
            const nx = ((b - v) * breed) / (2 * lengte),
              nz = ((u - a) * breed) / (2 * lengte)
            const kant = nz < 0 ? -1 : 1,
              dx = nx * kant,
              dz = nz * kant
            const [p, q] = b > v ? [a, b] : [u, v]
            c.fillStyle = '#8e6245'
            c.strokeStyle = '#643f24'
            c.lineWidth = 0.8
            c.beginPath()
            c.moveTo(p - dx, q - dz)
            c.lineTo(p + dx, q + dz)
            c.lineTo(p + dx, q + dz - hoog)
            c.lineTo(p - dx, q - dz - hoog)
            c.closePath()
            c.fill()
            c.stroke()
            c.beginPath()
            c.moveTo(a + dx, b + dz)
            c.lineTo(u + dx, v + dz)
            c.lineTo(u + dx, v + dz - hoog)
            c.lineTo(a + dx, b + dz - hoog)
            c.closePath()
            if (!klein && hoog > 6) {
              const m = 1 + (v - b) ** 2 / ((u - a) ** 2 || 1e-8),
                dy = hoog / m
              const dx = Math.abs(u - a) < 1e-4 ? 0 : (-dy * (v - b)) / (u - a)
              const wang = c.createLinearGradient(a, b - hoog, a + dx, b - hoog + dy)
              wang.addColorStop(0, '#e1ba86')
              wang.addColorStop(0.12, tint[licht])
              wang.addColorStop(0.68, tint[licht])
              wang.addColorStop(0.69, '#e2b87f')
              wang.addColorStop(0.74, '#96603f')
              wang.addColorStop(0.81, '#aa7854')
              wang.addColorStop(1, '#765139')
              c.fillStyle = wang
            } else c.fillStyle = tint[licht]
            c.fill()
            c.strokeStyle = '#704427'
            c.lineWidth = klein ? 0.75 : 1
            c.stroke()
            c.beginPath()
            c.moveTo(a, b - hoog)
            c.lineTo(u, v - hoog)
            c.strokeStyle = '#684229'
            c.lineWidth = breed + 1.12
            c.stroke()
            c.strokeStyle = '#ffedc7'
            c.lineWidth = breed
            c.stroke()
            if (breed > 2.6) {
              c.beginPath()
              c.moveTo(a - 0.74 * dx, b - hoog - 0.74 * dz)
              c.lineTo(u - 0.74 * dx, v - hoog - 0.74 * dz)
              c.strokeStyle = '#fffced'
              c.lineWidth = breed * 0.19
              c.stroke()
              c.beginPath()
              c.moveTo(a + 0.75 * dx, b - hoog + 0.75 * dz)
              c.lineTo(u + 0.75 * dx, v - hoog + 0.75 * dz)
              c.strokeStyle = '#c59960'
              c.lineWidth = breed * 0.21
              c.stroke()
              venster(c, m, s, klein, vaart)
            }
          }
          opgangen(c, binnen, muren)
          loketfront(c, binnen)
          doorkijk(c, binnen, etages, speler, true)
          // Een muur die in de kijkrichting loopt kan de drempel erachter
          // bedekken. Houd dezelfde groene lijn op de vloer zichtbaar.
          const zicht = deursterkte(s, klein) * snede
          if (zicht > 0) {
            c.save()
            c.scale(1, samenpersing)
            c.rotate(hoek)
            c.scale(s, s)
            c.translate(-x, -z)
            c.globalAlpha = zicht
            c.lineCap = 'round'
            const dik = grens(1.55 + s * 0.062, 1.8, 4.8)
            c.lineWidth = (dik + 1.6) / s
            c.strokeStyle = '#fdf3da'
            c.stroke(deuren)
            c.lineWidth = dik / s
            c.strokeStyle = '#207369'
            c.stroke(deuren)
            c.restore()
          }
        }
        c.lineCap = 'butt'
        const zijde = co < 0 ? -1 : 1
        dozen.sort(
          (a, b) =>
            zijde * ((a.zone || 0) - (b.zone || 0)) ||
            Number(!!a.kap) - Number(!!b.kap) ||
            (a.zSort ?? a.z) - (b.zSort ?? b.z) ||
            (a.orde || 0) - (b.orde || 0),
        )
        for (const p of dozen) {
          c.globalAlpha = vloei(p.factor, 0, 0.56)
          const opbouw = 0.22 + 0.78 * p.factor
          if (p.kap) {
            perronkap(c, p.kap, binnen, opbouw)
            continue
          }
          if (p.huis?.code) {
            bijgebouw(c, p, binnen, opbouw, minuut)
            continue
          }
          if (p.boom) {
            const u = p.x,
              v = p.z * samenpersing,
              r = p.boom
            const y = v - (p.conifeer ? p.conifeer * 0.45 : r * 1.12) * p.factor
            c.fillStyle = '#60562d44'
            c.beginPath()
            c.ellipse(u + r * 0.42, v + r * 0.22, r, r * 0.64, 0, 0, Math.PI * 2)
            c.fill()
            c.fillStyle = '#644d34'
            c.fillRect(u - r * 0.11, y, r * 0.22, v - y)
            const licht = c.createRadialGradient(u - 0.37 * r, y - 0.5 * r, r * 0.12, u, y, r)
            licht.addColorStop(0, p.conifeer ? '#889759' : '#c6cb8f')
            licht.addColorStop(0.64, p.conifeer ? '#738650' : '#94a372')
            licht.addColorStop(1, p.conifeer ? '#526744' : '#667554')
            c.beginPath()
            c.ellipse(
              u,
              y,
              r,
              p.conifeer ? r + p.conifeer * 0.26 * p.factor : r * 0.93,
              0,
              0,
              Math.PI * 2,
            )
            c.fillStyle = licht
            c.fill()
          } else {
            // De noordelijke toren staat aan de zijgevel. Het metselwerk van
            // het paviljoen loopt aan de pleinzijde voor zijn voet langs.
            const achter = p.huis.vorm === 'toren' && p.huis.x > 50 && co > 0.12
            if (achter) {
              const x0 = 54.8 - x,
                z0 = -0.898 - z
              const u = (x0 * co - z0 * si) * s,
                v = (x0 * si + z0 * co) * s * samenpersing
              const goot = v - 11.496 * hoogte * s * (0.22 + 0.78 * p.factor)
              c.save()
              c.beginPath()
              c.rect(-w, -h, 2 * w, 2 * h)
              c.moveTo(u, goot)
              c.lineTo(u, v)
              c.lineTo(u - 10.5 * s * co, v - 10.5 * s * si * samenpersing)
              c.lineTo(u - 10.5 * s * co, goot - 10.5 * s * si * samenpersing)
              c.closePath()
              c.clip('evenodd')
            }
            huisje(c, p, s, co, si, opbouw, minuut)
            if (p.huis.vorm === 'vleugel') {
              const { links, rechts } = p.huis.deel
              opstappen(c, binnen, pad, { links, rechts, hoogte: opbouw, alfa: c.globalAlpha })
            }
            if (achter) c.restore()
          }
        }
        c.restore()
      }
    }

    return { samenpersing, kapgrens, kapstand, richting, projecteer, opVloer, maquette }
  })()
  return {
    ...lib.kaartpositie,
    ...lib.kaartdruk,
    ...lib.maquette,
    ...lib.terrein,
    maten: lib.bouwmaten.maten,
    versie: 'minimap-31cfe1ba405c',
    plattegrond: {
      noord: 14,
      sporen: [
        [
          [-195, -38.95],
          [235, -38.95],
        ],
        [
          [-195, -43.45],
          [235, -43.45],
        ],
        [
          [-195, -47.95],
          [235, -47.95],
        ],
        [
          [-195, -67.05],
          [235, -67.05],
        ],
        [
          [-195, -71.05],
          [235, -71.05],
        ],
        [
          [-195, -25.57],
          [-124.5, -25.57],
        ],
        [
          [-195, -21.07],
          [-125.5, -21.07],
        ],
        [
          [-11.03, -38.95],
          [69.97, -47.95],
        ],
        [
          [-51.53, -47.95],
          [29.47, -38.95],
        ],
        [
          [-11.1, -67.05],
          [29.4, -71.05],
        ],
        [
          [-11.1, -71.05],
          [29.4, -67.05],
        ],
        [
          [191, -43.45],
          [231.5, -38.95],
        ],
        [
          [-195, -51.43],
          [-160.9, -47.95],
        ],
        [
          [-195, -70.517],
          [-163.7, -73.994],
        ],
      ],
      trams: [
        [
          [-36.17, 171],
          [-39.62, 133.07],
          [-40.86, 121.51],
          [-42.49, 110],
          [-43.42, 103.55],
          [-44.15, 97.07],
          [-44.68, 90.58],
          [-44.73, 86.96],
          [-44.4, 83.35],
          [-43.69, 79.8],
          [-42.61, 76.34],
          [-41.17, 73.02],
          [-39.39, 69.87],
          [-37.28, 66.92],
          [-34.88, 64.21],
          [-32.21, 61.77],
          [-29.29, 59.63],
          [-26.16, 57.8],
          [-22.86, 56.32],
          [-19.42, 55.19],
          [-15.88, 54.43],
          [-12.28, 54.05],
          [-8.66, 54.04],
          [-5.06, 54.42],
          [-1.52, 55.18],
          [1.92, 56.31],
          [5.23, 57.79],
          [8.35, 59.62],
          [12.44, 62.53],
          [16.29, 65.76],
          [19.88, 69.28],
          [23.18, 73.07],
          [26.17, 77.11],
          [90.3, 171],
        ],
        [
          [-38.65, 171],
          [-39.65, 160.67],
          [-40.79, 150.35],
          [-47.27, 94.54],
          [-47.54, 90.96],
          [-47.49, 87.36],
          [-47.14, 83.78],
          [-46.48, 80.24],
          [-45.53, 76.77],
          [-44.18, 73.23],
          [-42.49, 69.85],
          [-40.45, 66.66],
          [-38.1, 63.69],
          [-35.46, 60.98],
          [-32.56, 58.55],
          [-29.43, 56.43],
          [-26.09, 54.64],
          [-22.59, 53.2],
          [-18.96, 52.12],
          [-15.24, 51.42],
          [-11.47, 51.1],
          [-7.69, 51.17],
          [-3.93, 51.63],
          [-0.24, 52.47],
          [3.35, 53.68],
          [6.79, 55.24],
          [10.06, 57.16],
          [13.11, 59.39],
          [16.81, 62.58],
          [20.32, 65.98],
          [23.62, 69.58],
          [26.71, 73.36],
          [29.57, 77.32],
          [93.26, 170.97],
        ],
        [
          [-75.93, -5.62],
          [7.05, 49.97],
          [10.4, 52.39],
          [13.56, 55.05],
          [16.52, 57.93],
          [19.27, 61.01],
          [21.79, 64.29],
          [24.07, 67.74],
          [26.09, 71.34],
          [28.2, 75.15],
          [30.54, 78.82],
        ],
        [
          [-57.93, 6.39],
          [-55.73, 7.97],
          [-53.65, 9.7],
          [-51.68, 11.56],
          [-48.17, 14.94],
          [-44.49, 18.14],
          [-40.65, 21.15],
          [-36.66, 23.95],
          [-22.82, 33.17],
          [-18.02, 36.15],
          [-13.02, 38.81],
          [-7.87, 41.13],
          [-5.01, 42.42],
          [-2.24, 43.89],
          [0.43, 45.53],
        ],
        [
          [-182.4, 48.6],
          [-112.6, 48.6],
          [-104.94, 48.46],
          [-97.29, 48.04],
          [-78.04, 46.64],
          [-74.52, 46.45],
          [-71, 46.39],
          [-43, 46.39],
        ],
        [
          [-159, 48.6],
          [-162.48, 48.71],
          [-165.95, 49.02],
          [-169.4, 49.54],
          [-174.19, 50.34],
          [-179.02, 50.96],
          [-182.39, 51.34],
        ],
      ],
      stoep: [
        [
          [-93.8, -6.3, 1.8],
          [-61.6, -6.3, 1.6],
          [-61.6, 2.8, 2.7],
          [-17.6, 2.8, 0.4],
          [-17.6, 3.9, 0.6],
          [-8.6, 3.9, 0.45],
          [-8.6, 6.98, 1.8],
          [8.6, 6.98, 1.8],
          [8.6, 3.9, 0.45],
          [14.8, 3.9, 0.6],
          [14.8, 2.8, 0.4],
          [58.6, 2.8, 4],
          [58.6, -8],
          [90, -8],
          [90, -17],
          [-94, -17],
        ],
        [
          [22.9, 33.9, 6],
          [31.4, 42.5, 8],
          [57.6, 24.3, 10.5],
          [57.6, 9.75, 7.5],
          [22.9, 9.75, 2],
        ],
        [
          [-83, 10.1, 5],
          [-83, 45.6, 5],
          [-41.9, 45.6, 5.5],
          [-41.9, 25, 5],
          [-64.5, 10.1, 3],
        ],
        [
          [-31, 13.6, 5.7],
          [-31, 23, 4.8],
          [-7, 39, 3.8],
          [5.9, 39, 6],
          [5.9, 13.6, 5.8],
        ],
        [
          [-31, 30.4, 0.5],
          [-31, 39, 5.2],
          [-18, 39, 0.5],
        ],
        [
          [-18.1, 50.1, 0.3],
          [-10.5, 49.45, 40],
          [-2.3, 50.25, 0.3],
          [-2.6, 48.2, 0.4],
          [-17.8, 48.1, 0.4],
        ],
        [
          [-17.4, 56.85, 0.3],
          [-6, 56.5, 0.3],
          [-6.6, 55.8, 0.3],
          [-9, 55.35, 0],
          [-14.6, 55.4, 0],
          [-17.2, 55.9, 0.3],
        ],
        [
          [-36.05, 79.65, 2.45],
          [-31.05, 79.65, 2.45],
          [-31.05, 74.65, 2.45],
          [-36.05, 74.65, 2.45],
        ],
      ],
      straten: [
        [
          [96.11, 182.4, 0],
          [24.76, 77.5, 0],
          [23.1, 74.6, 0],
          [21.4, 72.3, 0],
          [19.4, 70.4, 0],
          [17.1, 68.6, 0],
          [13.1, 66.5, 0],
          [9.4, 64.9, 0],
          [5.9, 64.35, 0],
          [-16.16, 64.35, 4.5],
          [2.25, 182.4, 0],
        ],
        [
          [-39.15, 182.4, 0],
          [-57.82, 62.6, 4.5],
          [-93.8, 62.6, 5],
          [-121.71, 182.4, 0],
        ],
        [
          [-131.78, 182.4, 0],
          [-103.67, 61.8, 4],
          [-118, 61.8, 1.5],
          [-118, 55.1, 1.5],
          [-182.4, 55.1, 0],
        ],
        [
          [-100.1, 45.9, 0],
          [-97.6, 45.9, 1.2],
          [-97.6, -4, 2.4],
          [-100.1, -4, 0],
        ],
        [
          [51.8, 42, 0],
          [47.9, 49.3, 0],
          [45.6, 55.4, 0],
          [44.3, 61.4, 0],
          [43.9, 65.1, 0],
          [43.9, 70.8, 0],
          [44.1, 75.2, 0],
          [45, 78.7, 0],
          [46.5, 83.4, 0],
          [51.59, 93, 0],
          [108.92, 177.28, 27],
          [182.4, 110.33, 0],
        ],
      ],
      groen: [
        [
          [25, 34.6, 0.6],
          [29.6, 39.4, 5.5],
          [34.6, 37.8, 1.5],
          [38, 34, 1.5],
          [37.6, 30.3, 0.3],
          [32, 30.3, 0],
          [32, 34.6, 0],
        ],
        [
          [42.2, 27.6, 0.8],
          [42.2, 31.8, 1.5],
          [55.4, 23, 6],
          [55.3, 13.2, 5],
          [49.6, 13.2, 0.3],
          [50, 16.5, 1.5],
          [49.6, 19.2, 2],
          [48.1, 21.8, 2],
          [47.2, 25.6, 1.5],
          [45.8, 28, 1.2],
        ],
        [
          [-79.8, 12.9, 1.2],
          [-79.8, 33.6, 2.6],
          [-73.8, 31, 6],
          [-64.6, 19.4, 9],
          [-61, 14.9, 0.8],
          [-64, 12.9, 0.8],
        ],
        [
          [-58, 17.4, 2.6],
          [-63.6, 22.2, 8],
          [-67.4, 27.4, 6],
          [-73.4, 32.6, 1.2],
          [-73.4, 42.8, 0.8],
          [-44.1, 42.8, 3.5],
          [-44.1, 26, 4],
        ],
        [
          [5.9, 66.5, 0],
          [-11.06, 66.5, 0],
          [-6.05, 103.6, 0],
          [-1.7, 103.6, 0],
          [-4.7, 92.6, 10],
          [-7.2, 81.5, 8],
          [-4.9, 69.9, 3.5],
          [2.4, 70.1, 3.6],
          [8.6, 76.3, 0.9],
          [8.9, 74.2, 0],
        ],
        [
          [-4, 82, 10],
          [-1.6, 101.5, 4.5],
          [13.4, 101.5, 5],
          [14.3, 91.5, 8],
          [10.6, 82.2, 16],
          [1.4, 71.9, 3.2],
          [-3, 73.4, 2.2],
        ],
      ],
      water: [
        [-56.6, 23.6, 1.8],
        [-60.3, 24.6, 2],
        [-60, 29.8, 1.6],
        [-61.2, 33.8, 1.2],
        [-57.2, 34.4, 1.2],
        [-56, 30.8, 1],
        [-52.9, 29.4, 1.8],
        [-52.8, 24.6, 2.2],
      ],
      bomen: [
        [46.4, 74.5, 4.5],
        [45.3, 68.9, 4],
        [45.6, 62.8, 4.1],
        [45.9, 58.8, 4],
        [47.7, 52.6, 4.6],
        [51.6, 44.8, 4.4],
        [56.3, 37, 4.2],
        [60.5, 33.1, 4.2],
        [65.3, 29.4, 4.2],
        [70.1, 26, 4.2],
        [100.5, 0.4, 3.8],
        [21.6, 74.4, 1.55],
        [28.7, 84.7, 1.5],
        [35.8, 95.6, 1.5],
        [42.9, 106.2, 1.3],
        [50, 116.8, 1.3],
        [47.9, 84.2, 1.6],
        [54.4, 95.6, 1.6],
        [61.7, 106.1, 1.6],
        [-86.9, 63.6, 1.3],
        [-77.9, 63.7, 1.3],
        [-66.4, 63.6, 1.3],
        [-94.7, 70.9, 1.3],
        [-97, 80.6, 1.3],
        [-99.3, 90.5, 1.3],
        [-101.6, 100.3, 1.3],
        [-72.2, 19, 1.7],
        [-8.6, 68.7, 1.6],
        [-8.5, 75.4, 1.6],
        [-8, 85.4, 1.3],
        [-4.9, 106, 3.2],
        [4.1, 108.5, 4.8],
        [2.6, 115, 4.8],
        [0.4, 107.3, 4.6],
        [-3.2, 117.5, 4.6],
        [38.5, 14.2, 2.8],
      ],
      versie: '4694885b32',
      drempels: [
        [1, 44.84, -8.58, 1, 0.96],
        [1, 52.89, -8.96, 1, 2.4],
        [0, 29.23, -3.98, 0, 2.22],
        [0, 30.18, -2.88, 1, 0.72],
        [0, 105.21, -19.17, 1, 0.84],
        [1, -44.87, -5.92, 0, 0.6],
        [1, -40.95, -8.47, 1, 0.9],
        [1, -42.59, -9.24, 0, 0.78],
        [1, 82.62, -15.82, 0, 1.32],
        [0, 62.42, -25.7, 0, 0.96],
        [0, 92.53, -14.08, 1, 0.96],
        [0, 94.78, -14.1, 1, 0.72],
        [0, 93.82, -13.26, 0, 0.84],
        [0, 55.08, -23.66, 1, 1.68],
        [0, 56.13, -25.07, 0, 0.84],
        [0, 57.05, -24.17, 1, 0.84],
        [0, -45, -3.42, 1, 0.6],
        [-1, -52.85, -1.32, 0, 1.08],
        [0, 94.79, -17.04, 1, 1.44],
        [0, -66.66, -28.55, 0, 1.5],
        [0, -66.25, -25.69, 0, 0.9],
        [0, 61.79, -24.03, 1, 0.96],
        [0, -58.3, -23.72, 1, 1.56],
        [0, -60.39, -25.55, 0, 0.72],
        [0, 81.38, -17.03, 1, 0.84],
        [0, -60.11, -28.4, 0, 1.02],
        [0, 63.7, -20.6, 1, 1.32],
        [0, -43.44, -4.68, 0, 0.72],
        [0, 88.84, -10.8, 1, 0.96],
        [0, 88.17, -12.45, 0, 0.78],
        [1, 86.42, -12.03, 1, 0.78],
        [0, -91.71, -17.61, 1, 0.84],
        [0, 29.51, -5.24, 0, 1.5],
        [0, 31.18, -6.92, 1, 0.9],
        [0, 97.86, -17.34, 1, 0.9],
        [1, 51.85, -4.59, 0, 0.78],
        [0, 81.24, -14, 1, 1.2],
        [0, 82.85, -12.2, 0, 1.62],
        [-1, 83.55, -16.32, 0, 0.84],
        [0, 54.42, -9.41, 1, 1.68],
        [0, 51.28, -8.89, 1, 1.26],
        [0, 52.66, -10.33, 0, 0.84],
        [0, 52.65, -4.58, 0, 0.96],
        [0, 64.05, -17.17, 1, 1.02],
        [0, -76.65, -16, 0, 0.9],
        [1, 85.65, -12.48, 0, 0.96],
        [1, 85, -13.18, 1, 0.72],
        [0, -73.32, -16, 0, 0.9],
        [1, 84.51, -12.48, 0, 0.72],
        [0, 21.24, -3.49, 1, 0.78],
        [1, 51.98, -7.44, 0, 1.02],
        [1, 51.9, -10.23, 0, 0.84],
        [1, 49.6, -8.8, 1, 0.84],
        [1, 50.25, -10.23, 0, 0.9],
        [1, 50.24, -7.44, 0, 0.96],
        [0, 32.14, -58.5, 1, 0.72],
        [1, 47.74, -7.44, 0, 1.56],
        [1, 47.76, -10.23, 0, 1.56],
        [1, -49.48, -5.51, 0, 0.66],
        [0, -91.71, -21.04, 1, 0.9],
        [0, 6.5, -12.6, 0, 2.52],
        [1, -45.96, -9.41, 0, 0.72],
        [0, -91.71, -26.5, 1, 0.9],
        [0, 43.27, -15.13, 0, 1.56],
        [0, 88.92, -13.88, 1, 0.96],
        [0, 88.01, -16.33, 0, 1.02],
        [0, 26.66, -14.96, 0, 1.68],
        [0, 26.16, -8.28, 0, 1.08],
        [0, 24.84, -10.23, 1, 0.78],
        [0, 27.71, -10.21, 1, 0.78],
        [1, -52.39, -7.25, 1, 1.02],
        [1, -53.2, -5.49, 0, 0.72],
        [0, 103.58, -18.25, 0, 1.08],
        [0, -70.03, -16, 0, 0.9],
        [0, -16.8, -2.25, 0, 1.56],
        [0, -41.09, -13.55, 1, 0.84],
        [0, -44.27, -11.56, 0, 0.72],
        [0, -10.24, -14.95, 0, 1.92],
        [1, -49.5, -9.23, 0, 0.72],
        [-1, -53.16, -6.4, 0, 1.98],
        [0, 84.26, -25.25, 1, 0.9],
        [-1, 88.9, -19.52, 1, 1.32],
        [0, 14.8, -57.5, 1, 0.84],
        [0, -21.1, -9.75, 1, 0.84],
        [0, 66.72, -26.9, 1, 0.84],
        [0, -89.99, -16, 0, 0.84],
        [0, 29.45, -54.7, 0, 1.02],
        [0, 25, -59.22, 1, 0.84],
        [0, 33.89, -59.22, 1, 0.84],
        [0, 33.35, -14.96, 0, 1.68],
        [0, 44.33, -6.85, 1, 1.08],
        [0, 44.33, -3.72, 1, 1.02],
        [0, -68.24, -20.82, 1, 1.68],
        [0, 105.2, -23.55, 1, 0.84],
        [0, 50, -15.14, 0, 1.68],
        [0, 46.67, -15.14, 0, 1.68],
        [0, 103.42, -28.42, 0, 0.72],
        [0, -26.67, -15.1, 0, 0.84],
        [0, -31.03, -8.5, 1, 1.08],
        [0, -36.67, -15.1, 0, 0.84],
        [0, -53.17, -15.1, 0, 1.38],
        [0, -49.88, -15.1, 0, 1.44],
        [0, -56.61, -15.1, 0, 1.44],
        [0, 75.03, -28.42, 0, 2.1],
        [0, -13.3, -1.02, 0, 1.2],
        [0, -10.22, -1.02, 0, 1.38],
        [0, 10.19, -1.02, 0, 1.56],
        [0, 10.25, -15.22, 0, 1.92],
        [0, -3.31, 2.29, 0, 1.62],
        [0, 0, 2.29, 0, 1.68],
        [0, 3.31, 2.29, 0, 1.62],
      ],
      lagen: {
        0: {
          omtrek: [
            [
              -57.9, -15.18, 54.7, -15.18, 54.7, -7.4, 55.98, -6.8, 55.98, -5, 54.7, -4.45, 54.7, -1.3,
              44.25, -1.3, 44.25, -2.16, 17.05, -2.16, 17.05, -0.05, 14.95, -0.05, 14.95, -0.95, 5.6,
              -0.95, 5.6, 2.38, -5.6, 2.38, -5.6, -0.95, -15.08, -0.95, -15.08, -2.16, -47.6, -2.16,
              -47.6, -1.35, -57.9, -1.35,
            ],
            [
              -95.38, -28.48, -58.36, -28.48, -58.36, -15.98, -64.95, -15.98, -64.95, -12.45, -78.25,
              -12.45, -78.25, -15.98, -85.2, -15.98, -85.2, -9.02, -91.7, -9.02, -91.7, -15.98, -95.38,
              -15.98,
            ],
            [54.95, -28.46, 89, -28.46, 89, -9.02, 81.24, -9.02, 81.24, -16, 54.95, -16],
            [
              94.75, -28.46, 112.06, -28.46, 112.06, -18.18, 105.45, -18.18, 105.45, -9.03, 92.55, -9.03,
              92.55, -18.18, 94.75, -18.18,
            ],
            [
              -33.805, -60.552, -24.729999999999997, -60.552, -24.729999999999997, -54.448, -33.805,
              -54.448,
            ],
            [
              -17.240000000000002, -60.552, -8.205, -60.552, -8.205, -54.448, -17.240000000000002,
              -54.448,
            ],
            [24.77, -60.552, 34.12, -60.552, 34.12, -54.448, 24.77, -54.448],
            [
              15.569999999999999, -61.39, 18.619999999999997, -61.39, 19.54, -60.47, 19.54, -54.53,
              18.619999999999997, -53.61, 15.569999999999999, -53.61, 14.649999999999999, -54.53,
              14.649999999999999, -60.47,
            ],
            [-0.5499999999999998, -55.84, 4.75, -55.84, 4.75, -54, -0.5499999999999998, -54],
            [42.2, 20.099999999999998, 45.2, 20.099999999999998, 45.2, 22.3, 42.2, 22.3],
            [-79.95, 38.65, -75.95, 38.65, -75.95, 41.699999999999996, -79.95, 41.699999999999996],
            [
              -0.8500000000000001, 26.55, 0.04999999999999999, 26.55, 0.04999999999999999, 27.55,
              -0.8500000000000001, 27.55,
            ],
            [
              -21.965233782117764, 16.317129986862618, -18.287681392097376, 18.732830386054395,
              -17.75712998686262, 21.294766217882238, -20.172830386054397, 24.972318607902626,
              -22.73476621788224, 25.502870013137382, -26.412318607902627, 23.087169613945605,
              -26.942870013137384, 20.525233782117763, -24.527169613945606, 16.847681392097375,
            ],
            [
              26.35, 13.7, 31.85, 13.7, 31.85, 17.5, 38.4, 17.5, 38.4, 29.5, 31.85, 29.5, 31.85, 34,
              26.35, 34,
            ],
          ],
          gevel: [
            [54.7, -7.4, 55.98, -6.8],
            [55.98, -5, 54.7, -4.45],
            [18.619999999999997, -61.39, 19.54, -60.47],
            [19.54, -54.53, 18.619999999999997, -53.61],
            [15.569999999999999, -53.61, 14.649999999999999, -54.53],
            [14.649999999999999, -60.47, 15.569999999999999, -61.39],
            [-21.965233782117764, 16.317129986862618, -20.481675715689086, 17.2916454888093],
            [-19.771239458526054, 17.758314884107712, -18.287681392097376, 18.732830386054395],
            [-18.287681392097376, 18.732830386054395, -17.75712998686262, 21.294766217882238],
            [-17.75712998686262, 21.294766217882238, -18.731645488809303, 22.778324284310916],
            [-19.198314884107713, 23.488760541473948, -20.172830386054397, 24.972318607902626],
            [-20.172830386054397, 24.972318607902626, -22.73476621788224, 25.502870013137382],
            [-22.73476621788224, 25.502870013137382, -24.218324284310917, 24.5283545111907],
            [-24.92876054147395, 24.06168511589229, -26.412318607902627, 23.087169613945605],
            [-26.412318607902627, 23.087169613945605, -26.942870013137384, 20.525233782117763],
            [-26.942870013137384, 20.525233782117763, -25.9683545111907, 19.041675715689085],
            [-25.50168511589229, 18.331239458526053, -24.527169613945606, 16.847681392097375],
            [-24.527169613945606, 16.847681392097375, -21.965233782117764, 16.317129986862618],
            [-57.9, -15.18, -57.33, -15.18],
            [-55.89, -15.18, -53.86, -15.18],
            [-52.48, -15.18, -50.6, -15.18],
            [-49.16, -15.18, -37.09, -15.18],
            [-36.25, -15.18, -27.09, -15.18],
            [-26.25, -15.18, -14.25, -15.18],
            [-12.49, -15.18, -11.2, -15.18],
            [-9.28, -15.18, -8.09, -15.18],
            [-6.22, -15.18, -0.94, -15.18],
            [0.93, -15.18, 6.32, -15.18],
            [8.08, -15.18, 9.29, -15.18],
            [11.21, -15.18, 12.48, -15.18],
            [14.23, -15.18, 15.77, -15.18],
            [17.53, -15.18, 19.18, -15.18],
            [20.83, -15.18, 22.48, -15.18],
            [24.24, -15.18, 25.82, -15.18],
            [27.5, -15.18, 29.19, -15.18],
            [30.84, -15.18, 32.51, -15.18],
            [34.19, -15.18, 35.79, -15.18],
            [37.55, -15.18, 39.2, -15.18],
            [40.84, -15.18, 42.49, -15.18],
            [44.05, -15.18, 45.83, -15.18],
            [47.51, -15.18, 49.16, -15.18],
            [50.84, -15.18, 52.39, -15.18],
            [54.04, -15.18, 54.7, -15.18],
            [54.7, -15.18, 54.7, -10.25],
            [54.7, -8.57, 54.7, -7.4],
            [55.98, -6.8, 55.98, -5],
            [54.7, -4.45, 54.7, -1.3],
            [44.25, -1.3, 54.7, -1.3],
            [44.25, -2.16, 44.25, -1.3],
            [17.05, -2.16, 29, -2.16],
            [30.43, -2.16, 44.25, -2.16],
            [17.05, -2.16, 17.05, -0.05],
            [14.95, -0.05, 17.05, -0.05],
            [14.95, -0.95, 14.95, -0.05],
            [5.6, -0.95, 9.41, -0.95],
            [10.97, -0.95, 14.95, -0.95],
            [5.6, -0.95, 5.6, 2.38],
            [-5.6, 2.38, -4.12, 2.38],
            [-2.5, 2.38, -0.84, 2.38],
            [0.84, 2.38, 2.5, 2.38],
            [4.12, 2.38, 5.6, 2.38],
            [-5.6, -0.95, -5.6, 2.38],
            [-15.08, -0.95, -13.9, -0.95],
            [-12.7, -0.95, -10.91, -0.95],
            [-9.53, -0.95, -5.6, -0.95],
            [-15.08, -2.16, -15.08, -0.95],
            [-47.6, -2.16, -46.83, -2.16],
            [-45.84, -2.16, -17.58, -2.16],
            [-16.02, -2.16, -15.08, -2.16],
            [-47.6, -2.16, -47.6, -1.35],
            [-57.9, -1.35, -47.6, -1.35],
            [-57.9, -15.18, -57.9, -1.35],
            [-95.38, -28.48, -67.41, -28.48],
            [-65.91, -28.48, -60.62, -28.48],
            [-59.6, -28.48, -58.36, -28.48],
            [-58.36, -28.48, -58.36, -27.49],
            [-58.36, -25.85, -58.36, -24.5],
            [-58.36, -22.94, -58.36, -21.57],
            [-58.36, -19.93, -58.36, -18.61],
            [-58.36, -17.08, -58.36, -15.98],
            [-64.95, -15.98, -64.07, -15.98],
            [-62.53, -15.98, -60.89, -15.98],
            [-59.35, -15.98, -58.36, -15.98],
            [-64.95, -15.98, -64.95, -12.45],
            [-78.25, -12.45, -64.95, -12.45],
            [-78.25, -15.98, -78.25, -12.45],
            [-85.2, -15.98, -78.25, -15.98],
            [-85.2, -15.98, -85.2, -9.02],
            [-91.7, -9.02, -85.2, -9.02],
            [-91.7, -15.98, -91.7, -9.02],
            [-95.38, -15.98, -91.7, -15.98],
            [-95.38, -28.48, -95.38, -15.98],
            [54.95, -28.46, 62.42, -28.46],
            [63.63, -28.46, 67.25, -28.46],
            [69.34, -28.46, 73.98, -28.46],
            [76.08, -28.46, 89, -28.46],
            [89, -28.46, 89, -27.36],
            [89, -25.82, 89, -24.4],
            [89, -22.86, 89, -18.47],
            [89, -16.93, 89, -14.36],
            [89, -13.4, 89, -11.28],
            [89, -10.32, 89, -9.02],
            [81.24, -9.02, 89, -9.02],
            [81.24, -16, 81.24, -14.6],
            [81.24, -13.4, 81.24, -9.02],
            [54.95, -16, 55.94, -16],
            [57.48, -16, 58.69, -16],
            [60.23, -16, 66.28, -16],
            [68.37, -16, 73.43, -16],
            [75.52, -16, 78.71, -16],
            [80.47, -16, 81.24, -16],
            [54.95, -28.46, 54.95, -24.5],
            [54.95, -22.82, 54.95, -21.57],
            [54.95, -19.83, 54.95, -18.51],
            [54.95, -16.87, 54.95, -16],
            [94.75, -28.46, 103.06, -28.46],
            [103.78, -28.46, 112.06, -28.46],
            [112.06, -28.46, 112.06, -18.18],
            [105.45, -18.18, 112.06, -18.18],
            [105.45, -18.18, 105.45, -14.26],
            [105.45, -13.06, 105.45, -9.03],
            [92.55, -9.03, 105.45, -9.03],
            [92.55, -18.18, 92.55, -14.56],
            [92.55, -13.6, 92.55, -9.03],
            [92.55, -18.18, 94.75, -18.18],
            [94.75, -28.46, 94.75, -18.18],
            [-33.8, -60.552, -24.73, -60.552],
            [-24.729999999999997, -60.55, -24.729999999999997, -54.45],
            [-33.8, -54.448, -24.73, -54.448],
            [-33.805, -60.55, -33.805, -54.45],
            [-17.24, -60.552, -8.2, -60.552],
            [-8.205, -60.55, -8.205, -54.45],
            [-17.24, -54.448, -8.2, -54.448],
            [-17.240000000000002, -60.55, -17.240000000000002, -54.45],
            [24.77, -60.552, 34.12, -60.552],
            [34.12, -60.55, 34.12, -59.64],
            [34.12, -58.8, 34.12, -54.45],
            [24.77, -54.448, 28.94, -54.448],
            [29.96, -54.448, 34.12, -54.448],
            [24.77, -60.55, 24.77, -59.64],
            [24.77, -58.8, 24.77, -54.45],
            [15.57, -61.39, 18.62, -61.39],
            [19.54, -60.47, 19.54, -54.53],
            [15.57, -53.61, 18.62, -53.61],
            [14.649999999999999, -60.47, 14.649999999999999, -57.92],
            [14.649999999999999, -57.08, 14.649999999999999, -54.53],
            [-0.55, -55.84, 4.75, -55.84],
            [4.75, -55.84, 4.75, -54],
            [-0.55, -54, 4.75, -54],
            [-0.5499999999999998, -55.84, -0.5499999999999998, -54],
            [42.2, 20.099999999999998, 45.2, 20.099999999999998],
            [45.2, 20.1, 45.2, 22.3],
            [42.2, 22.3, 45.2, 22.3],
            [42.2, 20.1, 42.2, 22.3],
            [-79.95, 38.65, -75.95, 38.65],
            [-75.95, 38.65, -75.95, 41.7],
            [-79.95, 41.699999999999996, -75.95, 41.699999999999996],
            [-79.95, 38.65, -79.95, 41.7],
            [-0.85, 26.55, 0.05, 26.55],
            [-0.85, 27.55, 0.05, 27.55],
            [26.35, 13.7, 31.85, 13.7],
            [31.85, 13.7, 31.85, 17.5],
            [31.85, 17.5, 38.4, 17.5],
            [38.4, 17.5, 38.4, 29.5],
            [31.85, 29.5, 38.4, 29.5],
            [31.85, 29.5, 31.85, 34],
            [26.35, 34, 31.85, 34],
            [26.35, 13.7, 26.35, 22.7],
            [26.35, 24.12, 26.35, 34],
          ],
          wand: [
            [-48, -15.18, -48, -10.02],
            [-48, -6.73, -48, -1.35],
            [-41, -15.18, -41, -13.97],
            [-41, -13.13, -41, -10.8],
            [-41, -5.77, -41, -2.16],
            [-31.14, -15.18, -31.14, -9.04],
            [-31.14, -7.96, -31.14, -2.16],
            [-21.3, -15.18, -21.3, -10.17],
            [-21.3, -9.33, -21.3, -2.16],
            [-15.08, -15.18, -15.08, -2.16],
            [15.08, -15.18, 15.08, -6.76],
            [15.08, -6.1, 15.08, -2.16],
            [27.84, -15.18, 27.84, -10.6],
            [27.84, -9.82, 27.84, -2.16],
            [44.25, -15.18, 44.25, -7.39],
            [44.25, -6.31, 44.25, -4.23],
            [44.25, -3.21, 44.25, -2.16],
            [51.18, -15.18, 51.18, -13.31],
            [51.18, -12, 51.18, -9.52],
            [51.18, -8.26, 51.18, -1.35],
            [-48, -11.46, -44.63, -11.46],
            [-43.91, -11.46, -41, -11.46],
            [-48, -4.84, -43.8, -4.84],
            [-43.08, -4.84, -41, -4.84],
            [-44.72, -4.84, -44.72, -3.72],
            [-44.72, -3.12, -44.72, -2.16],
            [-21.3, -8.9, -15.08, -8.9],
            [-21.3, -6.28, -15.08, -6.28],
            [15.08, -8.13, 25.62, -8.13],
            [26.7, -8.13, 44.25, -8.13],
            [15.08, -4.64, 20.04, -4.64],
            [27.84, -5.37, 28.76, -5.37],
            [30.26, -5.37, 31.12, -5.37],
            [20.04, -8.13, 20.04, -4.64],
            [21.36, -8.13, 21.36, -3.88],
            [21.36, -3.1, 21.36, -2.16],
            [24.72, -15.18, 24.72, -10.62],
            [24.72, -9.84, 24.72, -8.13],
            [31.12, -8.13, 31.12, -7.37],
            [31.12, -6.47, 31.12, -2.16],
            [34.85, -8.13, 34.85, -7.37],
            [34.85, -6.5, 34.85, -2.16],
            [31.33, -15.18, 31.33, -8.13],
            [40.9, -15.18, 40.9, -9.35],
            [31.33, -9.35, 44.25, -9.35],
            [51.18, -10.3, 52.24, -10.3],
            [53.08, -10.3, 54.7, -10.3],
            [51.18, -7.38, 54.7, -7.38],
            [51.18, -4.54, 52.17, -4.54],
            [53.13, -4.54, 54.7, -4.54],
            [-91.7, -28.48, -91.7, -26.95],
            [-91.7, -26.05, -91.7, -21.49],
            [-91.7, -20.59, -91.7, -18.03],
            [-91.7, -17.19, -91.7, -15.98],
            [-95.38, -22.8, -91.7, -22.8],
            [-95.38, -18.54, -91.7, -18.54],
            [-91.7, -15.98, -90.41, -15.98],
            [-89.57, -15.98, -85.2, -15.98],
            [-78.25, -15.98, -77.1, -15.98],
            [-76.2, -15.98, -73.77, -15.98],
            [-72.87, -15.98, -70.48, -15.98],
            [-69.58, -15.98, -64.95, -15.98],
            [-74.86, -15.98, -74.86, -12.45],
            [-71.26, -15.98, -71.26, -12.45],
            [-68.18, -28.48, -68.18, -21.66],
            [-68.18, -19.98, -68.18, -18.72],
            [-68.18, -17.08, -68.18, -15.98],
            [-68.18, -22.63, -58.36, -22.63],
            [-68.18, -25.5, -66.7, -25.5],
            [-65.8, -25.5, -60.75, -25.5],
            [-60.03, -25.5, -58.36, -25.5],
            [-65.48, -28.48, -65.48, -22.63],
            [-60.95, -28.48, -60.95, -26.53],
            [-60.95, -25.77, -60.95, -25.23],
            [-60.95, -24.47, -60.95, -22.63],
            [61.6, -28.46, 61.6, -24.51],
            [61.6, -23.55, 61.6, -22],
            [54.95, -25, 55.71, -25],
            [56.55, -25, 61.6, -25],
            [57, -25, 57, -24.59],
            [57, -23.75, 57, -22],
            [59.3, -25, 59.3, -22],
            [61.6, -25.8, 61.94, -25.8],
            [62.9, -25.8, 63.73, -25.8],
            [54.95, -22, 63.73, -22],
            [63.73, -28.46, 63.73, -21.26],
            [63.73, -19.94, 63.73, -17.68],
            [63.73, -16.66, 63.73, -16],
            [66.72, -28.46, 66.72, -27.32],
            [66.72, -26.48, 66.72, -16],
            [60.84, -22, 60.84, -21.78],
            [60.84, -20.8, 60.84, -16],
            [60.84, -19.19, 63.73, -19.19],
            [84.18, -28.46, 84.18, -25.7],
            [84.18, -24.8, 84.18, -12.43],
            [84.18, -22.2, 89, -22.2],
            [84.18, -16.24, 87.5, -16.24],
            [88.52, -16.24, 89, -16.24],
            [81.24, -17.9, 84.18, -17.9],
            [81.24, -17.9, 81.24, -17.45],
            [81.24, -16.61, 81.24, -16],
            [81.24, -15.24, 84.18, -15.24],
            [81.24, -12.43, 82.04, -12.43],
            [83.66, -12.43, 87.78, -12.43],
            [88.56, -12.43, 89, -12.43],
            [86.42, -12.43, 86.42, -9.02],
            [105.25, -28.46, 105.25, -23.97],
            [105.25, -23.13, 105.25, -19.59],
            [105.25, -18.75, 105.25, -18.18],
            [94.75, -18.18, 103.04, -18.18],
            [104.12, -18.18, 105.45, -18.18],
            [94.75, -18.18, 94.75, -17.76],
            [94.75, -16.32, 94.75, -14.46],
            [94.75, -13.74, 94.75, -9.03],
            [97.85, -18.18, 97.85, -17.79],
            [97.85, -16.89, 97.85, -15.26],
            [94.75, -15.26, 105.45, -15.26],
            [101.76, -15.26, 101.76, -9.03],
            [92.55, -15.93, 94.75, -15.93],
            [92.55, -13.28, 93.4, -13.28],
            [94.24, -13.28, 94.75, -13.28],
            [26.68, -57.78, 32.14, -57.78],
            [26.68, -60.29, 26.68, -57.78],
            [32.14, -60.29, 32.14, -58.86],
            [32.14, -58.14, 32.14, -57.78],
            [25, -56, 27.51, -56],
            [30.51, -56, 33.89, -56],
          ],
          balie: [
            [-13.4, -15.18, -13.4, -11, -7.2, -11, -7.2, -15.18],
            [-5.06, -15.18, -5.06, -10.07, -4.54, -9.55, 4.54, -9.55, 5.06, -10.07, 5.06, -15.18],
            [5.4, -12.6, 5.4, -9.3, 10.6, -9.3, 10.6, -12.6],
            [27.84, -3.98, 28.92, -3.98, 28.92, -2.16],
            [31.12, -4.55, 30.18, -4.55, 30.18, -3.05, 31.12, -3.05],
          ],
          deuren: [
            [29.23, -3.98, 0, 2.22],
            [30.18, -2.88, 1, 0.72],
            [105.25, -19.17, 1, 0.84],
            [62.42, -25.8, 0, 0.96],
            [92.55, -14.08, 1, 0.96],
            [94.75, -14.1, 1, 0.72],
            [93.82, -13.28, 0, 0.84],
            [54.95, -23.66, 1, 1.68],
            [56.13, -25, 0, 0.84],
            [57, -24.17, 1, 0.84],
            [-44.72, -3.42, 1, 0.6],
            [94.75, -17.04, 1, 1.44],
            [-66.66, -28.48, 0, 1.5],
            [-66.25, -25.5, 0, 0.9],
            [61.6, -24.03, 1, 0.96],
            [-58.36, -23.72, 1, 1.56],
            [-60.39, -25.5, 0, 0.72],
            [81.24, -17.03, 1, 0.84],
            [-60.11, -28.48, 0, 1.02],
            [63.73, -20.6, 1, 1.32],
            [-43.44, -4.84, 0, 0.72],
            [89, -10.8, 1, 0.96],
            [88.17, -12.43, 0, 0.78],
            [-91.7, -17.61, 1, 0.84],
            [29.51, -5.37, 0, 1.5],
            [31.12, -6.92, 1, 0.9],
            [97.85, -17.34, 1, 0.9],
            [81.24, -14, 1, 1.2],
            [82.85, -12.43, 0, 1.62],
            [54.7, -9.41, 1, 1.68],
            [51.18, -8.89, 1, 1.26],
            [52.66, -10.3, 0, 0.84],
            [52.65, -4.54, 0, 0.96],
            [63.73, -17.17, 1, 1.02],
            [-76.65, -15.98, 0, 0.9],
            [-73.32, -15.98, 0, 0.9],
            [21.36, -3.49, 1, 0.78],
            [32.14, -58.5, 1, 0.72],
            [-91.7, -21.04, 1, 0.9],
            [6.5, -12.6, 0, 2.52],
            [-91.7, -26.5, 1, 0.9],
            [43.27, -15.18, 0, 1.56],
            [89, -13.88, 1, 0.96],
            [88.01, -16.24, 0, 1.02],
            [26.66, -15.18, 0, 1.68],
            [26.16, -8.13, 0, 1.08],
            [24.72, -10.23, 1, 0.78],
            [27.84, -10.21, 1, 0.78],
            [103.58, -18.18, 0, 1.08],
            [-70.03, -15.98, 0, 0.9],
            [-16.8, -2.16, 0, 1.56],
            [-41, -13.55, 1, 0.84],
            [-44.27, -11.46, 0, 0.72],
            [-10.24, -15.18, 0, 1.92],
            [84.18, -25.25, 1, 0.9],
            [14.649999999999999, -57.5, 1, 0.84],
            [-21.3, -9.75, 1, 0.84],
            [66.72, -26.9, 1, 0.84],
            [-89.99, -15.98, 0, 0.84],
            [29.45, -54.448, 0, 1.02],
            [24.77, -59.22, 1, 0.84],
            [34.12, -59.22, 1, 0.84],
            [33.35, -15.18, 0, 1.68],
            [44.25, -6.85, 1, 1.08],
            [44.25, -3.72, 1, 1.02],
            [-68.18, -20.82, 1, 1.68],
            [105.25, -23.55, 1, 0.84],
            [50, -15.18, 0, 1.68],
            [46.67, -15.18, 0, 1.68],
            [103.42, -28.46, 0, 0.72],
            [-26.67, -15.18, 0, 0.84],
            [-31.14, -8.5, 1, 1.08],
            [-36.67, -15.18, 0, 0.84],
            [-53.17, -15.18, 0, 1.38],
            [-49.88, -15.18, 0, 1.44],
            [-56.61, -15.18, 0, 1.44],
            [75.03, -28.46, 0, 2.1],
            [-13.3, -0.95, 0, 1.2],
            [-10.22, -0.95, 0, 1.38],
            [10.19, -0.95, 0, 1.56],
            [10.25, -15.18, 0, 1.92],
            [-3.31, 2.38, 0, 1.62],
            [0, 2.38, 0, 1.68],
            [3.31, 2.38, 0, 1.62],
          ],
        },
        1: {
          omtrek: [
            [-57.78, -15.14, -15.35, -15.14, -15.35, -2.34, -41, -2.34, -41, -1.33, -57.78, -1.33],
            [
              15.35, -15.14, 54.36, -15.14, 54.36, -7.44, 55.35, -7.44, 55.99, -6.82, 55.99, -5.07,
              55.35, -4.45, 54.36, -4.45, 54.36, -1.38, 44.5, -1.38, 44.5, -2.34, 15.35, -2.34,
            ],
            [81.24, -17.58, 84, -17.58, 84, -15.82, 88.86, -15.82, 88.86, -9, 81.24, -9],
          ],
          gevel: [
            [55.35, -7.44, 55.99, -6.82],
            [55.99, -5.07, 55.35, -4.45],
            [-57.78, -15.14, -15.35, -15.14],
            [-15.35, -15.14, -15.35, -2.34],
            [-41, -2.34, -15.35, -2.34],
            [-41, -2.34, -41, -1.33],
            [-57.78, -1.33, -41, -1.33],
            [-57.78, -15.14, -57.78, -1.33],
            [15.35, -15.14, 54.36, -15.14],
            [54.36, -15.14, 54.36, -7.44],
            [54.36, -7.44, 55.35, -7.44],
            [55.99, -6.82, 55.99, -5.07],
            [54.36, -4.45, 55.35, -4.45],
            [54.36, -4.45, 54.36, -1.38],
            [44.5, -1.38, 54.36, -1.38],
            [44.5, -2.34, 44.5, -1.38],
            [15.35, -2.34, 44.5, -2.34],
            [15.35, -15.14, 15.35, -2.34],
            [81.24, -17.58, 84, -17.58],
            [84, -17.58, 84, -15.82],
            [84, -15.82, 88.86, -15.82],
            [88.86, -15.82, 88.86, -9],
            [81.24, -9, 88.86, -9],
            [81.24, -17.58, 81.24, -9],
          ],
          wand: [
            [-41, -15.14, -41, -8.92],
            [-41, -8.02, -41, -1.33],
            [-31.14, -15.14, -31.14, -9.12],
            [-31.14, -8.25, -31.14, -2.34],
            [-57.78, -9.32, -49.86, -9.32],
            [-49.14, -9.32, -46.32, -9.32],
            [-45.6, -9.32, -42.98, -9.32],
            [-42.2, -9.32, -41, -9.32],
            [-47.6, -15.14, -47.6, -9.32],
            [-44.19, -15.14, -44.19, -9.32],
            [-52.3, -9.32, -52.3, -7.76],
            [-52.3, -6.74, -52.3, -5.68],
            [-57.78, -5.68, -53.56, -5.68],
            [-52.84, -5.68, -49.81, -5.68],
            [-49.15, -5.68, -46.93, -5.68],
            [-45.61, -5.68, -45.17, -5.68],
            [-44.57, -5.68, -44.19, -5.68],
            [-51.09, -5.68, -51.09, -1.33],
            [-47.59, -5.68, -47.59, -1.33],
            [-44.19, -7.84, -41, -7.84],
            [-44.19, -7.84, -44.19, -7.3],
            [-44.19, -6.33, -44.19, -5.68],
            [44.5, -15.14, 44.5, -9.06],
            [44.5, -8.1, 44.5, -1.38],
            [51.1, -15.14, 51.1, -10.2],
            [51.1, -7.46, 51.1, -1.38],
            [44.5, -10.2, 46.98, -10.2],
            [48.54, -10.2, 49.8, -10.2],
            [50.7, -10.2, 51.48, -10.2],
            [52.32, -10.2, 54.36, -10.2],
            [44.5, -7.46, 46.96, -7.46],
            [48.52, -7.46, 49.76, -7.46],
            [50.72, -7.46, 51.47, -7.46],
            [52.49, -7.46, 54.36, -7.46],
            [49.63, -10.2, 49.63, -9.22],
            [49.63, -8.38, 49.63, -7.46],
            [52.89, -7.76, 52.89, -7.46],
            [52.89, -9.3, 54.36, -9.3],
            [51.1, -4.5, 51.46, -4.5],
            [52.24, -4.5, 54.36, -4.5],
            [81.24, -15.82, 81.96, -15.82],
            [83.28, -15.82, 84, -15.82],
            [81.24, -12.48, 84.15, -12.48],
            [84.87, -12.48, 85.17, -12.48],
            [86.13, -12.48, 86.57, -12.48],
            [87.34, -12.48, 88.86, -12.48],
            [85.1, -15.82, 85.1, -13.54],
            [85.1, -12.82, 85.1, -12.48],
            [86.45, -11.64, 86.45, -9],
          ],
          balie: [],
          deuren: [
            [44.5, -8.58, 1, 0.96],
            [52.89, -8.96, 1, 2.4],
            [-44.87, -5.68, 0, 0.6],
            [-41, -8.47, 1, 0.9],
            [-42.59, -9.32, 0, 0.78],
            [82.62, -15.82, 0, 1.32],
            [86.45, -12.03, 1, 0.78],
            [51.85, -4.5, 0, 0.78],
            [85.65, -12.48, 0, 0.96],
            [85.1, -13.18, 1, 0.72],
            [84.51, -12.48, 0, 0.72],
            [51.98, -7.46, 0, 1.02],
            [51.9, -10.2, 0, 0.84],
            [49.63, -8.8, 1, 0.84],
            [50.25, -10.2, 0, 0.9],
            [50.24, -7.46, 0, 0.96],
            [47.74, -7.46, 0, 1.56],
            [47.76, -10.2, 0, 1.56],
            [-49.48, -5.68, 0, 0.66],
            [-45.96, -9.32, 0, 0.72],
            [-52.3, -7.25, 1, 1.02],
            [-53.2, -5.68, 0, 0.72],
            [-49.5, -9.32, 0, 0.72],
          ],
        },
        2: {
          omtrek: [
            [
              -57.85, -15.15, -47.94, -15.15, -47.94, -4.53, -45, -4.53, -45, -1.83, -47.94, -1.83,
              -47.94, -1.05, -57.85, -1.05,
            ],
            [
              44.45, -15.15, 54.43, -15.15, 54.43, -7.23, 55.87, -7.23, 55.87, -4.55, 54.43, -4.55,
              54.43, -1.05, 44.45, -1.05,
            ],
            [54.95, -27.04, 88.91, -27.04, 88.91, -9.1, 81.6, -9.1, 81.6, -17.59, 54.95, -17.59],
          ],
          gevel: [
            [-57.85, -15.15, -47.94, -15.15],
            [-47.94, -15.15, -47.94, -4.53],
            [-47.94, -4.53, -45, -4.53],
            [-45, -4.53, -45, -1.83],
            [-47.94, -1.83, -45, -1.83],
            [-47.94, -1.83, -47.94, -1.05],
            [-57.85, -1.05, -47.94, -1.05],
            [-57.85, -15.15, -57.85, -1.05],
            [44.45, -15.15, 54.43, -15.15],
            [54.43, -15.15, 54.43, -7.23],
            [54.43, -7.23, 55.87, -7.23],
            [55.87, -7.23, 55.87, -4.55],
            [54.43, -4.55, 55.87, -4.55],
            [54.43, -4.55, 54.43, -1.05],
            [44.45, -1.05, 54.43, -1.05],
            [44.45, -15.15, 44.45, -1.05],
            [54.95, -27.04, 88.91, -27.04],
            [88.91, -27.04, 88.91, -9.1],
            [81.6, -9.1, 88.91, -9.1],
            [81.6, -17.59, 81.6, -9.1],
            [54.95, -17.59, 81.6, -17.59],
            [54.95, -27.04, 54.95, -17.59],
          ],
          wand: [],
          balie: [],
          deuren: [],
        },
        3: {
          omtrek: [
            [
              52.8, -6.609500000000001, 53.8005, -7.610000000000001, 55.2495, -7.610000000000001, 56.25,
              -6.609500000000001, 56.25, -5.160499999999999, 55.2495, -4.159999999999998, 53.8005,
              -4.159999999999998, 52.8, -5.160499999999999,
            ],
            [
              -48, -3.898999999999999, -47.013999999999996, -4.884999999999999, -45.586,
              -4.884999999999999, -44.599999999999994, -3.898999999999999, -44.599999999999994, -2.471,
              -45.586, -1.4850000000000003, -47.013999999999996, -1.4850000000000003, -48, -2.471,
            ],
            [
              14.2, -1.7140000000000004, 15.186, -2.700000000000001, 16.614, -2.700000000000001, 17.6,
              -1.7140000000000004, 17.6, -0.2859999999999996, 16.614, 0.7000000000000011, 15.186,
              0.7000000000000011, 14.2, -0.2859999999999996,
            ],
          ],
          gevel: [
            [52.8, -6.609500000000001, 53.8005, -7.610000000000001],
            [55.2495, -7.610000000000001, 56.25, -6.609500000000001],
            [56.25, -5.160499999999999, 55.2495, -4.159999999999998],
            [53.8005, -4.159999999999998, 52.8, -5.160499999999999],
            [-48, -3.898999999999999, -47.013999999999996, -4.884999999999999],
            [-45.586, -4.884999999999999, -44.599999999999994, -3.898999999999999],
            [-44.599999999999994, -2.471, -45.586, -1.4850000000000003],
            [-47.013999999999996, -1.4850000000000003, -48, -2.471],
            [14.2, -1.7140000000000004, 15.186, -2.700000000000001],
            [16.614, -2.700000000000001, 17.6, -1.7140000000000004],
            [17.6, -0.2859999999999996, 16.614, 0.7000000000000011],
            [15.186, 0.7000000000000011, 14.2, -0.2859999999999996],
            [53.8, -7.610000000000001, 55.25, -7.610000000000001],
            [56.25, -6.61, 56.25, -5.16],
            [53.8, -4.159999999999998, 55.25, -4.159999999999998],
            [52.8, -6.61, 52.8, -5.16],
            [-47.01, -4.884999999999999, -45.59, -4.884999999999999],
            [-44.599999999999994, -3.9, -44.599999999999994, -2.47],
            [-47.01, -1.4850000000000003, -45.59, -1.4850000000000003],
            [-48, -3.9, -48, -2.47],
            [15.19, -2.700000000000001, 16.61, -2.700000000000001],
            [17.6, -1.71, 17.6, -0.29],
            [15.19, 0.7000000000000011, 16.61, 0.7000000000000011],
            [14.2, -1.71, 14.2, -0.29],
          ],
          wand: [],
          balie: [],
          deuren: [],
        },
        '-1': {
          omtrek: [
            [
              -57.8, -59.76, -12.56, -59.76, -12.56, -60.5, -0.94, -60.5, -0.94, -59.76, 61.55, -59.76,
              61.55, -56.24, 4.54, -56.24, 4.54, -18.95, -7.4, -18.95, -7.4, -24.04, -25.15, -24.04,
              -25.15, -21.3, -28.2, -21.3, -28.2, -24.04, -41.3, -24.04, -41.3, -28.1, -0.56, -28.1,
              -0.56, -56.24, -0.94, -56.24, -0.94, -54.78, -12.56, -54.78, -12.56, -56.24, -57.8, -56.24,
            ],
            [5.46, -55.95, 12.04, -55.95, 12.04, -18.9, 5.46, -18.9],
            [
              -57.7, -9.3, -48.03, -9.3, -48.03, -6.6, -46.36, -6.6, -46.36, -3.66, -48.03, -3.66,
              -48.03, -1.39, -49.4, -1.39, -49.4, 0.26, -53.66, 0.26, -53.66, -1.39, -57.7, -1.39,
            ],
            [
              54.54, -22, 88.93, -22, 88.93, -21.62, 95.3, -21.62, 95.3, -17.05, 88.93, -17.05, 88.93,
              -15.74, 87.24, -15.74, 87.24, -14.1, 83, -14.1, 83, -15.74, 54.54, -15.74,
            ],
          ],
          gevel: [
            [-57.8, -59.76, -12.56, -59.76],
            [-12.56, -60.5, -12.56, -59.76],
            [-12.56, -60.5, -0.94, -60.5],
            [-0.94, -60.5, -0.94, -59.76],
            [-0.94, -59.76, 61.55, -59.76],
            [61.55, -59.76, 61.55, -56.24],
            [4.54, -56.24, 61.55, -56.24],
            [4.54, -56.24, 4.54, -18.95],
            [-7.4, -18.95, 4.54, -18.95],
            [-7.4, -24.04, -7.4, -18.95],
            [-25.15, -24.04, -7.4, -24.04],
            [-25.15, -24.04, -25.15, -21.3],
            [-28.2, -21.3, -25.15, -21.3],
            [-28.2, -24.04, -28.2, -21.3],
            [-41.3, -24.04, -28.2, -24.04],
            [-41.3, -28.1, -41.3, -24.04],
            [-41.3, -28.1, -0.56, -28.1],
            [-0.56, -56.24, -0.56, -28.1],
            [-0.94, -56.24, -0.56, -56.24],
            [-0.94, -56.24, -0.94, -54.78],
            [-12.56, -54.78, -0.94, -54.78],
            [-12.56, -56.24, -12.56, -54.78],
            [-57.8, -56.24, -12.56, -56.24],
            [-57.8, -59.76, -57.8, -56.24],
            [5.46, -55.95, 12.04, -55.95],
            [12.04, -55.95, 12.04, -18.9],
            [5.46, -18.9, 12.04, -18.9],
            [5.46, -55.95, 5.46, -18.9],
            [-57.7, -9.3, -48.03, -9.3],
            [-48.03, -9.3, -48.03, -6.6],
            [-48.03, -6.6, -46.36, -6.6],
            [-46.36, -6.6, -46.36, -3.66],
            [-48.03, -3.66, -46.36, -3.66],
            [-48.03, -3.66, -48.03, -1.39],
            [-49.4, -1.39, -48.03, -1.39],
            [-49.4, -1.39, -49.4, 0.26],
            [-53.66, 0.26, -49.4, 0.26],
            [-53.66, -1.39, -53.66, 0.26],
            [-57.7, -1.39, -53.66, -1.39],
            [-57.7, -9.3, -57.7, -1.39],
            [54.54, -22, 88.93, -22],
            [88.93, -22, 88.93, -21.62],
            [88.93, -21.62, 95.3, -21.62],
            [95.3, -21.62, 95.3, -17.05],
            [88.93, -17.05, 95.3, -17.05],
            [88.93, -17.05, 88.93, -15.74],
            [87.24, -15.74, 88.93, -15.74],
            [87.24, -15.74, 87.24, -14.1],
            [83, -14.1, 87.24, -14.1],
            [83, -15.74, 83, -14.1],
            [54.54, -15.74, 83, -15.74],
            [54.54, -22, 54.54, -15.74],
          ],
          wand: [
            [88.93, -21.62, 88.93, -20.18],
            [88.93, -18.86, 88.93, -17.05],
          ],
          balie: [],
          deuren: [
            [-52.85, -1.32, 0, 1.08],
            [83.55, -16.32, 0, 0.84],
            [-53.16, -6.4, 0, 1.98],
            [88.93, -19.52, 1, 1.32],
          ],
        },
      },
    },
    ruimten: {
      'D2-01': {
        naam: 'Kamer van de stationschef',
        vak: 'd2',
        min: [54.98, 0.55, -28.4],
        max: [61.52, 3.66, -24.95],
        vloer: 0.6019999999999999,
      },
      'D2-02': {
        naam: 'Gang bij de stationschef',
        vak: 'd2',
        min: [55.08, 0.55, -25.07],
        max: [57.05, 3.66, -22.04],
        vloer: 0.6019999999999999,
      },
      'D2-03': {
        naam: 'Eerste toiletgroep',
        vak: 'd2',
        min: [56.95, 0.55, -25.07],
        max: [59.26, 3.66, -22.04],
        vloer: 0.6019999999999999,
      },
      'D2-04': {
        naam: 'Tweede toiletgroep',
        vak: 'd2',
        min: [59.33, 0.55, -25.07],
        max: [61.79, 3.66, -22.04],
        vloer: 0.6019999999999999,
      },
      'D2-05': {
        naam: 'Portaal naast de stationschef',
        vak: 'd2',
        min: [61.68, 0.55, -28.34],
        max: [63.84, 3.66, -25.7],
        vloer: 0.6019999999999999,
      },
      'D2-06': {
        naam: 'Urinoirs',
        vak: 'd2',
        min: [61.67, 0.54, -25.86],
        max: [63.84, 3.66, -22.04],
        vloer: 0.6019999999999999,
      },
      'D2-07': {
        naam: 'Van Gend en Loos, verzending',
        vak: 'd2',
        min: [55, 0.5, -21.9],
        max: [61.22, 6.9, -16.05],
        vloer: 0.6,
      },
      'D2-08': {
        naam: 'Publiek, verzending',
        vak: 'd2',
        min: [60.84, 0.55, -19.26],
        max: [64.05, 6.9, -16.05],
        vloer: 0.6,
      },
      'D2-09': {
        naam: 'Vak achter de verzendbalie',
        vak: 'd2',
        min: [60.84, 0.55, -21.9],
        max: [63.7, 6.9, -19.12],
        vloer: 0.6,
      },
      'D2-10': {
        naam: 'Tussenruimte aan de loods',
        vak: 'd2',
        min: [63.58, 0.55, -28.12],
        max: [66.72, 6.9, -16.05],
        vloer: 0.6,
      },
      'D2-11': {
        naam: 'Snelgoederenloods',
        vak: 'd2',
        min: [64, 0.4, -28.42],
        max: [84.75, 6.9, -16.05],
        vloer: 0.6,
      },
      'D2-12': {
        naam: 'Lokaal voor werklieden',
        vak: 'd2',
        min: [84.26, 0.45, -28.4],
        max: [88.95, 6.9, -22.32],
        vloer: 0.6019999999999999,
      },
      'D2-13': {
        naam: 'Werkplaats Seinwezen',
        vak: 'd2',
        min: [84.14, 0.45, -22.08],
        max: [88.95, 6.9, -16.15],
        vloer: 0.6,
      },
      'D2-14': {
        naam: 'Bergruimte bij de afgifte',
        vak: 'd2',
        min: [81.38, 0.3, -17.9],
        max: [84.04, 3.6, -14.96],
        vloer: 0.6000000000000001,
      },
      'D2-15': {
        naam: 'Van Gend en Loos, publiek',
        vak: 'd2',
        min: [81.24, 0.3, -15.56],
        max: [84.02, 3.6, -12.2],
        vloer: 0.6000000000000001,
      },
      'D2-16': {
        naam: 'Van Gend en Loos, afgifte',
        vak: 'd2',
        min: [81.24, 0.3, -12.6],
        max: [86.3, 3.6, -8.9],
        vloer: 0.6000000000000001,
      },
      'D2-17': {
        naam: 'Privaat onder de trap',
        vak: 'd2',
        min: [86.42, 0.2, -9.94],
        max: [88.73, 3.58, -8.98],
        vloer: 0.28,
      },
      'D2-18': {
        naam: 'Zijportaal met kelderopgang',
        vak: 'd2',
        min: [84.12, 0.24, -16.33],
        max: [88.92, 3.6, -12.37],
        vloer: 0.6,
      },
      'D2-19': {
        naam: 'Keldertrap van de loods',
        vak: 'd2',
        min: [83, -2.62, -16.32],
        max: [87.24, 1.66, -14.1],
        vloer: -2.46,
      },
      'D2-20': {
        naam: 'Kelder onder de goederenlokalen',
        vak: 'd2',
        min: [54.54, -2.66, -22],
        max: [88.93, 0.45, -15.74],
        vloer: -2.46,
      },
      'D2-21': {
        naam: 'Trap naar verdieping en zolder',
        vak: 'd2',
        min: [86.4, 0.2, -12.45],
        max: [88.84, 7.62, -9.18],
        vloer: 0.26,
      },
      'M-01': {
        naam: 'Overloop van de machinistenwoning',
        vak: 'm',
        min: [86.42, 3.55, -12.53],
        max: [88.86, 7.32, -9.18],
        vloer: 3.85,
      },
      'M-02': {
        naam: 'Slaapkamer van de kinderen',
        vak: 'm',
        min: [81.24, 3.8, -15.82],
        max: [85.2, 7.05, -12.48],
        vloer: 3.85,
      },
      'M-03': {
        naam: 'Alkoof en mogelijke lichtkoker',
        vak: 'm',
        min: [81.34, 3.8, -17.58],
        max: [84, 7.32, -15.62],
        vloer: 3.85,
      },
      'M-04': {
        naam: 'Keuken van de machinist',
        vak: 'm',
        min: [85, 3.8, -15.84],
        max: [88.86, 7.05, -12.48],
        vloer: 3.85,
      },
      'M-05': {
        naam: 'Voorkamer van de machinist',
        vak: 'm',
        min: [81.24, 3.8, -12.68],
        max: [86.48, 7.05, -8.9],
        vloer: 3.85,
      },
      'M-06': {
        naam: 'Zolder van de snelgoederenloods',
        vak: 'm',
        min: [54.66, 6.98, -28.5],
        max: [89.16, 13.45, -8.74],
        vloer: 7.3,
      },
      'D3-01': {
        naam: 'Ketelhuis',
        vak: 'd3',
        min: [94.74, 0.26, -28.42],
        max: [105.24, 10.8, -18.22],
        vloer: 0.606,
      },
      'D3-02': {
        naam: 'Kelder bij het ketelhuis',
        vak: 'd3',
        min: [88.9, -2.6100000000000003, -21.62],
        max: [95.3, 0.56, -17.05],
        vloer: -2.41,
      },
      'D3-03': {
        naam: 'Kolenpark',
        vak: 'd3',
        min: [105.2, 0.4, -28.32],
        max: [112.06, 3.75, -18.1],
        vloer: 0.44999999999999973,
      },
      'D3-04': {
        naam: 'Privaat bij het kolenpark',
        vak: 'd3',
        min: [105.21199999999999, 0.5, -19.680000000000003],
        max: [106.7, 4.19, -18.57],
        vloer: 0.6,
      },
      'D3-05': {
        naam: 'Acculaadruimte',
        vak: 'd3',
        min: [94.751, 0.5, -18.25],
        max: [97.86, 4.54, -15.39],
        vloer: 0.6000000000000001,
      },
      'D3-06': {
        naam: 'Schaftlokaal',
        vak: 'd3',
        min: [97.845, 0.5, -18.25],
        max: [105.11, 4.54, -15.39],
        vloer: 0.56,
      },
      'D3-07': {
        naam: 'Smederij en werkplaats Seinwezen',
        vak: 'd3',
        min: [94.75, 0.54, -15.129999999999999],
        max: [101.69, 9.36, -9.07],
        vloer: 0.6,
      },
      'D3-08': {
        naam: 'Hoogspanningsruimte',
        vak: 'd3',
        min: [101.85, 0.54, -15.129999999999999],
        max: [105.62, 4.95, -9.07],
        vloer: 0.6,
      },
      'D3-09': {
        naam: 'Spiltrap in de zijaanbouw',
        vak: 'd3',
        min: [92.13, -2.43, -18.770000000000003],
        max: [94.786, 5.7, -16.13],
        vloer: 0.6,
      },
      'D3-10': {
        naam: 'Tussenportaal van de bankwerker',
        vak: 'd3',
        min: [92.53, 0.5, -15.91],
        max: [94.776, 5.7, -13.26],
        vloer: 0.6,
      },
      'D3-11': {
        naam: 'Privaat in de zijaanbouw',
        vak: 'd3',
        min: [92.63, 0.54, -15.91],
        max: [93.94999999999999, 3.6, -15.07],
        vloer: 0.6,
      },
      'D3-12': {
        naam: 'Vertrek van de bankwerker',
        vak: 'd3',
        min: [92.58, 0.54, -13.309999999999999],
        max: [94.786, 5.7, -9.01],
        vloer: 0.6,
      },
      'D1-01': {
        naam: 'Visitatiezaal',
        vak: 'd1',
        min: [-91.73, 0.55, -28.38],
        max: [-68.21, 10.25, -15.97],
        vloer: 0.6000000000000001,
      },
      'D1-02': {
        naam: 'Hoofdportaal',
        vak: 'd1',
        min: [-68.24, 0.47, -22.54],
        max: [-58.45, 6.7, -15.96],
        vloer: 0.6000000000000001,
      },
      'D1-03': {
        naam: 'Ontvanger van de douane',
        vak: 'd1',
        min: [-95.17, 0.55, -28.25],
        max: [-91.71, 4.45, -22.8],
        vloer: 0.6,
      },
      'D1-04': {
        naam: 'Kamer van de visiteurs',
        vak: 'd1',
        min: [-95.17, 0.55, -22.81],
        max: [-91.71, 4.45, -18.54],
        vloer: 0.6,
      },
      'D1-05': {
        naam: 'Ruimte voor lijfvisitatie',
        vak: 'd1',
        min: [-95.17, 0.55, -18.54],
        max: [-91.71, 4.45, -16.1],
        vloer: 0.6,
      },
      'D1-06': {
        naam: 'Pakketpost',
        vak: 'd1',
        min: [-91.62, 0.45, -16],
        max: [-85.2, 7.15, -9.06],
        vloer: 0.6000000000000001,
      },
      'D1-07': {
        naam: 'Bergplaats van de douane',
        vak: 'd1',
        min: [-78.25, 0.55, -16],
        max: [-74.81, 4.45, -12.45],
        vloer: 0.56,
      },
      'D1-08': {
        naam: 'Kommiezen',
        vak: 'd1',
        min: [-74.9, 0.55, -16],
        max: [-71.19, 4.45, -12.45],
        vloer: 0.6000000000000001,
      },
      'D1-09': {
        naam: 'Controleur',
        vak: 'd1',
        min: [-71.33, 0.55, -16],
        max: [-64.95, 4.45, -12.45],
        vloer: 0.6000000000000001,
      },
      'D1-10': {
        naam: 'Portaal perronzijde',
        vak: 'd1',
        min: [-68.04, 0.55, -28.55],
        max: [-65.44, 6.66, -25.69],
        vloer: 0.606,
      },
      'D1-11': {
        naam: 'Urinoir voor heren',
        vak: 'd1',
        min: [-68.04, 0.45, -25.93],
        max: [-65.44, 6.66, -22.7],
        vloer: 0.6059999999999999,
      },
      'D1-12': {
        naam: 'Werkkast bij de herentoiletten',
        vak: 'd1',
        min: [-65.465, 0.5, -28.17],
        max: [-64.42, 2.96, -27.1],
        vloer: 0.5659999999999998,
      },
      'D1-13': {
        naam: 'Herentoiletten met voorruimte',
        vak: 'd1',
        min: [-65.66, 0.5, -28.38],
        max: [-60.9, 6.66, -25.335],
        vloer: 0.6059999999999999,
      },
      'D1-14': {
        naam: 'Damestoiletten met voorruimte',
        vak: 'd1',
        min: [-65.47, 0.5, -25.45],
        max: [-60.9, 6.66, -22.7],
        vloer: 0.6059999999999999,
      },
      'D1-15': {
        naam: 'Kamer van de bewaarster',
        vak: 'd1',
        min: [-60.99, 0.5, -28.4],
        max: [-58.33, 6.66, -25.44],
        vloer: 0.6059999999999999,
      },
      'D1-16': {
        naam: 'Toiletportaal in de kopgevel',
        vak: 'd1',
        min: [-60.985, 0.48, -25.55],
        max: [-58.3, 6.66, -22.7],
        vloer: 0.5059999999999998,
      },
      'B3-01': {
        naam: 'Buffetten tussen beide zalen',
        vak: 'b3',
        min: [-48.03, 0.6, -11.35],
        max: [-41.09, 6.24, -4.95],
        vloer: 0.64,
      },
      'B3-02': {
        naam: 'Buffetkamer aan het perron',
        vak: 'b3',
        min: [-47.67, 0.6, -15.1],
        max: [-41.095, 6.03, -11.565],
        vloer: 0.64,
      },
      'B3-03': {
        naam: 'Kleine kamer aan het plein',
        vak: 'b3',
        min: [-44.385, 0.6, -4.685],
        max: [-41.095, 6.03, -2.26],
        vloer: 0.64,
      },
      'B3-04': {
        naam: 'Wenteltrap naast het buffet',
        vak: 'b3',
        min: [-48.7, -2.27, -6.6],
        max: [-46.36, 3.32, -3.66],
        vloer: -2.24,
      },
      'B3-05': {
        naam: 'Kelder onder de wachtkamer',
        vak: 'b3',
        min: [-57.7, -2.27, -7.42],
        max: [-48.03, 0.36, -1.46],
        vloer: -2.24,
      },
      'B3-06': {
        naam: 'Keldertrap aan het plein',
        vak: 'b3',
        min: [-53.66, -1.79, -1.32],
        max: [-49.4, 0.3, 0.26],
        vloer: -1.76,
      },
      'B3-07': {
        naam: 'Onderbouw aan de perronzijde',
        vak: 'b3',
        min: [-57.7, -2.29, -9.3],
        max: [-48.03, 0.36, -6.4],
        vloer: -2.24,
      },
      'B4-01': {
        naam: 'Stationsrestauratie',
        vak: 'b4',
        min: [-41.1, 0.6, -15.1],
        max: [-31.24, 6.26, -2.25],
        vloer: 0.64,
      },
      'B5-01': {
        naam: 'Wachtkamer eerste en tweede klasse',
        vak: 'b5',
        min: [-31.03, 0.6, -15.1],
        max: [-21.45, 6.26, -2.25],
        vloer: 0.64,
      },
      'B6-01': {
        naam: 'Damessalon',
        vak: 'b6',
        min: [-21.1, 0.6, -15.035],
        max: [-15.375, 6.22, -8.875],
        vloer: 0.6400000000000001,
      },
      'B6-02': {
        naam: 'Herenkapsalon aan het plein',
        vak: 'b6',
        min: [-21.11, 0.6, -6.315],
        max: [-15.49, 6.03, -2.255],
        vloer: 0.6400000000000001,
      },
      'Z-01': {
        naam: 'Woningentree en trap',
        vak: 'z',
        min: [-47.6, 0.63, -4.42],
        max: [-45, 7.3, -1.99],
        vloer: 0.64,
      },
      'Z-03': {
        naam: 'Ronde kamer in de zuidtoren',
        vak: 'z',
        min: [-48.12, 5.8, -4.53],
        max: [-44.95, 15.26, -1.83],
        vloer: 10.56,
      },
      'Z-04': {
        naam: 'Spits van de zuidtoren',
        vak: 'z',
        min: [-48, 15.23, -4.89],
        max: [-44.6, 21.9, -1.48],
        vloer: 15.238,
      },
      'Z-05': {
        naam: 'Portaal van de restaurateurswoning',
        vak: 'z',
        min: [-52.205, 6.23, -9.235],
        max: [-44.26, 10.25, -5.79],
        vloer: 6.56,
      },
      'Z-06': {
        naam: 'Keuken van de restaurateur',
        vak: 'z',
        min: [-57.69, 6.54, -14.99],
        max: [-47.68, 10.5, -9.41],
        vloer: 6.56,
      },
      'Z-08': {
        naam: 'Provisiekamer',
        vak: 'z',
        min: [-47.53, 6.24, -14.97],
        max: [-44.26, 10.25, -9.415],
        vloer: 6.25,
      },
      'Z-09': {
        naam: 'Keukenlift',
        vak: 'z',
        min: [-47.56, 0.64, -11.385],
        max: [-46.6, 10.25, -10.16],
        vloer: 6.57,
      },
      'Z-10': {
        naam: 'Kamer van de kok',
        vak: 'z',
        min: [-44.115, 6.2, -15],
        max: [-41.095, 10.3, -9.15],
        vloer: 6.25,
      },
      'Z-11': {
        naam: 'Middenkamer, werk- en kinderkamer',
        vak: 'z',
        min: [-57.74, 6.5, -9.24],
        max: [-52.395, 10.52, -5.495],
        vloer: 6.56,
      },
      'Z-12': {
        naam: 'Grote voorkamer, de nette kamer',
        vak: 'z',
        min: [-57.74, 6.5, -5.84],
        max: [-51.08, 10.52, -1.368],
        vloer: 6.56,
      },
      'Z-13': {
        naam: 'Kleine voorkamer, slaapkamer',
        vak: 'z',
        min: [-51.095, 6.5, -5.51],
        max: [-47.585, 10.52, -1.368],
        vloer: 6.56,
      },
      'Z-14': {
        naam: 'Linnenkast',
        vak: 'z',
        min: [-47.595, 6.5, -5.915],
        max: [-46.955, 8.91, -4.82],
        vloer: 6.52,
      },
      'Z-15': {
        naam: 'Privaat van de woning',
        vak: 'z',
        min: [-45.66, 6.2, -5.92],
        max: [-44.1, 10.25, -4.68],
        vloer: 6.25,
      },
      'Z-16': {
        naam: 'Bergplaats achter de toren',
        vak: 'z',
        min: [-45.1, 6.2, -7.9],
        max: [-41.095, 11.08, -2.34],
        vloer: 6.25,
      },
      'Z-17': {
        naam: 'Gang naar de zolder',
        vak: 'z',
        min: [-44.12, 6.2, -9.245],
        max: [-40.95, 10.36, -7.78],
        vloer: 6.25,
      },
      'Z-18': {
        naam: 'Zolder boven de zuidvleugel',
        vak: 'z',
        min: [-41.12, 6.24, -15.4],
        max: [-15.31, 11.25, -1.93],
        vloer: 6.5,
      },
      'Z-19': {
        naam: 'Hoge kap boven de zuidwoning',
        vak: 'z',
        min: [-57.95, 10.33, -15.45],
        max: [-47.5, 17.65, -0.95],
        vloer: 10.56,
      },
      'B10-01': {
        naam: 'Sorteerlokaal',
        vak: 'b10',
        min: [44.05, 0.55, -15.14],
        max: [51.33, 6.22, -1.37],
        vloer: 0.6400000000000001,
      },
      'B10-02': {
        naam: 'Postconducteurs',
        vak: 'b10',
        min: [50.88, 0.55, -15.14],
        max: [54.45, 6.22, -10.28],
        vloer: 0.6400000000000001,
      },
      'B10-03': {
        naam: 'Dienstportaal van de post',
        vak: 'b10',
        min: [51.28, 0.55, -10.33],
        max: [54.42, 6.22, -7.3],
        vloer: 0.6400000000000001,
      },
      'B10-04': {
        naam: 'Ingang van de noordwoning',
        vak: 'b10',
        min: [51.28, 0.55, -4.58],
        max: [54.47, 6.04, -1.36],
        vloer: 0.5840000000000001,
      },
      'B7-01': {
        naam: 'Garderobe en uitgiftebalie',
        vak: 'b7',
        min: [15.29, 0.6, -7.98],
        max: [19.92, 5.94, -4.765],
        vloer: 0.6400000000000001,
      },
      'B7-02': {
        naam: 'Gang van de hal naar de chef',
        vak: 'b7',
        min: [15.29, 0.6, -4.515],
        max: [21.24, 6.03, -2.29],
        vloer: 0.6400000000000001,
      },
      'B8-01': {
        naam: 'Telegraafkantoor',
        vak: 'b8',
        min: [15.3, 0.6, -14.96],
        max: [24.615, 6.03, -8.285],
        vloer: 0.6400000000000001,
      },
      'B8-02': {
        naam: 'Dienstgang bij de telegraaf',
        vak: 'b8',
        min: [24.835, 0.6, -14.96],
        max: [27.705, 6.03, -8.285],
        vloer: 0.6400000000000001,
      },
      'B8-03': {
        naam: 'Adjunct-chef',
        vak: 'b8',
        min: [27.965, 0.6, -14.96],
        max: [31.155, 6.03, -8.285],
        vloer: 0.6400000000000001,
      },
      'B8-04': {
        naam: 'Conducteurskamer',
        vak: 'b8',
        min: [31.505, 0.6, -14.96],
        max: [40.795, 5.94, -9.36],
        vloer: 0.6400000000000001,
      },
      'B8-05': {
        naam: 'Kasten van de treinploegen',
        vak: 'b8',
        min: [31.5, 0.6, -10.4],
        max: [44.09, 3.29, -8.285],
        vloer: 0.54,
      },
      'B8-06': {
        naam: 'Arbeiders en treinsmid',
        vak: 'b8',
        min: [41.02, 0.6, -15.13],
        max: [44.3, 5.945, -9.34],
        vloer: 0.6400000000000001,
      },
      'B8-07': {
        naam: 'Kamer van de chef',
        vak: 'b8',
        min: [21.475, 0.6, -7.975],
        max: [27.635, 6.03, -2.25],
        vloer: 0.6400000000000001,
      },
      'B9-01': {
        naam: 'Postvestibule',
        vak: 'b9',
        min: [27.97, 0.6, -5.5],
        max: [31.18, 6.03, -2.2],
        vloer: 0.6400000000000001,
      },
      'B9-02': {
        naam: 'Binnenportaal post',
        vak: 'b9',
        min: [27.97, 0.6, -7.99],
        max: [31.18, 6.03, -5.24],
        vloer: 0.6400000000000001,
      },
      'B9-03': {
        naam: 'Telefooncel',
        vak: 'b9',
        min: [27.97, 0.6, -3.98],
        max: [28.92, 3.08, -2.43],
        vloer: 0.6200000000000001,
      },
      'B9-04': {
        naam: 'Kast van de post',
        vak: 'b9',
        min: [30.18, 0.62, -4.55],
        max: [31.18, 3.35, -3.05],
        vloer: 0.6400000000000001,
      },
      'B9-05': {
        naam: 'Publieksruimte post',
        vak: 'b9',
        min: [31.1, 0.62, -7.98],
        max: [34.95, 6.03, -2.25],
        vloer: 0.6400000000000001,
      },
      'B9-06': {
        naam: 'Bijkantoor',
        vak: 'b9',
        min: [34.367, 0.55, -7.975],
        max: [44.33, 6.22, -2.25],
        vloer: 0.6400000000000001,
      },
      'N-01': {
        naam: 'Trapkamer van de noordwoning',
        vak: 'n',
        min: [51.29, 0.4, -7.37],
        max: [55.99, 7.62, -4.42],
        vloer: 0.5840000000000001,
      },
      'N-02': {
        naam: 'Bordes van de noordwoning',
        vak: 'n',
        min: [51.26, 5.8, -7.48],
        max: [55.99, 11.66, -4.42],
        vloer: 6.25,
      },
      'N-03': {
        naam: 'Ronde kamer in de noordtoren',
        vak: 'n',
        min: [52.93, 10.17, -7.23],
        max: [55.87, 15.3, -4.55],
        vloer: 10.5,
      },
      'N-04': {
        naam: 'Spits van de noordtoren',
        vak: 'n',
        min: [52.8, 14.72, -7.61],
        max: [56.25, 22.2, -4.16],
        vloer: 15.28,
      },
      'N-05': {
        naam: 'Woningportaal',
        vak: 'n',
        min: [49.6, 6.2, -10.23],
        max: [54.44, 10.42, -7.44],
        vloer: 6.25,
      },
      'N-06': {
        naam: 'Keuken',
        vak: 'n',
        min: [51.28, 6.19, -15.09],
        max: [54.16, 10.42, -10.16],
        vloer: 6.25,
      },
      'N-07': {
        naam: 'Slaapkamer van de ouders',
        vak: 'n',
        min: [44.81, 6.21, -15.185],
        max: [50.914, 10.38, -10.165],
        vloer: 6.25,
      },
      'N-08': {
        naam: 'Middenkamer',
        vak: 'n',
        min: [44.7, 6.19, -10.23],
        max: [49.66, 13.6, -7.44],
        vloer: 6.25,
      },
      'N-09': {
        naam: 'Doorgang naar de noordzolder',
        vak: 'n',
        min: [44.27, 6.2, -9.1],
        max: [44.84, 8.6, -8.06],
        vloer: 6.25,
      },
      'N-10': {
        naam: 'Woonkamer van de spoorwegbeambte',
        vak: 'n',
        min: [44.81, 6.21, -7.505],
        max: [50.914, 10.38, -1.374],
        vloer: 6.25,
      },
      'N-11': {
        naam: 'Kamertje van de oudste zoon',
        vak: 'n',
        min: [51.304, 6.23, -4.595],
        max: [54.135, 10.38, -1.374],
        vloer: 6.25,
      },
      'N-12': {
        naam: 'Kast naast de keuken',
        vak: 'n',
        min: [52.89, 6.2, -10.22],
        max: [54.36, 8.26, -9.295],
        vloer: 6.25,
      },
      'N-13': {
        naam: 'Privaat',
        vak: 'n',
        min: [52.89, 6.2, -9.305],
        max: [54.36, 8.26, -7.45],
        vloer: 6.25,
      },
      'N-14': {
        naam: 'Zolder boven de noordvleugel',
        vak: 'n',
        min: [15.22, 6.21, -15.4],
        max: [44.32, 11.25, -1.79],
        vloer: 6.25,
      },
      'N-15': {
        naam: 'Hoge kap boven de noordwoning',
        vak: 'n',
        min: [44.45, 10.28, -15.45],
        max: [54.95, 17.65, -0.95],
        vloer: 10.5,
      },
      'B1-04': {
        naam: 'Vestibule',
        vak: 'b1',
        min: [-14.86, 0.6, -14.95],
        max: [14.86, 3.6, -0.8],
        vloer: 0.641,
      },
      'B1-05': {
        naam: 'Plaatskaartenbureau achter de loketten',
        vak: 'b1',
        min: [-5.06, 0.6, -15.02],
        max: [5.06, 4.4, -9.55],
        vloer: 0.641,
      },
      'B1-06': {
        naam: 'Kaartcontrole en uitgang',
        vak: 'b1',
        min: [-13.4, 0.6, -14.95],
        max: [-7.2, 2.4, -11],
        vloer: 0.641,
      },
      'B1-08': {
        naam: 'Bagagebank en afgifte van rijwielen',
        vak: 'b1',
        min: [5.4, 0.6, -12.6],
        max: [10.6, 2.6, -9.3],
        vloer: 0.641,
      },
      'B2-01': {
        naam: 'Wachtkamer derde klasse',
        vak: 'b2',
        min: [-57.7, 0.6, -15.1],
        max: [-48.04, 6.5, -1.46],
        vloer: 0.64,
      },
      'A4-01': {
        naam: 'Voet van de hoge traptoren',
        vak: 'a4',
        min: [14.93, 0.6, -1.95],
        max: [17.05, 4.9, -0.05],
        vloer: 0.64,
      },
      'A4-04': {
        naam: 'Spits van de hoge traptoren',
        vak: 'a4',
        min: [14.2, 16.655, -2.7],
        max: [17.6, 22.6, 0.7],
        vloer: 16.86,
      },
      'C4-03': {
        naam: 'Grote tunneltrap',
        vak: 'c4',
        min: [-7.4, -3.45, -24.2],
        max: [4.52, 0.65, -18.95],
        vloer: -2.7,
      },
      'C4-04': {
        naam: 'Reizigerstunnel onder de sporen',
        vak: 'c4',
        min: [-0.56, -4.42, -49.56],
        max: [4.56, 0.06, -28.05],
        vloer: -4.37,
      },
      'C4-05': {
        naam: 'Bagagetunnel',
        vak: 'c4',
        min: [5.46, -4.42, -49.56],
        max: [12.04, 0.06, -18.9],
        vloer: -4.37,
      },
      'C5-04': {
        naam: 'Wachthuis eerste en tweede klasse',
        vak: 'c5',
        min: [-33.48, 0.43, -60.23],
        max: [-24.05, 4.63, -54.77],
        vloer: 0.4500000000000002,
      },
      'C5-05': {
        naam: 'Wachthuis derde klasse',
        vak: 'c5',
        min: [-18.05, 0.43, -60.23],
        max: [-8.53, 4.63, -54.77],
        vloer: 0.4500000000000002,
      },
      'C5-07': {
        naam: 'Plaatskaartenhokje bij de trap',
        vak: 'c5',
        min: [-0.57, 0.43, -55.86],
        max: [4.77, 3.02, -53.8],
        vloer: 0.4500000000000002,
      },
      'C5-08': {
        naam: 'Seinhuis P',
        vak: 'c5',
        min: [14.8, 0.44, -61.24],
        max: [19.39, 4.53, -53.76],
        vloer: 0.4500000000000002,
      },
      'C5-09': {
        naam: 'Voorruimte van het privaatgebouw',
        vak: 'c5',
        min: [25, 0.44, -60.29],
        max: [33.89, 4.59, -54.7],
        vloer: 0.4500000000000002,
      },
      'C5-10': {
        naam: 'Privaten aan de zuidkant',
        vak: 'c5',
        min: [25, 0.44, -55.98],
        max: [28.27, 4.59, -54.7],
        vloer: 0.4700000000000002,
      },
      'C5-11': {
        naam: 'Privaten aan de noordkant',
        vak: 'c5',
        min: [30.51, 0.44, -56],
        max: [33.89, 4.59, -54.7],
        vloer: 0.4700000000000002,
      },
      'C5-12': {
        naam: 'Urinoirs van het middenperron',
        vak: 'c5',
        min: [26.68, 0.44, -60.3],
        max: [32.14, 4.59, -57.78],
        vloer: 0.4500000000000002,
      },
    },
  }
})()
