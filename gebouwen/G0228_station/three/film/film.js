// De film van het station: van nu terug naar voor de oorlog. Alles is een functie van de tijd (één GSAP-tijdlijn), zodat
// HyperFrames elk beeld precies kan opzoeken. Twee maten uit dezelfde bron: liggend en staand. Zie LEESMIJ.md.
//
// De regie: nooit twee nieuwe dingen tegelijk. Eerst staat het beeld, dan komt de zin, en die staat altijd in het midden. Een zin van
// tien woorden blijft drie en een halve tel staan: dan lees je hem rustig en zie je de foto ook. Er zijn vier bewegingen, en elke
// beweging betekent één ding:
//   de schuif, van links naar rechts    een ouder beeld komt over het vorige: terug in de tijd. De toren staat steeds op dezelfde plek
//   erin                                de camera duikt in de torenklok, en de wijzers draaien terug naar 13.28 uur
//   de strook, van rechts naar links    1944 en 1945 glijden voorbij: de tijd loopt vooruit
//   omhoog                              het station wordt weer heel
window.FILM = (() => {
  // Alle teksten, ook die van het slot, dat de pagina zelf speelt (web/film/speler.js). Een | is waar een telefoon de regel breekt, een / breekt altijd.
  const TEKST = {
    nu: 'Dit is |station Nijmegen.',
    kennen: 'Zo kennen we het nu.',
    vroeger: 'Maar hoe zag /het er vroeger uit?',
    sinds: 'Dit gebouw staat er |pas sinds 1954.',
    toen: '22 februari 1944 |om 13.28 uur',
    oorlog: ['Er vielen bommen op de |stad en op het station.', 'Bijna 800 mensen |kwamen om het leven.', 'Later dat jaar brandde de |rest van het station uit.'],
    over: 'Dit bleef ervan over.',
    was: 'Dit was |station Nijmegen.',
    slot: 'Tot nu toe zag je het |alleen in zwart-wit.',
    los: 'Nu loop je er |voor het eerst |zelf doorheen.',
    weer: 'Loop er |zelf rond.',           // voor wie de film al zag
    // voor wie de film niet kan zien
    verteld: 'Film van bijna een minuut. Dit is station Nijmegen, in 2026. Zo kennen we het nu. Maar hoe zag het er vroeger uit? We gaan terug langs 2013, 1996, 1975 en 1957. Dit gebouw staat er pas sinds 1954. De wijzers van de torenklok draaien terug naar 22 februari 1944 om 13.28 uur. Er vielen bommen op de stad en op het station. Bijna 800 mensen kwamen om het leven. Later dat jaar brandde de rest van het station uit. De ruïne wordt weer het gebouw van voor de oorlog: dit was station Nijmegen. Tot nu toe zag je het alleen in zwart-wit.',
  };
  const g = (id, stijl = '', html = '') => { const e = document.createElement('div'); e.id = id; e.style.cssText = stijl; e.innerHTML = html; return e; };
  // T en B: top en voet van de toren, op elke foto. voor: plaats van de voorgevelplaat (2000 px breed) op het toneel. slot: middens, bovenkant en
  // hoogte van de vier cijfers achter de voorgevel; toen: hetzelfde achter de klok. veilig: het deel van het doek dat in elk venster te zien is.
  // buiten: zo ver naast het doek begint en eindigt een schuif, zodat ook de rand van een heel breed venster meedoet.
  const MAAT = {
    liggend: { W: 2240, H: 1170, ox: 160, oy: 0, veilig: [345, 20, 1895, 1050], b: 1920, h: 1080, buiten: 300, T: [342, 200], B: [342, 785], cijfer: { x: 525, b: 1210, onder: 691, max: 520 }, achter: 770,
      kaart: { y: 540, fs: 128 }, regel: { y: 958, fs: 68 }, regels: 1, voor: { s: 0.96, x: 0, y: -141.6 }, slot: { m: [364, 690, 1106, 1524], top: 46, h: 374 },
      klok: { x: 960, y: 420, r: 300 }, toen: { m: [332, 570, 1364, 1628], top: 262, h: 316 }, doc: [[1270, 850], [1194, 850], [1209, 866]], docy: 74, onder: 924, opzij: 250, tussen: 150, trek: 0 },
    staand: { W: 1080, H: 2200, ox: 0, oy: 140, veilig: [40, 240, 1040, 1885], b: 1080, h: 1920, buiten: 200, T: [292, 600], B: [292, 1312], cijfer: { x: 90, b: 900, onder: 672, max: 470 }, achter: 1290,
      kaart: { y: 900, fs: 108 }, regel: { y: 1530, fs: 82 }, regels: 2, voor: { s: 1.0216, x: -393.3, y: 284.4 }, slot: { m: [150, 392, 641, 902], top: 122, h: 290 },
      klok: { x: 540, y: 980, r: 380 }, toen: { m: [147, 380, 634, 877], top: 366, h: 290 }, doc: [[1435, 960], [1348, 960], [1286, 921]], docy: 480, onder: 1441, opzij: 40, tussen: 80, trek: 1 },
  };
  // De plaat van de voorgevel (voorgevel.py) en het midden van de foto erop (RAN GN8177, 3972 x 2688). Daarmee zet de kijker zijn
  // camera precies achter de foto; waar de fotograaf stond, staat in camera.json.
  const PLAAT = { b: 2000, h: 1354, midden: 2000 * 2688 / 3972 / 2 };
  // foto, jaartal, kleur van de grond en de cijfers, letter van de cijfers: elke tijd zijn eigen letter
  const TOREN = [
    ['C2026-3', '2026', '#ffc917', '#0a2f86', 'C-nu'],
    ['C2013', '2013', '#ef5a32', '#fff3df', 'C-2000'],
    ['F24321', '1996', '#25306b', '#f58a2c', 'C-90'],
    ['HUA150572', '1975', '#e07a26', '#4a1d0e', 'C-70'],
    ['HUA150569', '1957', '#dcb7a6', '#5e2a2a', 'C-60'],
    ['HUA150563', '1954', '#c3d0d2', '#a83a2a', 'C-50'],
  ];
  const VRAAG = ['#0b3a94', '#ffc917'], ZWART = ['#0b0b0b', '#f3f1ea'], PAPIER = ['#d6d5d0', '#2c3338'], ROOD = '#b4412c', GRIJS = '#b9b7ae';
  // De torenklok op de foto van 1954 (HUA 150563): midden en straal van de ring, in beeldpunten van de uitsnede. Hij hangt daar recht van voren.
  const KLOK = { foto: 'HUA150563', x: 402.5, y: 194.5, r: 31 };
  // 13.28 uur in graden. De wijzers draaien drie en een half uur terug, elk op zijn eigen snelheid.
  const UUR = 44, MINUUT = 168, UREN = 3.4667;

  // 0 → 1: snel op gang, en dan steeds langzamer tot stilstand
  const uitloop = (p) => { const a = .26, n = 1.9, tot = a / 2 + (1 - a) / (n + 1); return (p < a ? p * p / (2 * a) : a / 2 + (1 - a) / (n + 1) * (1 - Math.pow((1 - p) / (1 - a), n + 1))) / tot; };
  const wanneer = (e, y) => { let a = 0, b = 1; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; if (e(m) < y) a = m; else b = m; } return a; };
  const golf = (p) => (1 - Math.cos(Math.PI * p)) / 2;        // 'sine.inOut': de schuif, de strook en de duik, en in speler.js de randen

  function bouw(maat, maten, bron) {
    const M = MAAT[maat], T = TEKST, doek = document.getElementById('root'), tl = gsap.timeline({ paused: true });
    // het doek is ruimer dan het toneel: zo blijft op een lange telefoon of in een breed venster alles in beeld
    doek.style.width = M.W + 'px'; doek.style.height = M.H + 'px';
    const root = g('toneel', `left:${M.ox}px;top:${M.oy}px;width:${M.b}px;height:${M.h}px`); doek.append(root);
    const heelDoek = `left:${-M.ox}px;top:${-M.oy}px;width:${M.W}px;height:${M.H}px;`, H = M.B[1] - M.T[1], breed = M.W + 2 * M.buiten;
    const aan = (e, t) => tl.set(e, { autoAlpha: 1 }, t), uit = (e, t) => tl.set(e, { autoAlpha: 0 }, t), weg = (...e) => gsap.set(e, { autoAlpha: 0 });
    const verloop = [];                   // [tijd, grond, inkt, duur, hoe]: daarmee kleurt de pagina de randen mee

    // --- bouwstenen
    let nr = 0;
    // een blad: een gekleurd vlak over het hele doek, met daarbinnen de maten van het toneel
    const blad = (kleur, ouder = root, plek = heelDoek) => {
      const e = g('blad' + ++nr, plek + `background:${kleur}`), b = g(`blad${nr}-in`, `left:${M.ox}px;top:${M.oy}px;width:${M.b}px;height:${M.h}px`);
      e.className = 'blad'; e.append(b); ouder.append(e); return [e, b];
    };
    // een zin: de woorden komen na elkaar op, in leesvolgorde
    const zin = (ouder, s, kleur, { y, fs } = M.regel, midden = false) => {
      const e = g('zin' + ++nr, `top:${y}px;font-size:${fs}px;color:${kleur}`); e.className = midden ? 'zin kaart' : 'zin';
      e.innerHTML = s.split(M.regels > 1 ? /[|/]/ : '/').map((r) => `<div>${r.replaceAll('|', '').trim().split(' ').map((x) => `<span>${x}</span>`).join(' ')}</div>`).join('');
      ouder.append(e); return e;
    };
    const zeg = (e, van, tot, fs = M.regel.fs) => {
      tl.fromTo(e.querySelectorAll('span'), { autoAlpha: 0, y: .22 * fs }, { autoAlpha: 1, y: 0, duration: .5, ease: 'power2.out', stagger: .07 }, van);
      if (tot) tl.to(e, { autoAlpha: 0, duration: .3, ease: 'power1.in' }, tot - .3);
    };
    // cijfers op dezelfde breedte en dezelfde onderkant, wat de letter ook is
    const meet = document.createElement('canvas').getContext('2d');
    const cijfers = (ouder, s, letter, kleur) => {
      const e = g('jaar' + s, `font-family:"${letter}";color:${kleur};font-size:400px`, s), V = M.cijfer; e.className = 'cijfers'; ouder.append(e);
      meet.font = `400px "${letter}"`; const q = meet.measureText(s), br = q.actualBoundingBoxLeft + q.actualBoundingBoxRight, ho = q.actualBoundingBoxAscent + q.actualBoundingBoxDescent;
      const k = Math.min(V.b / br, V.max / ho), fa = q.fontBoundingBoxAscent, fd = q.fontBoundingBoxDescent, basis = (400 - (fa + fd)) / 2 + fa;       // grondlijn binnen een regel van 400 px hoog
      gsap.set(e, { x: V.x + (V.b - br * k) / 2 + q.actualBoundingBoxLeft * k, y: V.onder - (basis + q.actualBoundingBoxDescent) * k, scale: k }); return e;
    };
    // vier losse cijfers op vaste plekken: achter de klok en achter de voorgevel
    const plek = (ouder, id, tek, kleur, { m, top, h }, i) => {
      meet.font = '400px "C-39"'; const nul = meet.measureText('0'), k = h / (nul.actualBoundingBoxAscent + nul.actualBoundingBoxDescent);
      const q = meet.measureText(tek), fa = q.fontBoundingBoxAscent, fd = q.fontBoundingBoxDescent, basis = (400 - (fa + fd)) / 2 + fa;
      const e = g(id, `font-family:"C-39";font-size:400px;color:${kleur}`, tek); e.className = 'cijfers'; ouder.append(e);
      gsap.set(e, { x: m[i] - (q.actualBoundingBoxRight - q.actualBoundingBoxLeft) / 2 * k, y: top + h - (basis + nul.actualBoundingBoxDescent) * k, scale: k }); return e;
    };
    // een uitgeknipte foto, met de toren op zijn vaste plek
    const naarToneel = (n) => { const m = maten[n], k = H / Math.hypot(m.B[0] - m.T[0], m.B[1] - m.T[1]), a = Math.atan2(m.B[0] - m.T[0], m.B[1] - m.T[1]);
      return { m, k, a, op: (x, y) => { const dx = (x - m.T[0]) * k, dy = (y - m.T[1]) * k; return [M.T[0] + dx * Math.cos(a) - dy * Math.sin(a), M.T[1] + dx * Math.sin(a) + dy * Math.cos(a)]; } }; };
    const print = (ouder, n) => {
      const { m, k, a } = naarToneel(n), e = g('p-' + n); e.className = 'print vol';
      e.innerHTML = `<img src="${bron}${n}.webp" width="${m.w}" height="${m.h}" style="transform:translate(${M.T[0]}px,${M.T[1]}px) rotate(${a}rad) scale(${k}) translate(${-m.T[0]}px,${-m.T[1]}px)">`;
      ouder.append(e); return e;
    };
    // de schuif: een lijn loopt van links naar rechts, en links ervan ligt het oudere beeld. Zo verandert eerst de toren, dan cijfer voor cijfer het jaar
    const schuif = (e, t, duur, vorig, grond, inkt) => {
      const rand = g('rand' + ++nr, `left:${-M.ox}px;top:${-M.oy}px;height:${M.H}px`); rand.className = 'rand'; e.before(rand); weg(rand, e);
      const o = { duration: duur, ease: golf, immediateRender: false };
      aan([rand, e], t); tl.fromTo(e, { clipPath: `inset(0px ${M.W + M.buiten}px 0px 0px)` }, { clipPath: `inset(0px ${-M.buiten}px 0px 0px)`, ...o }, t);
      tl.fromTo(rand, { x: -M.buiten }, { x: M.W + M.buiten, ...o }, t); uit([rand, vorig], t + duur); verloop.push([t, grond, inkt, duur, 'rechts']);
    };

    // --- 1. nu: eerst alleen de zin, midden in beeld. Dan komt het station op, en daarachter het jaartal
    const [nu, nuIn] = blad(TOREN[0][2]), titel = zin(nuIn, T.nu, TOREN[0][3], M.kaart, true);
    const lijst = g('achter', `left:${-M.ox}px;top:${-M.oy}px;width:${M.W}px;height:${M.oy + M.achter}px;overflow:hidden`), lijstIn = g('achter-in', `left:${M.ox}px;top:${M.oy}px`); lijst.append(lijstIn); nuIn.append(lijst);
    const jaar0 = cijfers(lijstIn, TOREN[0][1], TOREN[0][4], TOREN[0][3]), foto0 = print(nuIn, TOREN[0][0]); weg(foto0, jaar0);
    verloop.push([0, TOREN[0][2], TOREN[0][3], 0, '']);
    tl.to(titel.querySelectorAll('span'), { autoAlpha: 0, y: -.22 * M.kaart.fs, duration: .4, ease: 'power2.in', stagger: .05 }, 1.7);
    aan(foto0, 2.0); tl.fromTo(foto0, { y: M.H + M.oy - M.T[1] }, { y: 0, duration: 1.25, ease: 'power3.out', immediateRender: false }, 2.0);
    const y0 = gsap.getProperty(jaar0, 'y'); aan(jaar0, 2.7); tl.fromTo(jaar0, { y: y0 + M.achter - M.cijfer.onder + M.cijfer.max }, { y: y0, duration: 1.1, ease: 'power3.out', immediateRender: false }, 2.7);
    zeg(zin(nuIn, T.kennen, TOREN[0][3]), 3.75);

    // --- 2. de vraag
    let t = 5.7;
    const SCHUIF = 1.25, MAATSLAG = 2;
    const [vraag, vraagIn] = blad(VRAAG[0]); zin(vraagIn, T.vroeger, VRAAG[1], M.kaart, true); schuif(vraag, t, SCHUIF, nu, ...VRAAG); t += 2.7;

    // --- 3. terug in de tijd, op een vaste maat
    let vorig = vraag, laatst;
    for (const [n, jaar, k0, k1, letter] of TOREN.slice(1)) {
      const [e, b] = blad(k0), c = cijfers(b, jaar, letter, k1), p = print(b, n); schuif(e, t, SCHUIF, vorig, k0, k1); vorig = e; laatst = { e, b, c, p, k1 }; t += MAATSLAG;
    }
    t += SCHUIF - MAATSLAG + .1; zeg(zin(laatst.b, T.sinds, laatst.k1), t, t + 2.7); t += 2.6;

    // --- 4. de torenklok in, en de wijzers terug
    const [donker, donkerIn] = blad('none'), zwart = g('zwart', heelDoek + `background:${ZWART[0]}`), strook = g('strook'); donkerIn.append(zwart, strook); weg(donker);
    const V = naarToneel(KLOK.foto), P = V.op(KLOK.x, KLOK.y), r0 = KLOK.r * V.k, K = M.klok, S = K.r / r0, DUIK = 1.7, D = t;
    const wijzer = (id, lang, staart, dik) => `<g id="${id}">${[...Array(9)].map((_, i) => `<rect class="${id}" x="${-dik / 2}" y="${-lang}" width="${dik}" height="${lang + staart}" fill="${ZWART[1]}" ${i ? `opacity="${(.26 * (1 - i / 9)).toFixed(3)}"` : `stroke="${ZWART[0]}" stroke-width="3" paint-order="stroke"`}/>`).reverse().join('')}</g>`;
    const klokje = g('klok', `left:${P[0]}px;top:${P[1]}px`, `<svg width="1" height="1" style="transform:scale(${r0 / 100})"><path fill="#c9c6bc" fill-rule="evenodd" d="M0-100a100 100 0 1 1-.01 0zM0-62a62 62 0 1 0 .01 0z"/>${[...Array(12)].map((_, i) => `<circle r="6.6" cx="${(83 * Math.sin(i * Math.PI / 6)).toFixed(2)}" cy="${(-83 * Math.cos(i * Math.PI / 6)).toFixed(2)}" fill="${ZWART[0]}"/>`).join('')}${wijzer('uur', 54, 15, 11)}${wijzer('minuut', 90, 20, 7)}<circle r="7.5" fill="${ZWART[1]}"/></svg>`);
    const jaren = g('jaren'), schaal = (e) => { const a = g('verschuif' + ++nr), b = g('schaal' + nr, `transform-origin:${P[0]}px ${P[1]}px`); a.className = b.className = 'vol'; e.before(a); a.append(b); b.append(e); return [a, b]; };
    strook.append(jaren, klokje);
    const [va, vb] = schaal(laatst.p), [ka, kb] = schaal(klokje), diep = (p) => (Math.pow(S, golf(p)) - 1) / (S - 1);
    tl.fromTo([va, ka], { x: 0, y: 0 }, { x: K.x - P[0], y: K.y - P[1], duration: DUIK * .85, ease: golf, immediateRender: false }, D);
    tl.fromTo([vb, kb], { scale: 1 }, { scale: S, duration: DUIK, ease: diep, immediateRender: false }, D);
    tl.to(laatst.c, { autoAlpha: 0, duration: .5, ease: 'power1.inOut' }, D);
    aan(donker, D); gsap.set([zwart, klokje], { opacity: 0 });
    tl.fromTo(klokje, { opacity: 0 }, { opacity: 1, duration: .4, ease: 'none', immediateRender: false }, D + .62);
    tl.fromTo(zwart, { opacity: 0 }, { opacity: 1, duration: .8, ease: golf, immediateRender: false }, D + .5); verloop.push([D + .5, ...ZWART, .8, 'over']); uit(laatst.e, D + 1.35);
    // elke wijzer sleept een waaier van zichzelf mee: dezelfde beweging, telkens iets later. Zo is snel draaien vloeiend en stilstaan scherp
    const DRAAI = 4, D0 = D + .75, D1 = D0 + DRAAI, tik = D1 + .32, stand = 1 / 60, draai = (kies, nul, uren, perUur) => klokje.querySelectorAll(kies).forEach((e, i, alle) => {
      const laat = (alle.length - 1 - i) * .0034, o = { svgOrigin: '0 0' };
      gsap.set(e, { rotation: nul + uren * perUur, ...o });
      tl.fromTo(e, { rotation: nul + uren * perUur, ...o }, { rotation: nul + stand * perUur, duration: DRAAI, ease: uitloop, immediateRender: false }, D0 + laat);
      tl.to(e, { rotation: nul, duration: .16, ease: 'back.out(2.2)' }, tik);        // de laatste minuut verspringt, zoals een stationsklok
    });
    draai('rect.uur', UUR, UREN, 30); draai('rect.minuut', MINUUT, UREN, 360);
    // achter de klok telt het jaartal terug: 1954 wordt 1944
    const dof = '#3b3a37', [een, negen] = [plek(jaren, 'k1', '1', dof, M.toen, 0), plek(jaren, 'k9', '9', dof, M.toen, 1)], tel = [];
    for (let j = 54; j > 43; j--) tel.push([plek(jaren, 'kt' + j, String(j)[0], dof, M.toen, 2), plek(jaren, 'ke' + j, String(j)[1], dof, M.toen, 3)]);
    weg(tel.slice(1)); tl.fromTo(jaren, { opacity: 0 }, { opacity: 1, duration: .5, ease: 'none' }, D + 1.2);
    tel.forEach((e, i) => { if (!i) return; const q = i < 10 ? D0 + DRAAI * wanneer(uitloop, i / 9.7) : tik; uit(tel[i - 1], q); aan(e, q); });
    tl.to([een, negen, ...tel.at(-1)], { color: ZWART[1], duration: .5, ease: 'power1.out' }, tik);
    t = tik + .45; const toen = zin(strook, T.toen, ZWART[1]); zeg(toen, t, t + 2.6); t += 2.45;

    // --- 5. 1944 en 1945 glijden voorbij. De foto's worden niet geknipt
    const STAP = 1.35, DOF = .22; let x = 0, half = M.b / 2 + M.ox + M.opzij;
    const glijd = (naar, duur) => { tl.to(strook, { x: -naar, duration: duur, ease: golf }, t); };
    ['F33020', 'F64265', 'F26984'].forEach((n, i) => {
      const [bb, hh] = M.doc[i], vb = Math.min(bb, M.b); x += half + (i ? M.tussen : 0) + vb / 2; half = vb / 2;
      const e = g('d-' + n, `left:${x + M.b / 2 - vb / 2}px;top:${M.docy}px;width:${vb}px;height:${M.onder - M.docy}px;overflow:hidden`, `<img src="${bron}d-${n}.webp" style="position:absolute;left:0;top:0;width:${bb}px;height:${hh}px;max-width:none">`);
      strook.append(e); glijd(x, STAP); gsap.set(e, { opacity: DOF });
      // de foto drijft langzaam door: liggend de hele foto, staand binnen haar lijst, zodat ook een telefoon haar van links tot rechts ziet
      const rust = 3.3, van = t, duur = STAP + rust + .9, ruim = bb - vb;
      if (M.trek) tl.fromTo(e.firstChild, { x: -.12 * ruim }, { x: -.88 * ruim, duration: duur, ease: 'none', immediateRender: false }, van);
      else tl.fromTo(e, { x: 26 }, { x: -26, duration: duur, ease: 'none', immediateRender: false }, van);
      // alleen de foto in het midden is helemaal licht: daar moet je kijken
      tl.to(e, { opacity: 1, duration: STAP, ease: golf }, t).to(e, { opacity: DOF, duration: STAP, ease: golf }, t + STAP + rust - .15);
      zeg(zin(donkerIn, T.oorlog[i], ZWART[1]), t + STAP - .15, t + STAP + rust); t += STAP + rust - .15;
    });

    // --- 6. papier: de ruïne, en dan omhoog weer heel
    const P0 = t, LAATSTE = 1.7, uiteind = x + breed; x = uiteind;
    const [pap, papIn] = blad(PAPIER[0], strook, `left:${uiteind - M.ox - M.buiten}px;top:${-M.oy}px;width:${breed}px;height:${M.H}px;`); papIn.style.left = `${M.ox + M.buiten}px`;
    glijd(uiteind, LAATSTE); verloop.push([P0, ...PAPIER, LAATSTE, 'links']);
    const VT = `translate(${M.voor.x}px,${M.voor.y}px) scale(${M.voor.s})`, voor = (ouder, id) => { const e = g(id, `width:${PLAAT.b}px;height:${PLAAT.h}px;transform:${VT};transform-origin:0 0`, `<img src="${bron}voor-${id}.webp" width="${PLAAT.b}" height="${PLAAT.h}" style="position:absolute;left:0;top:0;max-width:none">`); ouder.append(e); return e; };
    const oud = g('oud'), nieuw = g('nieuw', heelDoek), nieuwIn = g('nieuw-in', `left:${M.ox}px;top:${M.oy}px`); oud.className = 'vol'; nieuw.append(nieuwIn); papIn.append(oud, nieuw);
    const grijs = g('grijs'); oud.append(grijs); ['1', '9', '4', '5'].forEach((c, i) => plek(grijs, 'g' + i, c, GRIJS, M.slot, i)); voor(oud, 'ruine');
    const rode = ['1', '9', '4', '0'].map((c, i) => plek(nieuwIn, 'r' + i, c, ROOD, M.slot, i)); voor(nieuwIn, 'heel');
    tl.fromTo(grijs, { x: .1 * M.b }, { x: 0, duration: LAATSTE + .25, ease: 'sine.out', immediateRender: false }, P0);
    t += LAATSTE; zeg(zin(papIn, T.over, PAPIER[1]), t, t + 2.15); t += 2.2;
    // de zachte lijn loopt van de straat naar de torenspits; eronder is alles weer heel, met het jaartal erbij
    const HEEL = 2.9, zoom = 240, voet = M.H - (M.oy + M.onder + 40); nieuw.style.setProperty('--lijn', `${voet}px`); weg(nieuw); aan(nieuw, t);
    tl.fromTo(nieuw, { '--lijn': `${voet}px` }, { '--lijn': `${M.H + zoom}px`, duration: HEEL, ease: 'sine.inOut', immediateRender: false }, t); t += HEEL; uit(oud, t);
    zeg(zin(papIn, T.was, PAPIER[1]), t - .25, t + 1.95); t += 2;
    zeg(zin(papIn, T.slot, PAPIER[1]), t); const eind = t + 3.4; tl.set({}, {}, eind);

    // de jaartallen staan expres achter het gebouw, en de strook steekt buiten beeld
    root.querySelectorAll('.cijfers, .blad, .print, #strook > div').forEach((e) => { e.setAttribute('data-layout-allow-occlusion', ''); e.setAttribute('data-layout-allow-overflow', ''); });
    // wat de pagina nodig heeft om het laatste beeld zelf op te bouwen en om de randen mee te kleuren
    const cijfer = (e) => ({ t: e.textContent, x: +gsap.getProperty(e, 'x').toFixed(2), y: +gsap.getProperty(e, 'y').toFixed(2) });
    const los = Object.fromEntries(['3', '9'].map((c, i) => { const e = plek(root, 'x' + c, c, ROOD, M.slot, 2 + i), q = cijfer(e); e.remove(); return [c, q]; }));
    const slot = { W: M.W, H: M.H, ox: M.ox, oy: M.oy, b: M.b, veilig: M.veilig, buiten: M.buiten, duur: +eind.toFixed(3), grond: verloop.map(([q, ...r]) => [+q.toFixed(3), ...r]),
      schaal: +gsap.getProperty(rode[0], 'scale').toFixed(5), cijfers: rode.map(cijfer), los, regel: M.regel, regels: M.regels, foto: M.voor,
      tekst: { slot: T.slot, was: T.was, los: T.los, weer: T.weer, verteld: T.verteld },
      lens: { x: +(M.ox + M.voor.x + PLAAT.b / 2 * M.voor.s).toFixed(1), y: +(M.oy + M.voor.y + PLAAT.midden * M.voor.s).toFixed(1), breed: +(PLAAT.b * M.voor.s).toFixed(1) } };
    return { tl, slot };
  }
  // Wacht op de letters, bouwt de film en geeft hem aan HyperFrames. In data-slot staat wat gegevens.py nodig heeft.
  async function maak(maat, bron) {
    await Promise.all([...TOREN.map((t) => t[4]), 'C-39'].map((letter) => document.fonts.load(`400px "${letter}"`, '0123456789.')).concat(document.fonts.load('600 80px "Lopend"')));
    const { tl, slot } = bouw(maat, window.MATEN, bron);
    window.__timelines.main = tl;
    document.documentElement.dataset.slot = JSON.stringify(slot);
    await Promise.all([...document.images].map((i) => i.decode().catch(() => {})));
    tl.seek(0);
  }
  return { maak, MAAT };
})();
