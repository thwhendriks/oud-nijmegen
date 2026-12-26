// De film van het station: van nu terug naar het begin in 1894, en weer vooruit tot vlak voor de oorlog. Alles is een functie van de tijd
// (één GSAP-tijdlijn), zodat HyperFrames elk beeld precies kan opzoeken. Twee maten uit dezelfde bron: liggend en staand. Zie LEESMIJ.md.
//
// De regie. Eén vraag zet de reis in gang, een zin uit een krant van 1894 belooft wat er wacht, en aan het eind sta je ervoor. Eerst staat het
// beeld, dan komt de zin, altijd in het midden. Een zin van tien woorden blijft drie en een halve tel staan. Wat beweegt, betekent iets:
//   een foto valt op zijn plek     een ander jaar. De toren (en later de voorgevel) staat steeds op dezelfde plek, dus je ziet het gebouw veranderen
//   de lijn onderin                de tijd: een spoorlijn met elk jaar erop. Links ligt vroeger. De stip in het midden is waar we zijn. Twee keer
//                                  zoomt hij uit tot alles erop past: om te zien waar de reis heen gaat, en aan het eind om het geheel te zien
//   erin                           de camera duikt in de torenklok, en de wijzers draaien terug naar 13.28 uur
//   de strook, naar links          1944 en 1945 glijden voorbij: de tijd loopt vooruit
//   omhoog                         het station staat er weer, zo nieuw als in 1894
window.FILM = (() => {
  // Alle teksten, ook die van het slot, dat de pagina zelf speelt (web/film/speler.js). Een | is waar een telefoon de regel breekt, een / breekt altijd.
  const TEKST = {
    nu: 'Dit is |station Nijmegen.',
    kennen: 'Zo kennen we het nu.',
    vraag: 'Maar zag het er |altijd zo uit?',
    hint: 'In 1894 noemde |een krant /het station |een paleis.',        // Algemeen Handelsblad, 8 augustus 1894
    sinds: 'Het station van nu |is van 1954.',
    toen: '22 februari 1944 |om 13.28 uur',
    oorlog: ['Er vielen bommen op de |stad en op het station.', 'Bijna 800 mensen |kwamen om het leven.', 'Later dat jaar brandde de |rest van het station uit.'],
    over: 'Dit bleef ervan over.',
    was: 'Dit was |station Nijmegen.',
    maker: 'De architect was |Cornelis Peters.',
    leraar: 'Zijn leermeester ontwierp |Amsterdam Centraal.',
    lang: 'Bijna vijftig jaar lang |kwam je hier aan.',
    intact: 'Zo stond het er |vlak voor de oorlog.',
    oud: 'het oude station', dit: 'het station van nu',          // bij het overzicht op de lijn
    slot: 'Tot nu toe kende je het |alleen van oude foto’s.',
    los: 'Nu loop je er |voor het eerst |zelf doorheen.',
    weer: 'Loop er |zelf rond.',           // voor wie de film al zag
    // voor wie de film niet kan zien
    verteld: 'Een film van bijna anderhalve minuut, zonder geluid. Eerst station Nijmegen zoals we het nu kennen, in 2026. Zag het er altijd zo uit? In 1894 noemde een krant het station een paleis. De film gaat langs tweeëntwintig foto’s terug in de tijd, tot 1954: uit dat jaar is het station van nu. Dan draait de torenklok terug naar 22 februari 1944, 13.28 uur. Er vielen bommen op de stad en op het station, en bijna 800 mensen kwamen om het leven. Later dat jaar brandde de rest van het station uit. Daarna staat het oude station er weer, zoals het in 1894 nieuw was: een groot bakstenen gebouw met een hoge middengevel en een spits torentje. De architect was Cornelis Peters. Zijn leermeester ontwierp Amsterdam Centraal. Bijna vijftig jaar lang kwam je hier aan. De film eindigt met een foto uit 1940, vlak voor de oorlog, en die gaat over in een model waar je zelf doorheen loopt.',
  };
  const g = (id, stijl = '', html = '') => { const e = document.createElement('div'); e.id = id; e.style.cssText = stijl; e.innerHTML = html; return e; };
  // T en B: top en voet van de toren, op elke foto. cijfer: het vak van het jaartal achter het station. zin: de plek van de tekst zolang de lijn er is.
  // klein en voor: plaats van de voorgevelplaat (2000 px breed) in de film en op het laatste beeld. slot: middens, bovenkant en hoogte van de vier
  // losse cijfers achter de voorgevel; toen: hetzelfde achter de klok. veilig: het deel van het doek dat in elk venster te zien is.
  // buiten: zo ver naast het doek begint een blad dat inschuift, zodat ook de rand van een heel breed venster meedoet.
  // lijn: hoogte van de rails, onderkant van de jaartallen, beeldpunten per jaar (gewoon en in het overzicht), letter van de jaartallen
  // en van de namen in het overzicht, en hoe ver hij inzoomt.
  // kop: [x van het midden, onderkant, hoogte] van het portret; opzij: zo ver schuift de gevel er dan voor opzij.
  // amsterdam: [x midden tussen de twee torens, hoogte van de straat, hoogte van de toren].
  const MAAT = {
    liggend: { W: 2240, H: 1170, ox: 160, oy: 0, veilig: [345, 20, 1895, 1050], b: 1920, h: 1080, buiten: 300, T: [342, 125], B: [342, 660], cijfer: { x: 525, b: 1210, onder: 572, max: 470 }, achter: 735,
      kaart: { y: 500, fs: 128 }, wenk: { y: 470, fs: 112 }, zin: { y: 834, fs: 68 }, regel: { y: 958, fs: 68 }, regels: 1, klein: { s: 0.76, x: 200, y: -96 }, voor: { s: 0.96, x: 0, y: -141.6 }, slot: { m: [364, 690, 1106, 1524], top: 46, h: 374 },
      klok: { x: 960, y: 408, r: 285 }, toen: { m: [332, 570, 1364, 1628], top: 250, h: 316 }, doc: [[1091, 730], [1026, 730], [1038, 744]], docy: 60, onder: 790, opzij: 250, tussen: 150, trek: 0,
      lijn: { y: 980, onder: 1046, jaar: 100, heel: 10.1, fs: 50, naam: 56, zoom: 1.36 }, kop: [1500, 792, 480], opzijgevel: -150, amsterdam: [960, 650, 530] },
    staand: { W: 1080, H: 2200, ox: 0, oy: 140, veilig: [40, 240, 1040, 1885], b: 1080, h: 1920, buiten: 200, T: [292, 480], B: [292, 1130], cijfer: { x: 90, b: 900, onder: 556, max: 430 }, achter: 1230,
      kaart: { y: 860, fs: 108 }, wenk: { y: 860, fs: 108 }, zin: { y: 1346, fs: 82 }, regel: { y: 1530, fs: 82 }, regels: 2, klein: { s: 0.86, x: -247, y: 286 }, voor: { s: 1.0216, x: -393.3, y: 284.4 }, slot: { m: [150, 392, 641, 902], top: 122, h: 290 },
      klok: { x: 540, y: 800, r: 360 }, toen: { m: [147, 380, 634, 877], top: 200, h: 290 }, doc: [[1360, 910], [1278, 910], [1271, 910]], docy: 370, onder: 1280, opzij: 40, tussen: 80, trek: 1,
      lijn: { y: 1622, onder: 1702, jaar: 130, heel: 5.9, fs: 56, naam: 48, zoom: 1.4 }, kop: [770, 1290, 560], opzijgevel: -190, amsterdam: [540, 1130, 600] },
  };
  // De plaat van de voorgevel (voorgevel.py) en het midden van de foto erop (RAN GN8177, 3972 x 2688). Daarmee zet de kijker zijn
  // camera precies achter de foto; waar de fotograaf stond, staat in camera.json. top en voet: het beeld op de middengevel en de drempel eronder.
  const PLAAT = { b: 2000, h: 1354, midden: 2000 * 2688 / 3972 / 2, top: [915, 178.75], voet: [905, 981.25] };
  // Elke tijd zijn eigen stijl: foto, jaar, tellen tot de volgende, grond, tweede tint, cijfers, letter, patroon. Rustig op gang, dan sneller, en langzamer naar 1954
  const TERUG = [
    ['C2025-3', 2025, 1.4, '#0b3a94', '#0a3080', '#ffc917', 'C-nu', ''],
    ['C2019-1', 2019, 1.15, '#f4efe6', '#e9e2d5', '#cb2c13', 'C-nu', 'vlak'],
    ['C2016', 2016, 1, '#0b7a72', '#0a6d66', '#fff3df', 'C-nu', 'vlak'],
    ['C2014', 2014, .9, '#f9d5c5', '#f3c6b3', '#9b1c3c', 'C-nu', 'vlak'],
    ['C2013', 2013, .88, '#cb3e17', '#bd3712', '#fff3df', 'C-nu', 'vlak'],
    ['C2008', 2008, .74, '#9fd0e6', '#8cc3dc', '#0f3a5f', 'C-2000', 'cirkels'],
    ['C2007', 2007, .7, '#c9d94a', '#bacb3b', '#23400f', 'C-2000', 'cirkels'],
    ['C2006', 2006, .7, '#f2d9b0', '#e9caa0', '#a8231b', 'C-2000', 'cirkels'],
    ['DF5053', 2004, .66, '#176f69', '#13635e', '#fbe9c6', 'C-2000', 'cirkels'],
    ['C2003', 2003, .8, '#e8a0b4', '#df8fa5', '#5a1030', 'C-2000', 'cirkels'],
    ['F24321', 1996, .84, '#25306b', '#1d2759', '#f58a2c', 'C-90', 'zigzag'],
    ['ZN35912-A', 1989, .7, '#ff6a9f', '#f55a91', '#1c1b1a', 'C-80', 'zon'],
    ['KN14358-9', 1986, .68, '#f3b61f', '#e5a610', '#1c1b1a', 'C-80', 'zon'],
    ['ZN34628-B', 1983, .66, '#d8cdb8', '#c9bda6', '#93290b', 'C-80', 'zon'],
    ['KN13406-30', 1981, .68, '#656e36', '#59622d', '#f5ead0', 'C-80', 'zon'],
    ['F32934', 1977, .66, '#c98a1b', '#ba7d14', '#2e1407', 'C-70', 'bogen'],
    ['HUA150572', 1975, .68, '#e07a26', '#d16a17', '#4a1d0e', 'C-70', 'bogen'],
    ['HUA150570', 1971, .95, '#7a4c2a', '#6d4223', '#f3cf8c', 'C-70', 'bogen'],
    ['F33209', 1960, .8, '#b9cdbb', '#a8bfab', '#28483d', 'C-60', 'bloemen'],
    ['HUA150569', 1957, .9, '#dcb7a6', '#cfa592', '#5e2a2a', 'C-50', 'sterren'],
    ['D1035', 1956, 1.05, '#f3dc9b', '#e8cd84', '#1f5a63', 'C-50', 'sterren'],
    ['HUA150563', 1954, 0, '#c3d0d2', '#b3c3c6', '#983021', 'C-50', 'sterren'],
  ];
  const VOORUIT = [
    ['F91732', 1900, .8, '#1f4438', '#19392f', '#ecc873', 'C-1900', 'zweep'],
    ['F33128', 1906, .72, '#f0dcae', '#e5cd97', '#7a2331', 'C-1900', 'zweep'],
    ['F33125', 1908, .64, '#3d5a6c', '#345061', '#f6e3c0', 'C-1900', 'zweep'],
    ['F33142', 1912, .62, '#7a2130', '#6c1a28', '#f3d9a4', 'C-1900', 'zweep'],
    ['F91735', 1915, .62, '#d9bd7d', '#cdae6a', '#2c3a24', 'C-1900', 'zweep'],
    ['F62819', 1920, .64, '#14213d', '#1b2a4b', '#e5b95c', 'C-1920', 'waaiers'],
    ['GN355-B', 1927, .64, '#2e6b66', '#275d59', '#f6e7c6', 'C-1920', 'waaiers'],
    ['F63728', 1931, .68, '#e8e0cc', '#dcd2b8', '#a8231b', 'C-39', 'vaart'],
    ['F33189', 1935, .8, '#9db0b8', '#8fa3ac', '#20313a', 'C-39', 'vaart'],
  ];
  const NU = ['#ffc917', '#0a2f86'], VRAAG = ['#0b3a94', '#ffc917'], ZWART = ['#0b0b0b', '#f3f1ea'], PAPIER = ['#d6d5d0', '#2c3338'], ROOD = '#b4412c', GRIJS = '#b9b7ae';
  // De torenklok op de foto van 1954 (HUA 150563): midden en straal van de ring, in beeldpunten van de uitsnede. Hij hangt daar recht van voren.
  const KLOK = { foto: 'HUA150563', x: 402.5, y: 194.5, r: 31 };
  // 13.28 uur in graden. De wijzers draaien drie en een half uur terug, elk op zijn eigen snelheid.
  const UUR = 44, MINUUT = 168, UREN = 3.4667;
  // De jaren met een stip op de lijn
  const BEGIN = 1894, HEDEN = 2026, STIP = [1894, 1944, 1954, 2026];

  // 0 → 1: snel op gang, en dan steeds langzamer tot stilstand
  const uitloop = (p) => { const a = .26, n = 1.9, tot = a / 2 + (1 - a) / (n + 1); return (p < a ? p * p / (2 * a) : a / 2 + (1 - a) / (n + 1) * (1 - Math.pow((1 - p) / (1 - a), n + 1))) / tot; };
  const wanneer = (e, y) => { let a = 0, b = 1; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; if (e(m) < y) a = m; else b = m; } return a; };
  const golf = (p) => (1 - Math.cos(Math.PI * p)) / 2;        // 'sine.inOut': de strook en de duik, en in speler.js de randen
  const vaart = (p) => (p < .5 ? 4 * p * p * p : 1 - Math.pow(2 - 2 * p, 3) / 2);        // 'power2.inOut': de lijn

  // De patronen achter de cijfers, in de tweede tint: genoeg om een tijd te herkennen, te zacht om naar te kijken. Op een vlak van 2400 x 2400
  const herhaal = (n, f) => [...Array(n)].map((_, i) => f(i)).join('');
  const PATROON = {
    vlak: () => herhaal(5, (i) => `<path d="M${-900 + i * 760} 2400L${-900 + i * 760 + 2400} 0h380L${-900 + i * 760 + 380} 2400z"/>`),
    cirkels: () => [[420, 330, 300], [1250, 820, 430], [2080, 260, 260], [250, 1420, 380], [1880, 1500, 330], [980, 1950, 280]].map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="none" stroke-width="${(r * .34).toFixed()}"/>`).join(''),
    zigzag: () => herhaal(7, (i) => `<path fill="none" stroke-width="44" d="M-60 ${170 + i * 350}${herhaal(18, (j) => `l75 ${j % 2 ? 120 : -120}`)}" transform="translate(${i % 2 ? 1180 : 0} 0)"/><path d="M${i % 2 ? 420 : 1730} ${60 + i * 350}l150 210h-300z"/><circle cx="${i % 2 ? 860 : 2140}" cy="${190 + i * 350}" r="52"/>`),
    zon: () => `<mask id="s-ID"><path fill="#fff" d="M0 0h2400v2400H0z"/>${herhaal(9, (i) => `<path fill="#000" d="M0 ${430 + i * 118}h2400v${14 + i * 9}H0z"/>`)}</mask><circle cx="1330" cy="700" r="690" mask="url(#s-ID)"/>`,
    bogen: () => herhaal(6, (i) => `<circle cx="300" cy="1500" r="${330 + i * 260}" fill="none" stroke-width="130"/>`),
    bloemen: () => [[330, 330, 1.1], [1130, 640, 1.5], [2010, 300, 1.2], [560, 1230, 1.4], [1700, 1330, 1.7], [1030, 1950, 1.2]].map(([x, y, s]) => `<g transform="translate(${x} ${y}) scale(${s})">${herhaal(9, (i) => `<ellipse cy="-128" rx="44" ry="92" transform="rotate(${i * 40})"/>`)}<circle r="30"/></g>`).join(''),
    sterren: () => [[300, 420, 1], [1080, 250, .8], [1960, 520, 1.25], [640, 1120, 1.2], [1460, 1060, .9], [2090, 1500, 1], [360, 1880, 1.1], [1240, 1820, 1.2]].map(([x, y, s]) => `<g transform="translate(${x} ${y}) scale(${s})">${herhaal(8, (i) => `<path d="M-9 0L0 ${i % 2 ? -150 : -230}L9 0z" transform="rotate(${i * 45})"/><circle cy="${i % 2 ? -150 : -230}" r="17" transform="rotate(${i * 45})"/>`)}</g>`).join(''),
    zweep: () => herhaal(9, (i) => `<path fill="none" stroke-width="${26 + (i % 3) * 12}" stroke-linecap="round" d="M${-260 + i * 330} 2450C${-420 + i * 330} 1750 ${180 + i * 330} 1500 ${40 + i * 330} 900S${-190 + i * 330} 260 ${60 + i * 330} 90c90 -70 210 10 170 120s-170 90 -160 -10"/>`),
    waaiers: () => herhaal(8, (r) => herhaal(8, (k) => `<g transform="translate(${k * 400 + (r % 2 ? 0 : -200)} ${330 + r * 300})">${herhaal(3, (i) => `<path fill="none" stroke-width="24" d="M${-(190 - i * 62)} 0a${190 - i * 62} ${190 - i * 62} 0 0 1 ${2 * (190 - i * 62)} 0"/>`)}</g>`)),
    vaart: () => herhaal(6, (i) => `<path fill="none" stroke-width="38" stroke-linecap="round" d="M${[180, 900, 420, 1300, 60, 760][i]} ${230 + i * 330}h${[1500, 1300, 1700, 1000, 1200, 1400][i]}m-${[1240, 1040, 1440, 760, 940, 1140][i]} 84h${[1500, 1300, 1700, 1000, 1200, 1400][i]}"/>`),
  };

  function bouw(maat, maten, bron) {
    const M = MAAT[maat], T = TEKST, L = M.lijn, doek = document.getElementById('root'), tl = gsap.timeline({ paused: true });
    // het doek is ruimer dan het toneel: zo blijft op een lange telefoon of in een breed venster alles in beeld
    doek.style.width = M.W + 'px'; doek.style.height = M.H + 'px';
    const root = g('toneel', `left:${M.ox}px;top:${M.oy}px;width:${M.b}px;height:${M.h}px`), heelDoek = `left:${-M.ox}px;top:${-M.oy}px;width:${M.W}px;height:${M.H}px;`; doek.append(root);
    // boven alles: de lijn, en een zin die over meer foto's heen blijft staan. Deze laag heeft steeds de kleur van het moment
    const boven = g('boven', `left:${M.ox}px;top:${M.oy}px;width:${M.b}px;height:${M.h}px`); doek.append(boven);
    const H = M.B[1] - M.T[1], breed = M.W + 2 * M.buiten;
    const aan = (e, t) => tl.set(e, { autoAlpha: 1 }, t), uit = (e, t) => tl.set(e, { autoAlpha: 0 }, t), weg = (...e) => gsap.set(e, { autoAlpha: 0 });
    const van = (e, a, b, t) => tl.fromTo(e, a, { ...b, immediateRender: false }, t);
    const verloop = [];                   // [tijd, grond, inkt, duur, hoe]: daarmee kleurt de pagina de randen mee
    const kleed = (t, [grond, inkt], duur = 0, hoe = '', op = t) => { verloop.push([t, grond, inkt, duur, hoe]); tl.set(boven, { color: inkt, '--grond': grond }, op); };

    // --- bouwstenen
    let nr = 0;
    // een blad: een gekleurd vlak over het hele doek, met daarbinnen de maten van het toneel
    const blad = (kleur, ouder = root, plek = heelDoek) => {
      const e = g('blad' + ++nr, plek + `background:${kleur}`), b = g(`blad${nr}-in`, `left:${M.ox}px;top:${M.oy}px;width:${M.b}px;height:${M.h}px`);
      e.className = 'blad'; e.append(b); ouder.append(e); return [e, b];
    };
    // een zin: de woorden komen na elkaar op, in leesvolgorde
    const zin = (ouder, s, kleur, { y, fs } = M.zin, midden = false) => {
      const e = g('zin' + ++nr, `top:${y}px;font-size:${fs}px;color:${kleur}`); e.className = midden ? 'zin kaart' : 'zin';
      e.innerHTML = s.split(M.regels > 1 ? /[|/]/ : '/').map((r) => `<div>${r.replaceAll('|', '').trim().split(' ').map((x) => `<span>${x}</span>`).join(' ')}</div>`).join('');
      ouder.append(e); return e;
    };
    const zeg = (e, van, tot, fs = M.zin.fs) => {
      tl.fromTo(e.querySelectorAll('span'), { autoAlpha: 0, y: .22 * fs }, { autoAlpha: 1, y: 0, duration: .45, ease: 'power2.out', stagger: .06 }, van);
      if (tot) tl.to(e, { autoAlpha: 0, duration: .28, ease: 'power1.in' }, tot - .28);
    };
    // cijfers op dezelfde breedte en dezelfde onderkant, wat de letter ook is. Met k erbij: een jaar tussen twee foto's in, op dezelfde schaal
    const meet = document.createElement('canvas').getContext('2d');
    const cijfers = (ouder, s, letter, kleur, k) => {
      const e = g('jaar' + ++nr, `font-family:"${letter}";color:${kleur};font-size:400px`, s), V = M.cijfer; e.className = 'cijfers'; ouder.append(e);
      meet.font = `400px "${letter}"`; const q = meet.measureText(s), br = q.actualBoundingBoxLeft + q.actualBoundingBoxRight, ho = q.actualBoundingBoxAscent + q.actualBoundingBoxDescent;
      k ??= Math.min(V.b / br, V.max / ho); const fa = q.fontBoundingBoxAscent, fd = q.fontBoundingBoxDescent, basis = (400 - (fa + fd)) / 2 + fa;       // grondlijn binnen een regel van 400 px hoog
      gsap.set(e, { x: V.x + (V.b - br * k) / 2 + q.actualBoundingBoxLeft * k, y: V.onder - (basis + q.actualBoundingBoxDescent) * k, scale: k }); return [e, k];
    };
    // vier losse cijfers op vaste plekken: achter de klok en achter de voorgevel
    const plek = (ouder, id, tek, kleur, { m, top, h }, i, letter = 'C-39') => {
      meet.font = `400px "${letter}"`; const nul = meet.measureText('0'), breedst = Math.max(...[...'0123456789'].map((c) => { const b = meet.measureText(c); return b.actualBoundingBoxLeft + b.actualBoundingBoxRight; }));
      // een brede letter wordt kleiner, zodat de cijfers los van elkaar blijven. C-39 niet: die staat ook op het laatste beeld van de pagina
      const k = Math.min(h / (nul.actualBoundingBoxAscent + nul.actualBoundingBoxDescent), letter === 'C-39' ? 9 : .98 * Math.min(...m.slice(1).map((x, j) => x - m[j])) / breedst);
      const q = meet.measureText(tek), fa = q.fontBoundingBoxAscent, fd = q.fontBoundingBoxDescent, basis = (400 - (fa + fd)) / 2 + fa;
      const e = g(id, `font-family:"${letter}";font-size:400px;color:${kleur}`, tek); e.className = 'cijfers'; ouder.append(e);
      gsap.set(e, { x: m[i] - (q.actualBoundingBoxRight - q.actualBoundingBoxLeft) / 2 * k, y: top + h - (basis + nul.actualBoundingBoxDescent) * k, scale: k }); return e;
    };
    const vier = (ouder, jaar, kleur, letter) => { const e = g('vier' + ++nr); e.className = 'vol'; ouder.append(e); [...String(jaar)].forEach((c, i) => plek(e, `c${nr}-${i}`, c, kleur, M.slot, i, letter)); return e; };
    // een uitgeknipte foto, met de toren op zijn vaste plek
    const naarToneel = (n) => { const m = maten[n], k = H / Math.hypot(m.B[0] - m.T[0], m.B[1] - m.T[1]), a = Math.atan2(m.B[0] - m.T[0], m.B[1] - m.T[1]);
      return { m, k, a, op: (x, y) => { const dx = (x - m.T[0]) * k, dy = (y - m.T[1]) * k; return [M.T[0] + dx * Math.cos(a) - dy * Math.sin(a), M.T[1] + dx * Math.sin(a) + dy * Math.cos(a)]; } }; };
    const plaatje = (ouder, n, draai, [x, y]) => { const m = maten[n], e = g(`p${++nr}-` + n, `transform-origin:${x}px ${y}px`); e.className = 'print vol'; e.innerHTML = `<img src="${bron}${n}.webp" width="${m.w}" height="${m.h}" style="transform:${draai}">`; ouder.append(e); return e; };
    const toren = (ouder, n) => { const { m, k, a } = naarToneel(n); return plaatje(ouder, n, `translate(${M.T[0]}px,${M.T[1]}px) rotate(${a}rad) scale(${k}) translate(${-m.T[0]}px,${-m.T[1]}px)`, M.B); };
    // een foto van het oude station, met het beeld op de middengevel en de drempel eronder op de plek die ze op de plaat van de voorgevel hebben
    const opPlaat = ([x, y]) => [M.klein.x + x * M.klein.s, M.klein.y + y * M.klein.s], [G0, G1] = [opPlaat(PLAAT.top), opPlaat(PLAAT.voet)];
    const gevel = (ouder, n) => { const m = maten[n], k = (G1[1] - G0[1]) / (m.B[1] - m.T[1]); return plaatje(ouder, n, `translate(${G0[0]}px,${G0[1]}px) scale(${k}) translate(${-m.T[0]}px,${-m.T[1]}px)`, G1); };
    const patroon = (ouder, soort, toon) => { if (!soort) return; const id = 'pat' + ++nr, k = Math.max(M.W, M.H) / 2400, e = g(id, `left:0;top:0;width:${M.W}px;height:${M.H}px`); e.className = 'patroon'; e.innerHTML = `<svg width="${2400 * k}" height="${2400 * k}" viewBox="0 0 2400 2400" fill="${toon}" stroke="${toon}" stroke-width="0">${PATROON[soort]().replaceAll('ID', id)}</svg>`; ouder.prepend(e); };

    // --- de tijdlijn: een spoorlijn met elk jaar erop. De liniaal schuift, de stip waar we zijn staat stil in het midden
    const X = (j) => (j - HEDEN) * L.jaar, lijn = g('lijn', `left:${-M.ox}px;top:${L.y - 150}px;width:${M.W}px;height:${M.H - M.oy - L.y + 150}px`), spil = g('spil', `left:${M.ox + M.b / 2}px;top:150px;transform-origin:0 ${L.onder - L.y}px`), liniaal = g('liniaal');
    const dik = L.fs * .15, naast = (j) => STIP.some((s) => s !== j && Math.abs(s - j) < 3), jaren = [...Array(HEDEN - BEGIN + 1)].map((_, i) => BEGIN + i), laag = L.onder - L.y;
    const stip = (j) => `<circle class="stip" cx="${X(j)}" r="${L.fs * .3}" stroke-width="${dik}"/><text class="vast" x="${X(j)}" y="${laag}" font-size="${L.fs}">${j}</text>`;
    liniaal.innerHTML = `<svg width="1" height="1"><g id="gewoon"><path class="rails" stroke-width="${dik * .7}" d="M${X(BEGIN)} 0H0"/><path stroke-width="${dik * .5}" d="${jaren.filter((j) => !STIP.includes(j)).map((j) => { const l = L.fs * (j % 5 ? .2 : .34); return `M${X(j)} ${-l}v${2 * l}`; }).join('')}"/>${jaren.filter((j) => j % 5 === 0 && !STIP.includes(j) && !naast(j)).map((j) => `<text x="${X(j)}" y="${laag}" font-size="${L.fs}">${j}</text>`).join('')}</g><line id="gedaan" x1="0" x2="0" y1="0" y2="0" stroke-width="${dik * 1.5}"/><g id="stippen">${STIP.map(stip).join('')}</g></svg>`;
    const hierben = g('hierben', '', `<svg width="1" height="1"><circle id="puls" r="${L.fs * .42}" stroke-width="${dik}"/><circle id="punt" r="${L.fs * .42}"/></svg>`);
    spil.append(liniaal, hierben); lijn.append(spil); boven.append(lijn);
    const [gedaan, gewoon, stippen, puls, punt] = ['#gedaan', '#gewoon', '#stippen', '#puls', '#punt'].map((q) => lijn.querySelector(q));
    let hier = HEDEN;
    const rijd = (naar, t, duur, ease = vaart) => { van(liniaal, { x: -X(hier) }, { x: -X(naar), duration: duur, ease }, t); van(gedaan, { attr: { x1: X(hier) } }, { attr: { x1: X(naar) }, duration: duur, ease }, t); hier = naar; };
    const stopt = (t, tot) => { tl.to(spil, { scale: L.zoom, duration: .8, ease: 'power2.inOut' }, t); van(puls, { attr: { r: L.fs * .42 }, opacity: .8 }, { attr: { r: L.fs * 1.5 }, opacity: 0, duration: 1.1, ease: 'power2.out' }, t + .1); tl.to(spil, { scale: 1, duration: .6, ease: 'power2.inOut' }, tot); };
    gsap.set(puls, { opacity: 0 });
    // het overzicht: de liniaal krimpt tot de hele tijd erop past. 'rond' is het jaar waar we dan staan, stukken: [van, tot, kleur, dikte, dekking]
    const ZOOM = 1, KIER = (10 * L.heel - .8 * L.fs) / 2, wanneerOp = (j, p, rond) => (p === L.heel ? j - (BEGIN + HEDEN) / 2 : j - rond) * p;
    const overzicht = (t, rond, stukken, stippenNu) => {
      const over = g('overzicht' + ++nr), uitzoomen = [], o = { duration: ZOOM, ease: 'power2.inOut' }, a = L.jaar, b = L.heel; over.className = 'overzicht'; spil.append(over); weg(over);
      const zoom = (e, van0, naar0) => { van(e, van0, { ...naar0, ...o }, t); uitzoomen.push([e, naar0, van0]); };
      stukken.forEach(([j0, j1, kleur, dikte, dekking = 1]) => { const e = g('stuk' + ++nr, `width:100px;height:${dikte}px;top:${-dikte / 2}px;background:${kleur};opacity:${dekking};transform-origin:0 0`); over.append(e);
        zoom(e, { x: wanneerOp(j0, a, rond), scaleX: (j1 - j0) * a / 100 }, { x: wanneerOp(j0, b, rond), scaleX: (j1 - j0) * b / 100 }); });
      stippenNu.forEach(([j, kleur]) => { const kant = stippenNu.length > 2 ? { 1944: ['end', KIER], 1954: ['start', -KIER] }[j] : null, [anker, dx] = kant ?? ['middle', 0];
        const e = g('jaarstip' + ++nr, `color:${kleur}`, `<svg width="1" height="1"><circle class="stip" r="${L.fs * .3}" stroke-width="${dik}"/><text class="vast" x="${dx}" y="${laag}" font-size="${L.fs}" style="text-anchor:${anker}">${j}</text></svg>`); over.append(e);
        zoom(e, { x: wanneerOp(j, a, rond) }, { x: wanneerOp(j, b, rond) }); });
      aan(over, t); uit([stippen, gedaan], t); zoom(liniaal, { x: -X(rond), scaleX: 1 }, { x: wanneerOp(HEDEN, b, rond), scaleX: b / a }); zoom(hierben, { x: 0 }, { x: wanneerOp(rond, b, rond) });
      van(gewoon, { opacity: 1 }, { opacity: 0, duration: .45, ease: 'none' }, t); van(lijn, { '--rand': '16%' }, { '--rand': '0%', duration: ZOOM, ease: 'none' }, t);
      const terug = (q) => { uitzoomen.forEach(([e, van0, naar0]) => van(e, van0, { ...naar0, ...o }, q)); van(gewoon, { opacity: 0 }, { opacity: 1, duration: .45, ease: 'none' }, q + ZOOM - .45); van(lijn, { '--rand': '0%' }, { '--rand': '16%', duration: ZOOM, ease: 'none' }, q); uit(over, q + ZOOM); aan([stippen, gedaan], q + ZOOM); };
      return { over, terug };
    };

    // --- een foto valt op zijn plek: eerst schiet de lijn erheen en telt het jaartal mee, elk jaar een cijfer, en precies op dat jaar valt de foto
    let vorig;
    const val = (t, i, duur, [e, b, c, p, kleuren]) => {
      kleed(t, kleuren); aan(e, t); if (vorig) uit(vorig, t); vorig = e;
      van(p, { rotation: i % 2 ? -1.3 : 1.1, scale: 1.04 }, { rotation: 0, scale: 1, duration: duur, ease: 'power3.out' }, t);
      const y = gsap.getProperty(c, 'y'); van(c, { y: y + .1 * M.cijfer.max }, { y, duration: duur * 1.15, ease: 'power3.out' }, t);
    };
    const tussen = (jaar, naar) => { const s = Math.sign(naar - jaar); return [...Array(Math.max(0, Math.abs(naar - jaar) - 1))].map((_, i) => jaar + s * (i + 1)); };
    // de rit van het ene naar het andere jaar eindigt net na de val. 'maak' zet een jaartal klaar op het blad dat er dan ligt
    const rit = (jaar, naar, valt, duur, eerste, maak) => {
      const n = Math.abs(naar - jaar), start = valt - duur, lang = duur * 1.35; let staat = eerste;
      tussen(jaar, naar).forEach((j, i) => { const e = maak(j), q = Math.min(valt - .02, start + lang * wanneer(vaart, (i + .5) / n)); weg(e); uit(staat, q); aan(e, q); staat = e; });
      rijd(naar, start, lang);
    };
    const RIT = (n) => Math.min(.55, .2 + .035 * n);

    // --- 1. nu: eerst alleen de zin, midden in beeld. Dan komt het station op, daarachter het jaartal, en onderin de lijn
    const [nu, nuIn] = blad(NU[0]), titel = zin(nuIn, T.nu, NU[1], M.kaart, true);
    const lijst = g('achter', `left:${-M.ox}px;top:${-M.oy}px;width:${M.W}px;height:${M.oy + M.achter}px;overflow:hidden`), lijstIn = g('achter-in', `left:${M.ox}px;top:${M.oy}px`); lijst.append(lijstIn); nuIn.append(lijst);
    const [jaar0] = cijfers(lijstIn, '2026', 'C-nu', NU[1]), foto0 = toren(nuIn, 'C2026-3'); weg(foto0, jaar0); kleed(0, NU); vorig = nu;
    tl.to(titel.querySelectorAll('span'), { autoAlpha: 0, y: -.22 * M.kaart.fs, duration: .35, ease: 'power2.in', stagger: .04 }, 1.55);
    aan(foto0, 1.8); van(foto0, { y: M.H + M.oy - M.T[1] }, { y: 0, duration: 1.15, ease: 'power3.out' }, 1.8);
    const y0 = gsap.getProperty(jaar0, 'y'); aan(jaar0, 2.4); van(jaar0, { y: y0 + M.achter - M.cijfer.onder + M.cijfer.max }, { y: y0, duration: 1, ease: 'power3.out' }, 2.4);
    weg(lijn); aan(lijn, 3); van(lijn, { y: M.H - M.oy - L.y + 150 }, { y: 0, duration: .9, ease: 'power3.out' }, 3);
    zeg(zin(nuIn, T.kennen, NU[1]), 3.3, 5.1); zeg(zin(nuIn, T.vraag, NU[1]), 5.2, 7.5);

    // --- 2. de belofte, uit een krant van 1894
    let t = 7.5;
    const [wenk, wenkIn] = blad(VRAAG[0]), belofte = zin(wenkIn, T.hint, VRAAG[1], M.wenk, true); weg(wenk); kleed(t, VRAAG); aan(wenk, t); uit(nu, t); vorig = wenk;
    zeg(belofte, t + .05, t + 3.4, M.wenk.fs); overzicht(t + .55, HEDEN, [[BEGIN, HEDEN, 'currentColor', dik * .7, .5]], [[BEGIN, 'inherit'], [HEDEN, 'inherit']]).terug(t + 2.75); t += 3.8;

    // --- 3. terug in de tijd
    rijd(2025, t - .1, .4); let laatst;
    TERUG.forEach(([n, jaar, tel, grond, toon, inkt, letter, pat], i) => {
      const [e, b] = blad(grond), [c, k] = cijfers(b, String(jaar), letter, inkt), p = toren(b, n); weg(e); patroon(e, pat, toon);
      val(t, i, i < 3 || !tel ? .4 : .24, laatst = [e, b, c, p, [grond, inkt]]);
      const na = TERUG[i + 1]; if (na) rit(jaar, na[1], t + tel, RIT(jaar - na[1]) * (i < 2 ? 1.3 : 1), c, (j) => { const [x] = cijfers(b, String(j), letter, inkt, k); p.before(x); return x; }), t += tel;
    });
    // 1954: hier staan we stil. Het gebouw van nu is van dat jaar
    const [bl54, in54, jaar54, foto54, [, inkt54]] = laatst;
    stopt(t + .15, t + 2.9); zeg(zin(in54, T.sinds, inkt54), t + .45, t + 3); t += 3;

    // --- 4. de torenklok in, en de wijzers terug
    const [donker, donkerIn] = blad('none'), zwart = g('zwart', heelDoek + `background:${ZWART[0]}`), strook = g('strook'); donkerIn.append(zwart, strook); weg(donker);
    const V = naarToneel(KLOK.foto), P = V.op(KLOK.x, KLOK.y), r0 = KLOK.r * V.k, K = M.klok, S = K.r / r0, DUIK = 1.6, D = t;
    const wijzer = (id, lang, staart, dik) => `<g id="${id}">${[...Array(9)].map((_, i) => `<rect class="${id}" x="${-dik / 2}" y="${-lang}" width="${dik}" height="${lang + staart}" fill="${ZWART[1]}" ${i ? `opacity="${(.26 * (1 - i / 9)).toFixed(3)}"` : `stroke="${ZWART[0]}" stroke-width="3" paint-order="stroke"`}/>`).reverse().join('')}</g>`;
    const klokje = g('klok', `left:${P[0]}px;top:${P[1]}px`, `<svg width="1" height="1" style="transform:scale(${r0 / 100})"><path fill="#c9c6bc" fill-rule="evenodd" d="M0-100a100 100 0 1 1-.01 0zM0-62a62 62 0 1 0 .01 0z"/>${[...Array(12)].map((_, i) => `<circle r="6.6" cx="${(83 * Math.sin(i * Math.PI / 6)).toFixed(2)}" cy="${(-83 * Math.cos(i * Math.PI / 6)).toFixed(2)}" fill="${ZWART[0]}"/>`).join('')}${wijzer('uur', 54, 15, 11)}${wijzer('minuut', 90, 20, 7)}<circle r="7.5" fill="${ZWART[1]}"/></svg>`);
    const telraam = g('jaren'), schaal = (e) => { const a = g('verschuif' + ++nr), b = g('schaal' + nr, `transform-origin:${P[0]}px ${P[1]}px`); a.className = b.className = 'vol'; e.before(a); a.append(b); b.append(e); return [a, b]; };
    strook.append(telraam, klokje);
    const [va, vb] = schaal(foto54), [ka, kb] = schaal(klokje), diep = (p) => (Math.pow(S, golf(p)) - 1) / (S - 1);
    van([va, ka], { x: 0, y: 0 }, { x: K.x - P[0], y: K.y - P[1], duration: DUIK * .85, ease: golf }, D);
    van([vb, kb], { scale: 1 }, { scale: S, duration: DUIK, ease: diep }, D);
    tl.to(jaar54, { autoAlpha: 0, duration: .5, ease: 'power1.inOut' }, D);
    aan(donker, D); gsap.set([zwart, klokje], { opacity: 0 });
    van(klokje, { opacity: 0 }, { opacity: 1, duration: .4, ease: 'none' }, D + .62);
    van(zwart, { opacity: 0 }, { opacity: 1, duration: .75, ease: golf }, D + .5); kleed(D + .5, ZWART, .75, 'over', D + .7); uit(bl54, D + 1.3);
    van(lijn, { opacity: 1 }, { opacity: 0, duration: .35, ease: 'none' }, D + .1); van(lijn, { opacity: 0 }, { opacity: 1, duration: .5, ease: 'none' }, D + 1.05);
    // elke wijzer sleept een waaier van zichzelf mee: dezelfde beweging, telkens iets later. Zo is snel draaien vloeiend en stilstaan scherp
    const DRAAI = 3.5, D0 = D + .75, tik = D0 + DRAAI + .3, stand = 1 / 60, draai = (kies, nul, uren, perUur) => klokje.querySelectorAll(kies).forEach((e, i, alle) => {
      const laat = (alle.length - 1 - i) * .0034, o = { svgOrigin: '0 0' };
      gsap.set(e, { rotation: nul + uren * perUur, ...o });
      van(e, { rotation: nul + uren * perUur, ...o }, { rotation: nul + stand * perUur, duration: DRAAI, ease: uitloop }, D0 + laat);
      tl.to(e, { rotation: nul, duration: .16, ease: 'back.out(2.2)' }, tik);        // de laatste minuut verspringt, zoals een stationsklok
    });
    draai('rect.uur', UUR, UREN, 30); draai('rect.minuut', MINUUT, UREN, 360);
    // achter de klok telt het jaartal terug, en de lijn loopt mee: 1954 wordt 1944
    const dof = '#3b3a37', [een, negen] = [plek(telraam, 'k1', '1', dof, M.toen, 0), plek(telraam, 'k9', '9', dof, M.toen, 1)], tel = [];
    for (let j = 54; j > 43; j--) tel.push([plek(telraam, 'kt' + j, String(j)[0], dof, M.toen, 2), plek(telraam, 'ke' + j, String(j)[1], dof, M.toen, 3)]);
    weg(tel.slice(1)); tl.fromTo(telraam, { opacity: 0 }, { opacity: 1, duration: .5, ease: 'none' }, D + 1.15);
    tel.forEach((e, i) => { if (!i) return; const q = i < 10 ? D0 + DRAAI * wanneer(uitloop, i / 9.7) : tik; uit(tel[i - 1], q); aan(e, q); });
    rijd(1944, D0, DRAAI + .3, uitloop);
    tl.to([een, negen, ...tel.at(-1)], { color: ZWART[1], duration: .5, ease: 'power1.out' }, tik);
    t = tik + .4; stopt(tik, t + 2.3); zeg(zin(strook, T.toen, ZWART[1]), t, t + 2.4); t += 2.25;

    // --- 5. 1944 en 1945 glijden voorbij. De foto's worden niet geknipt
    const STAP = 1.3, RUST = 3, DOF = .22; let x = 0, half = M.b / 2 + M.ox + M.opzij;
    const glijd = (naar, duur) => { tl.to(strook, { x: -naar, duration: duur, ease: golf }, t); };
    tl.to(lijn, { opacity: .5, duration: .6, ease: 'none' }, t);
    ['F33020', 'F64265', 'F26984'].forEach((n, i) => {
      const [bb, hh] = M.doc[i], vb = Math.min(bb, M.b); x += half + (i ? M.tussen : 0) + vb / 2; half = vb / 2;
      const e = g('d-' + n, `left:${x + M.b / 2 - vb / 2}px;top:${M.docy}px;width:${vb}px;height:${M.onder - M.docy}px;overflow:hidden`, `<img src="${bron}d-${n}.webp" style="position:absolute;left:0;top:0;width:${bb}px;height:${hh}px;max-width:none">`);
      strook.append(e); glijd(x, STAP); gsap.set(e, { opacity: DOF });
      if (i) rijd([1944, 1944.14, 1944.75][i], t, STAP, golf);
      // de foto drijft langzaam door: liggend de hele foto, staand binnen haar lijst, zodat ook een telefoon haar van links tot rechts ziet
      const duur = STAP + RUST + .9, ruim = bb - vb;
      if (M.trek) van(e.firstChild, { x: -.12 * ruim }, { x: -.88 * ruim, duration: duur, ease: 'none' }, t);
      else van(e, { x: 24 }, { x: -24, duration: duur, ease: 'none' }, t);
      // alleen de foto in het midden is helemaal licht: daar moet je kijken
      tl.to(e, { opacity: 1, duration: STAP, ease: golf }, t).to(e, { opacity: DOF, duration: STAP, ease: golf }, t + STAP + RUST - .15);
      zeg(zin(donkerIn, T.oorlog[i], ZWART[1]), t + STAP - .2, t + STAP + RUST); t += STAP + RUST - .15;
    });

    // --- 6. papier: de ruïne, en dan omhoog het station zoals het in 1894 nieuw was. Het zijn drie foto's van dezelfde gevel, precies op elkaar
    const LAATSTE = 1.6, uiteind = x + breed; x = uiteind;
    const [, papIn] = blad(PAPIER[0], strook, `left:${uiteind - M.ox - M.buiten}px;top:${-M.oy}px;width:${breed}px;height:${M.H}px;`); papIn.style.left = `${M.ox + M.buiten}px`;
    const voor = (ouder, id, v = M.klein, naam = id) => { const e = g(id, `width:${PLAAT.b}px;height:${PLAAT.h}px;transform-origin:0 0`, `<img src="${bron}voor-${naam}.webp" width="${PLAAT.b}" height="${PLAAT.h}" style="position:absolute;left:0;top:0;max-width:none">`); e.className = 'plaat'; ouder.append(e); gsap.set(e, { x: v.x, y: v.y, scale: v.s }); return e; };
    const oud = g('oud'), nieuw = g('nieuw', heelDoek), nieuwIn = g('nieuw-in', `left:${M.ox}px;top:${M.oy}px`); oud.className = 'vol'; nieuw.append(nieuwIn); papIn.append(oud, nieuw);
    const grijs = vier(oud, 1945, GRIJS); voor(oud, 'ruine'); vier(nieuwIn, BEGIN, ROOD, 'C-1890'); const plaat94 = voor(nieuwIn, 'gevel94', M.klein, 'nieuw');
    van(lijn, { opacity: .5 }, { opacity: 0, duration: .3, ease: 'none' }, t); glijd(uiteind, LAATSTE); kleed(t, PAPIER, LAATSTE, 'links', t + .4); rijd(1945, t + .3, .5);
    van(lijn, { opacity: 0 }, { opacity: 1, duration: .5, ease: 'none' }, t + LAATSTE - .3); van(grijs, { x: .1 * M.b }, { x: 0, duration: LAATSTE + .25, ease: 'sine.out' }, t);
    t += LAATSTE - .1; zeg(zin(papIn, T.over, PAPIER[1]), t, t + 2.1); t += 2.15;
    // de zachte lijn loopt van de straat naar de torenspits; eronder staat alles er weer, met het jaartal erbij
    const HEEL = 2.4, zoom = 240, voet = M.H - (M.oy + M.zin.y - 30); nieuw.style.setProperty('--lijn', `${voet}px`); weg(nieuw); aan(nieuw, t);
    van(nieuw, { '--lijn': `${voet}px` }, { '--lijn': `${M.H + zoom}px`, duration: HEEL, ease: 'sine.inOut' }, t); tl.to(grijs, { opacity: 0, duration: 1.1, ease: 'none' }, t + .35); rijd(BEGIN, t, HEEL * .85, 'power2.inOut'); t += HEEL; uit(oud, t); stopt(t - .4, t + 2);
    zeg(zin(papIn, T.was, PAPIER[1]), t - .3, t + 1.9); t += 1.95;

    // --- 7. wie het maakte: het portret ernaast. Dan schuift alles door, en staat op dezelfde plek het station van zijn leermeester
    const los = (ouder, n, [x, voet, h], onder, hoogte) => { const m = maten[n], k = h / hoogte(m); return plaatje(ouder, n, `translate(${x}px,${voet}px) scale(${k}) translate(${-m.T[0]}px,${-onder(m)}px)`, [x, voet]); };
    const kop = los(papIn, 'PETERS', M.kop, (m) => m.h, (m) => m.h), amsterdam = los(papIn, 'ACS', M.amsterdam, (m) => m.B[1], (m) => m.B[1] - m.T[1]), PAN = 1.1; weg(kop, amsterdam);
    // staand staat het jaartal boven de gevel: dat blijft dan staan
    if (M.trek) tl.to(plaat94, { x: M.klein.x + M.opzijgevel, duration: .7, ease: 'power2.inOut' }, t - .15); else tl.to(nieuwIn, { x: M.opzijgevel, duration: .7, ease: 'power2.inOut' }, t - .15);
    aan(kop, t); van(kop, { x: .5 * M.b, rotation: 4 }, { x: 0, rotation: 0, duration: .7, ease: 'power3.out' }, t); zeg(zin(papIn, T.maker, PAPIER[1]), t + .45, t + 2.75); t += 2.65;
    const verder = { duration: PAN, ease: 'power2.inOut' }; tl.to(nieuwIn, { x: -breed, ...verder }, t); tl.to(kop, { x: -breed, ...verder }, t);
    aan(amsterdam, t); van(amsterdam, { x: breed }, { x: 0, ...verder }, t); zeg(zin(papIn, T.leraar, PAPIER[1]), t + PAN - .25, t + PAN + 2.6);
    // de lijn is die van het station in Nijmegen: bij Amsterdam Centraal, dat vijf jaar ouder is, gaat hij even weg
    van(lijn, { opacity: 1 }, { opacity: 0, duration: .4, ease: 'none' }, t); t += PAN + 2.6; van(lijn, { opacity: 0 }, { opacity: 1, duration: .35, ease: 'none' }, t - .55);

    // --- 8. weer vooruit, langs een halve eeuw ansichtkaarten. De zin blijft staan
    tl.set(gedaan, { attr: { x2: X(BEGIN) } }, t - .45); const eerst = VOORUIT[0]; rijd(eerst[1], t - .4, .54);
    vorig = donker; zeg(zin(boven, T.lang, 'inherit'), t + .1, t + VOORUIT.reduce((s, v) => s + v[2], 0) - .1);
    VOORUIT.forEach(([n, jaar, tel, grond, toon, inkt, letter, pat], i) => {
      const [e, b] = blad(grond), c = vier(b, jaar, inkt, letter), p = gevel(b, n), na = VOORUIT[i + 1]?.[1] ?? 1940; weg(e); patroon(e, pat, toon);
      val(t, i, .24, [e, b, c, p, [grond, inkt]]); rit(jaar, na, t + tel, RIT(na - jaar), c, (j) => { const x = vier(b, j, inkt, letter); p.before(x); return x; }); t += tel;
    });

    // --- 9. 1940: het laatste jaar dat het er zo stond. Dan het overzicht op de lijn, en de foto groeit naar de plek waar de pagina hem overneemt
    const [slotblad, slotIn] = blad(PAPIER[0]), rode = ['1', '9', '4', '0'].map((c, i) => plek(slotIn, 'r' + i, c, ROOD, M.slot, i)), heel = voor(slotIn, 'heel'), k = M.klein; weg(slotblad);
    kleed(t, PAPIER); aan(slotblad, t); uit(vorig, t);
    van(heel, { x: k.x - .02 * PLAAT.b * k.s, y: k.y - .04 * PLAAT.voet[1] * k.s, scale: k.s * 1.04 }, { x: k.x, y: k.y, scale: k.s, duration: .45, ease: 'power3.out' }, t);
    zeg(zin(slotIn, T.intact, PAPIER[1]), t + .35, t + 2.75); t += 2.6;
    // de liniaal krimpt tot de hele tijd erop past: het oude station in rood, het station van nu in grijs
    const { over } = overzicht(t, 1940, [[BEGIN, HEDEN, 'currentColor', dik * .7, .4], [BEGIN, 1944, ROOD, dik * 1.7], [1954, HEDEN, 'currentColor', dik * 1.7]], STIP.map((j) => [j, j < 1950 ? ROOD : 'inherit']));
    tl.to(punt, { opacity: 0, duration: .4, ease: 'none' }, t + .4);
    [[T.oud, BEGIN, 1944, ROOD], [T.dit, 1954, HEDEN, 'inherit']].forEach(([s, a, b, kleur], i) => { const e = g('naam' + i, `left:${wanneerOp((a + b) / 2, L.heel)}px;top:${-L.fs * .64 - L.naam}px;font-size:${L.naam}px;color:${kleur}`, `<span>${s}</span>`); e.className = 'naam'; over.append(e); tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: .4, ease: 'power1.out' }, t + ZOOM - .15 + i * .35); });
    t += ZOOM + 2.3; tl.to(lijn, { autoAlpha: 0, y: 60, duration: .5, ease: 'power2.in' }, t);
    van(heel, { x: k.x, y: k.y, scale: k.s }, { x: M.voor.x, y: M.voor.y, scale: M.voor.s, duration: 1.5, ease: 'power2.inOut' }, t + .1); t += 1.25;
    zeg(zin(slotIn, T.slot, PAPIER[1], M.regel), t); const eind = t + 3.5; tl.set({}, {}, eind);

    // de jaartallen staan expres achter het gebouw en achter elkaar, en de strook en de lijn steken buiten beeld
    doek.querySelectorAll('.cijfers').forEach((e) => e.setAttribute('data-layout-allow-overlap', ''));
    doek.querySelectorAll('.cijfers, .blad, .print, .plaat, .patroon, #strook > div, #lijn, #lijn *').forEach((e) => { e.setAttribute('data-layout-allow-occlusion', ''); e.setAttribute('data-layout-allow-overflow', ''); });
    // wat de pagina nodig heeft om het laatste beeld zelf op te bouwen en om de randen mee te kleuren
    const cijfer = (e) => ({ t: e.textContent, x: +gsap.getProperty(e, 'x').toFixed(2), y: +gsap.getProperty(e, 'y').toFixed(2) });
    const losse = Object.fromEntries(['3', '9'].map((c, i) => { const e = plek(root, 'x' + c, c, ROOD, M.slot, 2 + i), q = cijfer(e); e.remove(); return [c, q]; }));
    const slot = { W: M.W, H: M.H, ox: M.ox, oy: M.oy, b: M.b, veilig: M.veilig, buiten: M.buiten, duur: +eind.toFixed(3), grond: verloop.map(([q, ...r]) => [+q.toFixed(3), ...r]),
      schaal: +gsap.getProperty(rode[0], 'scale').toFixed(5), cijfers: rode.map(cijfer), los: losse, regel: M.regel, regels: M.regels, foto: M.voor,
      tekst: { slot: T.slot, was: T.was, los: T.los, weer: T.weer, verteld: T.verteld },
      lens: { x: +(M.ox + M.voor.x + PLAAT.b / 2 * M.voor.s).toFixed(1), y: +(M.oy + M.voor.y + PLAAT.midden * M.voor.s).toFixed(1), breed: +(PLAAT.b * M.voor.s).toFixed(1) } };
    return { tl, slot };
  }
  // Wacht op de letters, bouwt de film en geeft hem aan HyperFrames. In data-slot staat wat gegevens.py nodig heeft.
  async function maak(maat, bron) {
    const letters = new Set(['C-nu', 'C-39', 'C-1890', ...TERUG.map((t) => t[6]), ...VOORUIT.map((t) => t[6])]);
    await Promise.all([...letters].map((letter) => document.fonts.load(`400px "${letter}"`, '0123456789')).concat(document.fonts.load('600 80px "Lopend"')));
    const { tl, slot } = bouw(maat, window.MATEN, bron);
    window.__timelines.main = tl;
    document.documentElement.dataset.slot = JSON.stringify(slot);
    await Promise.all([...document.images].map((i) => i.decode().catch(() => {})));
    tl.seek(0);
  }
  return { maak, MAAT };
})();
