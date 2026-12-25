// De film van het station: van nu terug naar 1939. Alles is een functie van de tijd (één GSAP-tijdlijn), zodat
// HyperFrames elk beeld precies kan opzoeken. Twee maten uit dezelfde bron: liggend en staand. Zie LEESMIJ.md.
window.FILM = (() => {
  // Alle teksten, ook die van het slot, dat de pagina zelf speelt (web/film/speler.js). Een | is waar een telefoon de regel breekt.
  const TEKST = {
    nu: 'Dit is |station Nijmegen.',
    verbouwd: 'Het werd |vaak verbouwd.',
    gebouwd: 'Het gebouw |is van 1954.',
    voor: 'En daarvoor?',
    tijd: '13.28',
    datum: '22 februari |1944',
    oorlog: ['Bommen vallen |op Nijmegen.', 'Bijna 800 |mensen sterven.', 'Later dat jaar |brandt de rest uit.'],
    over: 'Dit bleef over.',
    slot: 'Dit was |station Nijmegen.',
    los: 'Loop er |zelf rond.',
    // voor wie de film niet kan zien
    verteld: 'Film van een halve minuut. Dit is station Nijmegen, in 2026. Het werd vaak verbouwd. Het gebouw is van 1954. En daarvoor? Op 22 februari 1944, om 13.28 uur, vallen er bommen op Nijmegen. Bijna 800 mensen sterven. Later dat jaar brandt de rest van het station uit. De ruïne wordt stuk voor stuk weer het gebouw van voor de oorlog: dit was station Nijmegen.',
  };
  const g = (id, stijl = '', html = '') => { const e = document.createElement('div'); e.id = id; e.style.cssText = stijl; e.innerHTML = html; return e; };
  // Eén rasterlijn (x = 355 liggend, 90 staand) voor toren, tekst, documenten en de hoek van de voorgevel.
  // voor: plaats van de voorgevelplaat (2000 px breed) op het toneel; cijfers van het slot: middens, bovenkant, hoogte. Die blijven binnen
  // veilig (het deel van het doek dat in elk venster te zien is), anders valt op een tablet de 1 van 1940 weg.
  const MAAT = {
    liggend: { W: 2240, H: 1170, ox: 160, oy: 0, veilig: [460, 20, 2010, 1062], b: 1920, h: 1080, T: [437, 215], B: [437, 800], cijfer: { x: 620, b: 1210, onder: 706, max: 520 }, regel: { x: 355, y: 964, fs: 76 }, regels: 1,
      voor: { s: 0.96, x: 0, y: -141.6 }, slot: { m: [416, 688, 1106, 1524], top: 46, h: 374 }, tijd: { x: 700, b: 1130, onder: 700 }, datum: { x: 688, y: 756, fs: 132 }, uur: 330, min: 545,
      doc: [[355, 95, 1270, 850], [355, 95, 1194, 850], [243, 95, 1209, 866]], onder: 945 },
    staand: { W: 1080, H: 2200, ox: 0, oy: 140, veilig: [40, 240, 1040, 1885], b: 1080, h: 1920, T: [292, 600], B: [292, 1312], cijfer: { x: 90, b: 900, onder: 672, max: 470 }, regel: { x: 90, y: 1532, fs: 95 }, regels: 2,
      voor: { s: 1.0216, x: -393.3, y: 284.4 }, slot: { m: [150, 392, 641, 902], top: 122, h: 290 }, tijd: { x: 90, b: 900, onder: 420 }, datum: { fs: 150, y: 1350 }, uur: 330, min: 545,
      doc: [[0, 480, 1435, 960, -150], [0, 480, 1348, 960, -130], [-88, 480, 1286, 921, 0]], onder: 1441 },
  };
  // De plaat van de voorgevel (voorgevel.py) en het midden van de foto erop (RAN GN8177, 3972 x 2688). Daarmee zet de kijker zijn
  // camera precies achter de foto; waar de fotograaf stond, staat in camera.json.
  const PLAAT = { b: 2000, h: 1354, midden: 2000 * 2688 / 3972 / 2 };
  // foto, jaartal, duur in seconden, kleur van de grond, de wijzers en de cijfers, letter van de cijfers
  const TOREN = [
    ['C2026-3', '2026', 3.10, '#ffc917', '#f7b600', '#0a2f86', 'C-nu'],
    ['C2025-3', '2025', 0.62, '#0b3a94', '#0a3080', '#ffc917', 'C-nu'],
    ['C2019-1', '2019', 0.54, '#f4efe6', '#e6dfd2', '#e2371f', 'C-nu'],
    ['C2013', '2013', 0.48, '#ef5a32', '#e24a22', '#fff3df', 'C-2000'],
    ['C2008', '2008', 0.44, '#9fd0e6', '#8cc3dc', '#0f3a5f', 'C-2000'],
    ['C2006', '2006', 0.44, '#f2d9b0', '#e9caa0', '#b3261e', 'C-2000'],
    ['DF5053', '2004', 0.42, '#1f8a83', '#187a74', '#fbe9c6', 'C-2000'],
    ['F24321', '1996', 0.56, '#25306b', '#1d2759', '#f58a2c', 'C-90'],
    ['KN14358-9', '1986', 0.44, '#f3b61f', '#e5a610', '#1c1b1a', 'C-80'],
    ['ZN34628-B', '1983', 0.42, '#d8cdb8', '#c9bda6', '#c4431d', 'C-80'],
    ['KN13406-30', '1981', 0.42, '#7c8646', '#6f793c', '#f5ead0', 'C-80'],
    ['HUA150572', '1975', 0.52, '#e07a26', '#d16a17', '#4a1d0e', 'C-70'],
    ['HUA150570', '1970', 0.44, '#8b5a35', '#7d4e2b', '#f3cf8c', 'C-70'],
    ['F33209', '1960', 0.46, '#b9cdbb', '#a8bfab', '#28483d', 'C-60'],
    ['HUA150569', '1957', 0.50, '#dcb7a6', '#cfa592', '#5e2a2a', 'C-60'],
    ['HUA150563', '1954', 2.60, '#c3d0d2', '#b3c3c6', '#a83a2a', 'C-50'],
    ['HUA156779', '1953', 0.80, '#cbc5b6', '#bcb5a4', '#3b3a36', 'C-bouw'],
    ['HUA160623', '1950', 1.40, '#b9b4a6', '#a9a495', '#2c2b28', 'C-bouw'],
  ];
  function bouw(maat, maten, bron) {
    const M = MAAT[maat], T = TEKST, doek = document.getElementById('root'), tl = gsap.timeline({ paused: true });
    // het doek is ruimer dan het toneel: zo blijft op een lange telefoon of in een breed venster alles in beeld
    doek.style.width = M.W + 'px'; doek.style.height = M.H + 'px';
    const root = g('toneel', `left:${M.ox}px;top:${M.oy}px;width:${M.b}px;height:${M.h}px`); doek.append(root);
    const heelDoek = `left:${-M.ox}px;top:${-M.oy}px;width:${M.W}px;height:${M.H}px;`;
    const H = M.B[1] - M.T[1], klok = [M.T[0], M.T[1] + 0.143 * H];
    const grond = g('grond', heelDoek); grond.className = 'vlak'; root.append(grond);
    // wijzers van papier, draaiend om de torenklok
    const R = 2600, wig = (r, w0, w1, st) => `<polygon points="${-w0},${st} ${w0},${st} ${w1},${-r} ${-w1},${-r}"/>`;
    const w = g('wijzers', '', `<svg width="${M.b}" height="${M.h}" style="position:absolute;left:0;top:0;overflow:visible"><g transform="translate(${klok[0]} ${klok[1]})"><circle r="46"/><g id="uur">${wig(R, 40, 520, 90)}</g><g id="minuut">${wig(R, 22, 210, 90)}</g></g></svg>`); w.className = 'vol'; root.append(w);
    let t = 0; const beats = [];
    for (const [n, jaar, duur, k0, k1, k2, letter] of TOREN) {
      const c = g('c-' + jaar + n, `font-family:"${letter}";color:${k2};font-size:400px`, jaar); c.className = 'cijfers'; root.append(c);
      const m = maten[n], s = H / Math.hypot(m.B[0] - m.T[0], m.B[1] - m.T[1]), a = Math.atan2(m.B[0] - m.T[0], m.B[1] - m.T[1]) * 180 / Math.PI;
      const p = g('p-' + n, `transform-origin:${M.B[0]}px ${M.B[1]}px`); p.className = 'print vol';
      p.innerHTML = `<img src="${bron}${n}.webp" width="${m.w}" height="${m.h}" style="transform:translate(${M.T[0]}px,${M.T[1]}px) rotate(${a}deg) scale(${s}) translate(${-m.T[0]}px,${-m.T[1]}px)">`;
      root.append(p); beats.push({ n, jaar, t, duur, k0, k1, k2, c, p }); t += duur;
    }
    // cijfers op dezelfde breedte en dezelfde onderkant, wat de letter ook is
    const meet = document.createElement('canvas').getContext('2d');
    for (const b of beats) {
      meet.font = `400px ${getComputedStyle(b.c).fontFamily}`; const q = meet.measureText(b.jaar);
      const br = q.actualBoundingBoxLeft + q.actualBoundingBoxRight, ho = q.actualBoundingBoxAscent + q.actualBoundingBoxDescent;
      const s = Math.min(M.cijfer.b / br, M.cijfer.max / ho), fa = q.fontBoundingBoxAscent, fd = q.fontBoundingBoxDescent;
      const basis = (400 - (fa + fd)) / 2 + fa;            // grondlijn binnen een regel van 400 px hoog
      b.cx = M.cijfer.x + (M.cijfer.b - br * s) / 2 + q.actualBoundingBoxLeft * s; b.cy = M.cijfer.onder - (basis + q.actualBoundingBoxDescent) * s;
      gsap.set(b.c, { x: b.cx, y: b.cy, scale: s, autoAlpha: 0 }); gsap.set(b.p, { autoAlpha: 0 });
    }
    beats.forEach((b, i) => {
      if (!i) { gsap.set(grond, { backgroundColor: b.k0 }); gsap.set(w, { color: b.k1 }); gsap.set([b.c, b.p], { autoAlpha: 1 }); }   // beeld 0 is nooit leeg
      else tl.set(grond, { backgroundColor: b.k0 }, b.t).set(w, { color: b.k1 }, b.t).set([b.c, b.p], { autoAlpha: 1 }, b.t);
      if (i) {
        tl.fromTo(b.p, { rotation: i % 2 ? -1.3 : 1.1, scale: 1.035 }, { rotation: 0, scale: 1, duration: .17, ease: 'power3.out' }, b.t);
        tl.fromTo(b.c, { y: b.cy + 46 }, { y: b.cy, duration: .2, ease: 'power3.out' }, b.t);
      }
      if (i < beats.length - 1) tl.set([b.c, b.p], { autoAlpha: 0 }, b.t + b.duur);
    });
    w.querySelector('svg').style.fill = 'currentColor';
    const op = (jaar) => beats.find((x) => x.jaar === jaar), zwart = t;

    // tekst: één vaste plek, schuift per woord achter een snijlijn omhoog en staat dan stil
    const tekst = (s, van, tot, kleur, o = {}) => {
      const e = g('t' + Math.round(van * 100), `left:${o.x ?? M.regel.x}px;top:${o.y ?? M.regel.y}px;font-size:${o.fs ?? M.regel.fs}px;color:${kleur}`); e.className = 'regel';
      e.innerHTML = (M.regels > 1 ? s.split('|') : [s.replaceAll('|', '')]).map((r) => `<div class="rij">${r.trim().split(' ').map((x) => `<span class="hok"><span class="w">${x}</span></span>`).join(' ')}</div>`).join('');
      root.append(e); gsap.set(e, { autoAlpha: 0 }); tl.set(e, { autoAlpha: 1 }, van);
      if (!o.direct) tl.fromTo(e.querySelectorAll('.w'), { yPercent: 112 }, { yPercent: 0, duration: .34, ease: 'power3.out', stagger: .05 }, van);
      if (tot != null) tl.set(e, { autoAlpha: 0 }, tot);
      return e;
    };
    const kleurmee = (e, van, tot) => { for (const b of beats) if (b.t >= van - .01 && b.t < tot) tl.set(e, { color: b.k2 }, b.t); };
    tekst(T.nu, .30, beats[1].t, beats[0].k2);
    kleurmee(tekst(T.verbouwd, op('2019').t, op('1954').t, op('2019').k2), op('2019').t, op('1954').t);
    tekst(T.gebouwd, op('1954').t + .12, op('1953').t, op('1954').k2);
    kleurmee(tekst(T.voor, op('1953').t, zwart, op('1953').k2), op('1953').t, zwart);

    // de wijzers draaien terug, rusten even bij 1954 en slaan dan stil op 13.28 uur
    const uur = '#uur', min = '#minuut', U = 44, V = 168, t54 = op('1954').t, draai = (van, tot, n0, n1, ease) => {
      tl.fromTo(min, { rotation: V + 360 * n0, svgOrigin: '0 0' }, { rotation: V + 360 * n1, duration: tot - van, ease, immediateRender: false }, van);
      tl.fromTo(uur, { rotation: U + 30 * n0, svgOrigin: '0 0' }, { rotation: U + 30 * n1, duration: tot - van, ease, immediateRender: false }, van);
    };
    gsap.set(min, { rotation: V + 360 * 5.55, svgOrigin: '0 0' }); gsap.set(uur, { rotation: U + 30 * 5.55, svgOrigin: '0 0' });
    draai(1.9, t54 + 1.1, 5.55, 1.3, 'power2.inOut'); draai(t54 + 1.5, zwart, 1.3, 0, 'power2.in');

    // --- 22 februari 1944: zwart, stil, ongeknipte foto's
    const Z = zwart, zw = g('zwart', heelDoek + 'background:#0b0b0b'); zw.className = 'vlak'; root.append(zw); gsap.set(zw, { autoAlpha: 0 }); tl.set(zw, { autoAlpha: 1 }, Z).set([w, grond], { autoAlpha: 0 }, Z);
    tl.set([beats.at(-1).c, beats.at(-1).p], { autoAlpha: 0 }, Z);
    const stil = g('stil', '', `<svg width="${M.b}" height="${M.h}" style="position:absolute;left:0;top:0"><g transform="translate(${klok[0]} ${klok[1]})" stroke="#f3f1ea" stroke-linecap="butt"><line x1="0" y1="0" x2="0" y2="${-M.uur}" stroke-width="26" transform="rotate(${U})"/><line x1="0" y1="0" x2="0" y2="${-M.min}" stroke-width="14" transform="rotate(${V})"/><circle r="24" fill="#f3f1ea" stroke="none"/></g></svg>`); stil.className = 'vol'; root.append(stil);
    const tijd = g('tijd', 'font-family:"C-39";color:#f3f1ea;font-size:400px', T.tijd); tijd.className = 'cijfers'; root.append(tijd);
    { meet.font = `400px ${getComputedStyle(tijd).fontFamily}`; const q = meet.measureText(T.tijd), br = q.actualBoundingBoxLeft + q.actualBoundingBoxRight, s = M.tijd.b / br, fa = q.fontBoundingBoxAscent, fd = q.fontBoundingBoxDescent, basis = (400 - (fa + fd)) / 2 + fa;
      gsap.set(tijd, { x: M.tijd.x + q.actualBoundingBoxLeft * s, y: M.tijd.onder - (basis + q.actualBoundingBoxDescent) * s, scale: s }); }
    const DUUR = [2.3, 2.1, 2.2, 2.7], z = [Z]; DUUR.forEach((d) => z.push(z.at(-1) + d));
    gsap.set([stil, tijd], { autoAlpha: 0 }); tl.set([stil, tijd], { autoAlpha: 1 }, z[0]).set([stil, tijd], { autoAlpha: 0 }, z[1]);
    tekst(T.datum, z[0], z[1], '#f3f1ea', { direct: true, ...M.datum });
    ['F33020', 'F64265', 'F26984'].forEach((n, i) => {
      const [x, y, bb, hh, dx = 0] = M.doc[i], e = g('d-' + n, `left:0;top:${y}px;width:${M.b}px;height:${M.onder - y}px;overflow:hidden`, `<img src="${bron}d-${n}.webp" style="position:absolute;left:${x + dx}px;top:0;width:${bb}px;height:${hh}px;max-width:none">`);
      root.append(e); gsap.set(e, { autoAlpha: 0 }); tl.set(e, { autoAlpha: 1 }, z[i + 1]).set(e, { autoAlpha: 0 }, z[i + 2]);
      tekst(T.oorlog[i], z[i + 1], z[i + 2], '#f3f1ea', { direct: true });
    });

    // --- papier: de ruïne, en stuk voor stuk weer heel
    const P = z.at(-1), pap = g('papier', heelDoek + 'background:#d6d5d0'); pap.className = 'vlak'; root.append(pap); gsap.set(pap, { autoAlpha: 0 }); tl.set(pap, { autoAlpha: 1 }, P).set(zw, { autoAlpha: 0 }, P);
    const rood = '#b4412c', stilgrijs = '#b9b7ae';
    // cijfers van het slot: vier losse plekken achter het gebouw; de laatste telt terug
    const S = M.slot, font = 400; meet.font = `${font}px "C-39"`; const nul = meet.measureText('0'), hh = nul.actualBoundingBoxAscent + nul.actualBoundingBoxDescent, sf = S.h / hh;
    const plek = (id, tek, i) => { const q = meet.measureText(tek), fa = q.fontBoundingBoxAscent, fd = q.fontBoundingBoxDescent, basis = (font - (fa + fd)) / 2 + fa;
      const e = g(id, `font-family:"C-39";font-size:${font}px;color:${stilgrijs}`, tek); e.className = 'cijfers slot'; root.append(e);
      gsap.set(e, { x: S.m[i] - (q.actualBoundingBoxRight - q.actualBoundingBoxLeft) / 2 * sf, y: S.top + S.h - (basis + nul.actualBoundingBoxDescent) * sf, scale: sf, autoAlpha: 0 }); return e; };
    const j = [plek('j0', '1', 0), plek('j1', '9', 1), plek('j2', '4', 2)], laatste = [5, 4, 3, 2, 1, 0].map((c) => plek('j3' + c, String(c), 3));
    tl.set([...j, laatste[0]], { autoAlpha: 1 }, P);
    const VT = `translate(${M.voor.x}px,${M.voor.y}px) scale(${M.voor.s})`, voor = (id, html) => { const e = g(id, `width:${PLAAT.b}px;height:${PLAAT.h}px;transform:${VT};transform-origin:0 0`, html); root.append(e); return e; };
    const img = (n) => `<img src="${bron}${n}.webp" width="${PLAAT.b}" height="${PLAAT.h}" style="position:absolute;left:0;top:0;max-width:none">`;
    const ruine = voor('ruine', img('voor-ruine')); gsap.set(ruine, { autoAlpha: 0 }); tl.set(ruine, { autoAlpha: 1 }, P);
    tekst(T.over, P, P + 2.0, '#2c3338');
    // stukken van de voorgevelfoto (1600 px breed), in volgorde van landen: [naam, veelhoek, hoek, dx, dy]
    const STUK = [
      ['onder', [[294, 612], [1102, 622], [1102, 742], [294, 742]], -1.4, 0, 46],
      ['midden', [[572, 436], [860, 436], [860, 640], [572, 640]], 1.2, 0, 40],
      ['links', [[290, 452], [574, 462], [574, 640], [290, 632]], -1.6, -50, 10],
      ['rechts', [[858, 478], [1036, 492], [1036, 660], [858, 640]], 1.7, 50, 10],
      ['vleugels', [[-10, 480], [292, 480], [292, 742], [-10, 742]], -1.1, -60, 14],
      ['post', [[1100, 540], [1160, 540], [1390, 560], [1430, 430], [1620, 430], [1620, 742], [1100, 742]], 1.1, 60, 14],
      ['dak-l', [[290, 326], [606, 326], [606, 346], [576, 444], [576, 470], [290, 460]], -2.2, -40, -60],
      ['dak-r', [[820, 360], [1036, 370], [1036, 500], [858, 482], [858, 440]], 2.2, 40, -60],
      ['top', [[604, 120], [826, 120], [826, 368], [862, 438], [572, 438], [572, 330], [604, 330]], -1.8, 0, -90],
      ['spits', [[1028, 150], [1108, 150], [1108, 600], [1102, 640], [1032, 640]], 2.6, 20, -110],
      ['plein', [[-10, 738], [1620, 738], [1620, 1000], [-10, 1000]], 0, 0, 60],
      ['masten', [[534, 160], [670, 160], [670, 300], [606, 350], [606, 742], [566, 742], [566, 300], [534, 300]], 0, 0, 0],
      ['vlag', [[1108, 290], [1170, 290], [1170, 580], [1108, 580]], 0, 0, 0],
    ];
    const G0 = P + 2.0, stap = .175, stukken = STUK.map(([n, v, hoek, dx, dy], i) => {
      const e = voor('s-' + n, `<div class="stuk" style="position:absolute;inset:0;clip-path:polygon(${v.map(([x, y]) => `${(x * 1.25).toFixed(1)}px ${(y * 1.25).toFixed(1)}px`).join(',')})">${img('voor-heel')}</div>`);
      const cx = v.reduce((a, q) => a + q[0], 0) / v.length * 1.25, cy = v.reduce((a, q) => a + q[1], 0) / v.length * 1.25, k = e.firstChild; gsap.set(e, { autoAlpha: 0 }); gsap.set(k, { transformOrigin: `${cx}px ${cy}px` });
      const t0 = G0 + Math.min(i, 10) * stap; tl.set(e, { autoAlpha: 1 }, t0);
      if (i < 11) tl.fromTo(k, { x: dx, y: dy, rotation: hoek, scale: 1.05 }, { x: 0, y: 0, rotation: 0, scale: 1, duration: .26, ease: 'power3.out' }, t0);
      return e;
    });
    const heel = voor('heel', img('voor-heel')), klaar = G0 + 10 * stap + .27; gsap.set(heel, { autoAlpha: 0 }); tl.set(heel, { autoAlpha: 1 }, klaar).set([...stukken, ruine], { autoAlpha: 0 }, klaar + .02);
    laatste.forEach((e, i) => { if (!i) return; const q = G0 + i * 2 * stap - .02; tl.set(laatste[i - 1], { autoAlpha: 0 }, q).set(e, { autoAlpha: 1 }, q); });
    tl.set([...j, ...laatste], { color: rood }, G0 + 10 * stap);
    tekst(T.slot, klaar - .1, null, '#2c3338');
    // de jaartallen staan expres achter het gebouw en mogen buiten beeld steken
    root.querySelectorAll('.cijfers').forEach((e) => { e.setAttribute('data-layout-allow-occlusion', ''); e.setAttribute('data-layout-allow-overflow', ''); });
    const eind = klaar + 2.5; tl.set({}, {}, eind);
    // wat de pagina nodig heeft om het laatste beeld zelf op te bouwen en om de randen mee te kleuren
    const cijfer = (e) => ({ t: e.textContent, x: +gsap.getProperty(e, 'x').toFixed(2), y: +gsap.getProperty(e, 'y').toFixed(2) });
    const slot = { W: M.W, H: M.H, ox: M.ox, oy: M.oy, veilig: M.veilig, duur: +eind.toFixed(3), grond: [...beats.map((b) => [+b.t.toFixed(3), b.k0, b.k2]), [+Z.toFixed(3), '#0b0b0b', '#f3f1ea'], [+P.toFixed(3), '#d6d5d0', '#2c3338']],
      schaal: +sf.toFixed(5), rood, cijfers: [...j, laatste[5]].map(cijfer), los: Object.fromEntries(['3', '9'].map((c, i) => { const e = plek('x' + c, c, 2 + i), q = cijfer(e); e.remove(); return [c, q]; })), regel: M.regel, regels: M.regels, foto: M.voor,
      tekst: { slot: T.slot, los: T.los, verteld: T.verteld },
      lens: { x: +(M.ox + M.voor.x + PLAAT.b / 2 * M.voor.s).toFixed(1), y: +(M.oy + M.voor.y + PLAAT.midden * M.voor.s).toFixed(1), breed: +(PLAAT.b * M.voor.s).toFixed(1) } };
    return { tl, slot };
  }
  // Wacht op de letters, bouwt de film en geeft hem aan HyperFrames. In data-slot staat wat gegevens.py nodig heeft.
  async function maak(maat, bron) {
    await Promise.all([...TOREN.map((t) => t[6]), 'C-39'].map((letter) => document.fonts.load(`400px "${letter}"`, '0123456789.')).concat(document.fonts.load('600 80px "Lopend"')));
    const { tl, slot } = bouw(maat, window.MATEN, bron);
    window.__timelines.main = tl;
    document.documentElement.dataset.slot = JSON.stringify(slot);
    await Promise.all([...document.images].map((i) => i.decode().catch(() => {})));
    tl.seek(0);
  }
  return { maak, MAAT };
})();
