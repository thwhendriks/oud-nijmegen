'use strict'
const $ = (id) => document.getElementById(id)
const entries = Object.values(C),
  keys = Object.keys(C),
  papers = Object.keys(D),
  codes = Object.keys(S)
const esc = (x) =>
  String(x ?? '').replace(
    /[&<>"']/g,
    (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c],
  )
const norm = (s) =>
  String(s)
    .normalize('NFD')
    .replace(/\p{M}/gu, '')
    .toLowerCase()
    .replace(/[-.,_/:·]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()
const match = (s, q) => q.split(' ').every((t) => s.includes(t) || s.replaceAll(' ', '').includes(t))
const uniq = (a) => [...new Set(a)],
  has = (o, k) => Object.hasOwn(o, k)
const gradesByMode = {
  recon: {
    g: 'Sterk bewijs uit Nijmegen',
    b: 'Aangevuld met voorbeelden',
    y: 'Deels bekend',
    r: 'Te weinig bekend',
  },
  local: { g: 'Veel bekend', y: 'Deels bekend', r: 'Weinig bekend' },
  photo: {
    g: 'Interieur in Nijmegen',
    b: 'Detail of looproute',
    y: 'Omgeving of vergelijking',
    x: 'Alleen andere gebouwen',
    r: 'Geen foto gevonden',
  },
  extra: {
    b: 'Vergelijkbare vorm',
    y: 'Vergelijkbaar detail',
    r: 'Alleen indirecte aanwijzingen',
    n: 'Buiten deze selectie',
  },
}
const legendTitles = {
  recon: 'Hoeveel is er bekend over de ruimtes?',
  local: 'Wat vertellen de bronnen van station Nijmegen zelf?',
  photo: 'Wat is er op de foto’s te zien?',
  extra: 'Wat vertellen andere gebouwen over de 24 minst bekende ruimtes?',
}
const phaseNames = {
  Zoekpost: 'Ligging onzeker',
  Eerder: 'Eerdere indeling',
  Onderzoeksgebied: 'Mogelijke locatie',
}
const originNames = {
  Nijmegen: 'Station Nijmegen',
  'Ander station': 'Andere stations',
  'Elders buiten het spoor': 'Andere gebouwen elders',
  'Nijmegen buiten het station': 'Andere gebouwen in Nijmegen',
}
const originLabel = (value) => originNames[value] || value
const verdicts = {
  g: 'Nijmeegse bronnen laten goed zien hoe deze ruimte eruitzag.',
  b: 'Voor de reconstructie gebruiken we ook bronnen van andere stations.',
  y: 'De hoofdvorm is bekend. Over de details weten we minder.',
  r: 'Er is te weinig bekend voor een volledige reconstructie.',
}
const summaryTitles = {
  Werkvoorstel: 'Mogelijke reconstructie',
  'Controle ter plekke': 'Wat we nog moeten controleren',
  'Open vraag': 'Verder onderzoek',
  Controle: 'Wat we nog moeten controleren',
  Bewijs: 'Wat de bronnen bevestigen',
}
const sectionTitles = {
  'Uitwerking bij ontbrekend bewijs': 'Wat we bij gebrek aan bronnen aannemen',
  'Wat de referentiefoto helpt bepalen': 'Wat de foto laat zien',
  'Verfijning per onderdeel': 'Details van het gebouw',
}
const cardStatus = (d) =>
  verdicts[d.grades.recon] ||
  (d.phase === 'Zoekpost'
    ? 'Het is onzeker waar deze ruimte lag en of ze in 1935–1939 nog bestond.'
    : d.status)
let chosen = 'B1-04',
  current = '',
  section = '',
  sourcePage = 0
const isFront = (k) => !!C[k]?.outside
const keyLink = (k, title) => '<a href="#' + k + '">' + esc(title || k + ' · ' + C[k].title) + '</a>'
const ext = (u, t) =>
  u
    ? '<a target="_blank" rel="noopener" href="' +
      esc(u) +
      '">' +
      esc(t) +
      (u.startsWith('http://') ? ' (pdf via HTTP)' : '') +
      ' ↗</a>'
    : ''
const docurl = (u, fragment = '') =>
  '#lees/' + encodeURIComponent(u) + (fragment ? '/' + encodeURIComponent(fragment) : '')
const docLink = (u, t) => '<a href="' + esc(docurl(u)) + '">' + esc(t || D[u].title) + '</a>'
function urlTo(raw) {
  if (raw.startsWith('#')) return [raw, false]
  if (/^https?:\/\//i.test(raw)) return [raw, true]
  return ['', false]
}
// De webeditie bewaart de openbare tabellen in het register, zonder losse mediabestanden.
const downloads = D['tram-en-trein'].downloads
function csvLink(name, title) {
  if (!has(downloads, name)) throw new Error('Onbekende tabel ' + name)
  return (
    '<button type="button" class="csvLink" data-csv="' +
    esc(name) +
    '">' +
    esc(title) +
    ' ↓ CSV</button>'
  )
}
$('reader').addEventListener('click', (e) => {
  const button = e.target.closest('button[data-csv]')
  if (!button) return
  const name = button.dataset.csv
  if (!has(downloads, name)) return
  const file = new Blob(['\ufeff', downloads[name]], { type: 'text/csv;charset=utf-8' })
  const link = document.createElement('a')
  link.href = URL.createObjectURL(file)
  link.download = name
  document.body.append(link)
  link.click()
  link.remove()
  setTimeout(() => URL.revokeObjectURL(link.href), 60000)
})

function link(raw, t, base) {
  if (raw.startsWith('#csv/')) return csvLink(raw.slice(5), t)
  const [url, out] = urlTo(raw, base)
  if (!url) return esc(t)
  if (D[base]?.tab && /^https:\/\/upload\.wikimedia\.org\/[^#]+\.mp3#t=\d+$/.test(raw)) {
    return (
      '<a class="listen" href="' +
      esc(url) +
      '" title="Luister vanaf ' +
      esc(t) +
      '">▶ ' +
      esc(t) +
      '</a>'
    )
  }
  return out ? ext(url, t) : '<a href="' + esc(url) + '">' + esc(t) + '</a>'
}
function inline(s, base) {
  let out = '',
    i = 0
  for (const m of s.matchAll(
    /\[([^\]\n]+)\]\((?:<([^>\n]+)>|([^)\n]+))\)|\*\*([^*\n]+)\*\*|\x60([^\x60\n]+)\x60/g,
  )) {
    out += esc(s.slice(i, m.index))
    out += m[1]
      ? link(m[2] || m[3], m[1], base)
      : m[4]
        ? '<b>' + esc(m[4]) + '</b>'
        : '<code>' + esc(m[5]) + '</code>'
    i = m.index + m[0].length
  }
  return out + esc(s.slice(i))
}
function prose(txt, base, anchor = '') {
  let out = '',
    ul = false,
    tab = false,
    quote = false
  const stop = () => {
    if (ul) out += '</ul>'
    if (tab) out += '</table></div>'
    tab = ul = false
  }
  for (let s of txt.split('\n')) {
    if (s.startsWith('\x60\x60\x60')) {
      stop()
      out += quote ? '</code></pre>' : '<pre><code>'
      quote = !quote
      continue
    }
    if (quote) {
      out += esc(s) + '\n'
      continue
    }
    s = s.trim()
    const pair = D[base]?.tab && s.match(/^<!-- fotopaar ([\w-]+) ([\w-]+) -->$/)
    if (pair) {
      stop()
      out += photoPair(D[base].album, pair.slice(1), anchor)
      continue
    }
    const mediaRow = D[base]?.tab && s.match(/^<!-- media ([\w -]+) -->$/)
    if (mediaRow) {
      stop()
      out +=
        '<div class="railMedia">' +
        mediaRow[1]
          .split(/\s+/)
          .map((k) => railFigure(k))
          .join('') +
        '</div>'
      continue
    }
    if (s.startsWith('|') && s.endsWith('|')) {
      if (ul) stop()
      if (/^[| :\-]+$/.test(s)) continue
      const tag = tab ? 'td' : 'th'
      if (!tab) out += '<div class="scroll"><table>'
      tab = true
      out +=
        '<tr>' +
        s
          .slice(1, -1)
          .split('|')
          .map((v) => '<' + tag + '>' + inline(v.trim(), base) + '</' + tag + '>')
          .join('') +
        '</tr>'
    } else if (/^[-*] /.test(s)) {
      if (tab) stop()
      if (!ul) out += '<ul>'
      ul = true
      out += '<li>' + inline(s.slice(2), base) + '</li>'
    } else {
      stop()
      if (!s) continue
      const head = s.match(/^(#{1,5}) (.*)/)
      if (head) {
        let h = head[1].length <= 2 ? 'h2' : 'h3'
        out +=
          '<' +
          h +
          ' id="' +
          esc(norm(head[2]).replaceAll(' ', '-')) +
          '">' +
          inline(head[2], base) +
          '</' +
          h +
          '>'
      } else if (s === '---') out += '<hr>'
      else out += '<p>' + inline(s, base) + '</p>'
    }
  }
  stop()
  return '<div class="prose">' + out + '</div>'
}
function opt(el, arr, prompt) {
  el.replaceChildren(new Option(prompt, ''), ...arr.map((x) => new Option(x, x)))
}
// Dezelfde woord- én codezoekactie als in de gezamenlijke wiki. Elke zoekterm is
// één woord. De variant zonder spaties bevat dus ook alle letterlijke treffers.
const klaarzetten = []
function indexeer(ids, maak) {
  const lijst = Object.create(null)
  for (const id of ids) {
    const vul = () => {
      const waarde = maak(id)
      Object.defineProperty(lijst, id, { value: waarde, configurable: true })
      return waarde
    }
    Object.defineProperty(lijst, id, { get: vul, configurable: true })
    klaarzetten.push(() => lijst[id])
  }
  return lijst
}
const compact = (s) => norm(s).replaceAll(' ', '')
const srcText = indexeer(codes, (k) =>
  compact(
    [
      ...['title', 'subject', 'code', 'archive', 'info', 'kind', 'origin', 'date', 'url', 'more'].map(
        (f) => S[k][f],
      ),
      ...S[k].cards,
    ].join(' '),
  ),
)
const smallText = indexeer(keys, (k) => {
  const d = C[k]
  return compact(
    [
      d.id,
      d.title,
      d.group,
      phaseNames[d.phase] || '',
      d.terms,
      d.outside
        ? 'bijgebouw ' +
          (d.id === 'NOORD' ? 'paviljoen fietsenstalling rijwielstalling noordeiland' : '')
        : '',
      ...d.uses.map((u) => S[u.ref].code),
    ].join(' '),
  )
})
const allText = indexeer(keys, (k) => {
  const d = C[k]
  return (
    smallText[k] +
    compact(d.summary.join(' ') + ' ' + d.sections.flat(2).join(' ')) +
    d.uses.map((u) => compact(String(u.text)) + srcText[u.ref]).join('')
  )
})
const docText = indexeer(papers, (k) => compact([k, D[k].title, D[k].group, D[k].body || ''].join(' ')))
const tested = (tekst, q) => q.every((term) => tekst.includes(term))
const codeIndex = new Map(keys.map((k) => [norm(k), k]))
const titels = Object.fromEntries(keys.map((k) => [k, norm(C[k].title)]))
const docTitels = Object.fromEntries(papers.map((k) => [k, norm(D[k].title)]))
let aanBeurt = 0
function vulIndex(deadline) {
  const stop = performance.now() + 4
  do {
    klaarzetten[aanBeurt++]()
  } while (
    aanBeurt < klaarzetten.length &&
    performance.now() < stop &&
    (!deadline || deadline.timeRemaining() > 1)
  )
  if (aanBeurt < klaarzetten.length) volgendeStuk()
  else klaarzetten.length = 0
}
function volgendeStuk() {
  if (window.requestIdleCallback) requestIdleCallback(vulIndex, { timeout: 160 })
  else setTimeout(vulIndex, 16)
}
requestAnimationFrame(volgendeStuk)
function byTerm(q, fields) {
  q = norm(q)
  if (!q) return order
  const key = codeIndex.get(q)
  if (key) return [key]
  const ref = exactSrc(q)
  if (ref) return S[ref].cards
  const buckets = [[], [], [], []],
    words = q.split(' ')
  for (const k of order) {
    if (tested(fields[k], words)) {
      const index = titels[k] === q ? 0 : titels[k].includes(q) ? 1 : tested(smallText[k], words) ? 2 : 3
      buckets[index].push(k)
    }
  }
  return buckets.flat()
}
function documenten(q) {
  const words = q.split(' '),
    top = [],
    rest = []
  for (const k of papers) if (tested(docText[k], words)) (docTitels[k].includes(q) ? top : rest).push(k)
  return top.concat(rest)
}

const starts = keys.filter((k) => isFront(k) && C[k].part !== 'Eerder')
const order = [
  ...starts,
  ...keys.filter((k) => !isFront(k)),
  ...keys.filter((k) => isFront(k) && !starts.includes(k)),
]
const groupNames = uniq(order.map((k) => C[k].group))
let album = [],
  idx = 0,
  zoom = 1,
  full = false,
  collection = [],
  activeGroup = ''
// De collecties leveren kleine voorbeelden en bewaren zelf de scans.
// Bij een smalle uitsnede op een miniatuur heeft het hele blad met een kader
// meer informatiewaarde dan een sterke vergroting van enkele pixels.
const toonBlad = (u, s = S[u.ref]) =>
  s.blad && u.crop?.length && (u.crop[2] < s.size[0] * 0.36 || u.crop[3] < s.size[1] * 0.27)
const afmeting = (u) =>
  u.crop?.length && !toonBlad(u) ? u.crop.slice(-2) : S[u.ref].size.length ? S[u.ref].size : [4, 3]
function med(u, whole = false, lazy = false) {
  const s = S[u.ref]
  if (!s.img) return ''
  const kader = !whole && toonBlad(u)
  const crop = !whole && u.crop?.length && !kader
  const [w, h] = s.size
  const [x, y, b, d] = crop ? u.crop : [0, 0, w, h]
  let src = lazy && !u.compare ? s.img : s.fullImage || s.img
  const attrs = ' data-bron="' + esc(u.ref) + '"'
  if (s.iiif && crop) {
    const breedte = Math.min(b, lazy ? 380 : 1800)
    src = s.iiif + u.crop.join(',') + '/' + breedte + ',/0/default.jpg'
  }
  if (!w || !h || (lazy && !crop && !kader)) {
    return (
      '<img loading="' +
      (lazy ? 'lazy' : 'eager') +
      '" decoding="async" alt="' +
      esc(s.title) +
      '"' +
      attrs +
      ' src="' +
      esc(src) +
      '">'
    )
  }
  const vak = kader
    ? '<rect x="' +
      u.crop[0] +
      '" y="' +
      u.crop[1] +
      '" width="' +
      u.crop[2] +
      '" height="' +
      u.crop[3] +
      '" fill="#b64d1a" fill-opacity=".09" stroke="#a7391f" stroke-width="2" vector-effect="non-scaling-stroke"/>'
    : ''
  const regio = s.iiif && crop
  return (
    '<svg viewBox="0 0 ' +
    b +
    ' ' +
    d +
    '" role="img" aria-label="' +
    esc(s.title) +
    '"><svg width="' +
    b +
    '" height="' +
    d +
    '" overflow="hidden"><image href="' +
    esc(src) +
    '"' +
    attrs +
    ' preserveAspectRatio="none" x="' +
    (regio ? 0 : -x) +
    '" y="' +
    (regio ? 0 : -y) +
    '" width="' +
    (regio ? b : w) +
    '" height="' +
    (regio ? d : h) +
    '"/>' +
    vak +
    '</svg></svg>'
  )
}
document.addEventListener(
  'error',
  (e) => {
    const target = e.target
    if (!target.matches?.('img[data-bron],image[data-bron]')) return
    const s = S[target.dataset.bron]
    if (!s) return
    const attr = target.matches('img') ? 'src' : 'href'
    if (target.getAttribute(attr) !== s.img && !s.iiif) {
      target.setAttribute(attr, s.img)
      return
    }
    // Als een buurbeeld ontbreekt, blijft de actieve foto in de kijker staan.
    const buur = target.closest('.veegBuur')
    if (buur) {
      buur.innerHTML = ico('images')
      return
    }
    const box = target.closest('.shot,.print,#canvas,button[data-image]')
    if (!box) {
      const el = target.closest('svg[role="img"]') || target
      el.outerHTML = ico('images')
      return
    }
    const text = 'Voorbeeld niet beschikbaar. Open de bron ↗'
    if (box.id === 'canvas') {
      box.classList.add('unavailable')
      box.innerHTML = ext(s.url, text)
      return
    }
    const frame = box.closest('.original,.mount')
    if (frame) {
      for (const el of frame.querySelectorAll('.fullscreen,.pin,#enlarge')) el.hidden = true
    }
    const link = document.createElement('a')
    link.className = box.className + ' unavailable'
    link.target = '_blank'
    link.href = s.url
    link.rel = 'noopener'
    link.textContent = text
    box.replaceWith(link)
  },
  true,
)

const shot = (u, key, lazy = false) =>
  '<button class="shot" data-ref="' +
  esc(u.ref) +
  '" data-image="' +
  esc(key) +
  '" aria-label="Vergroot ' +
  esc(S[u.ref].title) +
  '">' +
  med(u, false, lazy) +
  '<span>Vergroot ↗</span></button>'
// Deze bestaande pleinopnamen hebben in het register alleen een archiefcode als titel.
const railTitle = (k) =>
  ({
    F33104: 'Het schuine spoor bij het tramhuisje',
    GN5835: 'Haltebord aan het spoor naar St. Anna',
    GN5834: 'Beide halte-eilanden van bovenaf',
    F93343: '23 · handgrepen en beide beugels',
  })[k] || S[k].title
function photoPair(album, initial, anchor) {
  const photos = album.filter((k) => S[k].img && S[k].kind === 'Foto')
  const requested = anchor.match(/^paar-([A-Z0-9]+)-([A-Z0-9]+)$/)?.slice(1)
  const pair = requested?.every((k) => photos.includes(k)) ? requested : initial
  return (
    '<div class="railMedia photoPair">' +
    pair
      .map((selected, i) => {
        const options = photos
          .map(
            (k) =>
              '<option value="' +
              esc(k) +
              '"' +
              (selected === k ? ' selected' : '') +
              '>' +
              esc(S[k].code + ' · ' + railTitle(k) + ' · ' + S[k].date) +
              '</option>',
          )
          .join('')
        return (
          '<div><label>Foto ' +
          (i + 1) +
          '<select data-tram-photo>' +
          options +
          '</select></label>' +
          '<div aria-live="polite">' +
          railFigure(selected, true) +
          '</div></div>'
        )
      })
      .join('') +
    '</div>'
  )
}
$('reader').addEventListener('change', (e) => {
  const field = e.target.closest('select[data-tram-photo]')
  if (!field || !S[field.value]?.img) return
  field.closest('label').nextElementSibling.innerHTML = railFigure(field.value, true)
  const pair = [...field.closest('.photoPair').querySelectorAll('select')].map((el) => el.value)
  const chapter = location.hash.split('/').slice(0, 2).join('/')
  history.replaceState(history.state, '', chapter + '/paar-' + pair.join('-'))
})
function railFigure(ref, compare = false) {
  const s = S[ref],
    wide = s.size[0] > s.size[1] * 4
  const info = s.paper
    ? s.info
    : C.MBS.uses.concat(C.GTN.uses).find((u) => u.ref === ref)?.text || s.info
  const body = s.img
    ? shot({ ref, compare }, '@' + ref, true)
    : !s.audio
      ? ''
      : '<audio controls preload="none" aria-label="' +
        esc(s.title) +
        '" src="' +
        esc(s.audio) +
        '"></audio>'
  return (
    '<figure' +
    (wide ? ' class="plan"' : '') +
    '>' +
    body +
    '<figcaption><div class="kind">' +
    esc([s.code, s.origin, s.date].filter(Boolean).join(' · ')) +
    '</div>' +
    '<b>' +
    esc(railTitle(ref)) +
    '</b>' +
    (info ? '<p>' + esc(info) + '</p>' : '') +
    '<small>' +
    esc([s.archive, s.more].filter(Boolean).join(' · ')) +
    '</small>' +
    '<div class="links">' +
    ext(s.url, 'Open de bron') +
    (s.audio ? ext(s.audio, 'Open opname') : '') +
    '</div></figcaption></figure>'
  )
}
// De luisterpunten bedienen de bijbehorende speler. De originele opname blijft intact.
$('reader').addEventListener('click', (e) => {
  const a = e.target.closest('a.listen')
  if (!a || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return
  const players = [...$('reader').querySelectorAll('audio')]
  const player = players.find((p) => p.src === a.href.split('#')[0])
  if (!player) return
  e.preventDefault()
  for (const p of players) if (p !== player) p.pause()
  player.currentTime = Number(a.hash.slice(3))
  player.play().catch((err) => {
    if (err.name !== 'AbortError') msg('Open de opname via de link bij de speler.')
  })
  player.focus()
})
function refLinks(s) {
  const m = s.url?.split('#')
  return [
    s.audio ? ext(s.audio, 'Open opname') : '',
    s.paper ? docLink(s.paper, 'Lees het onderzoek') : '',
    s.img ? ext(s.fullImage || s.img, s.fullImage ? 'Grote scan openen' : 'Voorbeeld openen') : '',
    ...(s.variants || []).map((x) => ext(x.img, x.size.join(' × ') + ' px')),
    s.large ? ext(s.large, 'Groter bij Spoorwegmuseum') : '',
    s.rights ? ext(s.rights, s.credit) : '',
    s.url && has(D, m[0])
      ? docLink(m[0], 'Lees dossier')
      : ext(s.url, s.url.startsWith('http') ? 'Open de bron' : 'Open het document'),
  ]
    .filter(Boolean)
    .join('')
}
function sourceTitle(s) {
  return s.subject && s.title.endsWith(s.code) ? s.subject : s.title
}
function caption(u) {
  const s = S[u.ref]
  return (
    '<b>' +
    esc(sourceTitle(s)) +
    '</b>' +
    (s.date ? ' · ' + esc(s.date) : '') +
    '<p>' +
    esc(u.text || s.info) +
    '</p>' +
    (s.rights ? '<small>' + esc([s.archive, s.more].filter(Boolean).join(' · ')) + '</small>' : '') +
    '<div class="links">' +
    refLinks(s) +
    '</div>'
  )
}
function figure(id, i) {
  const d = C[chosen],
    u = d.uses[i]
  if (!u) return ''
  return (
    '<select aria-label="Kies ' +
    (id === 'b' ? 'de tweede afbeelding' : 'een afbeelding') +
    '" data-slot="' +
    id +
    '">' +
    d.uses
      .map((a, n) => {
        const s = S[a.ref]
        return s.img
          ? '<option value="' +
              n +
              '" ' +
              (n === i ? 'selected' : '') +
              '>' +
              (a.slot || n + 1) +
              ' · ' +
              esc(
                s.code +
                  '　' +
                  sourceTitle(s) +
                  (s.date ? ' · ' + s.date : '') +
                  (a.crop.length ? '　· uitsnede' : ''),
              ) +
              '</option>'
          : ''
      })
      .join('') +
    '</select>' +
    shot(u, i) +
    '<figcaption><span class="kind">' +
    esc(originLabel(u.origin) + '　·　' + u.role) +
    '</span><div>' +
    caption(u) +
    '</div></figcaption>'
  )
}
function paint() {
  kijkVeeg.stop()
  kijkVeeg.bereidVoor()
  $('canvas').scrollTo(0, 0)
  const u = album[idx],
    s = S[u.ref]
  $('vtitle').textContent = s.code + ' · ' + sourceTitle(s) + (s.date ? ' · ' + s.date : '')
  $('progress').textContent = idx + 1 + ' / ' + album.length
  $('prev').disabled = $('next').disabled = album.length < 2
  $('whole').hidden = !u.crop?.length
  $('whole').textContent = full ? 'Toon uitsnede' : 'Hele afbeelding'
  $('vlinks').innerHTML = refLinks(s)
  $('desc').innerHTML =
    '<small>' +
    esc(
      uniq([originLabel(u.origin || s.origin), u.role, s.archive, s.more].filter(Boolean)).join(' · '),
    ) +
    '</small><p>' +
    esc(u.text || s.info) +
    '</p><div class="tags">' +
    s.cards.map((k) => keyLink(k)).join('') +
    '</div>'
  $('canvas').classList.remove('unavailable')
  $('canvas').innerHTML = med(u, full)

  sizeMedia()
}
function sizeMedia() {
  const target = $('canvas').querySelector('svg,img')
  if (target) target.style.height = target.style.width = zoom * 100 + '%'
  $('less').disabled = zoom <= 1
  $('more').disabled = zoom >= 12
}
function media(key) {
  const detail = String(key).startsWith('!')
  const item = detail
    ? collection[Number(key.slice(1))]
    : String(key).startsWith('@')
      ? { ref: key.slice(1) }
      : C[chosen].uses[Number(key)]
  if (!item || !S[item.ref].img) return
  album = (
    detail || String(key).startsWith('@')
      ? collection
      : section === 'foto' || section === 'materiaal'
        ? selection()
        : Plek.beelden(C[chosen]).map((i) => C[chosen].uses[i])
  ).filter((u) => S[u.ref].img)
  idx = album.findIndex((u) => u === item || (u.ref === item.ref && String(key).startsWith('@')))
  if (idx < 0) {
    album = [item]
    idx = 0
  }
  full = false
  zoom = 1
  $('viewer').showModal()
  paint()
}
function step(n) {
  idx = (idx + n + album.length) % album.length
  full = false
  zoom = 1
  paint()
}
$('prev').onclick = () => step(-1)
$('next').onclick = () => step(1)
$('whole').onclick = () => {
  full = !full
  zoom = 1
  paint()
}
function magnify(n) {
  kijkVeeg.stop()
  const c = $('canvas'),
    x = (c.scrollLeft + c.clientWidth / 2) / c.scrollWidth,
    y = (c.scrollTop + c.clientHeight / 2) / c.scrollHeight
  zoom = Math.max(1, Math.min(12, zoom * n))
  sizeMedia()
  c.scrollLeft = x * c.scrollWidth - c.clientWidth / 2
  c.scrollTop = y * c.scrollHeight - c.clientHeight / 2
}
$('more').onclick = () => magnify(1.6)
$('less').onclick = () => magnify(1 / 1.6)
function sourceRow(u, key, context = false) {
  const s = S[u.ref],
    info = u.text || s.info,
    related = s.cards.filter((k) => context || k !== chosen)
  return (
    '<div class="row" data-ref="' +
    esc(u.ref.split('~')[0]) +
    '">' +
    (s.img ? shot(u, key, true) : '') +
    '<div><div class="kind">' +
    esc(
      uniq([s.code, s.kind, originLabel(u.origin || s.origin), u.role, s.date].filter(Boolean)).join(
        ' · ',
      ),
    ) +
    '</div><h3><a class="openSource" href="#bronnen/' +
    encodeURIComponent(u.ref.split('~')[0]) +
    '">' +
    esc(sourceTitle(s)) +
    '</a></h3>' +
    (s.subject && s.subject !== s.title && !s.title.endsWith(s.code)
      ? '<p>' + esc(s.subject) + '</p>'
      : '') +
    (info ? '<p>' + esc(info) + '</p>' : '') +
    (s.archive || s.more
      ? '<p class="hint">' +
        esc(uniq([s.archive, s.more].filter((v) => v && v !== info && v !== s.title)).join(' · ')) +
        '</p>'
      : '') +
    '<div class="links">' +
    refLinks(s) +
    '</div>' +
    (related.length
      ? '<details><summary>' +
        (context ? 'Bijbehorende ruimtes en gebouwen' : 'Ook gebruikt bij') +
        ' (' +
        related.length +
        ')</summary><div class="tags">' +
        related.map((k) => keyLink(k)).join('') +
        '</div></details>'
      : '') +
    '</div></div>'
  )
}
const isPhoto = (u) => S[u.ref].kind === 'Foto'
const selection = () =>
  Plek.bronnen(C[chosen], section).filter(
    (u) =>
      (section === 'foto' ? isPhoto(u) : !isPhoto(u)) &&
      (!activeGroup || activeGroup === (section === 'foto' ? u.origin : S[u.ref].kind)),
  )
function material() {
  const d = C[chosen],
    photo = section === 'foto',
    arr = Plek.bronnen(d, section).filter((u) => photo === isPhoto(u)),
    category = (u) => (photo ? u.origin : S[u.ref].kind)
  const buttons = ['', ...uniq(arr.map(category))]
    .map(
      (g) =>
        '<button data-group-filter="' +
        esc(g) +
        '" ' +
        (activeGroup === g ? 'aria-current="true"' : '') +
        '>' +
        esc(g ? originLabel(g) : photo ? 'Alle foto’s' : 'Alle soorten') +
        ' · ' +
        arr.filter((u) => !g || category(u) === g).length +
        '</button>',
    )
    .join('')
  const selected = selection()
  return (
    '<div class="tags chips">' +
    buttons +
    '</div><p class="hint">' +
    (photo ? 'Het bijschrift vertelt of je de ruimte zelf ziet of een voorbeeld van elders. ' : '') +
    'Verschillende uitsneden van hetzelfde beeld tellen apart mee.</p>' +
    selected.map((u) => sourceRow(u, d.uses.indexOf(u))).join('')
  )
}
function summary(d, base) {
  return d.summary
    .map(
      (t, i) =>
        '<p class="' +
        (i === 0 ? 'intro' : /^\*\*(Let op|Nog onzeker|Open vraag)/.test(t) ? 'warn' : '') +
        '">' +
        inline(
          t.replace(/^\*\*([^*]+)\*\*/, (s, title) =>
            summaryTitles[title] ? '**' + summaryTitles[title] + '**' : s,
          ),
          base,
        ) +
        '</p>',
    )
    .join('')
}
function block(title, s) {
  return s ? '<div class="section"><h2>' + esc(title) + '</h2>' + s + '</div>' : ''
}
function details(d, all = false) {
  const rows = d.sections.filter(
    ([t]) =>
      all ||
      !/^(Foto’s|Nijmeegse bronnen|Andere stations|Overdracht|Samen controleren|Omgeving en aanvullende)/.test(
        t,
      ),
  )
  return rows
    .map(
      ([t, lines], i) =>
        '<details ' +
        (!all && i < 2 ? 'open' : '') +
        '><summary>' +
        esc(sectionTitles[t] || t) +
        '</summary>' +
        prose(lines.join('\n'), '') +
        '</details>',
    )
    .join('')
}
let toast
function msg(t) {
  $('message').textContent = t
  $('message').hidden = false
  clearTimeout(toast)
  toast = setTimeout(() => ($('message').hidden = true), 3200)
}
const canonical = codes
  .filter((k) => !k.includes('~'))
  .sort(
    (a, b) =>
      Number(S[b].kind === 'Foto' && !!S[b].img && S[b].origin === 'Nijmegen') -
      Number(S[a].kind === 'Foto' && !!S[a].img && S[a].origin === 'Nijmegen'),
  )
const sourceIndex = new Map(
  canonical
    .slice()
    .reverse()
    .map((k) => [norm(k), k]),
)
const exactSrc = (q) => q && sourceIndex.get(q)
function sourcesMatching(q) {
  const precise = exactSrc(q)
  if (precise) return [precise]
  if (!q) return canonical
  const words = q.split(' ')
  return canonical.filter((k) => tested(srcText[k], words))
}
opt($('kind'), uniq(canonical.map((k) => S[k].kind)).sort(), 'Alle soorten bronnen')
$('origin').replaceChildren(
  new Option('Alle locaties', ''),
  ...uniq(canonical.map((k) => S[k].origin))
    .sort()
    .map((k) => new Option(originLabel(k), k)),
)
function catalog(pg = 0) {
  const q = norm($('sq').value),
    part = codeIndex.get(q),
    type = $('kind').value,
    origin = $('origin').value,
    local = $('local').value
  const matches = (
    part
      ? canonical.filter(
          (k) => S[k].cards.includes(part) || (S[k].paper && S[k].paper === C[part].guide),
        )
      : sourcesMatching(q)
  ).filter((k) => {
    const s = S[k]
    return (
      (!type || s.kind === type) &&
      (!origin || s.origin === origin) &&
      (!local || Boolean(s.img) === (local === 'img'))
    )
  })
  pg = Math.min(Math.max(0, pg), Math.max(0, Math.ceil(matches.length / 14) - 1))
  sourcePage = pg
  collection = matches.map((ref) => ({ ref }))
  $('scnt').textContent =
    (matches.length === canonical.length
      ? String(canonical.length)
      : matches.length + ' van ' + canonical.length) +
    ' bronnen' +
    (part ? ' voor ' + C[part].title : '')
  $('sources').innerHTML =
    collection
      .slice(pg * 14, pg * 14 + 14)
      .map((u) => sourceRow(u, '@' + u.ref, true))
      .join('') || '<p>Geen bronnen gevonden. Probeer minder filters.</p>'
  collectieOpmaak()
  $('pager').innerHTML =
    matches.length > 14
      ? '<button ' +
        (pg ? '' : 'disabled') +
        ' data-page="' +
        (pg - 1) +
        '">Vorige</button> ' +
        (pg + 1) +
        ' / ' +
        Math.ceil(matches.length / 14) +
        ' <button ' +
        ((pg + 1) * 14 >= matches.length ? 'disabled' : '') +
        ' data-page="' +
        (pg + 1) +
        '">Volgende</button>'
      : ''
}
$('pager').onclick = (e) => {
  if (e.target.dataset.page) {
    catalog(+e.target.dataset.page)
    window.scrollTo(0, 0)
  }
}
$('sq').oninput = $('local').onchange = $('kind').onchange = $('origin').onchange = () => catalog()
function clearCatalog(val = '') {
  $('sq').value = val
  $('kind').value = $('origin').value = $('local').value = ''
  catalog()
}
$('srst').onclick = () => clearCatalog()
const docKinds = [
  'Tram en trein',
  'Brononderzoek',
  'Kamerhoofdstukken',
  'Werkwijze',
  'Gegevensbestanden',
]
const docLabel = (k) =>
  ({
    Kamerhoofdstukken: 'Per gebouwdeel',
    Brononderzoek: 'Historisch onderzoek',
    Werkwijze: publicSite ? 'Uitleg bij de kaart' : 'Handleidingen',
  })[k] || k
$('dg').replaceChildren(
  new Option('Alle onderwerpen', ''),
  ...docKinds.filter((g) => papers.some((k) => D[k].group === g)).map((k) => new Option(docLabel(k), k)),
)
let laatsteDocumenten
function library() {
  const q = norm($('dq').value),
    g = $('dg').value,
    woorden = q.split(' ')
  const velden = JSON.stringify([q, g])
  if (velden === laatsteDocumenten) return
  laatsteDocumenten = velden
  $('documents').innerHTML =
    docKinds
      .filter((t) => !g || t === g)
      .map((group) => {
        const found = papers.filter((k) => D[k].group === group && (!q || tested(docText[k], woorden)))
        if (!found.length) return ''
        return (
          '<h2>' +
          esc(docLabel(group)) +
          '</h2><div class="grid">' +
          found
            .map((k) => {
              const title = D[k].title
              return (
                '<a class="docitem" ' +
                'href="' +
                esc(docurl(k)) +
                '"' +
                '>' +
                esc(title) +
                '<small>' +
                esc(D[k].action || (k.endsWith('.csv') ? 'Download CSV' : k.split('/').pop())) +
                '　→</small></a>'
              )
            })
            .join('') +
          '</div>'
        )
      })
      .join('') || '<p>Geen resultaten. Kies een ander onderwerp of een andere zoekterm.</p>'
}
$('dq').oninput = $('dg').onchange = library
function reader(k, anchor = '') {
  const d = D[k],
    u = k + (anchor ? '#' + anchor : '')
  if (!has(D, k)) return ($('reader').innerHTML = '<a href="#onderzoek">Terug naar alle onderzoeken</a>')

  const railTabs = d.tab
    ? '<nav class="tabs" aria-label="Tram en trein">' +
      papers
        .filter((p) => D[p].tab)
        .map(
          (p) =>
            '<a href="' +
            esc(docurl(p)) +
            '"' +
            (p === k ? ' aria-current="page"' : '') +
            '>' +
            esc(D[p].tab) +
            '</a>',
        )
        .join('') +
      '</nav>'
    : ''
  if (d.album) collection = d.album.map((ref) => ({ ref }))
  const guide = k === 'leeswijzer',
    mapTarget = K.remember()
  $('reader').innerHTML =
    '<div class="links"><a href="#onderzoek">← Onderzoek</a>' +
    (d.tab
      ? keyLink('GTN', 'Tramhuisje') + keyLink('MBS', 'Wachtlokaal')
      : guide
        ? '<a href="' + esc(mapTarget) + '">Terug naar de kaart</a>'
        : keyLink(chosen, 'Terug naar ' + C[chosen].title)) +
    '</div><h1>' +
    esc(d.title) +
    '</h1>' +
    railTabs +
    (d.body
      ? '<div class="reading">' + prose(d.body.replace(/^# [^\n]+\n/, ''), k, anchor) + '</div>'
      : '')
  if (anchor && d.body) {
    const el = [...$('reader').querySelectorAll('[id]')].find(
      (e) => e.id === anchor || e.id.startsWith(anchor + '-'),
    )
    if (el) el.scrollIntoView()
  }
}
$('results').onclick = (e) => {
  const bucket = e.target.dataset.all
  if (!bucket) return
  const q = $('q').value
  $('find').close()
  if (bucket === 'maps') {
    const k = byTerm(norm(q), allText)[0]
    Navigatie.navigate('zoek', '#ruimtes/zoek/' + encodeURIComponent(q))
  } else if (bucket === 'source') {
    Navigatie.navigate('zoek', '#bronnen/' + encodeURIComponent(q))
  } else {
    Navigatie.navigate('zoek', '#onderzoek/zoek/' + encodeURIComponent(q))
  }
}
document.addEventListener('keydown', (e) => {
  if ($('viewer').open) {
    if (e.key === 'ArrowLeft') step(-1)
    if (e.key === 'ArrowRight') step(1)
    return
  }
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault()
    if (!$('find').open) $('searchBtn').click()
  }
})
document.addEventListener('click', (e) => {
  const hit = e.target.closest('[data-image]'),
    close = e.target.closest('[data-close]'),
    a = e.target.closest('a')
  if (hit) media(hit.dataset.image)
  if (close) close.closest('dialog').close()
  if (a?.getAttribute('href')?.startsWith('#')) {
    const dlg = a.closest('dialog')
    if (dlg) dlg.close()
  }
})

function basisRoute(type, part, extra, restore) {
  if (type !== 'reader') $('reader').replaceChildren()
  current = type
  $(type).hidden = false
  if (window.scrollY) window.scrollTo(0, 0)
  if (type === 'catalog') {
    if (part && !restore) clearCatalog(part)
    else catalog(sourcePage)
  }
  if (type === 'library') {
    if (part === 'zoek') {
      $('dq').value = extra
      $('dg').value = ''
    }
    library()
  }
  if (type === 'reader') reader(part, extra)
  document.title =
    (type === 'reader' ? D[part]?.title : type === 'library' ? 'Onderzoek' : 'Foto’s en bronnen') +
    ' · Station Nijmegen'
}

const gegevens = Object.fromEntries(
  papers.filter((k) => D[k].rows).map((k) => [k, [null, D[k].rows.length - 1, D[k].rows[0].length]]),
)

// Coördinaten uit de uitgelijnde verdiepingsbladen van de gezamenlijke index.
// Per vlak de begrenzing in meters (x, -y). Deze geeft een zoekgebied aan,
// geen extra kamer in het reconstructiemodel. Zie START.md voor de herkomst.
const bladvakken = {
  ondergronds: {
    'C4-07': [4.5, -26.7, 5.5, -24.3],
    'C4-01': [-41.3, -28.1, 2, -24.1],
    'C4-02': [-26.1, -24.1, -22.2, -21.5],
    'C4-03': [-1, -24.1, 4.5, -19],
    'C4-06': [6.25, -22, 11.2, -19.6],
    'C5-02': [-57.8, -59.7, -0.5, -56.3],
    'C5-03': [4.5, -59.7, 61.5, -56.3],
    'C5-01': [-8.2, -60, -0.5, -56.3],
    'C5-06': [5.41, -55.88, 11.91, -54.27],
    'B3-08': [-47.5, -15.4, -41, -4.4],
    'B3-06': [-53.6, -0.3, -49.6, 0.85],
    'D2-19': [84.25, -15.71, 87.3, -13.85],
  },
  'begane-grond': {
    'C2-01': [-58, -28.64, 55, -15.71],
    'C4-01': [-41.3, -28.1, 2, -24.1],
    'C4-02': [-26.1, -24.1, -22.2, -21.5],
    'C4-03': [-1, -24.1, 4.5, -19],
    'C4-06': [6.25, -22, 11.2, -19.6],
    'C5-01': [-8.2, -60, -0.5, -56.3],
    'C5-06': [5.41, -55.88, 11.91, -54.27],
    'D2-19': [84.25, -15.71, 87.3, -13.85],
    'Z-01': [-47.5, -4.4, -44.3, -0.4],
    'B3-06': [-53.6, -0.3, -49.6, 0.85],
    'B1-01': [-5.08, -1.1, -1.7, 1.7],
    'B1-02': [-1.7, -2.05, 1.7, 1.7],
    'B1-03': [1.7, -1.1, 5.08, 1.7],
    'B7-03': [20.5, -7.8, 21.7, -3.7],
  },
  verdieping: {
    'Z-07': [-54.5, -10, -50.5, -9.2],
    'Z-02': [-46.5, -5.4, -45.35, -3.98],
    'Z-01': [-47.6, -3.98, -44.15, -0.4],
    'Z-18': [-40.85, -15.4, -37.4, -1.3],
    'N-14': [40, -15.4, 44.3, -1.3],
    'N-02': [50.7, -6.6, 55.95, -3.45],
    'B1-09': [-15, -15.4, 15, -14.1],
    'B1-10': [-15, -1, 15, 0],
    'A4-02': [14.785, -1.965, 18.315, 1.565],
  },
  kap: {
    'Z-18': [-40.85, -15.4, -15, -1.3],
    'N-14': [15, -15.4, 44.3, -1.3],
    'B1-11': [-15, -15.4, 15, 0],
  },
  voet: {
    'Z-01': [-47.5, -4.4, -44.3, -0.4],
    'A4-01': [14.785, -1.965, 18.315, 1.565],
    'N-01': [51, -7.25, 56, -3.6],
  },
  bordes: {
    'Z-02': [-47.496, -3.816, -44.244, -0.564],
    'A4-02': [14.785, -1.965, 18.315, 1.565],
    'N-02': [51.56, -7.34, 55.44, -3.46],
  },
  bovenbouw: {
    'Z-03': [-47.496, -3.816, -44.244, -0.564],
    'A4-03': [14.785, -1.965, 18.315, 1.565],
    'N-03': [51.56, -7.34, 55.44, -3.46],
  },
  spits: {
    'Z-04': [-47.496, -3.816, -44.244, -0.564],
    'A4-04': [14.785, -1.965, 18.315, 1.565],
    'N-04': [51.56, -7.34, 55.44, -3.46],
  },
}
const zones = {
  'B1-06': [
    ['B1-04'],
    'Uitgang aan de zuidkant van de hal. De precieze positie van de poortjes is onzeker.',
  ],
  'B1-08': [
    ['B1-04', 'B7-01'],
    'De bank is nog niet precies gelokaliseerd. Hal en garderobe zijn zoekgebieden.',
  ],
  'B9-03': [['B9-01', 'B9-02'], 'De plek binnen het postportaal is onzeker.'],
  'B9-04': [['B9-01', 'B9-02'], 'De plek binnen het postportaal is onzeker.'],
  'D2-20': [['D2-18', 'D2-19'], 'De markering toont de opgang. De omvang van de kelder is onbekend.'],
  'D3-02': [
    ['D3-01'],
    'Alleen het ketelhuis is gemarkeerd. De vermoedelijke uitbouw ligt tussen de trap en de loodskelder.',
  ],
}
const pleinpunten = {
  LAAG: [56, 60],
  LOODS: [61, 199],
  REMISE: [913, 219],
  BUREAU: [732, 394],
  STOOM: [212, 326],
}
// Een aanbouw en het hoofdvolume leiden naar hetzelfde onderzoeksdossier.
const pandCode = (code) =>
  ({
    achter: 'NOORD',
    strook: 'D1',
    pakketpost: 'D1',
    aanbouw: 'D1',
    laden: 'D2',
    woning: 'D2',
    accu: 'D3',
    kolen: 'D3',
  })[code] || code
const pandenWiki = new Map()
for (const g of Reiskaart.panden) {
  const k = pandCode(g.code)
  if (!pandenWiki.has(k)) pandenWiki.set(k, [])
  pandenWiki.get(k).push(g)
}
const niveausWiki = ['ondergronds', 'begane-grond', 'verdieping', 'kap', 'torens']
const torenLagen = Object.keys(stages)
const torenCode = (k) => /^(?:A4|Z|N)-0[1-4]$/.test(k)
// Omtrek van een bouwdeel in schermcoördinaten. Het plein en middenperron
// leveren zelf een precieze Path2D voor klikken. Gebruik de omtrek voor
// de aanwijzer en de overige, samengestelde dienstgebouwen.
function buitenRand(g, vw, pos) {
  const basis = Reiskaart.voetprint(g).map((q) => pos(...q))
  if (!vw.kap) return basis
  const lift = Math.sqrt(1 - vw.diepte ** 2) * vw.s
  const rij = basis.concat(basis.map(([x, y]) => [x, y - lift * g.goot]))
  const [u, v] = pos(g.x, g.z)
  if (g.code === 'PIJP')
    rij.push([u - 0.93 * vw.s, v - lift * g.nok], [u + 0.93 * vw.s, v - lift * g.nok])
  else if (g.code === 'GTN') rij.push([u, v - lift * Reiskaart.maten.tram.spits])
  else if (g.nok > g.goot)
    for (const kant of [-1, 1]) {
      const [x, y] =
        g.aslijn === 'x' ? pos(g.x + (kant * g.w) / 2, g.z) : pos(g.x, g.z + (kant * g.d) / 2)
      rij.push([x, y - lift * g.nok])
    }
  rij.sort(([x, y], [a, b]) => x - a || y - b)
  const draai = ([x, y], [a, b], [u, v]) => (a - x) * (v - y) - (b - y) * (u - x)
  function helft(punten) {
    const rand = []
    for (const p of punten) {
      while (rand.length > 1 && draai(rand.at(-2), rand.at(-1), p) <= 0) rand.pop()
      rand.push(p)
    }
    return rand.slice(0, -1)
  }
  return helft(rij).concat(helft(rij.reverse()))
}
function dienstDaken(vw, pos) {
  const gebouwen = []
  for (const g of Reiskaart.panden) {
    if (g.z > 0 || g.code.startsWith('C5-')) continue
    const [x, y] = pos(g.x, g.z)
    if (x < -g.r * vw.s || x > vw.w + g.r * vw.s || y < -g.r * vw.s || y > vw.h + (g.r + g.nok) * vw.s)
      continue
    const vorm = new Path2D(),
      rand = buitenRand(g, vw, pos),
      ys = []
    for (const [u, v] of rand) {
      vorm.lineTo(u - vw.w / 2, v - vw.h / 2)
      ys.push(v - vw.h / 2)
    }
    vorm.closePath()
    gebouwen.push({
      code: g.code,
      vorm,
      x: x - vw.w / 2,
      hoog: Math.min(...ys),
      laag: Math.max(...ys),
      y,
    })
  }
  gebouwen.sort((a, b) => a.y - b.y)
  vw.daken.unshift(...gebouwen)
}
function atlasData(plan) {
  const echt = new Map(plan.kamers.filter((k) => !k.kopie && has(C, k.code)).map((k) => [k.code, k]))
  const nieuw = (code, [a, b, c, d], laag, extra = {}) => ({
    code,
    naam: C[code].title,
    laag,
    a,
    b,
    c,
    d,
    x: (a + c) / 2,
    z: (b + d) / 2,
    oppervlak: (c - a) * (d - b),
    schets: true,
    ...extra,
  })
  const lagen = new Map([...plan.lagen].map(([n, rooms]) => [n, rooms.filter((k) => has(C, k.code))]))
  const plek = new Map(echt)
  for (const [i, level] of niveausWiki.slice(0, 4).entries()) {
    const set = lagen.get(i - 1)
    for (const [id, box] of Object.entries(bladvakken[level])) {
      if (set.some((x) => x.code === id)) continue
      const p = nieuw(id, box, i - 1)
      set.push(p)
      if (!plek.has(id) || levelsFor(id)[0] === level) plek.set(id, p)
    }
  }
  const torens = torenLagen.map((band) =>
    Object.entries(bladvakken[band]).map(([code, box]) => {
      const actual = echt.get(code)
      const p = actual ? { ...actual, band, laag: 3 } : { ...nieuw(code, box, 3), band }
      if (!plek.has(code)) plek.set(code, p)
      return p
    }),
  )
  for (const [code, panden] of pandenWiki) {
    if (plek.has(code) || !has(C, code)) continue
    const pand = panden.find((g) => g.code === code),
      { x, z, w, d } = pand
    const p = nieuw(code, [x - w / 2, z - d / 2, x + w / 2, z + d / 2], 0, {
      gebouw: true,
      schets: false,
      pand,
    })
    plek.set(code, p)
    echt.set(code, p)
    lagen.get(0).push(p)
  }
  // Alignering van de schets van het plein op de hartlijn en de voorgevel
  // van het hoofdgebouw (x 278–827 bij ca. 116 m). Geen historische maatvoering.
  for (const [code, [u, v]] of Object.entries(pleinpunten)) {
    const x = (u - 552) / 4.73,
      z = (v - 160) / 4.73
    const p = nieuw(code, [x - 2, z - 2, x + 2, z + 2], 0, {
      indicatie: true,
      historisch: C[code].phase === 'Eerder',
    })
    plek.set(code, p)
    lagen.get(0).push(p)
  }
  const all = new Map(
    order.map((code) => [code, plek.get(code) || { code, naam: C[code].title, laag: 9, los: true }]),
  )
  for (const groep of lagen.values()) groep.sort((a, b) => a.oppervlak - b.oppervlak)
  return { echt, plek, all, lagen, torens }
}
// Presets delen hun assen met de maquette. Zelf zoomen en pannen blijft mogelijk.
const gebieden = Object.fromEntries(
  Object.entries(cuts).map(([k, [naam, x, y, w, h]]) => [k, [naam, x, -y, w, h]]),
)
// Vaste buitenaanzichten. De hoek blijft herkenbaar op een staand scherm.
const gezichten = {
  gevel: ['Pleinzijde', 0, -12, 128, 49, -0.155],
  spoor: ['Spoorzijde', 0, -21, 128, 62, Math.PI - 0.155],
  plein: ['Stationsplein', -16, 24, 148, 59, -0.13],
  eiland: ['Noordeiland', 36, 22, 32, 31, -0.52],
  huisjes: ['Perronhuisjes', 1, -59, 78, 24, -0.165],
  dienst: ['Dienstgebouwen', 9, -22, 218, 58, -0.07],
}
Object.assign(gebieden, {
  ...gezichten,
  oud: ['Vroegere bijgebouwen', -4, 27, 191, 70],
  kelderZ: ['Kelder bij het buffet', -48, -8, 26, 19],
  kelderN: ['Kelders bij loods en ketelhuis', 89, -17, 27, 19],
  kelders: ['Wachtkamer, loods en ketelhuis', 24, -13, 164, 34],
  goods: ['Snelgoederenloods', 72, -20, 43, 33],
  engine: ['Ketelhuis en werkplaatsen', 101, -19, 27, 32],
  zuid: ['Restaurateurswoning', -48, -8, 28, 21],
  noord: ['Beambtenwoning', 47, -8, 27, 21],
  machinist: ['Machinistenwoning', 85, -13, 20, 17],
  loodskap: ['Zolder van de loods', 72, -22, 43, 24],
  tunnel: ['Onder de perrons', 4, -42, 132, 52],
  hoofdperron: ['Hoofdperron', 0, -22, 125, 24],
  middenperron: ['Middenperron', 2, -57, 136, 20],
  torenZ: ['Zuidtoren', -46, -5, 20, 17],
  torenA: ['Hoge traptoren', 16, -0.2, 20, 17],
  torenN: ['Noordtoren', 53, -5, 20, 17],
})
const oudGebied = {
  all: 'station',
  ground: 'hoofdgebouw',
  west: 'zuidvleugel',
  east: 'noordvleugel',
  customs: 'douanegebouw',
  rail: 'perrons',
  flat: 'machinist',
  upper: 'hoofdgebouw',
  towers: 'hoofdgebouw',
  tunnels: 'tunnel',
  galerij: 'hal',
  vleugels: 'hoofdgebouw',
  torenplan: 'hoofdgebouw',
}
const kleuren = { g: '#218564', b: '#4189bd', y: '#d89a28', r: '#bd5941', x: '#8661ad', n: '#8d9996' }
function kaartStatus(p) {
  if (!p) return ''
  const id = p.code
  if (id === 'HOK') return 'Los hokje tussen de coniferen. De functie is onbekend.'
  if (zones[id]) return zones[id][1]
  if (p.los)
    return (
      (phaseNames[C[id].phase] || 'Onderzoeksdossier') + ' · Geen afzonderlijke positie op de maquette.'
    )
  if (p.historisch)
    return 'Eerdere aanleg · Zoekgebied uit de oude pleinschets. Geen onderdeel van het station in 1935–1939.'
  if (p.indicatie)
    return 'Zoekgebied op basis van de schets van het plein. De plaats is bij benadering aangegeven.'
  if (p.band && !p.schets)
    return 'Traptoren · ' + stages[p.band] + '. Een doorsnede bevestigt niet op elke hoogte een vloer.'
  if (p.schets && !p.gebouw)
    return 'Ligging volgens de schematische plattegrond. De stippellijn markeert het zoekgebied.'
  return phaseNames[C[id].phase] || ''
}
function tekenBronlagen(c, set, a, vw, pos) {
  const { mode, tint, id, area } = a
  c.save()
  for (const p of set.slice().reverse()) {
    const { code } = p,
      selected = code === id
    if (p.historisch && area !== 'oud' && !selected) continue
    const grade = has(facts, code) ? C[code].grades[mode] || 'n' : ''
    const kleur = mode && grade && (!tint || grade === tint) ? kleuren[grade] : ''
    if (!kleur && !selected && !p.band && !(p.schets && !p.gebouw && (vw.s > 6 || p.indicatie))) continue
    if (p.gebouw && !selected) continue
    if (vw.kap > 0.4 && !p.indicatie && !selected && !kleur) continue
    const [u, v] = pos(p.x, p.z)
    if (p.indicatie) {
      c.setLineDash([3, 3])
      c.strokeStyle = selected ? '#923e27' : '#83512f'
      c.lineWidth = 1.6
      c.beginPath()
      c.arc(u, v, selected ? 15 : 9, 0, Math.PI * 2)
      c.fillStyle = '#fffae8c9'
      c.fill()
      c.stroke()
      c.setLineDash([])
      c.fillStyle = '#603012'
      c.font = 'bold 12px system-ui'
      c.textAlign = 'center'
      c.fillText('?', u, v + 4)
      continue
    }
    if (!p.schets && !kleur && !zones[code] && !p.band && !(selected && p.pand && !vw.kap)) continue
    c.beginPath()
    const vormen = p.pand
      ? pandenWiki.get(code).map(Reiskaart.voetprint)
      : [
          [
            [p.a, p.b],
            [p.c, p.b],
            [p.c, p.d],
            [p.a, p.d],
          ],
        ]
    for (const vorm of vormen) {
      c.moveTo(...pos(...vorm[0]))
      for (const [x, z] of vorm.slice(1)) c.lineTo(...pos(x, z))
      c.closePath()
    }
    c.setLineDash(p.schets || zones[code] ? [4, 3] : [])
    c.fillStyle = kleur ? kleur + (tint ? 'b0' : '86') : selected ? '#b3482730' : '#fffae11a'
    c.strokeStyle = selected ? '#8a3820' : kleur || '#7c583cbf'
    c.lineWidth = selected ? 2 : 1
    c.fill()
    c.stroke()
  }
  c.restore()
}
function bouwFilter() {
  const select = $('scope')
  select.replaceChildren(
    ...[
      ['', 'Alles op deze laag'],
      ['all', 'Alle dossiers'],
      ['Binnenruimtes', 'Binnenruimtes'],
      ['Bijgebouwen', 'Bijgebouwen'],
      ['Eerder', 'Eerdere indelingen'],
      ['Zoekpost', 'Ligging onzeker'],
      ['los', 'Zonder vaste positie'],
    ].map(([v, n]) => new Option(n, v)),
  )
  select.options[1].text = 'Alle ' + keys.length + ' dossiers'
  const groep = document.createElement('optgroup')
  groep.label = 'Gebouwdeel'
  for (const g of groupNames) groep.append(new Option(g, g))
  select.append(groep)
  const opties = Object.entries(gebieden).filter(([k]) => k !== 'station')
  const secties = ['Buitenkant', 'Doorsneden'].map((label, i) => {
    const deel = document.createElement('optgroup')
    deel.label = label
    for (const [key, [naam]] of opties)
      if (has(gezichten, key) === !i) deel.append(new Option(naam, key))
    return deel
  })
  $('region').replaceChildren(
    new Option(gebieden.station[0], 'station'),
    ...secties,
    new Option('Eigen uitsnede', 'custom'),
  )
  $('region').lastElementChild.disabled = true
  $('stages').innerHTML = torenLagen
    .map((key) => `<button data-stage="${key}">${esc(stages[key])}</button>`)
    .join('')
}
function valtBinnen(k, scope, opLaag) {
  const d = C[k]
  if (!scope) return opLaag
  if (scope === 'all') return true

  if (scope === 'los') return !K.find(k)
  if (scope === 'Zoekpost') return !!zones[k] || ['Onderzoeksgebied', 'Zoekpost'].includes(d.phase)
  if (scope === 'Bijgebouwen') return isFront(k)
  if (scope === 'Binnenruimtes') return !isFront(k)
  return [d.group, d.phase, d.part].includes(scope)
}

// De wiki tekent de maquette lokaal met dezelfde kaartmodules als de wandeling.
const K = (() => {
  const R = Reiskaart,
    data = R.plattegrond,
    plan = R.indeling(R.ruimten)
  const druk = R.drukker(data, plan),
    relief = R.maquette(data)
  const { echt, plek, all, lagen, torens } = atlasData(plan)
  const find = (code) => plek.get(code),
    ids = [...plek.keys()]
  const names = ['Kelders en tunnels', 'Begane grond', 'Eerste verdieping', 'Daken en zolders', 'Torens']
  bouwFilter()
  const clamp = R.grens,
    board = $('planCanvas'),
    views = new Map()
  const a = {
    id: '',
    x: 0,
    z: -10,
    laag: 0,
    ratio: 0,
    angle: 0,
    cut: false,
    stage: 'spits',
    mode: '',
    tint: '',
    scope: '',
    area: 'station',
  }
  let vw,
    frame = 0,
    last = '',
    keep = '',
    hover = '',
    touches = new Map(),
    moving = false,
    pinch = null,
    origin
  const context = (canvas) => {
    let w = canvas.clientWidth,
      h = canvas.clientHeight
    if (!w || !h) return null
    const d = Math.min(devicePixelRatio || 1, 2.2, 2400 / Math.max(w, h))
    if (canvas.width !== Math.round(w * d) || canvas.height !== Math.round(h * d)) {
      canvas.width = Math.round(w * d)
      canvas.height = Math.round(h * d)
    }
    const c = canvas.getContext('2d', { alpha: false })
    c.setTransform(d, 0, 0, d, 0, 0)
    return { w, h, c, d }
  }
  const kwart = Math.PI / 2
  const starthoek = (w, h) => (w < h * 0.95 ? -kwart : 0) - 0.18
  const draaihoek = (hoek, w, h) => ((((hoek - starthoek(w, h)) / kwart) % 4) + 4) % 4
  const snijmaat = (w, h, dx, dz, hoek) => {
    const co = Math.abs(Math.cos(hoek)),
      si = Math.abs(Math.sin(hoek))
    return Math.min(w / (dx * co + dz * si), h / ((dx * si + dz * co) * R.samenpersing))
  }
  // Kader de opgetilde daken mee in. Zo blijven ook de schoorsteen en
  // de klokken van het tramhuisje op een klein kaartje helemaal zichtbaar.
  function pandBeeld(id, w, h, hoek) {
    const panden = pandenWiki.get(id)
    const top =
      Math.max(...panden.map((g) => g.nok), id === 'GTN' ? R.maten.tram.spits : 0) *
      Math.sqrt(1 - R.samenpersing ** 2)
    const punten = panden.flatMap(R.voetprint).map(([x, z]) => R.projecteer(x, z, hoek, R.samenpersing))
    const ax = punten.map((p) => p[0]),
      ay = punten.map((p) => p[1])
    const l = Math.min(...ax),
      r = Math.max(...ax),
      b = Math.max(...ay),
      t = Math.min(...ay) - top
    const [x, z] = R.opVloer((l + r) / 2, (t + b) / 2, hoek, R.samenpersing)
    return { x, z, s: Math.min(w / Math.max(r - l, 7), h / Math.max(b - t, 5), 58) }
  }
  // Dezelfde uitsnede voor een gebouwdeel, het register en de grote kaart.
  function regio(key, w, h, hoek) {
    const [, x, z, dx, dz, vast] = gebieden[key]
    hoek = vast ?? hoek
    return { x, z, hoek, s: snijmaat(w, h, dx, dz, hoek), kap: has(gezichten, key) ? 1 : 0 }
  }
  function mini(canvas, k) {
    if (!canvas) return
    const box = context(canvas)
    if (!box) return
    const { w, h, c } = box,
      p = find(k)
    const { regio: deel, laag, panorama, stand } = canvas.dataset
    const detail = k && canvas.closest('.plekZij') && document.body.classList.contains('plek')
    const stamp = [
      k,
      deel,
      laag,
      panorama,
      detail && stand,
      !!detail,
      w,
      h,
      canvas.width,
      canvas.height,
    ].join('/')
    if (canvas.dataset.geschilderd === stamp) return
    canvas.dataset.geschilderd = stamp
    const s = p
      ? Math.min(
          22,
          Math.max(
            3,
            Math.min(w / Math.max(24, (p.c - p.a) * 1.5), h / Math.max(14, (p.d - p.b) * 1.12)),
          ),
        )
      : Math.min(w / 129, h / 47)
    const q = {
      x: p?.x || 0,
      z: p?.z ?? -7,
      w,
      h,
      s,
      laag: p?.laag ?? 0,
      actief: p?.code,
      hoek: p ? -0.1 : -0.14,
      diepte: R.samenpersing,
      kap: p ? 0 : 1,
      meubels: [],
      minuut: 610,
    }
    if (deel && has(gebieden, deel)) {
      Object.assign(q, regio(deel, w, h, -0.14), { laag: Number(laag) || 0 })
      if (panorama) {
        const hal = deel === 'hal'
        q.s = clamp(w / (hal ? 53 : 137), h / (hal ? 27 : 51), h / (hal ? 18 : 35))
        if (deel === 'gevel') {
          q.hoek = -0.115
          q.z = w < 600 ? -9.2 : -15
        }
      }
    } else if (pandenWiki.has(k)) {
      q.hoek = -0.24
      Object.assign(q, pandBeeld(k, w * 0.78, h * 0.74, q.hoek), { kap: 1 })
    }
    if (detail) {
      if (!p) Object.assign(q, regio('gevel', w * 0.96, h, -0.14))
      else if (stand === 'omgeving') {
        // Houd dezelfde verdieping en dezelfde markering bij het uitzoomen.
        q.s = Math.min(q.s * 0.38, w / (p.indicatie ? 164 : 76))
        if (q.kap) q.z -= 4
      } else if (p.pand || pandenWiki.has(k)) {
        q.hoek = -0.38
        Object.assign(q, pandBeeld(k, w * 0.78, h * 0.65, q.hoek))
      } else if (p.indicatie) {
        q.s = w / 49
      } else {
        q.s = Math.min(
          28,
          snijmaat(
            w * 0.93,
            h * 0.88,
            Math.max(18, 1.28 * (p.c - p.a)),
            Math.max(12, 1.34 * (p.d - p.b)),
            q.hoek,
          ),
        )
      }
    }
    druk(c, q)
    relief(c, q)
    if (deel) {
      views.set(canvas, q)
      const stip = canvas.parentElement.querySelector('.deelStip')
      if (stip && !stip.hidden) aanwijzen(canvas, stip.textContent)
    }
    if (p) {
      const [u, v] = R.projecteer((p.x - q.x) * q.s, (p.z - q.z) * q.s, q.hoek, q.diepte)
      const g = detail && q.kap && pandenWiki.get(k)?.find((g) => g.code === k)
      const x = w / 2 + u,
        y = h / 2 + v - (g ? g.goot * q.s * Math.sqrt(1 - q.diepte ** 2) : 0)
      const vaag = p.schets || zones[k]
      if (vaag) {
        c.setLineDash([3, 3])
        c.strokeStyle = '#8c4228'
        c.lineWidth = 1.6
        c.beginPath()
        c.arc(x, y, detail ? 17 : 13, 0, Math.PI * 2)
        c.stroke()
        c.setLineDash([])
      }
      if (detail) {
        c.save()
        c.fillStyle = '#9637192e'
        c.beginPath()
        c.arc(x, y, 12, 0, Math.PI * 2)
        c.fill()
        const tekst = p.indicatie ? '?' : k
        c.font = '600 11px system-ui'
        c.textAlign = 'center'
        c.textBaseline = 'middle'
        const l = c.measureText(tekst).width + 14,
          dy = Math.max(2, y - (vaag ? 46 : 37))
        c.fillStyle = '#752e19'
        c.beginPath()
        c.roundRect(x - l / 2, dy, l, 21, 6)
        c.fill()
        c.fillStyle = '#fff'
        c.fillText(tekst, x, dy + 11)
        c.restore()
      }
      c.beginPath()
      c.arc(x, y, detail ? 6 : 4.7, 0, Math.PI * 2)
      c.fillStyle = '#9b3b22'
      c.fill()
      c.strokeStyle = '#fffae9'
      c.lineWidth = 2
      c.stroke()
    }
  }
  // Het gebouwdeel gebruikt de projectie van het getekende blad. Alleen
  // een bekende plek op deze verdieping krijgt een marker bij het lezen.
  function aanwijzen(canvas, id) {
    const stip = canvas?.parentElement.querySelector('.deelStip')
    if (!stip) return
    const q = views.get(canvas),
      p = echt.get(id)
    if (!q?.s || !p || zones[id] || p.laag !== q.laag) {
      stip.hidden = true
      return
    }
    const pand = q.kap && pandenWiki.get(id)?.find((g) => g.code === id)
    if (q.kap && !pand) {
      stip.hidden = true
      return
    }
    const punt = pand || p
    const [u, v] = R.projecteer((punt.x - q.x) * q.s, (punt.z - q.z) * q.s, q.hoek, q.diepte)
    const x = q.w / 2 + u,
      y = q.h / 2 + v - (pand ? pand.goot * q.s * Math.sqrt(1 - q.diepte ** 2) : 0)
    if (x < 8 || x > q.w - 8 || y < 8 || y > q.h - 8) {
      stip.hidden = true
      return
    }
    stip.style.left = x + 'px'
    stip.style.top = y + 'px'
    stip.style.setProperty('--verschuif', clamp(x, 35, q.w - 35) - x + 'px')
    stip.classList.toggle('onder', y < 38)
    stip.textContent = id
    stip.hidden = false
  }
  const observer = new ResizeObserver((items) => {
    for (const t of items) {
      if (t.target === board) {
        if (t.contentRect.width && (board.clientWidth !== vw?.w || board.clientHeight !== vw?.h))
          schedule()
      } else if (t.contentRect.width) mini(t.target, t.target.dataset.locator)
    }
  })
  observer.observe(board)
  function locators() {
    for (const el of views.keys())
      if (!el.isConnected) {
        observer.unobserve(el)
        views.delete(el)
      }
    for (const el of document.querySelectorAll('canvas[data-locator],canvas[data-regio],#dirCanvas')) {
      if (!views.has(el)) {
        views.set(el, 1)
        observer.observe(el)
      } else if (el.dataset.regio) mini(el, el.dataset.locator)
    }
  }
  // Vaste richting op de kleine kaart. De omtrek volgt het zichtbare gebied.
  const inset = $('inset'),
    plaat = document.createElement('canvas'),
    stil = matchMedia('(prefers-reduced-motion: reduce)')
  let schets, lichtbak
  function overzicht(bezet) {
    inset.hidden = a.ratio < 2.1 || vw.h < 344
    if (inset.hidden) return
    const box = context($('overview'))
    if (!box) return
    const { w, h, c } = box,
      s = w / 228
    if (!schets || schets.w !== w || schets.h !== h) {
      plaat.width = Math.round(w * 2)
      plaat.height = Math.round(h * 2)
      const pen = plaat.getContext('2d')
      pen.scale(2, 2)
      schets = {
        x: 9,
        z: -12,
        w,
        h,
        s,
        laag: 0,
        hoek: 0,
        diepte: R.samenpersing,
        kap: 1,
        meubels: [],
        minuut: 610,
      }
      druk(pen, schets)
      relief(pen, schets)
    }
    c.drawImage(plaat, 0, 0, w, h)
    const xy = (x, z) => [w / 2 + (x - schets.x) * s, h / 2 + (z - schets.z) * s * schets.diepte]
    c.beginPath()
    for (const [u, v] of [
      [0, 0],
      [vw.w, 0],
      [vw.w, vw.h],
      [0, vw.h],
    ])
      c.lineTo(...xy(...world(u, v)))
    c.closePath()
    c.fillStyle = '#fffbda42'
    c.fill()
    c.lineWidth = 3.5
    c.strokeStyle = '#fffae7d9'
    c.stroke()
    c.lineWidth = 1.6
    c.strokeStyle = '#963821'
    c.stroke()
    c.beginPath()
    c.arc(...xy(a.x, a.z), 2.6, 0, Math.PI * 2)
    c.fillStyle = '#963821'
    c.fill()
    bezet.push([vw.w - w - 24, 0, vw.w, h + 22])
  }
  inset.onclick = (e) => {
    if (!e.detail) {
      $('stationFit').click()
      return
    }
    const r = $('overview').getBoundingClientRect()
    a.area = 'custom'
    $('region').value = a.area
    a.x = schets.x + (e.clientX - r.left - r.width / 2) / schets.s
    a.z = schets.z + (e.clientY - r.top - r.height / 2) / schets.s / schets.diepte
    bound()
    suppress()
    paint()
    save()
  }
  function vervaag() {
    lichtbak?.remove()
    if (
      !stil.matches &&
      document.documentElement.dataset.input !== 'keyboard' &&
      board.animate &&
      board.width > 0
    ) {
      const old = document.createElement('canvas')
      old.width = board.width
      old.height = board.height
      old.className = 'former'
      old.getContext('2d').drawImage(board, 0, 0)
      board.after(old)
      lichtbak = old
      const prev = old.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 170, easing: 'ease-out' })
      prev.onfinish = () => {
        old.remove()
        if (lichtbak === old) lichtbak = null
      }
    }
  }
  function wissel() {
    vervaag()
    a.laag = +$('storey').value
    locate.value = ''
    a.scope = ''
    a.tint = ''
    a.cut = true
    if (has(gezichten, a.area)) a.area = 'custom'
    if (a.laag === 3 && torenCode(a.id)) a.stage = towerStage(a.id)
    if (!byLayer(a.id)) a.id = ''
    if (a.laag === 3 && a.area === 'station' && a.ratio === 1) gebied('hoofdgebouw')
  }
  // De muisrand is een losse SVG. Het station wordt alleen bij een
  // wijziging van positie, laag of selectie opnieuw geschilderd.
  board.insertAdjacentHTML('afterend', '<svg aria-hidden="true" id="mapHover"><path/></svg>')
  const rand = $('mapHover').firstElementChild
  function mark(id) {
    hover = id
    const k = byLayer(id)
    if (!k || !vw) {
      rand.removeAttribute('d')
      return
    }
    const panden = (vw.kap || k.pand) && pandenWiki.get(id)
    const vormen = panden
      ? panden.map((g) => buitenRand(g, vw, pos))
      : [
          [
            [k.a, k.b],
            [k.c, k.b],
            [k.c, k.d],
            [k.a, k.d],
          ].map((p) => pos(...p)),
        ]
    rand.setAttribute('d', vormen.map((p) => 'M' + p.map((q) => q.join(',')).join('L') + 'Z').join(''))
  }
  function paint(measureOnly = false) {
    if (frame) cancelAnimationFrame(frame)
    frame = 0
    if ($('spatial').hidden || $('plot').hidden) return
    const box = context(board)
    if (!box) return
    const { w, h, c, d } = box
    const diepte = R.samenpersing
    const hoek = starthoek(w, h) + a.angle * kwart
    const fit = schaal(w, h, hoek)
    const s = clamp(fit * (a.ratio || 1), fit * 0.73, 68)
    const kap = a.laag === 0 && !a.mode && !a.cut ? 1 : 0
    const snede = a.laag === 3 ? torenLagen.indexOf(a.stage) : a.laag
    vw = {
      x: a.x,
      z: a.z,
      actief: a.id,
      w,
      h,
      hoek,
      s,
      laag: snede,
      diepte,
      kap,
      meubels: kap ? null : [],
      minuut: 610,
      fit,
      daken: kap ? [] : null,
      d,
      c,
    }
    if (measureOnly === true) return
    board.dataset.zicht = kap ? 'buiten' : 'binnen'
    druk(c, a.laag !== 0 ? { ...vw, klein: s < 8.5 } : vw)
    relief(c, vw)
    tekenBronlagen(c, laag(), a, vw, pos)
    const busy = [
      [0, 0, 61, 64],
      [w - 64, h - 202, w, h],
      [0, h - 42, 108, h],
    ]
    overzicht(busy)
    if (kap) dienstDaken(vw, pos)
    const p = byLayer(a.id)
    if (p) {
      const dak = vw.daken?.find((g) => g.code === p.code)
      let [u, v] = pos(p.x, p.z)
      if (dak) {
        u = w / 2 + dak.x
        const boven = h / 2 + dak.hoog,
          onder = h / 2 + dak.laag
        const omgekeerd = boven < 32 && onder < h - 32
        v = omgekeerd ? onder + 18 : boven - 18
        if (v < 9 && onder > 20) v = 16
        c.beginPath()
        c.moveTo(u, v)
        c.lineTo(u, omgekeerd ? onder : boven)
        c.lineWidth = 3.5
        c.strokeStyle = '#fffae7'
        c.stroke()
        c.lineWidth = 1.5
        c.strokeStyle = '#973a22'
        c.stroke()
        vw.prik = [u, v]
      }
      if (!p.indicatie && (p.schets || kap || s * Math.min(p.c - p.a, p.d - p.b) < 20)) {
        c.beginPath()
        c.arc(u, v, 6, 0, Math.PI * 2)
        c.fillStyle = '#973a22'
        c.fill()
        c.strokeStyle = '#fff9ee'
        c.lineWidth = 2
        c.stroke()
        busy.push([u - 9, v - 9, u + 9, v + 9])
      }
    }
    if (hover) mark(hover)
    if (a.laag !== 3) R.opschriften(c, plan, vw, busy)
    for (const k of laag()) {
      if ((!k.schets && !k.band) || k.gebouw || (k.historisch && a.area !== 'oud' && k.code !== a.id))
        continue
      const [u, v] = pos(k.x, k.z)
      if (!k.band && !k.indicatie && k.code !== a.id && s < 10) continue
      const t = k.band
        ? { A4: 'Hoge traptoren', Z: 'Zuidtoren', N: 'Noordtoren' }[k.code.split('-')[0]]
        : k.indicatie
          ? k.naam
          : k.code
      c.font = '550 12px system-ui'
      const width = c.measureText(t).width + 10,
        top = v + (k.indicatie ? 14 : -27)
      if (
        u < width / 2 ||
        u > w - width / 2 ||
        top < 0 ||
        top > h - 20 ||
        busy.some(
          ([x, y, x2, y2]) => x < u + width / 2 && x2 > u - width / 2 && y < top + 18 && y2 > top,
        )
      )
        continue
      c.fillStyle = '#fffbf0ee'
      c.fillRect(u - width / 2, top, width, 18)
      c.textAlign = 'center'
      c.fillStyle = '#694425'
      c.fillText(t, u, top + 13)
      busy.push([u - width / 2, top, u + width / 2, top + 18])
    }
    c.save()
    c.translate(32, 34)
    const north = R.richting(hoek - (data.noord * Math.PI) / 180, diepte)
    c.fillStyle = '#fffaebec'
    c.strokeStyle = '#756449'
    c.lineWidth = 1
    c.beginPath()
    c.arc(0, 0, 16, 0, Math.PI * 2)
    c.fill()
    c.stroke()
    c.rotate(north)
    c.beginPath()
    c.moveTo(13, 0)
    c.lineTo(-8, -4)
    c.lineTo(-4, 0)
    c.lineTo(-8, 4)
    c.closePath()
    c.fillStyle = '#993b22'
    c.fill()
    c.rotate(-north)
    c.textAlign = 'center'
    c.font = 'bold 12px Georgia'
    c.fillText('N', Math.cos(north) * 23, Math.sin(north) * 23 + 4)
    c.restore()
    const m = [0.5, 1, 2, 5, 10, 20, 50, 100].filter((i) => i * s < 75).at(-1) || 0.5
    c.textAlign = 'left'
    c.fillStyle = '#fff7e2e8'
    c.fillRect(10, h - 37, m * s + 18, 29)
    c.fillStyle = '#514633'
    c.font = '12px system-ui'
    c.fillText(m + ' m', 19, h - 20)
    c.fillRect(19, h - 16, m * s, 1.5)
    $('modelPlus').disabled = s >= 67.99
    $('modelMinus').disabled = s <= fit * 0.731
    const label = kap ? 'Naar binnen' : 'Buitenkant'
    if ($('cutaway').textContent !== label) $('cutaway').textContent = label
  }
  function schedule() {
    if (!frame) frame = requestAnimationFrame(paint)
  }
  const pos = (x, z) => {
    const { w, h, s, hoek, diepte } = vw,
      [u, v] = R.projecteer((x - a.x) * s, (z - a.z) * s, hoek, diepte)
    return [w / 2 + u, h / 2 + v]
  }
  const world = (u, v) => {
    const { w, h, s, hoek, diepte } = vw,
      [x, z] = R.opVloer((u - w / 2) / s, (v - h / 2) / s, hoek, diepte)
    return [a.x + x, a.z + z]
  }
  const laag = () => (a.laag === 3 ? torens[torenLagen.indexOf(a.stage)] : lagen.get(a.laag))
  const byLayer = (id) => laag().find((k) => k.code === id)
  function detect(u, v) {
    const [x, z] = world(u, v)
    if (vw.kap) {
      if (vw.prik && Math.hypot(u - vw.prik[0], v - vw.prik[1]) < 11) return a.id
      // De paden van de minimap liggen rond het midden van het tekenvlak.
      // isPointInPath verwacht daarentegen de fysieke pixels van het canvas.
      const dak = vw.daken.findLast((p) =>
        vw.c.isPointInPath(p.vorm, (u - vw.w / 2) * vw.d, (v - vw.h / 2) * vw.d),
      )
      if (dak) return pandCode(dak.code)
    }
    const hit = (k) => !k.historisch || a.area === 'oud' || k.code === a.id
    const match = laag().find((k) => hit(k) && R.binnen(k, x, z))
    if (match) return match.code
    if (vw.kap) {
      // Controleer ook de bovenkant van het hoofdgebouw, in de kijkrichting.
      for (const hoogte of [5, 10, 15, 20]) {
        const [a, b] = world(u, v + hoogte * vw.s * Math.sqrt(1 - vw.diepte ** 2))
        if (Math.abs(a) <= R.maten.hal.breed / 2 && b >= -15.5 && b <= 2.25) return 'B1-04'
        const vleugel = R.maten.vleugels.find(
          (g) =>
            a >= g.links && a <= g.rechts && b >= -g.voor - g.diep && b <= -g.voor && hoogte <= g.nok,
        )
        if (vleugel) return a < 0 ? 'B2-01' : 'B8-01'
      }
    }
    if (a.laag === 0) {
      const pand = R.panden.find((g) => !g.code.startsWith('C5-') && R.inPand(g, x, z))
      if (pand) return pandCode(pand.code)
    }
    let limit = (6 / vw.s) ** 2,
      nearest = ''
    for (const k of laag()) {
      if (!hit(k)) continue
      const d = (x - clamp(x, k.a, k.c)) ** 2 + (z - clamp(z, k.b, k.d)) ** 2
      if (d < limit) {
        nearest = k.code
        limit = d
      }
    }
    return nearest
  }
  function zoom(factor, cx = vw.w / 2, cy = vw.h / 2) {
    a.area = 'custom'
    $('region').value = a.area
    const oud = clamp(a.ratio * vw.fit, vw.fit * 0.73, 68),
      s = clamp(oud * factor, vw.fit * 0.73, 68)
    const [x, z] = R.opVloer(cx - vw.w / 2, cy - vw.h / 2, vw.hoek, vw.diepte)
    const delta = 1 / oud - 1 / s
    a.x += x * delta
    a.z += z * delta
    a.ratio = s / vw.fit
    suppress()
    lichtbak?.remove()
    bound()
    schedule()
    save()
  }
  function bound() {
    a.x = clamp(a.x, -120, 132)
    a.z = clamp(a.z, -82, 62)
  }
  // Een vaste schaal voor alle doorsneden maakt verticaal vergelijken mogelijk.
  function schaal(w, h, hoek) {
    const si = Math.abs(Math.sin(hoek)),
      co = Math.abs(Math.cos(hoek))
    return Math.min(
      (w - 32) / (217 * co + 122 * si + 12),
      (h - 30) / ((217 * si + 122 * co) * R.samenpersing + 15),
    )
  }
  function draai(hoek, s = vw.s) {
    a.angle = draaihoek(hoek, vw.w, vw.h)
    a.ratio = Math.max(0.73, s / schaal(vw.w, vw.h, hoek))
    a.area = 'custom'
    $('region').value = a.area
  }
  function fit() {
    a.ratio = 1
    a.x = 9
    a.z = -13
    a.angle = 0
    a.cut = false
    a.area = 'station'
    paint(true)
  }
  function gebied(key) {
    if (!has(gebieden, key) || key === 'station') {
      fit()
      return
    }
    const { w, h } = vw
    const { x, z, hoek, s, kap } = regio(key, w - 36, h - 35, vw.hoek)
    if (kap) {
      a.laag = 0
      a.angle = draaihoek(hoek, w, h)
      paint(true)
    }
    a.x = x
    a.z = z
    a.area = key
    a.ratio = clamp(s / vw.fit, 0.73, 68 / vw.fit)
    a.cut = !kap && key !== 'oud'
  }
  function focus(id) {
    const p = byLayer(id) || find(id)
    if (!p) return
    const { w, h, fit, hoek, diepte } = vw
    a.x = p.x
    a.z = p.z
    a.laag = p.laag
    a.id = id
    a.area = p.historisch ? 'oud' : 'custom'
    if (pandenWiki.has(id) && !a.mode && p.laag === 0) {
      const buiten = pandBeeld(id, w * 0.73, h * 0.63, hoek)
      a.x = buiten.x
      a.z = buiten.z
      a.cut = false
      a.ratio = clamp(buiten.s / fit, 0.73, 68 / fit)
      return
    }
    const w0 = Math.max(p.c - p.a, 10),
      h0 = Math.max(p.d - p.b, 9)
    const si = Math.abs(Math.sin(hoek)),
      co = Math.abs(Math.cos(hoek))
    const s = clamp(
      Math.min((w - 68) / (co * w0 + si * h0), (h - 64) / ((si * w0 + co * h0) * diepte)),
      fit,
      36,
    )
    a.ratio = s / fit
    a.cut = !p.indicatie
  }
  const locate = $('locate'),
    results = $('mapLocations'),
    menu = $('mapSelect'),
    toggle = $('mapSearch'),
    pane = locate.parentElement
  const kamers = [...all.values()].sort((a, b) => a.code.localeCompare(b.code, 'nl', { numeric: true }))
  const naamIndex = new Map(kamers.map((k) => [k.code, compact(k.naam + ' ' + C[k.code].title)]))
  const klas = (k) => (has(facts, k) ? C[k].grades[a.mode] || 'n' : '')
  const geldig = (k) => !k.historisch || a.area === 'oud' || a.scope === 'Eerder' || k.code === a.id
  function lijstInfo() {
    const subset = new Set(
      laag()
        .filter(geldig)
        .map((k) => k.code),
    )
    const term = norm(locate.value)
    const hier = (k) => subset.has(k.code)
    let base = kamers.filter((k) => valtBinnen(k.code, a.scope, hier(k) || !!term))
    if (term) {
      const score = (k) =>
        compact(k.code) === compact(term) ? 0 : naamIndex.get(k.code).includes(compact(term)) ? 1 : 2
      const matches = new Set(byTerm(term, allText))
      base = base
        .filter((k) => matches.has(k.code) || naamIndex.get(k.code).includes(compact(term)))
        .sort((x, y) => score(x) - score(y) || hier(y) - hier(x))
    }
    return { base, term, hier, matching: a.tint ? base.filter((k) => klas(k.code) === a.tint) : base }
  }
  function naam(k) {
    return k.los ? 'Zonder vaste positie' : k.historisch ? 'Eerdere aanleg' : names[k.laag + 1]
  }
  function list() {
    const { base, term, hier, matching } = lijstInfo()
    const indexKey = [a.laag, a.stage, a.mode, a.scope, a.tint, a.area === 'oud', term].join('/')
    const teller = $('mapCount')
    if (results.dataset.list !== indexKey) {
      results.dataset.list = indexKey
      teller.textContent = matching.length
      results.innerHTML =
        matching
          .map(
            (k) =>
              `<button data-pin="${k.code}" data-grade="${a.mode ? klas(k.code) : ''}"><span>${k.code}</span>${esc(k.naam)}${term || !hier(k) ? '<small>' + esc(naam(k)) + '</small>' : ''}</button>`,
          )
          .join('') ||
        '<p class="hint" role="status">Geen locaties gevonden. Probeer minder filters.</p>'
      results.scrollTop = 0
      if (a.mode) {
        $('legendTitle').textContent = legendTitles[a.mode]
        $('legend').innerHTML = Object.entries(gradesByMode[a.mode])
          .map(([v, text]) => {
            const n = base.filter((k) => klas(k.code) === v).length
            return `<button data-tint="${v}" data-grade="${v}" aria-pressed="${v === a.tint}" ${!n && a.tint !== v ? 'disabled' : ''}><i class="mapDot"></i>${esc(text)} <b>${n}</b></button>`
          })
          .join('')
      }
      const options = a.scope || a.tint ? matching : kamers
      if (!term) {
        const prompt =
          a.scope || a.tint ? matching.length + ' locaties in selectie' : 'Kies een ruimte of gebouw'
        menu.replaceChildren(new Option(prompt, ''))
        for (const i of [a.laag, ...[-1, 0, 1, 2, 3, 9].filter((i) => i !== a.laag)]) {
          const groep = document.createElement('optgroup')
          groep.label = i === 9 ? 'Zonder vaste positie' : names[i + 1]
          for (const k of options)
            if ((hier(k) ? a.laag : k.laag) === i)
              groep.append(new Option(k.code + ' · ' + k.naam, k.code))
          if (groep.children.length) menu.append(groep)
        }
      }
      if (!term) {
        $('planTitle').textContent =
          matching.length +
          ' ' +
          (matching.length === 1 ? 'locatie' : 'locaties') +
          ' · ' +
          names[a.laag + 1]
        const groupNames = uniq(matching.map((k) => C[k.code].group))
        $('areaList').innerHTML = groupNames
          .map(
            (name) =>
              `<div><strong>${esc(name)}</strong>${matching
                .filter((k) => C[k.code].group === name)
                .map((k) => `<a href="#${k.code}"><small>${k.code}</small>${esc(C[k.code].title)}</a>`)
                .join('')}</div>`,
          )
          .join('')
      }
    }
    const old = results.querySelector('[aria-current]')
    if (old?.dataset.pin !== a.id) {
      old?.removeAttribute('aria-current')
      const el = a.id && results.querySelector('[data-pin="' + a.id + '"]')
      if (el) {
        el.setAttribute('aria-current', 'true')
        if (
          !term &&
          (el.offsetTop < results.scrollTop ||
            el.offsetTop + el.offsetHeight > results.scrollTop + results.clientHeight)
        )
          results.scrollTop = el.offsetTop - results.clientHeight / 2
      }
    }
    menu.value = a.id
  }
  function bladen(level, id) {
    const code = id?.split('-')[0]
    const favoriet = id === 'B1-04' ? '3210' : { D1: '3214', D2: '3213', D3: '3215', C4: '3219' }[code]
    const volgorde = uniq([favoriet, ...floors[level].sources].filter((k) => S[k]?.img))
    const labels = {
      3201: 'Station, plein en perron',
      3202: 'Fundering',
      3203: 'Hoofdgebouw',
      3204: 'Kapplan',
      3205: 'Voorgevel',
      3208: 'Woningen en doorsneden',
      3209: 'Doorsnede GH',
      3210: 'Vestibule',
      3211: 'Gaanderij en gewelf',
      3213: 'Bestelgoederengebouw',
      3214: 'Douanegebouw',
      3215: 'Machine- en ketelgebouw',
      3217: 'Perrons',
      3219: 'Tunnels en toegang · 4',
      3220: 'Tunnels en toegang · 5',
      N1: 'Goederenloods · gevels',
      N2: 'Snelgoederenloods',
    }
    collection = volgorde.map((ref) => ({ ref }))
    const shelf = $('drawingShelf')
    if (shelf.dataset.current === volgorde.join()) return
    shelf.dataset.current = volgorde.join()
    shelf.innerHTML = volgorde
      .map(
        (k) =>
          '<div><button data-image="@' +
          k +
          '" aria-label="Vergroot ' +
          esc(S[k].title) +
          '">' +
          (location.protocol === 'file:'
            ? ico('expand') + ' Open origineel'
            : med({ ref: k }, false, true)) +
          '</button><a href="#bronnen/' +
          k +
          '"><b>' +
          esc(labels[k] || S[k].title) +
          '</b><small>' +
          esc(S[k].title) +
          ' ↗</small></a></div>',
      )
      .join('')
  }
  function panel() {
    const p = byLayer(a.id) || all.get(a.id),
      d = C[a.id]
    $('priorFrame').hidden = !vorig
    $('heightMatrix').hidden = a.laag !== 3
    if (a.laag === 3) {
      $('heightMatrix').innerHTML =
        '<b>Alle torenhoogtes</b><div class="towerRow"><span></span><b>Zuidtoren</b><b>Hoge toren</b><b>Noordtoren</b></div>' +
        torenLagen
          .map(
            (stage, i) =>
              '<div class="towerRow"><span>' +
              stages[stage] +
              '</span>' +
              ['Z', 'A4', 'N']
                .map((t) => {
                  const id = t + '-0' + (i + 1)
                  return (
                    '<button class="plain" data-tower="' +
                    id +
                    '" aria-pressed="' +
                    (a.id === id) +
                    '">' +
                    id +
                    '</button>'
                  )
                })
                .join('') +
              '</div>',
          )
          .join('')
    }
    $('homePos').disabled = !p || !!p.los
    $('cutaway').hidden = a.laag !== 0 || !!a.mode
    const level = niveausWiki[a.laag + 1]
    bladen(level, a.id)
    $('storey').value = String(a.laag)
    $('region').value = a.area
    $('mode').value = a.mode
    $('scope').value = a.scope
    $('evidence').classList.toggle('using', !!(a.mode || a.scope))
    $('legendBlock').hidden = !a.mode
    $('stages').hidden = a.laag !== 3
    for (const b of $('stages').children)
      b.setAttribute('aria-pressed', String(b.dataset.stage === a.stage))
    const text = kaartStatus(p)
    const status = $('statusPlan')
    const grade = d && a.mode ? gradesByMode[a.mode][klas(d.id)] : ''
    status.hidden = !text && !grade
    status.innerHTML =
      (grade ? `<span data-grade="${klas(d.id)}"><i class="mapDot"></i>${esc(grade)}</span>` : '') +
      esc(text)
    const deel = Gebouwdelen.delen.get(a.scope)
    $('selection').innerHTML = d
      ? `<a class="pickRoom" href="#${d.id}">${thumb(d)}<span><small>${d.id} · ${esc(d.group)}</small><b>${esc(d.title)}</b></span><i>Open dossier ${ico('arrow')}</i></a>`
      : deel
        ? `<a class="pickRoom" href="${Gebouwdelen.link(deel.naam)}"><span><small>${deel.codes.length} dossiers · ${deel.refs.length} bronnen</small><b>${esc(deel.naam)}</b></span><i>Bekijk gebouwdeel ${ico('arrow')}</i></a>`
        : `<span><b>${names[a.laag + 1]}</b><small>Kies een ruimte op de kaart of in de lijst.</small></span><a href="#ruimtes">Alle ruimtes →</a>`
    const f = floors[level]
    $('planNote').innerHTML =
      esc(f.description) +
      (f.extra?.length ? '<br>Ligging onzeker · ' + f.extra.map((k) => keyLink(k)).join(', ') : '')
    list()
  }
  function save() {
    if ($('spatial').hidden) return
    const options = new URLSearchParams()
    if (a.mode) options.set('bron', a.mode)
    if (a.tint) options.set('kleur', a.tint)
    if (a.stage !== 'spits') options.set('toren', a.stage)
    if (a.scope) options.set('lijst', a.scope)
    if (!['station', 'custom'].includes(a.area)) options.set('gebied', a.area)
    if (!$('mapFilters').hidden) options.set('filter', '1')
    if ($('plot').hidden) options.set('lijstweergave', '1')
    last =
      '#kaart/' +
      (a.id || 'alles') +
      '/' +
      [
        a.laag,
        3,
        +a.cut,
        +a.angle.toFixed(6),
        +a.ratio.toFixed(5),
        +a.x.toFixed(3),
        +a.z.toFixed(3),
      ].join(',') +
      (options.size ? '/' + encodeURIComponent(options.toString()) : '')
    if (location.hash !== last) history.replaceState(history.state, '', last)
    keep = a.id
    $('tabPlan').href = last
    document.querySelector('[data-tab="tabPlan"]').href = last
  }
  let vorig = null
  function bewaar() {
    vorig = { ...a }
  }
  $('priorFrame').onclick = () => {
    if (!vorig) return
    Object.assign(a, vorig)
    vorig = null
    locate.value = ''
    suppress()
    panel()
    paint()
    save()
  }
  $('heightMatrix').onclick = (e) => {
    const k = e.target.closest('button')?.dataset.tower
    if (!k) return
    bewaar()
    a.stage = towerStage(k)
    pin(k)
    board.scrollIntoView({ block: 'center' })
    board.focus({ preventScroll: true })
  }
  function action(fn) {
    return () => {
      fn()
      suppress()
      paint()
      panel()
      save()
    }
  }
  function pin(id) {
    const f = all.get(id)
    if (!f) return
    if (!f.los) {
      if (groupNames.includes(a.scope) && a.scope !== C[id].group) {
        a.scope = ''
        a.tint = ''
      }
      if (f.historisch) {
        a.scope = 'Eerder'
        a.mode = ''
        a.tint = ''
      }
      if (!byLayer(id)) {
        vervaag()
        a.laag = f.laag
        if (a.laag === 3) a.stage = towerStage(id)
        if (a.tint && klas(id) !== a.tint) a.tint = ''
      }
      if ($('plot').hidden) {
        toonKaart(true)
        paint(true)
      }
      focus(id)
    } else {
      a.scope = 'all'
      a.mode = ''
      a.tint = ''
      fit()
    }
    a.id = id
    suppress()
    paint()
    panel()
    save()
  }
  function toonKaart(toon) {
    $('plot').hidden = !toon
    $('hideMap').textContent = toon ? 'Verberg kaart' : 'Toon kaart'
    $('hideMap').setAttribute('aria-expanded', String(toon))
  }
  function filters(visible) {
    $('mapFilters').hidden = !visible
    $('evidence').setAttribute('aria-expanded', String(visible))
  }
  function open(id, coords, options, legacy = false) {
    vorig = null
    suppress()
    search(false)
    toonKaart(true)
    $('planInfo').open = false
    const fromLevel = legacy ? niveausWiki.indexOf(id) - 1 : -2
    const detail = legacy ? coords : ''
    const args = new URLSearchParams(legacy ? '' : options || '')
    const bits = legacy ? null : coords?.split(',').map(Number)
    a.id = has(C, legacy ? options : id) ? (legacy ? options : id) : ''
    const f = all.get(a.id)
    a.mode = legacy ? 'recon' : has(gradesByMode, args.get('bron')) ? args.get('bron') : ''
    a.tint = a.mode && has(gradesByMode[a.mode], args.get('kleur')) ? args.get('kleur') : ''
    a.scope =
      legacy && id === 'overzicht'
        ? 'all'
        : Array.from($('scope').options).find((o) => o.value === args.get('lijst'))?.value || ''
    a.stage = has(stages, args.get('toren'))
      ? args.get('toren')
      : has(stages, detail)
        ? detail
        : torenCode(a.id)
          ? towerStage(a.id)
          : 'spits'
    a.area = has(gebieden, args.get('gebied')) ? args.get('gebied') : 'station'
    locate.value = ''
    filters(legacy || args.has('filter'))
    if (
      bits?.length === 7 &&
      bits.every(Number.isFinite) &&
      Number.isInteger(bits[0]) &&
      bits[0] >= -1 &&
      bits[0] <= 3
    ) {
      a.laag = bits[0]
      a.cut = !!bits[2]
      a.angle = clamp(bits[3], 0, 4)
      a.ratio = clamp(bits[4], 0.73, 160)
      a.x = bits[5]
      a.z = bits[6]
      bound()
      if (a.area === 'station' && a.ratio !== 1) a.area = 'custom'
    } else {
      a.laag = fromLevel >= -1 ? fromLevel : f && !f.los ? f.laag : 0
      if (detail === 'flat' || detail === 'upper') a.laag = 1
      if (detail === 'towers') a.laag = 3
      if (f && !f.los && !byLayer(a.id)) a.laag = f.laag
      if (f?.los) {
        a.scope = 'all'
        a.mode = ''
      }
      if (f?.historisch) {
        a.scope = 'Eerder'
        a.mode = ''
      }
      if (legacy && detail === 'oud') {
        a.scope = 'Eerder'
        a.mode = ''
      }
      const regioKeuze = a.area
      fit()
      if (f && !f.los) focus(f.code)
      else if (!legacy && regioKeuze !== 'station') {
        const verdieping = Number(args.get('laag'))
        if (Number.isInteger(verdieping) && verdieping >= -1 && verdieping <= 3) a.laag = verdieping
        gebied(regioKeuze)
      } else if (legacy) {
        gebied(oudGebied[detail] || detail || (a.laag === 3 ? 'hoofdgebouw' : 'station'))
        if (detail === 'oud') {
          a.scope = 'Eerder'
          a.mode = ''
        }
        if (detail === 'plein') {
          a.scope = 'Bijgebouwen'
          a.mode = ''
        }
      }
    }
    if (a.area === 'oud' && legacy) a.mode = ''
    panel()
    paint()
    if (args.has('lijstweergave')) {
      toonKaart(false)
      $('planInfo').open = true
    }
    save()
  }
  function path(id) {
    return last && keep === id ? last : '#kaart/' + id
  }
  function suppress() {
    if (hover) mark('')
    $('mapLabel').hidden = true
    board.style.cursor = ''
  }
  function pointers(e) {
    const r = board.getBoundingClientRect()
    return [e.clientX - r.left, e.clientY - r.top]
  }
  function startMove(draaien = false) {
    const [p, q] = touches.values()
    origin = { s: vw.s, x: a.x, z: a.z, u: p[0], v: p[1], hoek: vw.hoek, draaien }
    pinch = q
      ? {
          cx: (p[0] + q[0]) / 2,
          cy: (p[1] + q[1]) / 2,
          length: Math.max(1, Math.hypot(p[0] - q[0], p[1] - q[1])),
          hoek: Math.atan2(q[1] - p[1], q[0] - p[0]),
        }
      : null
    if (q || draaien) moving = true
  }
  // Pas navigeren bij click. Een tap op het canvas bevat na pointerup nog
  // een klik die anders op de inmiddels geopende foto terecht kan komen.
  let openOpKlik = ''
  board.onclick = () => {
    if (!openOpKlik) return
    const target = openOpKlik
    openOpKlik = ''
    Navigatie.navigate('kaart', '#' + target)
  }
  board.oncontextmenu = (e) => e.preventDefault()
  board.onpointerdown = (e) => {
    openOpKlik = ''
    if (![0, 2].includes(e.button) || touches.size >= 2) return
    suppress()
    board.setPointerCapture(e.pointerId)
    lichtbak?.remove()
    if (!touches.size) moving = false
    touches.set(e.pointerId, pointers(e))
    startMove(e.button === 2 || e.shiftKey)
  }
  board.onpointermove = (e) => {
    const [u, v] = pointers(e)
    if (!touches.has(e.pointerId)) {
      if (e.pointerType !== 'mouse' || touches.size) return
      const id = detect(u, v),
        tag = $('mapLabel')
      if (id !== hover) {
        mark(id)
        if (id) tag.textContent = id + ' · ' + C[id].title
      }
      tag.hidden = !id
      board.style.cursor = id ? 'pointer' : 'grab'
      if (id) {
        tag.style.transform = `translate(${clamp(u + 12, 8, vw.w - tag.offsetWidth - 8)}px,${v > tag.offsetHeight + 16 ? v - tag.offsetHeight - 12 : v + 20}px)`
      }
      return
    }
    touches.set(e.pointerId, [u, v])
    if (!moving && Math.hypot(u - origin.u, v - origin.v) < 5) return
    moving = true
    a.area = 'custom'
    $('region').value = a.area
    board.style.cursor = 'grabbing'
    if (origin.draaien) {
      draai(origin.hoek + ((u - origin.u) * Math.PI) / Math.max(240, vw.w * 0.44), origin.s)
      schedule()
      return
    }
    const [p, q] = touches.values()
    const x = q ? (p[0] + q[0]) / 2 : p[0],
      y = q ? (p[1] + q[1]) / 2 : p[1]
    const hoek = q ? origin.hoek + Math.atan2(q[1] - p[1], q[0] - p[0]) - pinch.hoek : origin.hoek
    const s = q
      ? clamp(
          (origin.s * Math.hypot(p[0] - q[0], p[1] - q[1])) / pinch.length,
          schaal(vw.w, vw.h, hoek) * 0.73,
          68,
        )
      : origin.s
    const vlak = (u, v, s, r) => R.opVloer((u - vw.w / 2) / s, (v - vw.h / 2) / s, r, vw.diepte)
    const [x0, z0] = vlak(pinch?.cx ?? origin.u, pinch?.cy ?? origin.v, origin.s, origin.hoek)
    const [x1, z1] = vlak(x, y, s, hoek)
    if (q) draai(hoek, s)
    a.x = origin.x + x0 - x1
    a.z = origin.z + z0 - z1
    bound()
    schedule()
  }
  board.onpointerleave = suppress
  board.onpointerup =
    board.onpointercancel =
    board.onlostpointercapture =
      (e) => {
        if (!touches.delete(e.pointerId)) return
        if (moving && frame) paint()
        if (touches.size) {
          startMove()
          return
        }
        board.style.cursor = ''
        if (!moving && e.type === 'pointerup') {
          const [u, v] = pointers(e),
            hit = detect(u, v)
          if (find(hit)) {
            if (a.id === hit) {
              openOpKlik = hit
              return
            } else {
              bewaar()
              pin(hit)
            }
          } else if (hit && has(C, hit)) {
            openOpKlik = hit
            return
          } else {
            a.id = ''
            panel()
            paint()
          }
        }
        save()
      }
  board.onwheel = (e) => {
    if (!vw) return
    e.preventDefault()
    zoom(Math.exp(-clamp(e.deltaY * (e.deltaMode ? 12 : 1), -150, 150) / 330), ...pointers(e))
  }
  board.onkeydown = (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey) return
    suppress()
    const steps = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }
    if (steps[e.key]) {
      const [u, v] = steps[e.key],
        [x, z] = world(vw.w / 2 + u * 50, vw.h / 2 + v * 50)
      a.x = x
      a.z = z
      a.area = 'custom'
      $('region').value = a.area
      bound()
      schedule()
    } else if (['+', '=', '-'].includes(e.key)) {
      e.preventDefault()
      return zoom(e.key === '-' ? 1 / 1.52 : 1.52)
    } else if (['q', 'e'].includes(e.key.toLowerCase())) {
      draai(vw.hoek + ((e.key.toLowerCase() === 'q' ? -1 : 1) * Math.PI) / 24)
      paint()
    } else if (e.key.toLowerCase() === 'd' && !$('cutaway').hidden) {
      e.preventDefault()
      if (!e.repeat) $('cutaway').click()
      return
    } else if (e.key === 'Home') {
      e.preventDefault()
      $('stationFit').click()
      return
    } else if (e.key === 'Enter' && a.id) location.hash = a.id
    else return
    e.preventDefault()
    save()
  }
  $('storey').replaceChildren(...names.map((n, i) => new Option(n, String(i - 1))))
  $('storey').onchange = action(wissel)
  $('stationFit').onclick = action(() => {
    bewaar()
    a.id = ''
    if (groupNames.includes(a.scope)) {
      a.scope = ''
      a.tint = ''
      locate.value = ''
    }
    fit()
  })
  $('region').onchange = action(() => {
    bewaar()
    a.id = ''
    const key = $('region').value
    if (has(gezichten, key) || key === 'oud') {
      a.laag = 0
      a.scope = key === 'oud' ? 'Eerder' : key === 'plein' || key === 'eiland' ? 'Stationsplein' : ''
      a.tint = ''
      a.mode = ''
      filters(false)
    } else if (['Eerder', 'Bijgebouwen'].includes(a.scope)) a.scope = ''
    else if (groupNames.includes(a.scope)) a.scope = ''
    if (key === 'machinist' || key === 'zuid' || key === 'noord') a.laag = 1
    if (key === 'loodskap') a.laag = 2
    if (key.startsWith('kelder') || key === 'tunnel') a.laag = -1
    gebied(key)
  })
  $('evidence').onclick = () => {
    const visible = $('mapFilters').hidden
    filters(visible)
    if (visible && !a.mode && !a.scope) {
      a.mode = 'recon'
      panel()
      paint()
    }
    if (visible) Finesse.enter($('mapFilters'))
    save()
  }
  $('mode').onchange = action(() => {
    a.mode = $('mode').value
    a.tint = ''
  })
  $('scope').onchange = action(() => {
    a.scope = $('scope').value
    a.tint = ''
    locate.value = ''
  })
  $('resetMap').onclick = action(() => {
    a.mode = ''
    a.tint = ''
    a.scope = ''
    locate.value = ''
  })
  $('legend').onclick = (e) => {
    const k = e.target.closest('[data-tint]')?.dataset.tint
    if (!k) return
    a.tint = a.tint === k ? '' : k
    list()
    paint()
    save()
    $('legend')
      .querySelector('[data-tint="' + k + '"]')
      ?.focus({ preventScroll: true })
  }
  $('stages').onclick = (e) => {
    const band = e.target.closest('button')?.dataset.stage
    if (!band) return
    a.stage = band
    a.tint = ''
    if (torenCode(a.id)) a.id = a.id.split('-')[0] + '-0' + (torenLagen.indexOf(band) + 1)
    panel()
    paint()
    save()
  }
  $('howMap').onclick = () => $('mapHelp').showModal()
  $('hideMap').onclick = () => {
    toonKaart($('plot').hidden)
    if ($('plot').hidden) $('planInfo').open = true
    else paint()
    save()
  }
  $('jumpIndex').onclick = () => {
    $('planInfo').open = true
    $('planInfo').scrollIntoView()
    $('planTitle').focus({ preventScroll: true })
  }
  $('drawLink').onclick = (e) => {
    e.preventDefault()
    const first = $('drawingShelf').querySelector('button')
    $('spatial').querySelector('.drawers').scrollIntoView()
    first?.focus({ preventScroll: true })
  }
  $('turn').onclick = action(() => draai(vw.hoek + kwart))
  $('northReset').onclick = action(() => draai(starthoek(vw.w, vw.h)))
  $('homePos').onclick = () => pin(a.id)
  $('modelPlus').onclick = () => zoom(1.52)
  $('modelMinus').onclick = () => zoom(1 / 1.52)
  $('cutaway').onclick = action(() => {
    bewaar()
    vervaag()
    a.cut = !!vw.kap
    if (!a.cut && pandenWiki.has(a.id)) focus(a.id)
    else if (!a.cut && a.id && vw.s > 15) {
      const p = byLayer(a.id)
      if (p) {
        a.x = p.x
        a.z = p.z - 6
        a.ratio = Math.min(vw.s, vw.h / 36, vw.w / 34) / vw.fit
      }
    } else if (a.cut && pandenWiki.has(a.id)) {
      const p = byLayer(a.id)
      a.x = p.x
      a.z = p.z
    }
    a.area = 'custom'
  })
  function search(open) {
    pane.classList.toggle('searching', open)
    toggle.setAttribute('aria-expanded', String(open))
    toggle.ariaLabel = open ? 'Zoeken sluiten' : 'Zoek op alle lagen'
    if (open) {
      list()
      locate.focus()
    } else if (locate.value) {
      locate.value = ''
      list()
    }
  }
  toggle.onclick = () => search(!pane.classList.contains('searching'))
  document.addEventListener('pointerdown', (e) => {
    if (pane.classList.contains('searching') && !pane.contains(e.target)) search(false)
  })
  locate.oninput = list
  pane.onkeydown = (e) => {
    if (e.key === 'Escape') {
      const mobile = pane.classList.contains('searching')
      search(false)
      ;(mobile ? toggle : locate).focus()
    } else if (e.target === locate && e.key === 'Enter') results.querySelector('button')?.click()
    else if (e.target === locate && e.key === 'ArrowDown') {
      e.preventDefault()
      results.querySelector('button')?.focus()
    } else if (results.contains(e.target) && ['ArrowDown', 'ArrowUp'].includes(e.key)) {
      e.preventDefault()
      const target =
        e.key === 'ArrowDown' ? e.target.nextElementSibling : e.target.previousElementSibling || locate
      target?.focus()
    }
  }
  function highlight(e) {
    const id = e.target.closest('[data-pin]')?.dataset.pin || ''
    if (id !== hover) {
      mark(id)
    }
  }
  results.onpointerover = (e) => {
    if (e.pointerType === 'mouse') highlight(e)
  }
  results.onfocusin = highlight
  results.onpointerleave = results.onfocusout = () => suppress()
  results.onclick = (e) => {
    const id = e.target.closest('[data-pin]')?.dataset.pin
    if (!id) return
    const mobile = pane.classList.contains('searching')
    bewaar()
    search(false)
    pin(id)
    if (mobile) menu.focus({ preventScroll: true })
    else if (!e.detail) results.querySelector('[aria-current]')?.focus({ preventScroll: true })
  }
  menu.onchange = () => {
    if (menu.value) {
      bewaar()
      pin(menu.value)
    } else $('stationFit').click()
  }
  return {
    open,
    path,
    find,
    locators,
    aanwijzen,
    ververs: (el) => mini(el, el.dataset.locator),
    ids,
    echt: (k) => echt.has(k),
    remember: () => last || '#kaart',
  }
})()

// Het register, de ruimtelezer en de vrije beeldvergelijker gebruiken dezelfde bronverwijzingen.
const emblemen = {
  home: 'M2 10l9-8 9 8m-16-1v9a1 1 0 0 0 1 1h4v-6h4v6h4a1 1 0 0 0 1-1V9',
  rooms: 'M3 19V5h7v7h9v7H3Zm0-7h4m3-7h9v4M10 15v4',
  map: 'M2 5l6-2 6 2 6-2v14l-6 2-6-2-6 2Zm6-2v14m6 2V5',
  images: 'M2 4h18v14H2zM2 15l5-5 5 5 3-3 5 5M15 7a1.4 1.4 0 1 1-.01 0',
  book: 'M11 6q-4-3-9-2v13q5-1 9 2 4-3 9-2V4q-5-1-9 2v13',
  tram: 'M5 15V6q0-2 2-2h8q2 0 2 2v9q0 2-2 2H7q-2 0-2-2ZM5 11h12M11 4v7M7 17l-3 3m11-3 3 3M8 14h.1m5.9 0h.1M8 2h6',
  arrow: 'M3 11h16m-6-6 6 6-6 6',
  right: 'M8 5l6 6-6 6',
  left: 'M14 5l-6 6 6 6',
  link: 'M8 9l-3 3a4 4 0 1 0 5 6l3-3m-4-8 3-3a4 4 0 1 1 6 6l-3 3M8 14l6-6',
  plus: 'M4 11h14m-7-7v14',
  minus: 'M4 11h14',
  rotate: 'M19 11a8 8 0 1 1-3-6l3 3m0-6v6h-6',
  target: 'M11 4a7 7 0 1 0 .01 0M11 1v5m0 10v5M1 11h5m10 0h5M11 10a1 1 0 1 0 .01 0',
  expand: 'M3 9V3h6m4 0h6v6m0 4v6h-6M9 19H3v-6',
  compare: 'M8 4H2v14h6m6 0h6V4h-6m-3-2v18',
  zoom: 'M9 2a7 7 0 1 0 .01 0M14 14l6 6M6 9h6M9 6v6',
}
function ico(key) {
  return `<svg aria-hidden="true" class="ic" viewBox="0 0 22 22" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"><path d="${emblemen[key]}"/></svg>`
}
const schema = (id) => '#kaart/' + id
const imgSlots = (d) => d.uses.flatMap((u, i) => (S[u.ref].img ? [i] : []))
function eerste(d) {
  const imgs = imgSlots(d),
    uses = d.uses
  return (
    imgs.find(
      (i) =>
        isPhoto(uses[i]) &&
        uses[i].origin === 'Nijmegen' &&
        ['Binnenfoto', 'Route', 'Deel in beeld'].includes(uses[i].role),
    ) ??
    imgs.find((i) => uses[i].origin === 'Nijmegen' && (d.outside || !isPhoto(uses[i]))) ??
    imgs[0]
  )
}
function thumb(d) {
  const u = d.uses[eerste(d)]
  return u
    ? `<span class="thumbnail">${med(u, false, true)}</span>`
    : `<span class="thumbnail">${ico('book')}</span>`
}
const halpunten = [
  {
    kop: 'De loketten',
    naam: 'Loketten',
    x: 63,
    y: 47,
    f: [65, 63, 38, 19],
    p: [49, 27, 34, 8],
    z: [73, 51, 2.1],
    tekst:
      'Het Algemeen Handelsblad beschreef in 1894 het eikenhout en de gesneden kroonlijst van het loketfront.',
    dubbel:
      'Op de tekening zie je de gebogen hoeken van de balie. De foto laat de houten kap erboven zien.',
  },
  {
    kop: 'De wachthekken',
    naam: 'Wachthekken',
    x: 44,
    y: 78,
    f: [44, 78, 13, 12],
    p: [49, 35, 27, 8],
    z: [43, 82, 3],
    tekst:
      'Lage hekjes leidden de reizigers naar de balie. Op de bouwtekening van 1892 kun je de rijen van bovenaf bekijken.',
    dubbel:
      'Op de foto vallen de hekjes achter elkaar weg. De tekening laat zien hoe de korte rijen voor de loketten naast elkaar staan.',
  },
  {
    kop: 'De bagageweegschaal',
    naam: 'Weegschaal',
    x: 87,
    y: 63,
    f: [92.5, 65, 6, 9],
    p: null,
    z: [100, 90, 2.45],
    tekst:
      'Rechts van de zuil zie je de ronde wijzerplaat. Het plateau voor de bagage staat onderaan de zuil.',
    dubbel:
      'De wijzerplaat is op de foto herkenbaar. Op deze uitsnede van de tekening is de weegschaal niet met zekerheid aan te wijzen.',
  },
]
const isLoket = (u) => u?.ref === 'F65730' && !u.crop?.length
const isBlad = (u) => u?.ref === '3210' && u.crop?.join() === '2210,2150,3570,2170'
const bronLink = (u) =>
  `<a class="broncode" href="#bronnen/${encodeURIComponent(u.ref.split('~')[0])}">${esc(S[u.ref].code)} ↗</a>`
const oneLine = (u) =>
  [originLabel(u.origin || S[u.ref].origin), u.role, S[u.ref].date].filter(Boolean).join(' · ')
const handvat = (d, k) => d.uses[k]?.ref
function onderweg(d) {
  const p = K.find(d.id)
  const niveau =
    phaseNames[d.phase] ||
    levelsFor(d.id)
      .map((l) => floors[l].short)
      .join(' · ') ||
    d.group
  const positie = !p
    ? 'Zonder vaste positie'
    : zones[d.id] || p.indicatie
      ? 'Zoekgebied'
      : p.schets
        ? 'Schematisch'
        : ''
  const bijschrift =
    !p && d.phase === 'Zoekpost' ? positie : uniq([positie, niveau].filter(Boolean)).join(' · ')
  const actie = p ? 'Open kaart' : 'Open kaartlijst'
  return (
    `<a class="locator" href="${K.path(d.id)}" aria-label="${actie} · ${esc(bijschrift)}">
   <canvas aria-hidden="true" data-locator="${d.id}" data-stand="detail"></canvas><span><small>${esc(bijschrift)}</small>
   <b>${ico('map')}${actie}</b></span>${ico('arrow')}</a>` +
    (p
      ? `<button type="button" class="kaartSchakel" aria-pressed="false" aria-label="Toon de omgeving op de kleine kaart">${ico('minus')}Omgeving</button>`
      : '')
  )
}
function roomLink(d, i, detail = 0) {
  return '#' + d.id + '/' + d.uses[i].slot + (isLoket(d.uses[i]) ? '/' + (detail + 1) : '')
}
function slotMenu(d, n, label) {
  return `<select aria-label="${label}" data-image-slot="${label}">${Plek.beelden(d)
    .map((i) => {
      const u = d.uses[i],
        s = S[u.ref]
      return `<option value="${i}" ${i === n ? 'selected' : ''}>${u.slot} · ${esc(s.code + '　' + sourceTitle(s) + (u.crop?.length ? ' · uitsnede' : ''))}</option>`
    })
    .join('')}</select>`
}
function gestapeld(d, base) {
  return d.summary.map((s, n) => {
    const m = s.match(/^\*\*([^*]+)\*\*\s*(?:—|–|-)?\s*([\s\S]*)$/)
    return { naam: m?.[1] || '', txt: m?.[2] || s, n }
  })
}
function tekstdeel(s, base) {
  if (s.naam === 'Controle ter plekke' || s.naam === 'Controle') {
    const steps = s.txt.split(
      /(?<=[.!?])\s+(?=(?:Bekijk|Controleer|Vergelijk|Loop|Meet|Leg|Kijk|Houd|Kies|Lees|Ga|Toets|Zet|Volg|Gebruik|Zoek|Plaats|Beoordeel|Open|Bepaal|Tel|Begin)\b)/,
    )
    if (steps.length > 1)
      return (
        '<ul class="checks">' + steps.map((x) => '<li>' + inline(x, base) + '</li>').join('') + '</ul>'
      )
  }
  return '<p>' + inline(s.txt, base) + '</p>'
}
function blok(kop, inner, cl = '') {
  return inner ? `<section class="chapterBlock ${cl}"><h2>${esc(kop)}</h2>${inner}</section>` : ''
}
function verhaal(d, i, other, num, guides, base) {
  const first = d.uses[num] && !S[d.uses[num].ref].img ? sourceRow(d.uses[num], num) : ''
  const focus =
    d.id === 'NOORD'
      ? '<div class="tags">' +
        [
          ['PG21977', 'Opschrift'],
          ['GL230321', 'Rood dak'],
          ['PG20754', 'Ligging'],
          ['PG21990', 'Advertentie'],
        ]
          .map(([ref, t]) => `<a href="#NOORD/${d.uses.find((u) => u.ref === ref).slot}">${t}</a>`)
          .join('') +
        '</div>'
      : ''
  const verder = `<div class="refRows">${guides}<a href="#bronnen/${d.id}">Bronnen voor deze plek</a></div>`
  const toelichting = details(d).replaceAll('<details open>', '<details>')
  return (
    first +
    (d.uses[i] ? Plek.foto(d, i) : '') +
    `<div class="leesVerder">${d.uses[i] ? Plek.beschrijf(d, i, other) : ''}${focus}
   ${Plek.bewijs(d, base)}
   ${blok(
     'Mogelijke reconstructie',
     gestapeld(d, base)
       .filter((x) => ['Werkvoorstel', 'Gebruik'].includes(x.naam))
       .map((x) => tekstdeel(x, base))
       .join(''),
   )}
   ${blok('Toelichting', toelichting, 'dossiers')}
   ${blok('Verder lezen', verder)}</div>`
  )
}
function halKeuze(detail, zoomed = false) {
  const p = halpunten[Math.max(0, detail)]
  for (const el of document.querySelectorAll('#place [data-detail]')) {
    const active = +el.dataset.detail === detail,
      marker = el.classList.contains('pin')
    if (marker) el.setAttribute('aria-pressed', active)
    else {
      const text = $(el.getAttribute('aria-controls')),
        show = active && text.hidden && el.hasAttribute('aria-expanded')
      el.setAttribute('aria-expanded', active)
      text.hidden = !active
      if (show) Finesse.enter(text)
      el.querySelector('svg').outerHTML = ico(active ? 'minus' : 'plus')
    }
  }
  const btn = $('enlarge'),
    holder = btn.parentNode
  btn.setAttribute('aria-pressed', zoomed)
  btn.innerHTML = ico(zoomed ? 'minus' : 'zoom') + (zoomed ? ' Hele foto' : ' Bekijk detail')
  holder.classList.toggle('zoomed', zoomed)
  holder.style.setProperty('--pos', p.z[0] + '% ' + p.z[1] + '%')
  holder.style.setProperty('--z', p.z[2])
  const pair = $('sideBySide')
  if (pair)
    pair.setAttribute(
      'href',
      pair.getAttribute('href').split('/').slice(0, 4).join('/') + '/' + (detail + 1),
    )
  const tab = $('place').querySelector('[data-pair]')
  if (tab && pair) tab.href = pair.href
}
function vergelijk(d, i, j, detail, side) {
  const items = [i, j],
    punten =
      d.id === 'B1-04' && items.some((n) => isBlad(d.uses[n])) && items.some((n) => isLoket(d.uses[n]))
  const title = (n) =>
    isBlad(d.uses[n]) ? 'Tekening' : isLoket(d.uses[n]) ? 'Foto' : S[d.uses[n].ref].code
  const p = halpunten[Math.max(0, detail)]
  const frames = items
    .map((n, l) => {
      const u = d.uses[n],
        s = S[u.ref],
        r = afmeting(u),
        box = punten && detail >= 0 && (isLoket(u) ? p.f : p.p)
      return `<figure data-frame="${l}" class="${side === l ? 'front' : ''}">
   ${slotMenu(d, n, 'Beeld ' + (l ? 'B' : 'A'))}
   <div class="mount"><button data-image="${n}" aria-label="Vergroot ${esc(s.code)}" class="print" style="--ratio:${r[0] / r[1]}">${med(u)}
   ${box ? `<span class="ring" style="left:${box[0]}%;top:${box[1]}%;width:${box[2]}%;height:${box[3]}%"></span>` : ''}</button><button class="fullscreen" data-image="${n}" aria-label="Vergroot beeld ${l ? 'B' : 'A'}">${ico('expand')}</button></div>
   <figcaption><span>${esc(sourceTitle(s))}</span>${bronLink(u)}</figcaption>
   <div class="beeldinfo"><small>${esc(oneLine(u))}</small><p>${esc(u.text || s.info)}</p><div class="links">${refLinks(s)}</div></div></figure>`
    })
    .join('')
  return `<div id="pairing">
 ${punten ? `<div class="compareNotes"><div class="switches">${halpunten.map((x, n) => `<button data-compare="${n}" aria-pressed="${detail === n}">${x.naam}</button>`).join('')}</div><p aria-live="polite">${detail >= 0 ? p.dubbel : 'Kies een detail om het op beide beelden aan te wijzen.'}</p></div>` : ''}
 <div class="phonePair switches">${items.map((n, l) => `<button data-swap="${l}" aria-pressed="${l === side}">${l ? 'B' : 'A'} · ${esc(title(n))}</button>`).join('')}</div>
 <div class="duet">${frames}</div></div>`
}
function ruimte(d, parts) {
  const uses = d.uses,
    imgs = Plek.beelden(d),
    base = '',
    indexVan = (nr) => uses.findIndex((u) => u.slot === Number(nr)),
    num = indexVan(section)
  const first = imgs.includes(num) ? num : imgs[0]
  const other =
    imgs.find((i) => i !== first && isLoket(uses[first]) && isBlad(uses[i])) ??
    imgs.find(
      (i) =>
        i !== first &&
        uses[i].origin === 'Nijmegen' &&
        (isPhoto(uses[first]) ? S[uses[i].ref].kind === 'Tekening' : isPhoto(uses[i])),
    ) ??
    imgs.find((i) => i !== first && handvat(d, i) !== handvat(d, first)) ??
    imgs.find((i) => i !== first)
  const photos = uses.filter(isPhoto).length
  const tabs = [
    ['', 'Verhaal'],
    ['foto', 'Foto’s', photos],
    ['vergelijk', 'Vergelijk', imgs.length > 1 ? null : 0],
    ['materiaal', 'Bronnen', uses.length - photos],
  ].filter((t) => t[2] !== 0)
  const tab = tabs.find((t) => t[0] === section)?.[0] || ''
  const pair = tab === 'vergelijk',
    isStory = !tab
  document.body.classList.toggle('plek', isStory)
  if (
    ['foto', 'materiaal'].includes(tab) &&
    parts[2] &&
    uses.some((u) =>
      tab === 'foto' ? isPhoto(u) && u.origin === parts[2] : !isPhoto(u) && S[u.ref].kind === parts[2],
    )
  )
    activeGroup = parts[2]
  let i = pair && imgs.includes(indexVan(parts[2])) ? indexVan(parts[2]) : first,
    j = pair && imgs.includes(indexVan(parts[3])) ? indexVan(parts[3]) : other
  let detail = Math.min(2, Math.max(-1, parseInt(parts[pair ? 4 : 2] || 1, 10) - 1)) || 0,
    side = parts[5] === 'b' ? 1 : 0
  const place = $('place'),
    stay = place.dataset.room === d.id
  const sectionsNav = stay
    ? ''
    : `<nav class="tabs roomTabs" aria-label="Onderdelen van deze ruimte">${tabs.map(([k, t, n]) => `<a data-key="${k}" ${n ? `data-count="${n}"` : ''} href="#${d.id}${k ? '/' + k : ''}" ${k === tab ? 'aria-current="page"' : ''} ${k === 'vergelijk' ? 'data-pair' : ''} ${!k ? 'data-story' : ''}>${t}</a>`).join('')}</nav>`
  const heading = `<div class="pageTop"><div class="where"><a href="#ruimtes/${encodeURIComponent(d.group)}">${esc(d.group)}</a>${ico('right')}<span>${d.id}</span></div><h1>${esc(d.title)}</h1></div>`
  const guides = d.guide && D[d.guide] ? docLink(d.guide, D[d.guide].title) : ''
  const menu = stay
    ? ''
    : '<div class="tabDock">' +
      sectionsNav +
      (tabs.length > 4
        ? '<label class="jumpTo" title="Alle onderdelen"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="currentColor"><circle cx="4" cy="12" r="1.85"/><circle cx="12" cy="12" r="1.85"/><circle cx="20" cy="12" r="1.85"/></svg><select id="jumpTo" aria-label="Alle onderdelen van deze ruimte">' +
          tabs
            .map(
              ([k, t]) =>
                '<option value="' + k + '" ' + (tab === k ? 'selected' : '') + '>' + t + '</option>',
            )
            .join('') +
          '</select></label>'
        : '') +
      '</div>'
  // Tijdens bladeren blijven de maquette en de tekst staan.
  const bestaand = stay && isStory && place.querySelector('.storytext')
  const alleenBeeld =
    bestaand && (!uses[num] || S[uses[num].ref].img) && !bestaand.querySelector(':scope>.row')
  let content = ''
  if (alleenBeeld) {
    bestaand.querySelector('.photoplate').outerHTML = Plek.foto(d, i)
    bestaand.querySelector('.uitleg').outerHTML = Plek.beschrijf(d, i, other)
  } else if (isStory) content = verhaal(d, i, other, num, guides, base)
  else if (tab === 'foto' || tab === 'materiaal')
    content = '<div id="mediaList">' + material() + '</div>'
  else if (pair) content = vergelijk(d, i, j, detail, side)
  const idx = order.indexOf(d.id)
  const otherRoom = (off, dir, label) => {
    const k = order[(idx + off + order.length) % order.length]
    return `<a href="#${k}">${ico(dir)}<span><small>${label} · ${k}</small>${esc(C[k].title)}</span></a>`
  }
  const rel = d.related.filter((k) => has(C, k))
  if (stay) {
    for (const a of place.querySelectorAll('.roomTabs a')) {
      const key = a.dataset.key
      if (key === tab) a.setAttribute('aria-current', 'page')
      else a.removeAttribute('aria-current')
      if (a.hasAttribute('data-pair') || a.hasAttribute('data-story'))
        a.href = '#' + d.id + (key ? '/' + key : '')
    }
    if ($('jumpTo')) $('jumpTo').value = tab
    const panel = place.querySelector('.roomContent')
    panel.className = 'roomContent ' + (tab || 'storytext')
    if (!alleenBeeld) panel.innerHTML = content
    const locator = place.querySelector('.locator')
    if (locator) locator.href = K.path(d.id)
    const small = place.querySelector('.smallMap')
    if (small) small.href = K.path(d.id)
  } else {
    place.dataset.room = d.id
    place.innerHTML =
      heading +
      menu +
      `<div class="plekLayout"><div class="roomContent ${tab || 'storytext'}">${content}</div>
   <aside class="plekZij" aria-label="Over deze plek"><div class="hereMap">${onderweg(d)}</div>
   ${Plek.kern(d, base)}<div class="plekIndex"></div></aside></div>` +
      (rel.length
        ? blok(
            'Gerelateerde ruimtes',
            '<div class="relatedList">' + rel.map((k) => keyLink(k)).join('') + '</div>',
            'relation',
          )
        : '') +
      `<nav class="prevNext" aria-label="Bladeren door ruimtes">${otherRoom(-1, 'left', 'Vorige')}${otherRoom(1, 'right', 'Volgende')}</nav>`
  }
  function updatePair(focus) {
    const hash = `#${chosen}/vergelijk/${uses[i].slot}/${uses[j].slot}/${detail + 1}/${side ? 'b' : 'a'}`
    if (hash !== location.hash) history.replaceState(history.state, '', hash)
    $('place').querySelector('[data-story]').href = roomLink(d, isLoket(uses[j]) ? j : i, detail)
    if (!focus) return
    if (focus.startsWith('[data-swap')) {
      for (const frame of $('pairing').querySelectorAll('[data-frame]'))
        frame.classList.toggle('front', Number(frame.dataset.frame) === side)
      for (const btn of $('pairing').querySelectorAll('[data-swap]'))
        btn.setAttribute('aria-pressed', String(Number(btn.dataset.swap) === side))
      Finesse.enter($('pairing').querySelector('.front'))
      return
    }
    $('pairing').outerHTML = vergelijk(d, i, j, detail, side)
    $('pairing').querySelector(focus)?.focus({ preventScroll: true })
  }
  if (pair) updatePair()
  if (isStory && imgs.length > 1) {
    place.querySelector('[data-pair]').href =
      '#' + d.id + '/vergelijk/' + uses[i].slot + '/' + uses[other].slot
  }
  if ($('enlarge')) halKeuze(detail)
  $('place').onchange = (e) => {
    const el = e.target
    if (el.id === 'jumpTo') {
      const idx = tabs.findIndex((t) => t[0] === el.value)
      $('place').querySelectorAll('.roomTabs a')[idx]?.click()
      return
    }
    if (!el.matches('[data-image-slot]')) return
    const n = +el.value
    if (!pair) {
      location.hash = roomLink(d, n)
      return
    }
    if (n === (side ? i : j) && matchMedia('(max-width:740px)').matches)
      msg('Beide beelden zijn nu gelijk.')
    if (el.closest('[data-frame]').dataset.frame === '0') i = n
    else j = n
    updatePair(`[data-image-slot="${el.dataset.imageSlot}"]`)
  }
  $('place').onclick = (e) => {
    const btn = e.target.closest('button')
    if (!btn) return
    const { groupFilter, detail: pt, compare, swap } = btn.dataset
    if (btn.classList.contains('kaartSchakel')) {
      const kaart = place.querySelector('canvas[data-locator]'),
        omgeving = kaart.dataset.stand !== 'omgeving'
      kaart.dataset.stand = omgeving ? 'omgeving' : 'detail'
      btn.setAttribute('aria-pressed', String(omgeving))
      btn.innerHTML = omgeving ? ico('plus') + 'Detail' : ico('minus') + 'Omgeving'
      K.ververs(kaart)
      Finesse.animate(kaart, [{ opacity: 0.72 }, { opacity: 1 }], 145)
    }
    if (groupFilter != null) {
      activeGroup = groupFilter
      history.replaceState(
        history.state,
        '',
        '#' + d.id + '/' + tab + (activeGroup ? '/' + encodeURIComponent(activeGroup) : ''),
      )
      $('mediaList').innerHTML = material()
      Lezer.compactRows($('mediaList'))
      $('mediaList').querySelector('[aria-current]')?.focus({ preventScroll: true })
    }
    if (pt != null || btn.id === 'enlarge') {
      const zoomed = $('enlarge').getAttribute('aria-pressed') === 'true'
      if (pt != null) detail = detail === +pt && !btn.classList.contains('pin') ? -1 : +pt
      else if (detail === -1) detail = 0
      halKeuze(detail, pt == null ? !zoomed : zoomed && detail !== -1)
      const uitleg = place.querySelector('.bijDePin')
      const punt = halpunten[detail]
      uitleg.hidden = !(btn.classList.contains('pin') && punt)
      if (!uitleg.hidden) uitleg.innerHTML = `<strong>${detail + 1} · ${punt.kop}</strong>${punt.tekst}`
      history.replaceState(history.state, '', roomLink(d, i, detail))
    }
    if (compare != null) {
      detail = detail === +compare ? -1 : +compare
      updatePair(`[data-compare="${compare}"]`)
    }
    if (swap != null) {
      side = +swap
      updatePair(`[data-swap="${swap}"]`)
    }
  }
}

// De vindplaats in d.uses blijft de publieke sleutel in adressen en bronlinks.
// Alleen de leesvolgorde verandert. Een foto van elders wordt geen opname van de kamer.
const Plek = (() => {
  const reeks = new WeakMap()
  const lokaal = (u) => u.origin === 'Nijmegen'
  function rang(u) {
    const s = S[u.ref]
    if (!lokaal(u)) return 9
    if (!isPhoto(u)) return s.kind === 'Tekening' ? (u.role === 'Omgeving' ? 6 : 4) : 7
    if (
      [
        'Binnenfoto',
        'Route',
        'Deel in beeld',
        'Stationsplein',
        'Dienstgebouwen',
        'Vroegere bijgebouwen',
        'Zuidelijke rand',
      ].includes(u.role)
    )
      return 0
    if (u.role === 'Buitenaanzicht') return 1
    if (u.role === 'Latere toestand') return 3
    if (u.role === 'Andere ruimte in Nijmegen') return 5
    return 2
  }
  function beelden(d) {
    if (!reeks.has(d)) {
      const nums = imgSlots(d).sort((a, b) => rang(d.uses[a]) - rang(d.uses[b]))
      // Toon ook het eerste bijbehorende bouwblad in de strook met voorbeelden.
      const blad = nums.findIndex((i) => lokaal(d.uses[i]) && S[d.uses[i].ref].kind === 'Tekening')
      if (blad > 3) nums.splice(3, 0, ...nums.splice(blad, 1))
      reeks.set(d, nums)
    }
    return reeks.get(d)
  }
  // De korte inleidingen vatten de werkkaarten samen. De bevindingen
  // en eventuele onzekerheden blijven ook in het verhaal staan.
  const hoofdstuk = {
    'B1-04': 'Wie vanaf het Stationsplein de hal in liep, zag recht voor zich de loketten.',
    'B1-05':
      'Achter het eiken loketfront verkochten de beambten plaatskaarten. Er waren vijf rechte loketten en twee op de hoeken.',
    'B1-08':
      'Bij de bagagebank konden reizigers hun reisgoed en rijwielen afgeven. Rechts van de loketten stond een weegschaal.',
    'B2-01':
      'In deze wachtkamer stonden vier zuilen. De foto en het bouwplan laten zien waar de toog stond en hoe de drie deuren op de zaal uitkwamen.',
    'C2-01':
      'Onder de kap liep je langs de kolommen naar de tunnel. Op de foto’s van de hal zijn de zes perrondeuren en de borden erboven te zien.',
    'C4-04':
      'De reizigerstunnel liep onder de sporen door. De doorsnede laat zien hoe hoog de vloer lag en waar de vensters en liggers zaten.',
    'C5-01':
      'Via de trap kwamen reizigers vanuit de tunnel op het middenperron. Op de bouwtekening zie je het bordes, de lichtopeningen en de leuning.',
    'C5-04':
      'De ingang van het wachthuis lag tegenover de lichtopening. De tekening toont zes vensters in de lange gevel. Wanneer de deur aan spoor 3 erbij kwam, is onbekend.',
    'D1-01':
      'Vanaf het perron kwamen reizigers in groepen de visitatiezaal binnen. Op de foto en de plattegrond herken je de U-vormige balie onder de kap.',
    'D1-10':
      'Vanaf het perron kwam je in een betegeld portaal naast het urinoir. Hoe de doorgang tussen de twee ruimtes eruitzag, is nog onzeker.',
    'X-01':
      'In 1937 wordt een koninklijke wachtkamer genoemd. Of het om een eigen vertrek ging en waar dat lag, is nog onbekend.',
    NOORD:
      'Rechts van de hoofdingang kon je je fiets stallen. Twee kranten uit 1921 beschrijven de lange vleugel met het schuine rode dak.',
    GTN: 'Op het plein stond een tramhuisje met twee gebogen portalen. Op foto F32804 zijn ook de bank en de schoorsteenkroon te zien.',
    MBS: 'Boven het dak stond in grote letters M.B.S. Aan de kant van de wachtenden hing een tweede bord. Op de foto’s is ook het vooruitstekende loket te zien.',
    CEL: 'Tussen de ingang en de tram stond een smalle telefooncel. Op de foto’s herken je het opschrift en de twee leidingbuizen. In het postportaal was nog een telefoon.',
    HOK: 'Achter de rijwielbewaarplaats staat tussen de coniferen een los hokje. Op de luchtfoto is vooral het lichte dak zichtbaar. Waarvoor het diende, is onbekend.',
    D1: 'Het gebouw van de douane en de pakketpost sloot aan op de lage perronkap. De bouwtekening laat de visitatiezaal, de kantoren en de beide kopgevels zien.',
    D2: 'Hoe zag de loods er in 1937 uit? In mei van dat jaar zijn de gevels en beide niveaus opgemeten. De tekeningen laten zich vergelijken met het ontwerp uit 1892.',
    D3: 'In 1926 werd de tekening van het ketelgebouw bijgewerkt. Je herkent de nieuwe indeling aan de smalle aanbouw en de dichtgezette zuidportalen.',
    PIJP: 'De ronde schoorsteen van het ketelgebouw rustte op een achtkantige voet. Op foto’s uit de jaren dertig lijkt de sierband eenvoudiger dan op de tekening.',
    LAAG: 'Voorbij de douane stond tussen de straat en de zuidelijke sporen een laag gebouw. Op luchtfoto’s is het te herkennen aan het platte dak en de afgeronde hoek.',
    LOODS:
      'Aan de zuidrand van het plein stond een grote loods met een kantoor dwars op de kap. De aansluiting op het hoekpand van Van Gend en Loos is nog onzeker.',
    REMISE:
      'In 1889 lagen hier de sporen en loodsen van de stoomtram. De remise verdween bij de verhuizing in 1898.',
    BUREAU:
      'Op het plan van 1892 staat bij het talud een klein bureau van de stoomtram. Het lag buiten het latere noordeiland.',
    STOOM:
      'Bij het plantsoen stond vroeger een laag wachthuis met een groot opschrift boven het dak. De oudere foto’s helpen om het te onderscheiden van de latere tramgebouwen.',
  }
  function naam(d, u) {
    const s = S[u.ref]
    if (isLoket(u)) return 'De loketten in 1895'
    if (u === d.uses[beelden(d)[0]]) {
      const kop = {
        'GTN/F32804': 'De twee portalen en de open sierkroon',
        'NOORD/F86868~335': 'De uitbreiding van de rijwielbewaarplaats',
        'B2-01/F33162': 'De zuilen en de buffetopening',
        'HOK/809779': 'Het lichte dak achter de aanbouw',
        'D1/GN166': 'De kopgevel na het bombardement',
      }[d.id + '/' + u.ref]
      if (kop) return kop
    }
    const kop = sourceTitle(s)
    if (!kop.includes(s.code) && kop !== s.archive) return kop
    if (s.kind === 'Tekening' && s.info) return s.info
    if (s.kind === 'Foto' && lokaal(u) && d.outside) return d.title
    return s.subject && s.subject !== s.title ? s.subject : kop
  }
  function aanduiding(u) {
    const s = S[u.ref]
    if (!lokaal(u))
      return u.origin === 'Ander station' ? 'Ander station' : originLabel(u.origin || s.origin)
    if (!isPhoto(u))
      return s.kind === 'Tekening' ? (/kaart/i.test(s.title) ? 'Kaart' : 'Bouwtekening') : s.kind
    return (
      {
        Omgeving: 'Omgeving',
        Buitenaanzicht: 'Buitenaanzicht',
        Binnenfoto: 'Binnenfoto',
        Route: 'Route',
        'Andere ruimte in Nijmegen': 'Andere ruimte',
        'Latere toestand': 'Latere opname',
        'Deel in beeld': 'Detail',
        'Direct of aanwijzing': 'Archieffoto',
      }[u.role] || 'Archieffoto'
    )
  }
  function datum(u) {
    const s = S[u.ref],
      jaar =
        s.date ||
        /^(?:ca\. |Circa )?(?:18|19|20)\d{2}(?:[–-]\d{4})?(?= · |\. |, )/.exec(s.info || '')?.[0] ||
        / · ((?:18|19|20)\d{2})$/.exec(s.title)?.[1] ||
        ''
    if (/^\d{4}-\d\d-\d\d$/.test(jaar))
      return new Date(jaar + 'T00:00:00Z').toLocaleDateString('nl-NL', {
        day: 'numeric',
        month: 'short',
        year: 'numeric',
        timeZone: 'UTC',
      })
    return jaar.replace(/^(\d{4})-(\d{4})$/, '$1–$2')
  }
  function beschrijving(d, u) {
    const s = S[u.ref]
    return uniq([naam(d, u), aanduiding(u), datum(u), s.code])
      .filter(Boolean)
      .join(' · ')
  }
  function strook(d, i) {
    const imgs = beelden(d),
      n = imgs.indexOf(i)
    // Houd rond het gekozen beeld altijd een buur zichtbaar. De beschikbare
    // breedte bepaalt hoeveel van deze zes beelden er naast elkaar passen.
    const begin = (m) => Math.max(0, Math.min(n - Math.floor((m - 1) / 2), imgs.length - m))
    const start = begin(6)
    const next = (off, dir, txt) =>
      `<a class="icon" aria-label="${txt} beeld" href="${roomLink(d, imgs[(n + off + imgs.length) % imgs.length])}">${ico(dir)}</a>`
    const opties = imgs
      .slice(start, start + 6)
      .map((nr, index) => {
        const u = d.uses[nr],
          title = esc(beschrijving(d, u))
        let mini = med(u, false, true).replace(
          '<svg viewBox',
          '<svg preserveAspectRatio="xMidYMid slice" viewBox',
        )

        const vanaf = [2, 3, 4, 5, 6].find(
          (m) => start + index >= begin(m) && start + index < begin(m) + m,
        )
        return `<a class="beeldVak" data-vanaf="${vanaf}" href="${roomLink(d, nr)}" title="${title}" aria-label="Beeld ${start + index + 1} · ${title}" ${nr === i ? 'aria-current="true"' : ''}><span aria-hidden="true">${mini}</span></a>`
      })
      .join('')
    return `<div class="film"><div class="beeldStrook">${opties}</div>${next(-1, 'left', 'Vorig')}<label class="selectSlide" title="Kies een beeld">${n + 1} / ${imgs.length}${slotMenu(d, i, 'Kies een beeld')}</label>${next(1, 'right', 'Volgend')}</div>`
  }
  // Dezelfde uitsnede en hetzelfde kader tijdens en na een veegbeweging.
  function beeldmaat(d, i) {
    const eerste = d.uses[beelden(d)[0]],
      u = d.uses[i]
    const [w, h] = afmeting(isLoket(u) ? u : eerste)
    return isLoket(u) || isLoket(eerste) ? w / h : Math.min(1.86, Math.max(1.34, w / h))
  }
  function afdruk(d, i) {
    const u = d.uses[i],
      ratio = beeldmaat(d, i)
    const [bw, bh] = afmeting(u)
    const vult = isPhoto(u) && !isLoket(u) && Math.abs(Math.log(bw / bh / ratio)) < 0.145
    return vult
      ? med(u).replace('<svg viewBox', '<svg preserveAspectRatio="xMidYMid slice" viewBox')
      : med(u)
  }
  function foto(d, i) {
    const imgs = beelden(d),
      u = d.uses[i],
      hal = isLoket(u),
      ratio = beeldmaat(d, i),
      plaat = afdruk(d, i)
    const label = [aanduiding(u), datum(u)].filter(Boolean).join(' · ')
    return `<figure class="photoplate" style="--beeldmaat:${ratio}">
   <div class="original ${hal ? 'loket' : ''}">
     <button class="print" data-image="${i}" aria-label="Vergroot ${esc(naam(d, u))}">${plaat}</button>
     <span class="beeldSoort">${esc(label)}</span>
     ${hal ? halpunten.map((p, j) => `<button class="pin" data-detail="${j}" aria-label="${p.kop}" style="left:${p.x}%;top:${p.y}%"><span class="number">${j + 1}</span></button>`).join('') + `<button id="enlarge" aria-pressed="false">${ico('zoom')} Bekijk detail</button>` : ''}
     <button class="fullscreen" data-image="${i}" aria-label="Beeldvullend bekijken">${ico('expand')}</button>
   </div>
   ${imgs.length > 1 ? strook(d, i) : ''}
   <figcaption aria-live="polite"><span>${esc(naam(d, u))}</span>${bronLink(u)}</figcaption>
   ${hal ? '<div class="bijDePin" role="status" hidden></div>' : ''}
   </figure>`
  }
  function beschrijf(d, i, second) {
    const u = d.uses[i],
      s = S[u.ref],
      hal = isLoket(u)
    const toelichting = u.text || s.info || ''
    const prefix = datum(u) + ' · '
    const tekst =
      toelichting === naam(d, u)
        ? ''
        : toelichting.startsWith(prefix)
          ? toelichting.slice(prefix.length)
          : toelichting
    const meta = uniq([
      originLabel(u.origin || s.origin),
      !lokaal(u) ? u.role : '',
      toonBlad(u) ? 'Aangegeven op het blad' : u.crop?.length ? 'Uitsnede' : '',
    ]).filter(Boolean)
    const keuze = second != null && S[d.uses[second].ref]
    const actie =
      keuze?.kind === 'Tekening'
        ? /kaart/i.test(keuze.title)
          ? 'Vergelijk met de kaart'
          : 'Vergelijk met de bouwtekening'
        : keuze?.kind === 'Foto' && !isPhoto(u)
          ? 'Vergelijk met de foto'
          : 'Vergelijk twee beelden'
    return `<div class="uitleg">${
      hal
        ? `<div class="callouts" aria-live="polite">${halpunten.map((p, n) => `<div><button data-detail="${n}" aria-controls="point${n}"><span class="number">${n + 1}</span>${p.kop}${ico('plus')}</button><p hidden id="point${n}">${p.tekst}</p></div>`).join('')}</div>`
        : `<div class="beeldinfo">${tekst ? ' <p>' + esc(tekst) + '</p>' : ''}</div>`
    }
     <div class="beeldActies">
       ${s.blad ? `<a class="bladBron" target="_blank" rel="noopener" href="${esc(s.url)}">Bekijk het originele blad bij Het Utrechts Archief ↗</a>` : ''}
       ${keuze ? `<a id="sideBySide" class="compareLink" href="#${d.id}/vergelijk/${d.uses[i].slot}/${d.uses[second].slot}">${ico('compare')} ${actie}</a>` : ''}
       <details class="imageSources"><summary>Herkomst en origineel</summary><small>${esc(meta.join(' · '))}</small><div class="links">${refLinks(s)}</div></details>
     </div></div>`
  }
  function kern(d, base) {
    const inleiding = hoofdstuk[d.id] || inline(gestapeld(d, base)[0]?.txt || cardStatus(d), base)
    const fotos = d.uses.filter((u) => lokaal(u) && isPhoto(u))
    const aantal = fotos.length
    const tekening = d.uses.filter((u) => S[u.ref].kind === 'Tekening')
    const n = tekening.length
    const rij = (link, icon, tekst, num) =>
      `<a href="${link}">${ico(icon)}<span>${tekst}</span><b>${num}</b>${ico('right')}</a>`
    const links =
      (aantal
        ? rij(
            '#' + d.id + '/foto/Nijmegen',
            'images',
            aantal === 1 ? 'Nijmeegse foto' : 'Nijmeegse foto’s',
            aantal,
          )
        : '') +
      (n ? rij('#' + d.id + '/materiaal/Tekening', 'rooms', n === 1 ? 'Tekening' : 'Tekeningen', n) : '')
    return `<div class="plekInfo"><div class="korteTekst"><strong>In het kort</strong><p>${inleiding}</p></div>
     ${links ? `<div class="plekLinks">${links}</div>` : ''}</div>`
  }
  function bewijs(d, base) {
    const data = gestapeld(d, base)
    const regels = data.filter(
      (s) => (hoofdstuk[d.id] || s.n > 0) && ['Nijmegen', '', 'Bewijs'].includes(s.naam),
    )
    const vraag = data.filter((s) => ['Open vraag', 'Let op', 'Nog onzeker'].includes(s.naam))
    const status = cardStatus(d),
      zaken = regels.map((s) => tekstdeel(s, base)).join('')
    const oordeel = `<div class="oordeel"><i data-grade="${d.grades.recon || 'n'}" aria-hidden="true"></i>${esc(status)}</div>`
    return (
      blok('Wat weten we?', zaken + oordeel) +
      vraag
        .map(
          (s) =>
            `<div class="onzeker"><div>${ico('query')}<strong>${esc(s.naam)}</strong></div>${tekstdeel(s, base)}</div>`,
        )
        .join('')
    )
  }
  function bronnen(d, sectie) {
    if (sectie !== 'foto') return d.uses
    return d.uses
      .filter(isPhoto)
      .sort((a, b) => rang(a) - rang(b) || Number(!S[a.ref].img) - Number(!S[b.ref].img))
  }
  return { beelden, afdruk, foto, beschrijf, kern, bewijs, bronnen }
})()

// De sleutel is een stabiele dossiercode. Naam, aantallen en beeldmateriaal
// blijven uit de wiki komen, ook als de titel van een gebouwdeel verandert.
const Gebouwdelen = (() => {
  const rubrieken = [
    [
      'Plein en perrons',
      [
        [
          'GTN',
          'plein',
          0,
          'F32804',
          'Op het plein stonden twee afzonderlijke tramgebouwen. Zoek het tramhuisje met de klokken en het wachtlokaal van de Maas-Buurtspoorweg. Rechts van de hoofdingang lag de rijwielbewaarplaats.',
        ],
        [
          'C2-01',
          'hoofdperron',
          0,
          'nij-perronplein',
          'Volg de overdekte hal naar de trap en de helling. Onder de sporen liepen aparte tunnels voor reizigers en bagage.',
        ],
        [
          'C5-04',
          'huisjes',
          0,
          'nij-wachthuis',
          'Aan weerszijden van de perrontrap stonden kleine gebouwen onder de kap. Vergelijk de twee wachthuizen, het plaatskaartenhokje en seinhuis P.',
        ],
      ],
    ],
    [
      'Hoofdgebouw',
      [
        [
          'B1-04',
          'hal',
          0,
          'F65730',
          'Vanuit de drie tochtportalen kwam je in de vestibule. Bekijk de plaatskaartenloketten, de bagagebank en de gaanderijen boven de hal.',
        ],
        [
          'B2-01',
          'zuidvleugel',
          0,
          'F33162',
          'Tussen de wachtkamers van de verschillende klassen lagen de buffetten. Naast het buffet daalde een wenteltrap af naar de kelder.',
        ],
        [
          'A4-01',
          'torenA',
          0,
          'F65727',
          'Waar de hal overgaat in de noordvleugel liggen de garderobe, de gang naar de chef en de spiltrap van de hoge toren.',
        ],
        [
          'B8-01',
          'noordvleugel',
          0,
          'F45949',
          'Langs de dienstgang lagen de kamers voor de chef, de conducteurs en de telegrafist. Bekijk ook de kasten voor de treinploegen.',
        ],
        [
          'B9-01',
          'noordvleugel',
          0,
          'GN8178',
          'Volg de ingang aan het plein via het dubbele portaal naar de wachtruimte van het postkantoor. Vergelijk de telefooncel binnen met die op het plein.',
        ],
        [
          'Z-01',
          'zuid',
          1,
          'SPM-29897',
          'De zuidtoren gaf toegang tot de woning van de restaurateur. Volg de trap omhoog naar het portaal, de keuken en de kamers onder de kap.',
        ],
        [
          'N-01',
          'noord',
          1,
          'F93148',
          'De trap in de noordtoren komt uit bij de woning van de spoorwegbeambte. Volg de kamers van de eerste verdieping tot aan de zolder.',
        ],
      ],
    ],
    [
      'Dienstgebouwen en werkplaatsen',
      [
        [
          'D1',
          'dienst',
          0,
          'GN166',
          'Aan de ene kant van het station stond de douane. Aan de andere kant lagen de goederenloods en het ketelhuis met zijn hoge schoorsteen.',
        ],
        [
          'D1-01',
          'douanegebouw',
          0,
          'nij-douane',
          'In de visitatiezaal stond een U-vormige balie. Aan de zaal en de portalen lagen de kamers van de douane en de pakketpost.',
        ],
        [
          'D1-10',
          'douanegebouw',
          0,
          '3214',
          'Aan de perronzijde gaf een betegeld portaal toegang tot de toiletten. Bekijk de voorruimtes, de kasten en de kamer van de bewaarster.',
        ],
        [
          'D2-01',
          'goods',
          0,
          'N2',
          'Van de kamer van de stationschef tot de verzendbalie. De opmeting van 1937 laat zien hoe de loods toen was ingedeeld.',
        ],
        [
          'M-01',
          'machinist',
          1,
          '3213',
          'Boven de loods lagen de machinistenwoning en een lange zolder. De functie van enkele vertrekken, waaronder de vermoedelijke keuken, is nog onzeker.',
        ],
        [
          'D3-01',
          'engine',
          0,
          '3215',
          'Bij de ketel en de kolenberging lagen de smederij, de acculaadruimte en de werkplaatsen. De revisie van 1926 toont hoe het gebouw was ingedeeld.',
        ],
      ],
    ],
    [
      'Eerdere indelingen en gebouwen',
      [
        [
          'H6-01',
          '',
          0,
          '3203',
          'Op het oude bouwplan staan toiletten en waskamers op de plaats van de latere kapsalon. De dossiers volgen de indeling op de tekening.',
        ],
        [
          'H2-01',
          '',
          0,
          '3213',
          'Het oorspronkelijke plan van de loods onderscheidt de kantoren, de lokalen van de spoorwegmaatschappijen en het lampenlokaal.',
        ],
        [
          'H3-01',
          '',
          0,
          '3215',
          'Het oude plan van het ketelhuis toont een machinelokaal en een bergplaats. Op de revisie van 1926 is de ruimte verder onderverdeeld.',
        ],
        [
          'H5-01',
          '',
          0,
          'PostP',
          'De vroege tekening van het middenperron laat twee dienstlokalen zien. Elk lokaal heeft een eigen dossier.',
        ],
        [
          'REMISE',
          'oud',
          0,
          'GN11107',
          'De remise, het bureau en het oude wachthuis horen bij de vroegere inrichting van het plein. De kaart toont hun ligging bij benadering.',
        ],
      ],
    ],
    [
      'Open onderzoek',
      [
        [
          'LAAG',
          '',
          0,
          '809779',
          'Langs de keermuur zijn op de foto’s een laag gebouw en een loods te onderscheiden. De precieze begrenzing is onzeker.',
        ],
        [
          'X-01',
          '',
          0,
          '3201',
          'De bronnen noemen deze ruimtes, maar hun ligging staat nog niet vast. De dossiers verzamelen de aanwijzingen voor verder onderzoek.',
        ],
      ],
    ],
  ]
  const delen = new Map(),
    hoofdstukken = []
  function voegToe(hoofdstuk, [id, gebied, laag, ref, inleiding]) {
    const naam = C[id]?.group
    if (!naam || delen.has(naam)) return
    const codes = order.filter((k) => C[k].group === naam)
    const refs = uniq(codes.flatMap((k) => C[k].uses.map((u) => u.ref.split('~')[0]))).sort(
      (a, b) => Number(S[b].origin === 'Nijmegen') - Number(S[a].origin === 'Nijmegen'),
    )
    const fotos = refs.filter((k) => S[k].kind === 'Foto' && S[k].img)
    const omslag = C[id].uses.find((u) => u.ref === ref && S[u.ref].img) || C[id].uses[eerste(C[id])]
    const deel = { naam, codes, refs, fotos, omslag, gebied, laag, inleiding, hoofdstuk }
    hoofdstuk.delen.push(deel)
    delen.set(naam, deel)
  }
  for (const [naam, specificaties] of rubrieken) {
    const hoofdstuk = { naam, delen: [] }
    for (const spec of specificaties) voegToe(hoofdstuk, spec)
    if (hoofdstuk.delen.length) hoofdstukken.push(hoofdstuk)
  }
  const extra = { naam: 'Overige gebouwdelen', delen: [] }
  for (const code of order) if (!delen.has(C[code].group)) voegToe(extra, [code, '', 0, '', ''])
  if (extra.delen.length) hoofdstukken.push(extra)
  const link = (naam) => '#ruimtes/' + encodeURIComponent(naam)
  const tel = (n, enkel, meer) => n + ' ' + (n === 1 ? enkel : meer)
  const aantal = (d) =>
    d.codes.every(isFront)
      ? tel(d.codes.length, 'gebouw', 'gebouwen')
      : tel(d.codes.length, 'ruimte', 'ruimtes')
  const bronAantal = (n) => tel(n, 'bron', 'bronnen')
  function kaart(deel) {
    const p = new URLSearchParams({ gebied: deel.gebied })
    if (deel.laag) p.set('laag', deel.laag)
    if (deel.naam) p.set('lijst', deel.naam)
    return '#kaart/alles//' + encodeURIComponent(p)
  }
  const panorama = $('openPanorama'),
    knoppen = $('panoramaTabs')
  function aanzicht(k) {
    $('dirCanvas').dataset.regio = k
    panorama.href = kaart({ gebied: k })
    panorama.ariaLabel = gebieden[k][0] + ' openen op de plattegrond'
    for (const b of knoppen.children) b.setAttribute('aria-pressed', String(b.dataset.kant === k))
  }
  aanzicht('gevel')
  knoppen.onclick = (e) => {
    const k = e.target.closest('button')?.dataset.kant
    if (!k || $('dirCanvas').dataset.regio === k) return
    aanzicht(k)
    K.locators()
    Finesse.animate($('dirCanvas'), [{ opacity: 0.68 }, { opacity: 1 }], 160)
  }
  function beeld(u, galerij = false) {
    // Bij een klein detail blijft na verkleining van het hele archiefblad
    // soms weinig over. Gebruik dan de leesmaat van de lokale server.
    let inhoud = u ? med(u, false, true) : ico('book')
    if (u?.crop?.length)
      inhoud = inhoud.replace('<svg viewBox', '<svg preserveAspectRatio="xMidYMid slice" viewBox')

    return `<span class="deelFoto" aria-hidden="true">${inhoud}</span>`
  }
  function ingang(d) {
    return `<a class="deelLink" href="${link(d.naam)}">${beeld(d.omslag)}<span><b>${esc(d.naam)}</b><small>${aantal(d)} · ${bronAantal(d.refs.length)}</small></span>${ico('right')}</a>`
  }
  function overzicht() {
    return hoofdstukken
      .map((h) => `<h2>${esc(h.naam)}</h2><div class="deelLijst">${h.delen.map(ingang).join('')}</div>`)
      .join('')
  }
  function resultaat(q) {
    const woorden = norm(q)
    if (!woorden || codeIndex.has(woorden) || exactSrc(woorden)) return ''
    const matches = [...delen.values()].filter((d) => norm(d.naam).includes(woorden))
    return matches.length
      ? `<h2>Gebouwdelen</h2><div class="deelLijst">${matches.map(ingang).join('')}</div>`
      : ''
  }
  function intro(d) {
    const plaat = d.gebied
      ? `<a class="deelKaart" href="${kaart(d)}" aria-label="${esc(d.naam)} op de plattegrond"><canvas aria-hidden="true" data-regio="${d.gebied}" data-laag="${d.laag}"></canvas><span>${ico('map')}Open kaart</span><i class="deelStip" hidden aria-hidden="true"></i></a>`
      : d.omslag
        ? `<a class="deelKaart tekening" href="#bronnen/${encodeURIComponent(d.omslag.ref.split('~')[0])}">${med({ ref: d.omslag.ref }, false, true)}<span>${ico('images')}${esc(S[d.omslag.ref].code)}</span></a>`
        : ''
    return `<div class="deelKop"><div><a class="terugDelen" href="#ruimtes">${ico('left')}Alle gebouwdelen</a><h1>${esc(d.naam)}</h1>${d.inleiding ? '<p>' + esc(d.inleiding) + '</p>' : ''}</div>${plaat}</div>`
  }
  function rij(k) {
    const d = C[k],
      plaats = K.find(k),
      bron = uniq(d.uses.map((u) => u.ref.split('~')[0])).length
    const ligging =
      phaseNames[d.phase] ||
      (!isFront(k) && plaats
        ? ['Ondergronds', 'Begane grond', 'Verdieping', 'Kap', 'Torens'][plaats.laag + 1]
        : '')
    const info = [ligging, bronAantal(bron)].filter(Boolean).join(' · ')
    const actie = plaats
      ? `<a class="deelPin" href="${K.path(k)}" aria-label="${esc(d.title)} op de kaart" title="Bekijk op de kaart">${ico('map')}</a>`
      : ''
    return `<div class="deelRij"><a class="deelOpen" href="#${k}">${beeld(d.uses[eerste(d)])}<span><b>${esc(d.title)}</b><small><span class="deelCode">${k}</span> · ${info}</small></span></a>${actie}</div>`
  }
  function bron(k, galerij) {
    const s = S[k],
      naam = sourceTitle(s),
      titel = naam === s.title && s.subject ? s.subject : naam
    const info = uniq([s.code, s.kind, originLabel(s.origin), s.date].filter(Boolean)).join(' · ')
    return `<a class="${galerij ? 'deelOpname' : 'deelLink deelBron'}" href="#bronnen/${encodeURIComponent(k)}">${beeld(s.img ? { ref: k } : null, galerij)}<span><b>${esc(titel)}</b><small>${esc(info)}</small></span>${galerij ? '' : ico('right')}</a>`
  }
  const root = $('building')
  function belicht(e) {
    if (e.pointerType && e.pointerType !== 'mouse') return
    const rij = e.target.closest('.deelRij')
    if (!rij || rij.contains(e.relatedTarget)) return
    const uit = e.type === 'pointerout' || e.type === 'focusout'
    K.aanwijzen(
      root.querySelector('.deelKaart canvas'),
      uit ? '' : rij.querySelector('.deelOpen').hash.slice(1),
    )
  }
  for (const event of ['pointerover', 'pointerout', 'focusin', 'focusout'])
    root.addEventListener(event, belicht)
  function pagina(naam, keuze, pagina) {
    const d = delen.get(naam),
      basis = link(naam)
    const tabs = [
      ['', d.codes.every(isFront) ? 'Gebouwen' : 'Ruimtes', d.codes],
      ['fotos', 'Foto’s', d.fotos],
      ['bronnen', 'Bronnen', d.refs],
    ].filter((t) => t[2].length)
    const [tab, titel, items] = tabs.find((t) => t[0] === keuze) || tabs[0]
    const perBlad = tab === 'fotos' ? 12 : tab ? 20 : items.length
    const bladen = Math.ceil(items.length / perBlad)
    const nr = Math.min(bladen, Math.max(1, parseInt(pagina, 10) || 1))
    const linkNaar = (i) => basis + '/' + tab + (i === 1 ? '' : '/' + i)
    const wissel =
      bladen > 1
        ? `<nav class="deelBladen" aria-label="Pagina’s met ${titel.toLowerCase()}">${nr > 1 ? '<a aria-label="Vorige pagina" href="' + linkNaar(nr - 1) + '">' + ico('left') + '</a>' : '<span></span>'}<span>${nr} / ${bladen}</span>${nr < bladen ? '<a aria-label="Volgende pagina" href="' + linkNaar(nr + 1) + '">' + ico('right') + '</a>' : '<span></span>'}</nav>`
        : ''
    if (root.dataset.deel !== naam) {
      root.dataset.deel = naam
      const buren = d.codes
        .flatMap((k) => (C[k].related || []).map((id) => C[id]?.group))
        .filter((g) => g && g !== naam)
      const verwant = uniq([...buren, ...d.hoofdstuk.delen.map((g) => g.naam)])
        .filter((g) => g !== naam)
        .sort((x, y) => buren.filter((g) => g === y).length - buren.filter((g) => g === x).length)
        .slice(0, 2)
      root.innerHTML =
        intro(d) +
        `<nav class="deelTabs" aria-label="${esc(naam)}">${tabs.map(([k, label, data]) => `<a data-deeltab="${k}" href="${basis + (k ? '/' + k : '')}">${label}<span>${data.length}</span></a>`).join('')}</nav><div id="deelInhoud"></div>` +
        (verwant.length
          ? `<section class="verder"><h2>Bekijk ook</h2><div class="deelLijst">${verwant.map((g) => ingang(delen.get(g))).join('')}</div></section>`
          : '')
    }
    for (const a of root.querySelectorAll('[data-deeltab]')) {
      if (a.dataset.deeltab === tab) a.setAttribute('aria-current', 'page')
      else a.removeAttribute('aria-current')
    }
    const inhoud = $('deelInhoud')
    K.aanwijzen(root.querySelector('.deelKaart canvas'), '')
    if (inhoud.dataset.blad !== tab + '/' + nr) {
      inhoud.dataset.blad = tab + '/' + nr
      const rijtjes = items.slice((nr - 1) * perBlad, nr * perBlad)
      const info =
        tab === 'fotos'
          ? 'Foto’s uit de dossiers, inclusief vergelijkingsmateriaal.'
          : 'Unieke bronverwijzingen uit de dossiers, inclusief foto’s.'
      inhoud.innerHTML =
        (tab ? `<div class="deelInfo"><span>${info}</span>${wissel}</div>` : '') +
        `<div class="${tab === 'fotos' ? 'deelGalerij' : tab ? 'deelLijst' : 'deelRijen'}">${rijtjes.map((k) => (tab ? bron(k, tab === 'fotos') : rij(k))).join('')}</div>${wissel}`
    }
    document.title = naam + (tab ? ' · ' + titel : '') + ' · Station Nijmegen'
    return d.gebied ? kaart(d) : '#kaart'
  }
  return { overzicht, pagina, link, resultaat, delen, kaart }
})()

// De vaste ruimtelijst en de leeskolom delen de navigatie met de mobiele vensters.
Object.assign(emblemen, {
  appearance: 'M20 11a9 9 0 1 1-18 0 9 9 0 1 1 18 0M11 2v18a9 9 0 0 0 0-18Z',
  gridView: 'M3 3h6v6H3zM13 3h6v6h-6zM3 13h6v6H3zM13 13h6v6h-6z',
  screen: 'M4 3.5h14q2 0 2 2V14q0 2-2 2H4q-2 0-2-2V5.5q0-2 2-2ZM11 16v3.5M7 19.5h8',
  sun: 'M15.5 11a4.5 4.5 0 1 1-9 0 4.5 4.5 0 0 1 9 0M11 1v2.5m0 15V21M1 11h2.5m15 0H21M4 4l1.7 1.7m10.6 10.6L18 18M4 18l1.7-1.7M16.3 5.7 18 4',
  moon: 'M19.7 13.2A9 9 0 0 1 8.8 2.3a9 9 0 1 0 10.9 10.9Z',
  panel: 'M4 3h14q2 0 2 2v12q0 2-2 2H4q-2 0-2-2V5q0-2 2-2ZM8 3v16',
  loupe: 'M9.5 2a7.5 7.5 0 1 0 .01 0M15 15l5 5',
  focus: 'M2 8V3h5M15 3h5v5M20 14v5h-5M7 19H2v-5M7 9h8M7 13h8',
  outline: 'M8 5h12M8 11h12M8 17h12M3 5h.3M3 11h.3M3 17h.3',
  close: 'M5 5l12 12M5 17 17 5',
  query: 'M11 2a9 9 0 1 0 .01 0M8.2 8a2.8 2.8 0 1 1 4.4 2.25Q11 11 11 12.6M11 16v-.2',
  menu: 'M3 5h16M3 11h16M3 17h16',
})
const Lezer = (() => {
  const doc = document.documentElement,
    body = document.body,
    rail = $('outline'),
    mast = $('mast'),
    nav = $('navigationTray'),
    outlineTray = $('outlineTray')
  const phone = matchMedia('(max-width: 930px)'),
    slim = matchMedia('(max-width: 1179px)')
  const prefs = $('readingPrefs'),
    defaultPref = { size: 'm', type: 'sans', line: 'normal', theme: 'system' }
  let settings = { ...defaultPref },
    collapsed = false,
    focus = false,
    wide = false,
    targets = [],
    activeSection = -1,
    frame = 0,
    lastTree = ''
  const saved = Thema.opgeslagen
  collapsed = !!saved?.collapsed
  for (const key of Object.keys(defaultPref)) settings[key] = saved?.settings?.[key] ?? defaultPref[key]
  function apply(bewaar = true) {
    settings.theme = Thema.kies(settings.theme)
    for (const pref of ['size', 'line', 'type']) doc.dataset[pref] = settings[pref]
    for (const btn of prefs.querySelectorAll('[data-setting]'))
      btn.setAttribute('aria-pressed', String(settings[btn.dataset.setting] === btn.value))
    if (bewaar)
      try {
        localStorage.setItem(Thema.sleutel, JSON.stringify({ settings, collapsed }))
      } catch {}
  }
  apply(false)
  window.addEventListener('storage', (e) => {
    if (e.key !== Thema.sleutel && e.key !== null) return
    try {
      settings.theme = JSON.parse(e.newValue)?.settings?.theme ?? 'system'
    } catch {
      return
    }
    apply(false)
  })
  prefs.addEventListener('click', (e) => {
    const btn = e.target.closest('button')
    if (btn?.dataset.setting) settings[btn.dataset.setting] = btn.value
    else if (btn?.id === 'resetRead') settings = { ...defaultPref }
    else if (btn?.id === 'smallCopy') prefs.close()
    else return
    apply()
    schedule()
  })
  function positionPrefs() {
    if (!prefs.open) return
    const r = $('letters').getBoundingClientRect()
    prefs.style.setProperty('--top', r.bottom + 6 + 'px')
    prefs.style.setProperty('--right', Math.max(9, innerWidth - r.right - 6) + 'px')
  }
  $('letters').onclick = () => {
    prefs.showModal()
    positionPrefs()
    prefs.scrollTop = 0
  }
  const icons = {
    tabStart: 'home',
    tabRooms: 'rooms',
    tabPlan: 'map',
    tabSources: 'images',
    tabDocs: 'book',
    tabRail: 'tram',
  }
  const names = {
    tabStart: 'Start',
    tabRooms: 'Ruimtes',
    tabPlan: 'Plattegrond',
    tabSources: 'Foto’s en bronnen',
    tabDocs: 'Onderzoek',
    tabRail: 'Tram en trein',
  }
  for (const [id, k] of Object.entries(icons))
    $(id).innerHTML = ico(k) + '<span>' + names[id] + '</span>'
  $('searchBtn').innerHTML =
    ico('loupe') +
    '<span>Zoeken</span><kbd>' +
    (/Mac|iPhone|iPad/.test(navigator.platform) ? '⌘ K' : 'Ctrl K') +
    '</kbd>'
  $('quickSearch').onclick = () => $('searchBtn').click()
  $('searchBtn').addEventListener('click', () => nav.close(), true)
  // De vaste tabbladen staan buiten de kolom die bij het navigeren beweegt.
  $('book').after($('phoneNav'))
  $('wideNav').insertAdjacentHTML(
    'afterend',
    '<section id="indexTree"><div class="treeTitle">Ruimtes per gebouwdeel</div><div id="roomTree"></div></section>',
  )
  mast.querySelector('.brand small').textContent = 'Stationswiki · 1935–1939'
  const tree = $('roomTree'),
    pane = document.querySelector('.indexPane'),
    desk = document.querySelector('.desk')
  function setMap(v) {
    const lane = v === 'kaart' && !phone.matches && !collapsed
    if (lane && pane.parentNode === desk) mast.querySelector('.top').append(pane)
    if (!lane && pane.parentNode !== desk) desk.prepend(pane)
    $('indexTree').hidden = lane || body.classList.contains('railArticle')
    body.classList.toggle('mapList', lane)
  }
  const groups = [...Gebouwdelen.delen.keys()]
  function paperTree(k) {
    return docKinds
      .map((g) => {
        const entries = papers.filter((v) => D[v].group === g)
        if (!entries.length) return ''
        const found = entries.includes(k)
        return `<details ${found ? 'open' : ''}><summary>${ico('right')}<span>${esc(docLabel(g))}</span></summary><div>${entries
          .map((v) => {
            const csv = !!D[v].rows,
              label = D[v].tab || D[v].title
            return `<a data-doc="${esc(v)}" href="${esc(docurl(v))}"><span>${esc(label)}${csv ? ' · CSV' : ''}</span></a>`
          })
          .join('')}</div></details>`
      })
      .join('')
  }
  // Beide bomen blijven bestaan. Bewaar ook handmatig geopende groepen en positie.
  const trees = new Map()
  function initTree(research) {
    const el = document.createElement('div')
    if (research) el.innerHTML = paperTree('')
    else
      el.innerHTML = groups
        .map((g, i) => {
          const rooms = order.filter((k) => C[k].group === g)
          if (!rooms.length) return ''
          return `<details data-index="${i}"><summary>${ico('right')}<span>${esc(g)}</span></summary>
       <div><a class="naarDeel" data-id="deel-${i}" href="${Gebouwdelen.link(g)}" aria-label="Overzicht van ${esc(g)}"><span>Overzicht</span><small>${rooms.length}</small></a>${rooms.map((k) => `<a data-id="${k}" href="#${k}" title="${esc(k + ' · ' + C[k].title)}"><span>${esc(C[k].title)}</span><small>${k}</small></a>`).join('')}</div></details>`
        })
        .join('')
    const links = new Map(
      Array.from(el.querySelectorAll('a'), (a) => [research ? a.dataset.doc : a.dataset.id, a]),
    )
    trees.set(research, { el, links, y: 0, tab: '', sel: null })
  }
  function updateTree(d, part) {
    if (current === 'spatial' || (current === 'reader' && D[part]?.tab)) return
    const research = current === 'library' || current === 'reader'
    if (!trees.has(research)) initTree(research)
    const state = trees.get(research)
    const next = research ? part : current === 'building' ? 'deel-' + groups.indexOf(part) : d?.id
    const changed = lastTree !== state
    if (changed) {
      if (lastTree) lastTree.y = tree.parentElement.scrollTop
      tree.replaceChildren(state.el)
      tree.previousElementSibling.textContent = research
        ? 'Onderzoek per onderwerp'
        : 'Ruimtes per gebouwdeel'
      tree.parentElement.scrollTop = state.y
      lastTree = state
    }
    const keep = d && ['foto', 'materiaal', 'vergelijk'].includes(section) ? section : ''
    if (!research && keep !== state.tab) {
      state.tab = keep
      for (const [k, a] of state.links) {
        const card = C[k]
        if (!card) continue
        const hasTab =
          (keep === 'vergelijk' && imgSlots(card).length > 1) ||
          (keep === 'foto' && card.uses.some(isPhoto)) ||
          (keep === 'materiaal' && card.uses.some((u) => !isPhoto(u)))
        const href = '#' + k + (hasTab ? '/' + keep : '')
        if (a.getAttribute('href') !== href) a.setAttribute('href', href)
      }
    }
    const active = state.links.get(next)
    if (!changed && state.sel === active && (!active || active.closest('details').open)) return
    state.sel?.removeAttribute('aria-current')
    state.sel = active
    if (active) {
      active.closest('details').open = true
      active.setAttribute('aria-current', 'page')
      if (!phone.matches) revealRoom()
    }
  }
  function revealRoom() {
    const a =
      mast.querySelector('#chapters:not([hidden]) a[aria-current]') ||
      tree.querySelector('a[aria-current]')
    if (!a) return
    const scroll = a.closest('#chapters,#indexTree'),
      r = a.getBoundingClientRect(),
      box = scroll.getBoundingClientRect()
    if (r.top < box.top + 25 || r.bottom > box.bottom - 18)
      scroll.scrollTop += r.top - box.top - scroll.clientHeight * 0.38
  }
  function navState() {
    const left = phone.matches,
      right = slim.matches || focus
    setMap(body.dataset.view)
    body.classList.toggle('noTree', collapsed || focus)
    body.classList.toggle('quiet', focus)
    body.classList.toggle('widePage', wide)
    if (!left) {
      nav.close()
      if (mast.parentNode !== body) $('mastAnchor').before(mast)
    } else if (mast.parentNode !== nav) nav.append(mast)
    const zij =
      (body.classList.contains('plek') && $('place').querySelector('.plekIndex')) || $('outside')
    if (!right) {
      outlineTray.close()
      if (rail.parentNode !== zij) zij.append(rail)
    } else if (rail.parentNode !== outlineTray) outlineTray.append(rail)
    const action = $('toggleTree')
    if (action.dataset.left !== String(left)) {
      action.dataset.left = left
      action.innerHTML = ico(left ? 'menu' : 'panel')
    }
    action.setAttribute('aria-expanded', String(left ? nav.open : !collapsed && !focus))
    action.title = action.ariaLabel = left
      ? 'Open navigatie'
      : collapsed || focus
        ? 'Toon zijbalk'
        : 'Verberg zijbalk'
    $('plainRead').setAttribute('aria-pressed', String(focus))
    $('plainRead').title = $('plainRead').ariaLabel = focus ? 'Verlaat leesmodus' : 'Leesmodus'
    const roomMap = $('place').querySelector('.hereMap .locator') || rail.querySelector('.locator')
    if (roomMap && current === 'story' && $('place').querySelector('.hereMap')) {
      if (!right && !wide && !body.classList.contains('plek')) {
        if (roomMap.parentNode !== rail) rail.append(roomMap)
      } else $('place').querySelector('.hereMap').append(roomMap)
    }
    $('openOutline').hidden = !right || !targets.length
  }
  function close() {
    nav.close()
    outlineTray.close()
    prefs.close()
  }
  for (const dlg of [nav, outlineTray]) {
    dlg.onclick = (e) => {
      if (e.target === dlg || e.target.closest('a')) dlg.close()
    }
  }
  nav.onclose = () => {
    if (phone.matches) $('toggleTree').setAttribute('aria-expanded', 'false')
  }
  $('toggleTree').onclick = () => {
    if (phone.matches) {
      nav.showModal()
      revealRoom()
      $('toggleTree').setAttribute('aria-expanded', 'true')
      return
    }
    if (focus) {
      focus = false
      collapsed = false
    } else collapsed = !collapsed
    apply()
    navState()
    revealRoom()
  }
  $('plainRead').onclick = () => {
    focus = !focus
    navState()
    schedule()
  }
  document.addEventListener('keydown', (e) => {
    if (focus && e.key === 'Escape' && !document.querySelector('dialog[open],:popover-open')) {
      focus = false
      navState()
    }
  })
  function setActive() {
    frame = 0
    if (!targets.length) return
    let i = 0
    for (let j = 0; j < targets.length; j++)
      if (targets[j].getBoundingClientRect().top <= (current === 'story' ? 148 : 112)) i = j
    if (window.scrollY > 100 && window.scrollY + innerHeight >= doc.scrollHeight - 4)
      i = targets.length - 1
    if (i === activeSection) return
    activeSection = i
    const buttons = rail.querySelectorAll('[data-section]')
    for (const b of buttons)
      if (+b.dataset.section === i) b.setAttribute('aria-current', 'location')
      else b.removeAttribute('aria-current')
    const toc = rail.querySelector('.toc'),
      btn = buttons[i]
    if (toc && btn) {
      if (
        btn.offsetTop < toc.scrollTop ||
        btn.offsetTop + btn.offsetHeight > toc.scrollTop + toc.clientHeight
      )
        toc.scrollTop = btn.offsetTop - toc.clientHeight * 0.4
    }
  }
  function schedule() {
    if (!frame) frame = requestAnimationFrame(setActive)
  }
  window.addEventListener('scroll', schedule, { passive: true })
  window.addEventListener('resize', () => {
    schedule()
    positionPrefs()
  })
  for (const m of [phone, slim])
    m.addEventListener('change', () => {
      navState()
      schedule()
    })
  $('openOutline').onclick = () => {
    outlineTray.showModal()
    setActive()
  }
  rail.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-section]')
    if (!btn) return
    const t = targets[+btn.dataset.section]
    outlineTray.close()
    Pagina.reveal(t)
    if (t === targets[0]) window.scrollTo(0, 0)
    else t.scrollIntoView({ block: 'start' })
    t.tabIndex = -1
    t.focus({ preventScroll: true })
    schedule()
  })
  function begin(k, part) {
    close()
    body.classList.remove('plek')
    const slot = $('place').querySelector('.hereMap'),
      locator = rail.querySelector('.locator')
    if (slot && locator) slot.append(locator)
    rail.replaceChildren()
    targets = []
    activeSection = -1
    const room = has(C, (k || 'B1-04').toUpperCase())
    wide = room ? ['vergelijk', 'foto', 'materiaal'].includes(part) : k !== 'lees' || !D[part]?.body
    if (wide) focus = false
    body.classList.toggle('widePage', !!wide)
    body.classList.toggle('quiet', focus)
    $('plainRead').hidden = !!wide
    body.dataset.view = room ? 'room' : k
    setMap(body.dataset.view)
    body.dataset.readable = String(room || k === 'lees')
  }
  function page(active, k, part) {
    const room = current === 'story',
      d = room ? C[chosen] : null,
      reader = current === 'reader'
    updateTree(d, part)
    const name = names[active],
      dest = $(active).getAttribute('href')
    const crumb = d?.id || active + '/' + k + '/' + part
    if ($('bread').dataset.crumb !== crumb || k === 'bronnen') {
      $('bread').dataset.crumb = crumb
      $('bread').innerHTML = d
        ? `<a href="#ruimtes">Ruimtes</a>${ico('right')}<a href="#ruimtes/${encodeURIComponent(d.group)}">${esc(d.group)}</a>${ico('right')}<span>${d.id}</span>`
        : current === 'building'
          ? `<a href="#ruimtes">Ruimtes en gebouwen</a>${ico('right')}<span>${esc(part)}</span>`
          : reader
            ? `<a href="${esc(dest)}">${name}</a>${ico('right')}<span>${esc(D[part]?.tab || D[part]?.title || 'Document')}</span>`
            : `<span>${name}</span>`
    }
    $('mast').classList.toggle('justTree', room)
    const article = room ? $('place') : reader ? $('reader') : null
    if (article && !wide) {
      const top = article.querySelector('h1')
      const heads = [...article.querySelectorAll('h2')].filter(
        (el) => !el.closest('details,.row,table,#outline'),
      )
      targets = [top, ...heads].filter(Boolean)
      if (targets.length > 1) {
        rail.innerHTML = `<h2 class="outlineTitle">${ico('outline')} Op deze pagina</h2><nav class="toc" aria-label="Inhoudsopgave">${targets.map((h, i) => `<button data-section="${i}">${i ? esc(h.textContent.trim()) : 'Bovenaan'}</button>`).join('')}</nav>`
      } else targets = []
    }
    if (['foto', 'materiaal'].includes(section) && room) compactRows($('mediaList'))
    navState()
    if (room)
      document.title =
        C[chosen].title +
        ' · ' +
        ($('place').querySelector('.roomTabs [aria-current]')?.textContent || 'Ruimte') +
        ' · Station Nijmegen'
    if (!wide) schedule()
  }
  function compactRows(container) {
    if (!container) return
    if (container.id === 'mediaList') MediaLijst.decorate(container)
    for (const row of container.querySelectorAll('.row')) {
      if (row.querySelector('.infoMore')) continue
      const text = row.querySelector('div:has(>h3)')
      if (!text) continue
      const extra = [...text.children].filter(
        (x) =>
          x.matches('div.links,p.hint,details') || (x.matches('p') && x !== text.querySelector('p')),
      )
      if (!extra.length) continue
      const details = document.createElement('details')
      details.className = 'infoMore'
      details.innerHTML = '<summary>Brongegevens</summary>'
      details.append(...extra)
      text.append(details)
    }
  }
  const filterViews = {}
  function addFilters(container, id, selects, reset, placeholder) {
    const field = $(id),
      line = field.parentElement,
      label = id + 'Filters'
    field.placeholder = placeholder
    line.classList.add('filterLine')
    const toggle = document.createElement('button')
    toggle.className = 'filterToggle'
    toggle.setAttribute('aria-controls', label)
    toggle.setAttribute('aria-expanded', 'false')
    line.append(toggle)
    const tray = document.createElement('div')
    tray.id = label
    tray.className = 'filterTray'
    tray.hidden = true
    line.after(tray)
    for (const select of selects) tray.append($(select))
    function update() {
      const count = selects.filter((x) => $(x).value).length
      toggle.innerHTML =
        '<svg class="ic" aria-hidden="true" viewBox="0 0 22 22" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round"><path d="M3 7h3m5 0h8M3 15h8m5 0h3"/><circle cx="8.5" cy="7" r="2.4"/><circle cx="13.5" cy="15" r="2.4"/></svg>Filters' +
        (count ? ' (' + count + ')' : '')
      $(reset).hidden = !count && !field.value
      toggle.classList.toggle('set', !!count)
    }
    filterViews[container] = update
    toggle.onclick = () => {
      tray.hidden = !tray.hidden
      toggle.setAttribute('aria-expanded', String(!tray.hidden))
      if (!tray.hidden) Finesse.enter(tray)
    }
    tray.addEventListener('change', update)
    field.addEventListener('input', update)
    $(reset).addEventListener('click', update)
    update()
  }
  addFilters('catalog', 'sq', ['kind', 'origin', 'local'], 'srst', 'Zoek op nummer, naam of jaar…')
  addFilters('places', 'roomSearch', ['roomGroup', 'roomKind'], 'clearRooms', 'Naam, kamercode of bron…')
  $('catalog').querySelector('p').textContent = 'Foto’s, bouwtekeningen en documenten uit de archieven.'
  $('library').querySelector('p').textContent =
    'Onderzoek, tekeningen en dienstregelingen van het station, de trams en de treinen.'
  return { begin, page, compactRows, filters: (k) => filterViews[k]?.() }
})()

// Bouwstenen voor dossier en naslagwerk. De volgorde in de brondocumenten blijft behouden.
const Pagina = (() => {
  const list = $('indexTree'),
    chapter = document.createElement('section')
  chapter.id = 'chapters'
  chapter.hidden = true
  list.after(chapter)
  Object.assign(emblemen, {
    clock: 'M11 2a9 9 0 1 0 .01 0M11 6v5l4 2',
    stack: 'M2 7l9-5 9 5-9 5zM2 11l9 5 9-5M2 15l9 5 9-5',
    mark: 'M5 18V4a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v15l-6-4-6 4Z',
    tick: 'M4 11l5 5L19 6',
    file: 'M5 2h8l5 5v13H5ZM13 2v6h5M8 12h7M8 16h5',
    down: 'M5 8l6 6 6-6',
    enter: 'M19 5v8H4m5 5-5-5 5-5',
  })

  const isHeading = (n) => n?.matches('h2')
  function blockAfter(h) {
    const box = document.createElement('div')
    box.className = 'sectionBody'
    while (h.nextElementSibling && !isHeading(h.nextElementSibling)) box.append(h.nextElementSibling)
    h.after(box)
    return box
  }
  function fold(h, box, i) {
    if (!box.children.length || h.querySelector('a,button')) return
    const btn = document.createElement('button')
    btn.type = 'button'
    btn.className = 'foldBtn'
    box.id = 'fold-' + i
    btn.setAttribute('aria-controls', box.id)
    btn.setAttribute('aria-expanded', 'true')
    btn.setAttribute('aria-label', 'Inklappen · ' + h.textContent)
    btn.innerHTML = ico('down')
    btn.onclick = () => {
      box.hidden = !box.hidden
      btn.setAttribute('aria-expanded', String(!box.hidden))
      btn.setAttribute('aria-label', (box.hidden ? 'Uitklappen' : 'Inklappen') + ' · ' + h.textContent)
      if (!box.hidden) Finesse.enter(box)
    }
    h.append(btn)
  }
  function reveal(t) {
    if (!t) return
    const box = t.matches('h2') ? t.nextElementSibling : t.closest('.sectionBody')
    if (box?.hidden && box.classList.contains('sectionBody'))
      box.previousElementSibling.querySelector('.foldBtn')?.click()
    const more = t.closest('details')
    if (more) more.open = true
  }
  const schedule = [
    ['11.58', 'Vertrek', 'Trein 387 naar Venlo', 'Dienst', 'rond-het-middaguur'],
    ['12.05', 'Aankomst', 'Trein 384 uit Venlo', 'Trein', ''],
    ['12.08', 'Vertrek', 'Trein 384 naar Kesteren', 'Dienst', 'rond-het-middaguur'],
  ]
  function middag() {
    const t = document.createElement('section')
    t.className = 'trainTime'
    t.innerHTML = `<div>${ico('clock')} <b>Nijmegen rond het middaguur</b><span>Werkdagen</span></div><ol>${schedule.map(([time, action, caption, key, anchor]) => `<li><a href="${docurl(key === 'Trein' ? 'trein-384' : 'dienstregeling', anchor)}"><time datetime="${time.replace('.', ':')}">${time}</time><span>${action}</span><b>${caption}</b></a></li>`).join('')}</ol>`
    return t
  }

  function transport(doc, k) {
    const tabs = doc.querySelector(':scope>.tabs')
    if (!tabs) return
    const links = [...tabs.querySelectorAll('a')]
    chapter.innerHTML = `<div class="treeTitle">Tram en trein</div><nav aria-label="Hoofdstukken Tram en trein">${links.map((a, i) => `<a href="${esc(a.hash)}" ${a.hasAttribute('aria-current') ? 'aria-current="page"' : ''}><small>${String(i + 1).padStart(2, '0')}</small>${esc(a.textContent)}</a>`).join('')}</nav>`
    const top = tabs.previousElementSibling,
      idx = links.findIndex((a) => a.hasAttribute('aria-current'))
    const quick = document.createElement('label')
    quick.className = 'railSwitch'
    quick.innerHTML =
      ico('tram') +
      '<span>Tram en trein</span>' +
      ico('right') +
      `<b>${esc(D[k].tab)}</b>` +
      ico('down') +
      '<select aria-label="Wissel hoofdstuk">' +
      links
        .map(
          (a, n) => `<option value="${n}" ${n === idx ? 'selected' : ''}>${esc(a.textContent)}</option>`,
        )
        .join('') +
      '</select>'
    quick.querySelector('select').onchange = (e) => (location.hash = links[+e.target.value].hash)
    top.before(quick)
    tabs.remove()
    const nav = document.createElement('nav')
    nav.className = 'prevNext'
    nav.ariaLabel = 'Meer over tram en trein'
    nav.innerHTML = [
      [-1, 'left', 'Vorige'],
      [1, 'right', 'Volgende'],
    ]
      .map(([n, dir, label]) => {
        const a = links[idx + n]
        return a
          ? `<a href="${esc(a.hash)}">${ico(dir)}<span><small>${label}</small>${esc(a.textContent)}</span></a>`
          : '<span></span>'
      })
      .join('')
    doc.append(nav)
    if (k === 'tram-en-trein') {
      const first = doc.querySelector('.reading .prose>p')
      if (first) first.after(middag())
    }
  }
  function tramPair(pair) {
    const menu = pair.previousElementSibling,
      options = [...menu.querySelectorAll('a[href*="/paar-"]')]
    const selects = [...pair.querySelectorAll('[data-tram-photo]')]
    if (!options.length || selects.length !== 2) return
    const items = options.map((a) => [a.textContent, a.hash.split('/paar-')[1].split('-')])
    const toolbar = document.createElement('div')
    toolbar.className = 'pairToolbar'
    toolbar.innerHTML = `<label>Fotopaar<select aria-label="Fotopaar"><option value="" disabled>Eigen keuze</option>${items.map(([name], i) => `<option value="${i}">${esc(name)}</option>`).join('')}</select></label><button aria-label="Vorig fotopaar">${ico('left')}</button><button aria-label="Volgend fotopaar">${ico('right')}</button>`
    const indicator = toolbar.querySelector('select')
    const sync = () => {
      const found = items.findIndex(([, keys]) => keys.every((v, i) => selects[i]?.value === v))
      indicator.value = found < 0 ? '' : String(found)
      const refs = selects.map((el) => el.value)
      for (const btn of swap.children)
        btn.textContent = (btn === swap.firstChild ? 'A' : 'B') + ' · ' + S[refs[+btn.value]].code
    }
    function choose(n) {
      const values = items[(n + items.length) % items.length][1]
      for (const [i, el] of selects.entries()) {
        el.value = values[i]
        el.dispatchEvent(new Event('change', { bubbles: true }))
        Finesse.enter(el.closest('label').nextElementSibling)
      }
      sync()
    }
    indicator.onchange = () => choose(+indicator.value)
    for (const [i, btn] of toolbar.querySelectorAll('button').entries())
      btn.onclick = () => choose(indicator.value === '' ? (i ? 0 : -1) : +indicator.value + (i ? 1 : -1))
    const swap = document.createElement('div')
    swap.className = 'pairMobile switches'
    swap.innerHTML =
      '<button value="0" aria-pressed="true"></button><button value="1" aria-pressed="false"></button>'
    swap.onclick = (e) => {
      const which = e.target.closest('button')
      if (!which) return
      for (const btn of swap.children) btn.setAttribute('aria-pressed', String(btn === which))
      pair.dataset.front = which.value
      Finesse.enter(pair.children[which.value])
    }
    pair.dataset.front = '0'
    menu.replaceWith(toolbar, swap)
    for (const el of selects) el.addEventListener('change', sync)
    sync()
  }
  function scanTable(table) {
    if (!table.rows.length) return
    const rows = [...table.rows].slice(1)
    const headers = [...table.rows[0].cells]
    const container = table.closest('.scroll')
    if (container) {
      container.tabIndex = 0
      container.setAttribute('role', 'region')
      container.ariaLabel =
        'Tabel · ' +
        headers
          .slice(0, 3)
          .map((c) => c.textContent)
          .join(', ')
    }
    for (const cell of headers) cell.scope = 'col'
    if (!table.tHead && headers.every((x) => x.tagName === 'TH')) {
      const header = table.rows[0]
      table.createTHead().append(header)
    }
    if (headers.length >= 5) table.classList.add('wideTable')
    if (rows.length < 7 || table.closest('.glassBook')) return
    const wrap = table.closest('.scroll')
    if (!wrap) return
    const filter = document.createElement('div')
    filter.className = 'tableFilter'
    filter.innerHTML = `<input type="search" placeholder="Zoek in tabel…" aria-label="Zoek in tabel · ${esc(table.rows[0].cells[0]?.textContent)}"><small aria-live="polite"></small>`
    wrap.before(filter)
    const values = rows.map((tr) =>
      norm(tr.textContent + ' ' + [...tr.cells].map((x) => x.textContent).join(' ')),
    )
    const update = () => {
      const q = norm(filter.firstChild.value)
      let n = 0
      for (const [i, row] of rows.entries()) {
        row.hidden = !!q && !match(values[i], q)
        if (!row.hidden) n++
      }
      filter.lastChild.textContent =
        (n === rows.length ? n : n + ' van ' + rows.length) + ' ' + (n === 1 ? 'rij' : 'rijen')
    }
    filter.firstChild.oninput = update
    update()
  }
  function artikel(k) {
    const doc = $('reader'),
      d = D[k]
    if (!d) return
    const links = doc.querySelector(':scope>.links'),
      body = doc.querySelector('.reading>.prose'),
      title = doc.querySelector('h1')
    if (!title) return
    const rail = d.tab
    if (links && body) {
      links.classList.add('sourceFoot')
      doc.append(links)
    }
    if (rail) transport(doc, k)
    if (!body) return
    const begin = body.querySelector(':scope>p:first-child')
    if (begin) begin.classList.add('docLead')
    for (const x of body.querySelectorAll('.railMedia:not(.photoPair) figure figcaption')) {
      const small = x.querySelector('small'),
        source = x.querySelector('.links')
      if (!small || !source || (!small.textContent && !source.textContent)) continue
      const credit = document.createElement('details')
      credit.className = 'credit'
      credit.innerHTML = '<summary>Brongegevens</summary>'
      credit.append(small, source)
      x.append(credit)
    }
    for (const pair of body.querySelectorAll('.photoPair')) tramPair(pair)
    for (const link of body.querySelectorAll('h2>.glassBack')) link.remove()
    for (const table of body.querySelectorAll('table')) scanTable(table)
    const heads = [...body.querySelectorAll(':scope>h2')]
    for (const [i, h] of heads.entries()) {
      const box = blockAfter(h)
      fold(h, box, i)
    }
    if (d.glass) {
      for (const link of doc.querySelectorAll('.glassSet .glassToggle'))
        link.classList.add('glassControl')
    }
  }
  function render(k, anchor) {
    const reader = current === 'reader',
      rail = reader && D[k]?.tab
    chapter.hidden = !rail
    document.body.classList.toggle('volume', reader && !!D[k]?.body)
    document.body.classList.toggle('railArticle', !!rail)
    list.hidden = !!rail || document.body.classList.contains('mapList')
    if (reader) artikel(k)
    if (anchor && reader && D[k]?.body) {
      const target = [...$('reader').querySelectorAll('[id]')].find(
        (x) => x.id === anchor || x.id.startsWith(anchor + '-'),
      )
      if (target) {
        reveal(target)
        target.scrollIntoView()
      }
    }
  }
  return { render, reveal }
})()

// Gedeelde bediening voor de leesweergaven, navigatie en zoekdialoog.
const Finesse = (() => {
  const root = document.documentElement,
    fine = matchMedia('(hover:hover) and (pointer:fine)'),
    reduced = matchMedia('(prefers-reduced-motion: reduce)')
  const noMotion = () => root.dataset.input === 'keyboard' || reduced.matches
  const ease = 'cubic-bezier(.23,1,.32,1)'
  const last = new WeakMap()
  function animate(el, frames, duration = 180) {
    if (!el || noMotion()) return
    last.get(el)?.cancel()
    last.set(el, el.animate(frames, { duration, easing: ease }))
  }
  function enter(el) {
    animate(el, [
      { opacity: 0.52, transform: 'translateY(-3px)' },
      { opacity: 1, transform: 'none' },
    ])
  }
  function finishMotion() {
    for (const a of document.getAnimations())
      if (last.get(a.effect?.target) === a || a.effect?.target?.matches?.('canvas.former')) a.finish()
  }
  reduced.addEventListener('change', () => {
    if (reduced.matches) finishMotion()
  })
  function modality(mode) {
    if (mode === 'keyboard' && root.dataset.input !== 'keyboard') finishMotion()
    root.dataset.input = mode
  }
  document.addEventListener(
    'keydown',
    (e) => {
      modality('keyboard')
      dismiss()
      if (
        e.key === '/' &&
        !e.ctrlKey &&
        !e.metaKey &&
        !e.altKey &&
        !e.target.closest('input,textarea,select,[contenteditable]') &&
        !document.querySelector('dialog[open]')
      ) {
        e.preventDefault()
        $('searchBtn').click()
      }
    },
    true,
  )
  document.addEventListener(
    'pointerdown',
    (e) => {
      modality(e.pointerType)
      dismiss()
    },
    true,
  )
  document.addEventListener(
    'pointermove',
    (e) => {
      if (root.dataset.input === 'keyboard' && e.pointerType === 'mouse') modality('mouse')
    },
    { passive: true },
  )
  document.addEventListener(
    'click',
    (e) => {
      const summary = e.target.closest('summary')
      if (summary && !summary.parentElement.open && !noMotion())
        requestAnimationFrame(() => {
          if (summary.isConnected && summary.parentElement.open) enter(summary.nextElementSibling)
        })
    },
    true,
  )

  // Eén aanwijzer voor compacte knoppen. De volgende knop in dezelfde reeks reageert direct.
  const hint = document.createElement('span')
  hint.id = 'tip'
  hint.setAttribute('aria-hidden', 'true')
  hint.hidden = true
  document.body.append(hint)
  let previous = 0,
    timer,
    trigger,
    reset
  function dismiss() {
    clearTimeout(timer)
    if (!hint.hidden) previous = performance.now()
    trigger = null
    hint.hidden = true
  }
  document.addEventListener('pointerover', (e) => {
    if (!fine.matches || e.pointerType === 'touch' || root.dataset.input === 'keyboard') return
    const target = e.target.closest(
      '#bookbar .tool, .chartTools button, .photoplate .icon, .photoplate .pin, #place .fullscreen, .foldBtn, #directory a[aria-label]',
    )
    if (!target || target === trigger || target.disabled || target.closest('dialog')) return
    dismiss()
    trigger = target
    const label =
      target.id === 'pageLink' ? 'Link kopiëren' : target.getAttribute('aria-label') || target.title
    if (!label) return
    if (!target.hasAttribute('aria-label')) target.setAttribute('aria-label', label)
    target.removeAttribute('title')
    timer = setTimeout(
      () => {
        if (!target.isConnected || !target.matches(':hover') || target !== trigger) return
        const r = target.getBoundingClientRect()
        hint.textContent = label.split(' · ')[0]
        hint.hidden = false
        const w = hint.offsetWidth,
          h = hint.offsetHeight
        hint.style.left = Math.max(8, Math.min(innerWidth - w - 8, r.left + (r.width - w) / 2)) + 'px'
        hint.style.top = (r.bottom + h + 14 > innerHeight ? r.top - h - 6 : r.bottom + 6) + 'px'
        enter(hint)
      },
      previous && performance.now() - previous < 340 ? 0 : 450,
    )
  })
  document.addEventListener('pointerout', (e) => {
    if (trigger && !trigger.contains(e.relatedTarget)) dismiss()
  })
  window.addEventListener('scroll', dismiss, { passive: true, capture: true })
  window.addEventListener('blur', dismiss)
  function copied() {
    const btn = $('pageLink')
    clearTimeout(reset)
    btn.innerHTML = ico('tick')
    btn.classList.add('done')
    animate(
      btn.firstChild,
      [
        { transform: 'scale(.7)', opacity: 0.4 },
        { transform: 'scale(1)', opacity: 1 },
      ],
      160,
    )
    reset = setTimeout(() => {
      btn.innerHTML = ico('link')
      btn.classList.remove('done')
    }, 1750)
  }
  // De indicator blijft op zijn eigen positie in de rij bij een andere kolombreedte.
  let tab
  function tabs() {
    const active = $('place').querySelector('.roomTabs [aria-current]')
    if (!active) return
    const old = $('place').querySelector('.activeInk')
    if (!old)
      active.insertAdjacentHTML('beforeend', '<span aria-hidden="true" class="activeInk"></span>')
    else if (old.parentElement !== active) active.append(old)
    const row = active.parentNode,
      x = active.offsetLeft,
      end = x + active.offsetWidth
    if (end > row.scrollLeft + row.clientWidth || x < row.scrollLeft)
      row.scrollLeft = Math.max(0, x - (row.clientWidth - active.offsetWidth) / 2)
    if (active.matches('[data-story]')) row.scrollLeft = 0
    const ink = active.lastChild,
      nav = active.parentNode,
      left = active.offsetLeft - nav.scrollLeft,
      w = active.offsetWidth
    if (tab && tab.id === chosen && tab.width === innerWidth && w && tab.w && tab.href !== active.hash) {
      animate(
        ink,
        [{ transform: `translateX(${tab.left - left}px) scaleX(${tab.w / w})` }, { transform: 'none' }],
        210,
      )
    }
    tab = { id: chosen, href: active.hash, left, w, width: innerWidth }
    const d = C[chosen]
    if (d && !$('place').querySelector('.where .smallMap'))
      $('place')
        .querySelector('.where')
        .insertAdjacentHTML(
          'beforeend',
          `<a class="smallMap" href="${esc(K.path(chosen))}">${ico('map')}Kaart</a>`,
        )
  }
  // Zoeken in dezelfde index als de registers. Alleen bestaande sleutels worden onthouden.
  const find = $('find'),
    q = $('q'),
    resultsBox = $('results')
  $('searchBtn').setAttribute('aria-keyshortcuts', 'Meta+k Control+k /')
  const groups = {
    maps: ['Ruimtes', 'rooms'],
    source: ['Bronnen', 'images'],
    docs: ['Onderzoek', 'book'],
  }
  const choice = document.createElement('div')
  choice.id = 'searchScope'
  choice.setAttribute('role', 'group')
  choice.ariaLabel = 'Zoek binnen'
  q.after(choice)
  const field = document.createElement('div')
  field.className = 'zoekveld'
  field.innerHTML = ico('loupe')
  q.before(field)
  field.append(q)
  q.autofocus = true
  q.setAttribute('aria-controls', 'results')
  const smal = matchMedia('(max-width:930px)')
  const placeholder = () => {
    q.placeholder = smal.matches ? 'Zoek in de wiki' : 'Zoek op naam, code of trefwoord'
  }
  placeholder()
  smal.addEventListener('change', placeholder)
  field.insertAdjacentHTML(
    'beforeend',
    `<button type="button" id="wisTerm" aria-label="Zoekopdracht wissen" hidden>${ico('close')}</button>
   <button type="button" id="toetsenWeg" aria-label="Toetsenbord verbergen" hidden>
     <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">
       <rect x="2" y="3" width="20" height="13" rx="2.4"/><path d="M6 6.8h.1m3.9 0h.1m3.9 0h.1m3.9 0h.1M6 10h.1m3.9 0h.1m3.9 0h.1m3.9 0h.1M9 13h6m-6 6 3 2.5 3-2.5"/>
     </svg>
   </button>`,
  )
  find.querySelector('[data-close]').textContent = 'Sluiten'
  const feedback = document.createElement('span')
  feedback.className = 'srWiki'
  feedback.setAttribute('role', 'status')
  choice.after(feedback)
  resultsBox.insertAdjacentHTML(
    'afterend',
    `<div class="keyHelp"><span><kbd>↑</kbd><kbd>↓</kbd> Kiezen</span><span><kbd>↵</kbd> Openen</span><span><kbd>Esc</kbd> Sluiten</span></div>`,
  )
  let scope = '',
    recent = [],
    direct = false
  const sets = { maps: C, source: S, docs: D }
  try {
    recent = JSON.parse(sessionStorage.getItem('stationswiki-v4') || '[]')
      .filter(([g, k]) => sets[g] && has(sets[g], k))
      .slice(0, 4)
  } catch {
    recent = []
  }
  function remember() {
    const path = location.hash.slice(1).split('/')
    let key
    try {
      key = decodeURIComponent(path[1] || '')
    } catch {
      return
    }
    const g =
      current === 'story'
        ? 'maps'
        : current === 'reader'
          ? 'docs'
          : current === 'catalog'
            ? 'source'
            : ''
    if (g === 'maps') key = chosen
    if (!g || !has(sets[g], key)) return
    recent = [[g, key], ...recent.filter(([a, b]) => a !== g || b !== key)].slice(0, 4)
    try {
      sessionStorage.setItem('stationswiki-v4', JSON.stringify(recent))
    } catch {}
  }
  function mark(str) {
    const value = q.value.trim(),
      s = String(str || '')
    if (!value) return esc(s)
    const start = s.toLowerCase().indexOf(value.toLowerCase())
    return start < 0
      ? esc(s)
      : esc(s.slice(0, start)) +
          '<mark>' +
          esc(s.slice(start, start + value.length)) +
          '</mark>' +
          esc(s.slice(start + value.length))
  }
  function row(g, k) {
    const data = sets[g][k],
      room = g === 'maps',
      source = g === 'source'
    const url = room ? '#' + k : source ? '#bronnen/' + encodeURIComponent(k) : docurl(k)
    const sub = room
      ? k + ' · ' + data.group
      : source
        ? data.code + ' · ' + data.kind + ' · ' + originLabel(data.origin)
        : docLabel(data.group)
    return `<a href="${esc(url)}">${ico(groups[g][1])}<span><span class="treffer">${mark(source ? sourceTitle(data) : data.title)}</span><small>${mark(sub)}</small></span>${ico('enter')}</a>`
  }
  function search() {
    const value = norm(q.value)
    let n = 0,
      html = ''
    direct = false
    $('wisTerm').hidden = !q.value
    choice.hidden = !value
    if (value) {
      const room = codeIndex.get(value)
      const found = {
        maps: byTerm(value, allText),
        source: room
          ? canonical.filter(
              (k) => S[k].cards.includes(room) || (S[k].paper && S[k].paper === C[room].guide),
            )
          : sourcesMatching(value),
        docs: documenten(value),
      }
      const order = exactSrc(value) ? ['source', 'maps', 'docs'] : ['maps', 'source', 'docs']
      const delen =
        !room && !exactSrc(value) && value.length >= 3
          ? [...Gebouwdelen.delen.values()].filter((d) => norm(d.naam).includes(value)).slice(0, 3)
          : []
      const aantal = (g) => found[g].length + (g === 'maps' ? delen.length : 0)
      const sum = order.reduce((a, k) => a + aantal(k), 0)
      choice.innerHTML = ['', ...Object.keys(groups)]
        .map(
          (g) =>
            `<button data-scope="${g}" aria-pressed="${scope === g}">${g ? groups[g][0] : 'Alles'} <span>${g ? aantal(g) : sum}</span></button>`,
        )
        .join('')
      n = scope ? aantal(scope) : sum
      if (delen.length && (!scope || scope === 'maps')) {
        html +=
          '<h3>Gebouwdelen</h3>' +
          delen
            .map(
              (d) =>
                `<a href="${Gebouwdelen.link(d.naam)}">${ico('rooms')}<span>${mark(d.naam)}<small>${d.codes.length} dossiers · ${d.refs.length} bronnen</small></span>${ico('enter')}</a>`,
            )
            .join('')
        direct = norm(delen[0].naam) === value
      }
      for (const g of scope ? [scope] : order) {
        const hits = found[g],
          max = scope ? 16 : 5
        if (!hits.length) continue
        if (!html) {
          const first = hits[0]
          direct =
            g === 'maps'
              ? first === room || titels[first] === value
              : g === 'source'
                ? first === exactSrc(value)
                : docTitels[first] === value
        }
        html +=
          `<h3>${groups[g][0]} · ${hits.length}</h3>` +
          hits
            .slice(0, max)
            .map((k) => row(g, k))
            .join('') +
          (hits.length > max
            ? `<button class="plain" data-all="${g}">Alle ${hits.length} resultaten bekijken →</button>`
            : '')
      }
      if (!n)
        html =
          '<p class="emptySearch">Geen resultaten' +
          (scope ? ' in ' + groups[scope][0].toLowerCase() : '') +
          '. ' +
          (scope && sum
            ? '<button class="plain" data-scope="">Zoek in alles</button>'
            : 'Probeer een andere spelling of een bronnummer.') +
          '</p>'
    } else {
      scope = ''
      if (recent.length) html = '<h3>Recent bekeken</h3>' + recent.map(([g, k]) => row(g, k)).join('')
      const links = [
        ['maps', 'B1-04'],
        ['maps', 'NOORD'],
        ['docs', 'tram-en-trein'],
        ['maps', 'D1'],
        ['maps', 'C4-06'],
      ].filter(([g, k]) => has(sets[g], k) && !recent.some(([a, b]) => g === a && k === b))
      if (links.length)
        html +=
          '<h3>Snel naar</h3>' +
          links
            .slice(0, 3)
            .map(([g, k]) => row(g, k))
            .join('')
    }
    direct = direct || n === 1
    feedback.textContent = value ? n + (n === 1 ? ' resultaat' : ' resultaten') : ''
    resultsBox.innerHTML = html
    resultsBox.scrollTop = 0
  }
  $('searchBtn').onclick = () => {
    if (find.open) return
    q.value = ''
    search()
    find.showModal()
    q.focus({ preventScroll: true })
  }
  q.oninput = search
  $('wisTerm').onclick = () => {
    q.value = ''
    search()
    q.focus({ preventScroll: true })
  }
  $('toetsenWeg').onclick = () => q.blur()
  find.addEventListener('keydown', (e) => {
    if (e.isComposing) return
    if (e.key === 'Escape') {
      e.preventDefault()
      find.close()
      return
    }
    if (e.key === 'Enter' && e.target === q) {
      e.preventDefault()
      // De zoektoets geeft bij meerdere mogelijkheden de lijst alle ruimte.
      if (smal.matches && matchMedia('(pointer:coarse)').matches && !direct) q.blur()
      else resultsBox.querySelector('a')?.click()
      return
    }
    if (!['ArrowDown', 'ArrowUp'].includes(e.key)) return
    e.preventDefault()
    const rows = [q, ...resultsBox.querySelectorAll('a,button')]
    rows[(rows.indexOf(e.target) + (e.key === 'ArrowDown' ? 1 : -1) + rows.length) % rows.length].focus()
  })
  // Laat de invoer en het toetsenbord op hun plaats als alleen het filter wijzigt.
  // Safari kan de focus tussen aanraken en klikken weghalen.
  let aangeraakt = null
  find.addEventListener('pointerdown', (e) => {
    aangeraakt = smal.matches && document.activeElement === q ? e.target.closest('[data-scope]') : null
  })
  function vergeetTik() {
    aangeraakt = null
  }
  find.addEventListener('pointercancel', vergeetTik)
  find.addEventListener('close', vergeetTik)
  find.addEventListener('mousedown', (e) => {
    if (document.activeElement === q && e.target.closest('[data-scope],#wisTerm,#toetsenWeg'))
      e.preventDefault()
  })
  find.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-scope]')
    const doorTypen = btn === aangeraakt
    vergeetTik()
    if (btn) {
      scope = btn.dataset.scope
      search()
      if (root.dataset.input === 'keyboard') choice.querySelector('[aria-pressed=true]')?.focus()
      else if (!smal.matches || (doorTypen && document.activeElement !== q))
        q.focus({ preventScroll: true })
    } else if (e.target === find) {
      const r = find.getBoundingClientRect()
      if (e.clientX < r.left || e.clientY < r.top || e.clientX > r.right || e.clientY > r.bottom)
        find.close()
    }
  })
  function linkDetails(e) {
    const el = e.target.closest('button[data-detail]')
    if (!el || el.contains(e.relatedTarget) || !fine.matches) return
    const on = e.type === 'pointerover' || e.type === 'focusin'
    for (const other of $('place').querySelectorAll(`button[data-detail="${el.dataset.detail}"]`)) {
      if (other !== el) other.classList.toggle('linked', on)
    }
  }
  for (const evt of ['pointerover', 'pointerout', 'focusin', 'focusout'])
    $('place').addEventListener(evt, linkDetails)
  function page() {
    dismiss()
    remember()
    if (current === 'story') tabs()
    else tab = null
  }
  return { page, enter, search, copied, animate, recente: () => recent.slice() }
})()

// Bouw de startpagina pas bij het eerste bezoek. Een rechtstreekse link
// naar een dossier laadt geen beelden van de startpagina.
const Startpagina = (() => {
  const start = $('start')
  const wandeling = [
    ['GTN', 'F32804', 'Bij de tramhalte', 'Het tramhuisje met de twee klokken op het Stationsplein.'],
    ['B1-04', 'F65730', 'Aan het loket', 'De loketten en de bagageweegschaal in de vestibule.'],
    ['C5-01', 'F58063', 'Naar het perron', 'De trap van de reizigerstunnel naar het middenperron.'],
  ]
  function foto(ref, alt = '', voorblad = false) {
    const s = S[ref],
      url = voorblad ? s.fullImage || s.img : s.img
    return `<img src="${esc(url)}" alt="${esc(alt)}" decoding="async" ${voorblad ? 'fetchpriority="high"' : 'loading="lazy"'}>`
  }
  function ingang(href, icon, title, sub) {
    return `<a href="${esc(href)}"><i>${ico(icon)}</i><span><b>${esc(title)}</b><small>${esc(sub)}</small></span>${ico('right')}</a>`
  }
  function plaatsen() {
    const tram = docurl('tram-en-trein')
    start.innerHTML = `<div class="voorblad">
     <div class="pleinFoto">${foto('F45955', 'Wachtrij op het Stationsplein voor de ingang van het station', true)}</div>
     <div class="welkom">
       <p class="tijdvak">1935 – 1939</p>
       <h1>Station Nijmegen</h1>
       <p class="inleiding">Ontdek het oude station aan de hand van historische foto’s en bouwtekeningen.</p>
       <button id="startZoeken" type="button" aria-haspopup="dialog" aria-controls="find">${ico('loupe')}<span>Zoek een ruimte, foto of bron</span><kbd></kbd></button>
     </div>
     <a class="pleinBron" href="#bronnen/F45955" aria-label="Bron van de foto van het Stationsplein rond 1930, RAN F45955">${ico('images')} Stationsplein, rond 1930</a>
   </div>
   <nav id="hervat" aria-label="Recent bekeken" hidden></nav>
   <section aria-labelledby="verkennen">
     <h2 id="verkennen">Verken het station</h2>
     <div class="startKeuze">
       <a class="startKaart" href="#kaart">
         <canvas data-regio="gevel" data-panorama="1" aria-hidden="true"></canvas>
         <span>${ico('map')} Open plattegrond ${ico('arrow')}</span>
       </a>
       <div class="startIndex">
         ${ingang('#ruimtes', 'rooms', 'Ruimtes en gebouwen', Gebouwdelen.delen.size + ' gebouwdelen · ' + keys.length + ' dossiers')}
         ${ingang('#bronnen', 'images', 'Foto’s en bronnen', canonical.length + ' bronnen in het archief')}
         ${ingang(tram, 'tram', 'Tram en trein', 'Lijnen, haltes en dienstregelingen')}
         ${ingang('#onderzoek', 'book', 'Onderzoek', 'Hoofdstukken en registers')}
       </div>
     </div>
   </section>
   <section aria-labelledby="wandeling">
     <h2 id="wandeling">Van het plein naar het perron</h2>
     <ol class="startRoute">${wandeling
       .map(
         ([id, ref, titel, sub], i) => `<li><a href="#${id}">
        <div>${foto(ref)}</div>
        <span class="startStap"><small>0${i + 1}</small>${titel}${ico('arrow')}</span>
        <span class="startBij">${sub}</span>
      </a></li>`,
       )
       .join('')}</ol>
   </section>`
    $('startZoeken').onclick = () => $('searchBtn').click()
    $('startZoeken').querySelector('kbd').textContent = $('searchBtn').querySelector('kbd').textContent
    // De verwijzing naar het archief en de tekst blijven bij een storing beschikbaar.
    start.addEventListener(
      'error',
      (e) => {
        const foto = e.target
        if (foto.tagName !== 'IMG') return
        if (foto.closest('.pleinFoto') && !foto.dataset.klein && S.F45955.fullImage) {
          foto.dataset.klein = '1'
          foto.src = S.F45955.img
        } else {
          foto.hidden = true
          foto.parentElement.classList.add('zonderBeeld')
          if (!foto.closest('.pleinFoto')) foto.parentElement.innerHTML = ico('images')
        }
      },
      true,
    )
  }
  function open() {
    if (!start.firstElementChild) plaatsen()
    const recent = Finesse.recente()
    $('hervat').hidden = !recent.length
    $('hervat').scrollLeft = 0
    $('hervat').innerHTML =
      `<b>${ico('clock')}Recent bekeken</b>` +
      recent
        .slice(0, 3)
        .map(([g, k]) => {
          const room = g === 'maps',
            bron = g === 'source'
          const url = room ? '#' + k : bron ? '#bronnen/' + encodeURIComponent(k) : docurl(k)
          const label = room ? C[k].title : bron ? S[k].code : D[k].title
          return `<a href="${esc(url)}"><span>${esc(label)}</span>${ico('right')}</a>`
        })
        .join('')
  }
  return { open }
})()

// Eén fotoreeks voor het dossier en de grote kijker. Pas na het uitrollen
// veranderen de bron, de selectie en het adres. Zo blijft de pagina tijdens
// de beweging buiten de renderlus, ook bij het snel doorbladeren van scans.
function veegReeks(root, lees, raakvlak, { alleenAanraking = false } = {}) {
  const rustig = matchMedia('(prefers-reduced-motion: reduce)')
  let baan,
    vinger,
    frame,
    slikKlik = false,
    laden,
    voorraad = []
  const rond = (nr, n) => ((nr % n) + n) % n

  // Bereid uitsluitend de twee buren voor. De URL komt uit de echte afdruk,
  // zodat ook IIIF-uitsneden en de lichtere lokale scans uit de cache komen.
  function vergeet() {
    clearTimeout(laden)
    voorraad = []
  }
  function bereidVoor() {
    vergeet()
    if (!matchMedia('(any-pointer:coarse)').matches || navigator.connection?.saveData) return
    laden = setTimeout(() => {
      const foto = lees()
      if (!foto) return
      const bron = document.createElement('template')
      for (const stap of foto.aantal === 2 ? [1] : [-1, 1]) {
        bron.innerHTML = foto.beeld(stap)
        const el = bron.content.querySelector('image,img')
        const src = el?.getAttribute('href') || el?.getAttribute('src')
        if (!src || voorraad.some((i) => i.getAttribute('src') === src)) continue
        const img = new Image()
        img.decoding = 'async'
        img.fetchPriority = 'low'
        img.src = src
        img.decode?.().catch(() => {})
        voorraad.push(img)
      }
    }, 180)
  }
  function stop() {
    cancelAnimationFrame(frame)
    vinger = null
    if (!baan) return
    baan.midden.style.translate = ''
    for (const el of baan.buren.values()) el.remove()
    baan.vak.classList.remove('veegt')
    baan = null
  }
  function buren(b) {
    // Ook bij opnieuw vastpakken blijven alleen de nabije foto's in beeld.
    for (const [nr, el] of b.buren) {
      if (Math.abs(nr - b.doel) > 2) {
        el.remove()
        b.buren.delete(nr)
      }
    }
    for (const nr of [b.doel - 1, b.doel, b.doel + 1]) {
      if (!nr || b.buren.has(nr)) continue
      const el = document.createElement('span')
      el.className = 'veegBuur'
      el.setAttribute('aria-hidden', 'true')
      el.inert = true
      el.innerHTML = b.beeld(nr)
      b.vak.append(el)
      b.buren.set(nr, el)
    }
  }
  function teken(b, x) {
    b.x = x
    b.midden.style.translate = x + 'px 0'
    for (const [nr, el] of b.buren) el.style.transform = 'translate3d(' + (nr * b.stap + x) + 'px,0,0)'
  }
  function land(b, snelheid) {
    const eind = -b.doel * b.stap,
      verschil = b.x - eind
    const klaar = () => {
      stop()
      if (b.doel % b.aantal) b.kies(b.doel % b.aantal)
    }
    if (rustig.matches || Math.abs(verschil) < 0.5) return klaar()
    // Kritisch gedempte veer, met de snelheid van de laatste vingerbeweging.
    // De positie hangt af van tijd, niet van het aantal frames op 60 of 120 Hz.
    const start = performance.now(),
      k = b.doel ? 0.031 : 0.039
    const v =
      Math.sign(verschil) *
      Math.max(-k * Math.abs(verschil), Math.min(1.6, snelheid * Math.sign(verschil)))
    const verder = (nu) => {
      if (!b.midden.isConnected) return stop()
      const t = Math.max(0, nu - start)
      const rest = (verschil + (v + k * verschil) * t) * Math.exp(-k * t)
      if (Math.abs(rest) < 0.4 || t > 310) return klaar()
      teken(b, eind + rest)
      frame = requestAnimationFrame(verder)
    }
    frame = requestAnimationFrame(verder)
  }
  function onthoud(p, e) {
    const spoor = p.spoor
    spoor.push([e.clientX, e.timeStamp])
    // Houd één meetpunt vóór het venster vast. Een trager scherm levert
    // soms maar twee of drie verplaatsingen voor een korte veeg.
    while (spoor.length > 2 && e.timeStamp - spoor[1][1] > 80) spoor.shift()
  }
  root.addEventListener('pointerdown', (e) => {
    if (!e.isPrimary || vinger) return stop()
    slikKlik = false
    if (alleenAanraking && e.pointerType !== 'touch') return
    const el = raakvlak(e.target)
    if (e.button !== 0 || !el) return stop()
    const foto = baan || lees()
    if (!foto) return
    cancelAnimationFrame(frame)
    vinger = { id: e.pointerId, x: e.clientX, y: e.clientY, begin: baan?.x || 0, foto, spoor: [] }
    onthoud(vinger, e)
    el.setPointerCapture(e.pointerId)
  })
  root.addEventListener('pointermove', (e) => {
    const p = vinger
    if (!p || p.id !== e.pointerId) return
    const dx = e.clientX - p.x,
      dy = e.clientY - p.y
    if (!p.horizontaal) {
      if (Math.max(Math.abs(dx), Math.abs(dy)) < 6) return
      if (Math.abs(dy) > Math.abs(dx)) {
        vinger = null
        if (baan) land(baan, 0)
        return
      }
      p.horizontaal = true
      if (!baan) {
        const stap = p.foto.vak.getBoundingClientRect().width + 8
        baan = { ...p.foto, stap, doel: 0, buren: new Map() }
        baan.vak.classList.add('veegt')
      }
      buren(baan)
    }
    onthoud(p, e)
    teken(baan, p.begin + dx)
  })
  function los(e) {
    const p = vinger
    if (!p || p.id !== e.pointerId) return
    vinger = null
    const b = baan
    if (!b) return
    slikKlik = true
    if (e.type !== 'pointerup' || !p.horizontaal) return land(b, 0)
    onthoud(p, e)
    const dx = e.clientX - p.x
    const [vorige, t] = p.spoor[e.timeStamp - p.spoor[0][1] > 135 ? 1 : 0]
    const v = (e.clientX - vorige) / Math.max(12, e.timeStamp - t)
    const ver = Math.abs(dx) >= Math.min(84, b.stap * 0.25)
    const snel = Math.abs(dx) >= 14 && Math.abs(v) > 0.42 && dx * v > 0
    // Een korte veeg telt mee. Terugtrekken voor loslaten annuleert de wissel.
    if ((ver || snel) && !(dx * v < 0 && Math.abs(v) > 0.42)) b.doel -= Math.sign(dx)
    land(b, Math.max(-3, Math.min(3, v)))
  }
  for (const evt of ['pointerup', 'pointercancel', 'lostpointercapture']) root.addEventListener(evt, los)
  root.addEventListener(
    'click',
    (e) => {
      if (slikKlik && e.detail && raakvlak(e.target)) {
        e.preventDefault()
        e.stopImmediatePropagation()
        slikKlik = false
      }
    },
    true,
  )
  return { stop, bereidVoor, vergeet, rond }
}

// Navigatie en bediening van de lezersversie.
document.querySelectorAll('[data-icon]').forEach((x) => (x.innerHTML = ico(x.dataset.icon)))
const groep = $('roomGroup'),
  soort = $('roomKind'),
  term = $('roomSearch')
opt(groep, groupNames, 'Alle gebouwdelen')
$('shortcuts').innerHTML = ['B1-04', 'B2-01', 'C4-04', 'NOORD', 'GTN', 'D1']
  .filter((k) => C[k])
  .map((k) => `<a href="#${k}">${thumb(C[k])}<span>${esc(C[k].title)}</span>${ico('right')}</a>`)
  .join('')
// Verander na 'Alle resultaten' de deelbare zoekterm als de gebruiker verder typt.
$('dq').addEventListener('input', () => {
  if (location.hash.startsWith('#onderzoek/zoek/'))
    history.replaceState(
      history.state,
      '',
      $('dq').value ? '#onderzoek/zoek/' + encodeURIComponent($('dq').value) : '#onderzoek',
    )
})
let laatsteLijst,
  alleRuimtes = false
$('browseModes').innerHTML =
  `<a href="#ruimtes">Gebouwdelen <span>${Gebouwdelen.delen.size}</span></a><a href="#ruimtes/lijst">Alle ruimtes <span>${keys.length}</span></a>`
function ruimteLijst(save = false) {
  const kind = soort.value,
    g = groep.value,
    q = term.value
  const filtered = !!(q || g || kind),
    lijst = JSON.stringify([q, g, kind, alleRuimtes])
  const status = $('roomStatus')
  const modes = $('browseModes')
  $('places').classList.toggle('filtered', filtered)
  modes.hidden = filtered
  status.hidden = !filtered
  $('shortcutsPanel').hidden = filtered || alleRuimtes
  for (const [i, l] of [...modes.children].entries()) {
    if (i === +alleRuimtes) l.setAttribute('aria-current', 'page')
    else l.removeAttribute('aria-current')
  }
  if (save)
    history.replaceState(
      history.state,
      '',
      '#ruimtes' +
        (filtered
          ? '/filter/' + [q, g, kind, alleRuimtes ? 'lijst' : ''].map(encodeURIComponent).join('/')
          : alleRuimtes
            ? '/lijst'
            : ''),
    )
  if (lijst === laatsteLijst) return
  laatsteLijst = lijst
  if (!filtered && !alleRuimtes) {
    $('directory').innerHTML = Gebouwdelen.overzicht()
    return
  }
  const found = byTerm(q, allText).filter((k) => {
    const d = C[k]
    return (
      (!g || d.group === g) &&
      (!kind ||
        (kind === 'loc'
          ? K.find(k)
          : kind === 'Bijgebouwen'
            ? isFront(k)
            : kind === 'Binnenruimtes'
              ? !isFront(k)
              : kind === d.phase))
    )
  })
  const deel = !g && !kind ? Gebouwdelen.resultaat(q) : ''
  status.innerHTML = found.length + ' van ' + keys.length + '<span> ruimtes en gebouwen</span>'
  $('directory').innerHTML =
    deel +
      uniq(found.map((k) => C[k].group))
        .map((name) => {
          const list = found.filter((k) => C[k].group === name)
          return `<h2><a class="openDeel" href="${Gebouwdelen.link(name)}">${esc(name)}${ico('right')}</a> <small>${list.length}</small></h2><div class="roomgrid">${list.map((k) => `<div><a href="#${k}"><small>${k}</small><span>${esc(C[k].title)}${phaseNames[C[k].phase] ? `<small>${esc(phaseNames[C[k].phase])}</small>` : ''}</span></a><a href="${K.path(k)}" aria-label="${k} op de kaart" title="${K.echt(k) ? 'Maquette' : K.find(k) ? 'Zoekgebied op de maquette' : 'Bekijk dossier in de kaartlijst'}">${ico(K.find(k) ? 'map' : 'rooms')}</a></div>`).join('')}</div>`
        })
        .join('') || '<p>Geen ruimtes gevonden. Probeer een andere zoekterm of wis de filters.</p>'
}
term.oninput = groep.onchange = soort.onchange = () => ruimteLijst(true)
$('clearRooms').onclick = () => {
  term.value = groep.value = soort.value = ''
  ruimteLijst(true)
  term.focus()
}
// Twee vaste doelen houden de gekozen indeling ook bij snelle wissels herkenbaar.
function beeldStand(id, kies) {
  const groep = document.createElement('div')
  groep.className = 'beeldStand'
  groep.setAttribute('role', 'group')
  groep.ariaLabel = 'Weergave van de beelden'
  groep.innerHTML = `<button type="button" aria-label="Lijst" title="Lijst" data-grid="0">${ico('outline')}</button>
   <button type="button" aria-label="Galerij" title="Galerij" data-grid="1">${ico('gridView')}</button>`
  if (id) groep.firstElementChild.id = id
  else groep.firstElementChild.className = 'mediaStyle'
  groep.onclick = (e) => {
    const btn = e.target.closest('button')
    if (btn && btn.getAttribute('aria-pressed') !== 'true') kies(btn.dataset.grid === '1')
  }
  return groep
}
function toonStand(groep, grid) {
  for (const b of groep.children)
    b.setAttribute('aria-pressed', String((b.dataset.grid === '1') === grid))
}
const MediaLijst = (() => {
  let grid = true
  function decorate(root) {
    const filters = root.querySelector('.tags')
    if (!filters || !root.closest('.foto') || root.querySelector('.mediaStyle')) return
    const bar = document.createElement('div')
    bar.className = 'mediaToolbar'
    filters.before(bar)
    bar.append(filters)
    // De native keuzelijst en de brede filterknoppen delen dezelfde route.
    const opties = [...filters.querySelectorAll('button[data-group-filter]')]
    if (opties.length > 1) {
      const menu = document.createElement('select')
      menu.className = 'fotoGroep'
      menu.ariaLabel = 'Welke foto’s wil je zien?'
      for (const knop of opties)
        menu.add(
          new Option(
            knop.textContent.trim(),
            knop.dataset.groupFilter,
            false,
            knop.hasAttribute('aria-current'),
          ),
        )
      menu.onchange = () => {
        opties[menu.selectedIndex].click()
        root.querySelector('.fotoGroep')?.focus({ preventScroll: true })
      }
      bar.append(menu)
    }
    const keuze = beeldStand('', (waarde) => {
      grid = waarde
      sync()
    })
    bar.append(keuze)
    function sync() {
      root.classList.toggle('imageGrid', grid)
      toonStand(keuze, grid)
    }
    sync()
  }
  return { decorate }
})()
let tileMode = true
function collectieOpmaak() {
  if (!$('switchGallery'))
    $('scnt').after(
      beeldStand('switchGallery', (waarde) => {
        tileMode = waarde
        collectieOpmaak()
      }),
    )
  const keuze = $('switchGallery').parentElement
  keuze.hidden = collection.length < 2
  toonStand(keuze, tileMode)
  $('sources').classList.toggle('tiles', tileMode && collection.length > 1)
  if (collection.length > 1) Lezer.compactRows($('sources'))
}
async function kopie(value, ready = 'Link gekopieerd.') {
  try {
    await navigator.clipboard.writeText(value)
    Finesse.copied()
    msg(ready)
  } catch {
    $('shareValue').value = value
    $('fallbackLink').showModal()
    $('shareValue').select()
  }
}
document.addEventListener('click', (e) => {
  if (e.target.closest('[data-share]')) kopie(location.href)
})
const peek = $('peek')
let waitPeek
function hidePeek() {
  clearTimeout(waitPeek)
  peek.hidden = true
}
function preview(e) {
  const link = e.target.closest('a[href^="#"]')
  if (
    !link ||
    link.contains(e.relatedTarget) ||
    !matchMedia('(min-width:901px) and (hover:hover) and (pointer:fine)').matches ||
    link.closest(
      'dialog,header,footer,.trail,.tabs,#bookbar,.roomTabs,.where,.photoplate,.plekZij,.beeldActies,.pickRoom,#shortcuts,#building,#start,#phoneNav',
    )
  )
    return
  const [, room, ref] = link.hash.match(/^#([^/]+)(?:\/([^/]+))?/) || []
  const d = has(C, room) ? C[room] : null,
    s = room === 'bronnen' && has(S, ref) ? S[ref] : null
  if (!d && !s) return
  hidePeek()
  waitPeek = setTimeout(() => {
    if (!link.isConnected || document.querySelector('dialog[open]')) return
    peek.innerHTML = d
      ? thumb(d) + `<div><small>${room} · ${esc(d.group)}</small><b>${esc(d.title)}</b></div>`
      : `${s.img ? '<span class="thumbnail">' + med({ ref }, false, true) + '</span>' : ''}<div><small>${esc(s.code)}</small><b>${esc(sourceTitle(s))}</b></div>`
    peek.hidden = false
    Finesse.enter(peek)
    const r = link.getBoundingClientRect()
    peek.style.left = Math.max(10, Math.min(innerWidth - peek.offsetWidth - 12, r.left)) + 'px'
    peek.style.top =
      (r.top > peek.offsetHeight + 12 ? r.top - peek.offsetHeight - 8 : r.bottom + 8) + 'px'
  }, 230)
}
for (const name of ['pointerover', 'focusin']) document.addEventListener(name, preview)
for (const name of ['pointerout', 'focusout'])
  document.addEventListener(name, (e) => {
    if (!e.target.closest('a')?.contains(e.relatedTarget)) hidePeek()
  })
window.addEventListener('scroll', hidePeek, true)
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') hidePeek()
})
function route() {
  hidePeek()
  const parts = location.hash
    .slice(1)
    .split('/')
    .map((x) => {
      try {
        return decodeURIComponent(x)
      } catch {
        return ''
      }
    })
  let [k, part = '', extra = ''] = parts
  if (!k || k === 'home') k = 'start'
  const old = k === 'niveau'
  if (old) k = 'kaart'
  const restore = Navigatie.start()
  Lezer.begin(k, part)
  const to =
    k === 'start'
      ? 'start'
      : k === 'kaart'
        ? 'spatial'
        : k === 'ruimtes'
          ? Gebouwdelen.delen.has(part)
            ? 'building'
            : 'places'
          : k === 'lees'
            ? 'reader'
            : k === 'onderzoek'
              ? 'library'
              : k === 'bronnen'
                ? 'catalog'
                : 'place'
  const from = current === 'story' ? 'place' : current
  if (from && from !== to) $(from).hidden = true
  let active = 'tabRooms',
    mapurl = K.remember()
  if (['onderzoek', 'lees', 'bronnen'].includes(k)) {
    if (k === 'bronnen' && !restore && !part && $('catalog').dataset.deep) {
      $('sq').value = ''
      sourcePage = 0
    }
    if (k === 'bronnen') $('catalog').dataset.deep = part
    if (restore && k === 'onderzoek') part = ''
    basisRoute(to, part, extra, restore)
    active = k === 'bronnen' ? 'tabSources' : k === 'lees' && D[part]?.tab ? 'tabRail' : 'tabDocs'
  } else {
    if (current === 'reader') $('reader').replaceChildren()
    section = ''
    activeGroup = ''
    if (k === 'start') {
      current = 'start'
      $('start').hidden = false
      Startpagina.open()
      active = 'tabStart'
      document.title = 'Station Nijmegen · Stationswiki 1935–1939'
    } else if (k === 'kaart') {
      current = 'spatial'
      $('spatial').hidden = false
      K.open(part, extra, parts[3], old)
      mapurl = K.remember()
      active = 'tabPlan'
      document.title = 'Plattegrond · Station Nijmegen'
    } else if (to === 'building') {
      current = 'building'
      $('building').hidden = false
      mapurl = Gebouwdelen.pagina(part, extra, parts[3])
    } else if (k === 'ruimtes') {
      current = 'places'
      $('places').hidden = false
      alleRuimtes = part === 'lijst' || (part === 'filter' && parts[5] === 'lijst')
      term.value = ['filter', 'zoek'].includes(part) ? extra : ''
      groep.value = part === 'filter' ? parts[3] || '' : ''
      soort.value = part === 'filter' ? parts[4] || '' : ''
      ruimteLijst()
      document.title = 'Ruimtes en gebouwen · Station Nijmegen'
    } else {
      current = 'story'
      $('place').hidden = false
      chosen = (k || 'B1-04').toUpperCase()
      if (!has(C, chosen)) {
        chosen = 'B1-04'
        part = ''
        msg('Onbekende ruimte. De vestibule is geopend.')
      }
      section = part
      if (restore) activeGroup = restore.group
      ruimte(C[chosen], parts)
      mapurl = K.path(chosen)
      document.title = C[chosen].title + ' · ' + chosen + ' · Station Nijmegen'
    }
    if (window.scrollY && !restore) window.scrollTo(0, 0)
  }
  $('tabPlan').href = mapurl
  document.querySelector('[data-tab="tabPlan"]').href = mapurl
  for (const el of document.querySelectorAll('#wideNav a,#phoneNav a')) {
    const tab = el.dataset.tab && active === 'tabRail' ? 'tabDocs' : active
    if ((el.dataset.tab || el.id) === tab) el.setAttribute('aria-current', 'page')
    else el.removeAttribute('aria-current')
  }
  Pagina.render(part, extra)
  if (current === 'reader') Tabellen.open(part, restore)
  Lezer.page(active, k, part)
  Lezer.filters(current)
  Register.page()
  Beeld.page()
  Finesse.page()
  K.locators()
  Navigatie.finish()
}
// Beeldvullend lezen. Ingezoomd verplaats je het blad, op overzicht wissel je van foto.
const doek = $('canvas'),
  vingers = new Map()
const kijkVeeg = veegReeks(
  doek,
  () => {
    const midden = doek.querySelector(':scope>svg,:scope>img')
    if (!$('viewer').open || album.length < 2 || zoom !== 1 || !midden) return
    return {
      vak: doek,
      midden,
      aantal: album.length,
      beeld: (n) => med(album[kijkVeeg.rond(idx + n, album.length)]),
      kies: step,
    }
  },
  (el) => !el.closest('button,a,[data-point],[tabindex]') && doek,
)
let beweging
function beginGebaar() {
  const [p, q] = vingers.values()
  beweging = {
    p,
    x: doek.scrollLeft,
    y: doek.scrollTop,
    afstand: q ? Math.hypot(p[0] - q[0], p[1] - q[1]) : 0,
    z: zoom,
  }
}
doek.addEventListener('pointerdown', (e) => {
  if (e.target.closest('button,a,[data-point]') || e.button !== 0) return
  vingers.set(e.pointerId, [e.clientX, e.clientY])
  beginGebaar()
  if (!e.target.closest('[tabindex]') && !doek.hasPointerCapture(e.pointerId))
    doek.setPointerCapture(e.pointerId)
})
doek.addEventListener('pointermove', (e) => {
  if (!vingers.has(e.pointerId)) return
  vingers.set(e.pointerId, [e.clientX, e.clientY])
  const [p, q] = vingers.values(),
    b = beweging
  if (q && b.afstand) magnify(((Math.hypot(p[0] - q[0], p[1] - q[1]) / b.afstand) * b.z) / zoom)
  else if (zoom > 1) doek.scrollTo(b.x + b.p[0] - p[0], b.y + b.p[1] - p[1])
})
for (const evt of ['pointerup', 'pointercancel', 'lostpointercapture'])
  doek.addEventListener(evt, (e) => {
    if (!vingers.delete(e.pointerId)) return
    if (vingers.size) {
      beginGebaar()
      return
    }
  })
doek.addEventListener('dblclick', (e) => {
  if (!e.target.closest('button,a')) magnify(zoom > 1 ? 1 / zoom : 2)
})
$('viewer').addEventListener('close', () => {
  kijkVeeg.stop()
  kijkVeeg.vergeet()
  vingers.clear()
  doek.replaceChildren()
})

// De wiki bouwt de resultaten opnieuw op bij een zoekopdracht, filter of paginawissel.
// Alleen de inhoudsopgave en de bediening blijven daarboven staan.
const Register = (() => {
  const views = {
    places: ['directory', 'roomSearch', 'clearRooms'],
    library: ['documents', 'dq', 'clearDocs'],
    catalog: ['sources', 'sq', 'srst'],
  }
  const initialized = new Set()

  function chooser(label, run) {
    const select = document.createElement('select')
    select.className = 'regJump'
    select.setAttribute('aria-label', label)
    select.addEventListener('change', () => run(select))
    return select
  }

  function groups(list, counter, field, reset) {
    let heads = []
    const jump = chooser('Ga naar een groep in de resultaten', (select) => {
      const target = select.value === 'top' ? field : heads[Number(select.value)]
      select.value = ''
      target.scrollIntoView({ block: 'start' })
      target.focus({ preventScroll: true })
    })
    counter.append(jump)
    return () => {
      heads = [...list.querySelectorAll(':scope > h2')]
      const options = [new Option('Ga naar', ''), new Option('Zoeken en filteren', 'top')]
      options[0].disabled = true
      let total = 0
      for (const [i, heading] of heads.entries()) {
        const count = heading.nextElementSibling.childElementCount
        total += count
        heading.tabIndex = -1
        const label = heading.firstChild.textContent.trim()
        options.push(new Option(label + ' (' + count + ')', i))
        if (!heading.querySelector('small'))
          heading.insertAdjacentHTML('beforeend', ' <small>' + count + '</small>')
      }
      jump.hidden = heads.length < 2
      jump.replaceChildren(...options)
      jump.value = ''
      if (list.id === 'documents') {
        reset.hidden = !field.value && !$('dg').value
        $('docCount').textContent =
          (total === papers.length ? total : total + ' van ' + papers.length) + ' documenten'
      }
    }
  }

  function gallery(list) {
    const toggle = $('switchGallery').parentElement
    const jump = chooser('Ga naar bronpagina', (select) => {
      catalog(Number(select.value))
      window.scrollTo(0, 0)
      jump.focus({ preventScroll: true })
    })
    toggle.before(jump)
    $('pager').addEventListener('click', (event) => {
      if (event.target.matches('button[data-page]')) jump.focus({ preventScroll: true })
    })
    return () => {
      list.classList.toggle('regSingle', collection.length === 1)
      const pages = Math.ceil(collection.length / 14)
      jump.hidden = pages < 2
      if (pages < 2) return
      jump.replaceChildren(
        ...Array.from({ length: pages }, (_, i) => new Option(i + 1 + ' / ' + pages, i)),
      )
      jump.value = String(sourcePage)
    }
  }

  // Een exacte bronlink krijgt ruimte voor het beeld, de herkomst en de gekoppelde dossiers.
  const catalogView = $('catalog'),
    title = catalogView.querySelector('h1'),
    normalTitle = title.textContent
  const clear = $('srst'),
    normalClear = clear.textContent
  function single() {
    const key = catalogView.dataset.deep
    const ref = key && exactSrc(norm(key))
    const detail = !!ref && collection.length === 1 && collection[0].ref === ref
    catalogView.classList.toggle('sourceDetail', detail)
    if (!detail) {
      title.textContent = normalTitle
      clear.textContent = normalClear
      return
    }
    const s = S[ref],
      row = $('sources').querySelector('.row'),
      shot = row.querySelector('.shot')
    title.textContent = sourceTitle(s)
    clear.innerHTML = ico('left') + 'Alle bronnen'
    const roomLinks = row.querySelector('details')
    if (roomLinks && s.cards.length <= 6) roomLinks.open = true
    if (shot) {
      shot.innerHTML = med({ ref }) + '<span>Vergroot ↗</span>'
      shot.style.setProperty('--verhouding', s.size[0] + '/' + s.size[1])
    }
    $('bread').innerHTML =
      `<a href="#bronnen">Foto’s en bronnen</a>${ico('right')}<span>${esc(s.code)}</span>`
    document.title = title.textContent + ' · ' + s.code + ' · Station Nijmegen'
  }
  clear.addEventListener('click', () => {
    if (!catalogView.dataset.deep) return
    catalogView.dataset.deep = ''
    history.replaceState(history.state, '', '#bronnen')
    single()
    $('bread').innerHTML = '<span>Foto’s en bronnen</span>'
    document.title = 'Foto’s en bronnen · Station Nijmegen'
  })
  function page() {
    if (current === 'catalog') single()
    if (!has(views, current) || initialized.has(current)) return
    const view = $(current)
    const [listId, fieldId, resetId] = views[current]
    const list = $(listId),
      field = $(fieldId)
    if (current === 'library') {
      list.insertAdjacentHTML(
        'beforebegin',
        '<div class="counter"><strong id="docCount" role="status"></strong><button class="plain" id="clearDocs">Wis filters</button></div>',
      )
      const news = view.querySelector('.glassNews')
      if (news) {
        view.querySelector('p').after(news)
        news.insertAdjacentHTML('afterbegin', ico('images'))
      }
      $('clearDocs').onclick = () => {
        field.value = $('dg').value = ''
        history.replaceState(history.state, '', '#onderzoek')
        library()
      }
    }
    const reset = $(resetId),
      counter = view.querySelector('.counter')
    reset.addEventListener('click', () => field.focus())
    field.setAttribute('aria-controls', listId)
    if (current !== 'library') {
      const full = field.placeholder,
        short = current === 'places' ? 'Naam of code…' : 'Naam of nummer…'
      const phone = matchMedia('(max-width: 520px)')
      const hint = () => {
        field.placeholder = phone.matches ? short : full
      }
      phone.addEventListener('change', hint)
      hint()
    }
    const render = current === 'catalog' ? gallery(list) : groups(list, counter, field, reset)
    function update() {
      render()
      const empty = list.querySelector(':scope > p')
      if (empty) {
        empty.classList.add('regEmpty')
        empty.insertAdjacentHTML('afterbegin', ico('loupe'))
      }
    }
    // Geen subtree-observatie. Toegevoegde aantallen, bijschriften en beelddetails
    // veroorzaken zo geen tweede tekenronde.
    new MutationObserver(update).observe(list, { childList: true })
    initialized.add(current)
    update()
  }
  return { page }
})()

// Dezelfde beeldkeuze in het verhaal en bij elk van de twee vergelijkingsbeelden.
const Beeld = (() => {
  const place = $('place'),
    viewer = $('viewer')
  const raster =
    '<svg class="ic" aria-hidden="true" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="2.5" y="2.5" width="6" height="6" rx="1"/><rect x="11.5" y="2.5" width="6" height="6" rx="1"/><rect x="2.5" y="11.5" width="6" height="6" rx="1"/><rect x="11.5" y="11.5" width="6" height="6" rx="1"/></svg>'
  const picker = document.createElement('dialog')
  picker.id = 'beeldKeuze'
  picker.setAttribute('aria-labelledby', 'beeldVraag')
  picker.innerHTML = `<div class="beeldKop"><strong id="beeldVraag"></strong><button class="tool" aria-label="Sluiten" data-close>${ico('close')}</button></div><div class="beeldLijst"></div>`
  document.body.append(picker)
  const list = picker.lastElementChild
  let slot, restore

  // Een bouwblad kan op verschillende plekken zijn uitgesneden. Behoud de uitsnede,
  // maar laad voor een voorbeeld alleen de zichtbare rijen en een kleine marge.
  const previews = new IntersectionObserver(
    (entries) => {
      for (const { isIntersecting, target } of entries) {
        if (!isIntersecting || !picker.open || !target.isConnected) continue
        previews.unobserve(target)
        const u = C[chosen].uses[+target.parentElement.value]
        target.innerHTML = med(u, false, true)
      }
    },
    { root: list, rootMargin: '90px' },
  )
  function openPicker(select) {
    slot = select
    const d = C[chosen],
      pair = select.closest('[data-frame]')
    $('beeldVraag').textContent = pair
      ? 'Kies beeld ' + (pair.dataset.frame === '0' ? 'A' : 'B')
      : 'Kies een beeld'
    list.innerHTML = Plek.beelden(d)
      .map((i, n) => {
        const u = d.uses[i],
          s = S[u.ref],
          active = +select.value === i
        const meta = [
          s.code,
          toonBlad(u) ? 'Aangegeven op het blad' : u.crop?.length ? 'Uitsnede' : '',
          u.role || s.kind,
        ]
          .filter(Boolean)
          .join(' · ')
        return `<button value="${i}" ${active ? 'aria-current="true" autofocus' : ''}>
       <span class="beeldMini" aria-hidden="true"></span>
       <span><b>${esc(sourceTitle(s))}</b><small>${esc(meta)}</small></span>
       ${active ? '<svg class="ic" aria-hidden="true" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m3 10 5 5 9-10"/></svg>' : '<small aria-hidden="true">' + (n + 1) + '</small>'}
     </button>`
      })
      .join('')
    picker.showModal()
    list.querySelector('[aria-current]').scrollIntoView({ block: 'center' })
    for (const el of list.querySelectorAll('.beeldMini')) previews.observe(el)
  }
  picker.addEventListener('close', () => {
    if (picker.open) return
    previews.disconnect()
    list.replaceChildren()
    slot = null
  })
  picker.addEventListener('click', (e) => {
    if (e.target === picker) {
      picker.close()
      return
    }
    const button = e.target.closest('.beeldLijst button')
    if (!button) return
    picker.close()
    if (slot.value === button.value) return
    slot.value = button.value
    if (slot.closest('.film')) remember(slot.previousElementSibling, roomLink(C[chosen], +slot.value))
    slot.dispatchEvent(new Event('change', { bubbles: true }))
  })
  list.addEventListener('keydown', (e) => {
    const btn = e.target.closest('button')
    if (!btn) return
    const next = {
      ArrowDown: btn.nextElementSibling,
      ArrowUp: btn.previousElementSibling,
      Home: list.firstElementChild,
      End: list.lastElementChild,
    }
    if (!Object.hasOwn(next, e.key)) return
    e.preventDefault()
    next[e.key]?.focus()
  })
  function enhance() {
    for (const select of place.querySelectorAll('[data-image-slot]:not([hidden])')) {
      const film = select.closest('.selectSlide'),
        active = document.activeElement === select
      const button = document.createElement('button')
      button.setAttribute('aria-haspopup', 'dialog')
      button.setAttribute('aria-controls', picker.id)
      const u = C[chosen].uses[+select.value],
        s = S[u.ref]
      if (film) {
        const count = select.selectedIndex + 1 + ' / ' + select.length
        button.className = 'selectSlide'
        button.innerHTML = raster + count
        button.title = 'Kies een beeld'
        button.setAttribute('aria-label', 'Kies een beeld, ' + count)
        film.replaceWith(button, select)
      } else {
        const label = select.dataset.imageSlot
        button.className = 'kiesPaar'
        button.title = 'Kies ' + label.toLowerCase()
        const name = [
          s.kind,
          s.code,
          toonBlad(u) ? 'Aangegeven op het blad' : u.crop?.length ? 'Uitsnede' : '',
        ]
          .filter(Boolean)
          .join(' · ')
        button.innerHTML = `<b>${label.slice(-1)}</b><span>${esc(name)}</span>${ico('right')}`
        button.setAttribute('aria-label', button.title + ', ' + name)
        select.before(button)
      }
      select.hidden = true
      button.onclick = () => openPicker(select)
      if (active) button.focus({ preventScroll: true })
    }
    for (const btn of place.querySelectorAll('.pin')) {
      btn.setAttribute('aria-controls', 'point' + btn.dataset.detail)
      btn.title = btn.getAttribute('aria-label')
    }
    for (const btn of place.querySelectorAll('.print,.fullscreen'))
      btn.setAttribute('aria-haspopup', 'dialog')
  }
  // De bestaande vergelijker vervangt alleen #pairing, ook na wisselen op mobiel.
  const pairObserver = new MutationObserver(enhance)
  function remember(el, hash) {
    restore = {
      hash,
      top: el.getBoundingClientRect().top,
      mini: el.classList.contains('beeldVak'),
      index: [...el.parentElement.children].indexOf(el),
    }
  }
  place.addEventListener(
    'click',
    (e) => {
      const link = e.target.closest('.film a')
      if (link && !e.metaKey && !e.ctrlKey && !e.shiftKey && !e.altKey) {
        if (link.matches('.beeldVak[aria-current]')) {
          e.preventDefault()
          return
        }
        remember(link, link.hash)
      }
    },
    true,
  )
  // Gebruik de eigen beeldvolgorde van de ruimte, ook bij niet-aaneensluitende broncodes.
  const reeks = veegReeks(
    place,
    () => {
      const knop = place.querySelector('.photoplate .print[data-image]')
      if (place.hidden || !knop || !place.querySelector('.film')) return
      const d = C[chosen],
        ids = Plek.beelden(d),
        index = ids.indexOf(+knop.dataset.image)
      if (ids.length < 2 || index < 0 || !knop.firstElementChild) return
      const nummer = (n) => ids[reeks.rond(index + n, ids.length)]
      return {
        vak: knop.closest('.original'),
        midden: knop.firstElementChild,
        aantal: ids.length,
        beeld: (n) => Plek.afdruk(d, nummer(n)),
        kies: (n) => {
          const knop = place.querySelector(
            n > 0 ? '.film>.icon:last-child' : '.film>.icon:first-of-type',
          )
          const hash = roomLink(d, nummer(n))
          remember(knop, hash)
          Navigatie.navigate('film', hash)
        },
      }
    },
    (el) => el.closest('.photoplate .print[data-image]'),
    { alleenAanraking: true },
  )
  function wissel(richting) {
    place.querySelector(richting > 0 ? '.film>.icon:last-child' : '.film>.icon:first-of-type')?.click()
  }
  place.addEventListener('keydown', (e) => {
    if (
      e.altKey ||
      e.ctrlKey ||
      e.metaKey ||
      e.shiftKey ||
      !e.target.closest('.photoplate .print,.film a,.film button')
    )
      return
    if (!['ArrowLeft', 'ArrowRight'].includes(e.key) || !place.querySelector('.film')) return
    e.preventDefault()
    wissel(e.key === 'ArrowRight' ? 1 : -1)
  })
  function page() {
    reeks.stop()
    reeks.bereidVoor()
    pairObserver.disconnect()
    picker.close()
    const previous = restore
    restore = null
    if (place.hidden) return
    const pair = $('pairing')
    if (pair) pairObserver.observe(pair.parentElement, { childList: true })
    enhance()
    if (previous?.hash === location.hash) {
      const el = previous.mini
        ? place.querySelector('.beeldVak[aria-current]')
        : place.querySelector('.film')?.children[previous.index]
      if (el) {
        window.scrollBy(0, el.getBoundingClientRect().top - previous.top)
        el.focus({ preventScroll: true })
      }
    }
  }

  // Vanuit Vergelijk doorloop je in de grote weergave precies dit paar.
  // De gewone kijker behoudt zijn eigen album, zoom, gebaren en bronlinks.
  document.addEventListener('click', (e) => {
    const frame = e.target.closest('#pairing [data-image]')?.closest('[data-frame]')
    const tram = e.target.closest('.photoPair [data-image]')?.closest('.photoPair')
    if (!viewer.open || (!frame && !tram)) return
    if (tram) {
      album = [...tram.querySelectorAll('[data-tram-photo]')].map((el) => ({ ref: el.value }))
      idx = [...tram.children].findIndex((x) => x.contains(e.target))
    } else {
      album = [...$('pairing').querySelectorAll('[data-image-slot]')].map(
        (el) => C[chosen].uses[+el.value],
      )
      idx = +frame.dataset.frame
    }
    $('progress').textContent = idx + 1 + ' / ' + album.length
  })
  for (const [id, icon, key] of [
    ['prev', 'left', 'ArrowLeft'],
    ['next', 'right', 'ArrowRight'],
    ['less', 'minus'],
    ['more', 'plus'],
  ]) {
    const btn = $(id)
    btn.innerHTML = ico(icon)
    btn.title = btn.getAttribute('aria-label')
    if (key) btn.setAttribute('aria-keyshortcuts', key)
  }
  const close = viewer.querySelector('[data-close]')
  close.before($('whole'))
  close.autofocus = true
  close.setAttribute('aria-label', 'Sluiten')
  close.title = 'Sluiten (Esc)'
  close.innerHTML = ico('close')
  return { page }
})()

const Tabellen = (() => {
  const sorteer = new Intl.Collator('nl', { numeric: true, sensitivity: 'base' })
  const row = document.createElement('dialog')
  row.id = 'record'
  row.ariaLabel = 'Alle kolommen van de gekozen rij'
  document.body.append(row)
  let active = null
  function load(k) {
    return Promise.resolve(D[k].rows)
  }
  function state() {
    if (current !== 'reader' || !active?.root.isConnected) return
    const { q, pg, dir, sort } = active
    return { q, pg, dir, sort }
  }
  function cell(x) {
    if (!x) return '<span class="blank">—</span>'
    if (has(C, x)) return `<a href="#${esc(x)}">${esc(x)}</a>`
    if (has(S, x)) return `<a href="#bronnen/${encodeURIComponent(x)}">${esc(x)}</a>`
    if (/^https?:\/\//i.test(x)) return ext(x, 'Open link')
    return esc(x)
  }
  function showRecord(head, values, n) {
    row.innerHTML = `<div><b>Rij ${n}</b><button class="tool" aria-label="Sluiten" data-close>${ico('close')}</button></div><dl>${head.map((h, i) => `<dt>${esc(h)}</dt><dd>${cell(values[i])}</dd>`).join('')}</dl>`
    row.showModal()
  }
  function open(k, restore) {
    active = null
    if (!has(gegevens, k)) return
    const doc = $('reader'),
      [, n, cols] = gegevens[k]
    const root = document.createElement('section')
    root.className = 'reading dataset'
    const st = (active = { root, q: '', pg: 0, dir: 1, sort: -1, ...restore?.csv })
    doc.querySelector(':scope>.links')?.remove()
    doc.querySelector(':scope>p')?.remove()
    root.innerHTML = `<div class="datasetInfo"><span>CSV　·　${n} rijen　·　${cols} kolommen</span><button data-csv="${esc(k)}">${ico('down')} Download CSV</button></div>
     <div class="tableFilter"><input type="search" aria-label="Zoek in alle rijen" placeholder="Zoek in alle rijen…" value="${esc(st.q)}"><small aria-live="polite">Laden…</small></div>
     <div class="scroll" tabindex="0" role="region" aria-label="Gegevenstabel, scroll voor meer kolommen"><table><thead></thead><tbody></tbody></table></div>
     <div class="tableFoot"><span>Kies een rijnummer voor alle kolommen.</span><button class="plain" aria-label="Vorige rijen">${ico('left')}</button><b></b><button class="plain" aria-label="Volgende rijen">${ico('right')}</button></div>`
    doc.append(root)
    load(k).then(
      (rows) => {
        if (st !== active || !root.isConnected) return
        const [head, ...data] = rows,
          search = data.map((x) => compact(x.join(' '))),
          count = 32
        const table = root.querySelector('table'),
          wrap = table.parentNode,
          filter = root.querySelector('input')
        const foot = root.querySelector('.tableFoot'),
          [prev, next] = foot.querySelectorAll('button')
        table.tHead.innerHTML =
          '<tr><th scope="col">Rij</th>' +
          head
            .map(
              (h, i) =>
                `<th scope="col"><button data-sort="${i}" class="plain">${esc(h)}${ico('down')}</button></th>`,
            )
            .join('') +
          '</tr>'
        function render() {
          const terms = compact(st.q) ? norm(st.q).split(' ') : []
          const ids = data.map((_, i) => i).filter((i) => tested(search[i], terms))
          if (st.sort !== -1)
            ids.sort((a, b) => st.dir * sorteer.compare(data[a][st.sort], data[b][st.sort]))
          for (const btn of table.tHead.querySelectorAll('button')) {
            const chosen = st.sort === +btn.dataset.sort
            btn.parentNode.setAttribute(
              'aria-sort',
              chosen ? (st.dir > 0 ? 'ascending' : 'descending') : 'none',
            )
          }
          st.pg = Math.min(st.pg, Math.max(0, Math.ceil(ids.length / count) - 1))
          const start = st.pg * count
          table.tBodies[0].innerHTML =
            ids
              .slice(start, start + count)
              .map(
                (i) =>
                  `<tr><td><button class="plain" aria-label="Toon rij ${i + 1}" data-record="${i}">${i + 1}</button></td>${head.map((_, j) => `<td><div>${cell(data[i][j])}</div></td>`).join('')}</tr>`,
              )
              .join('') ||
            `<tr><td colspan="${cols + 1}">Geen rijen gevonden. <button class="plain" data-reset>Wis zoekterm</button></td></tr>`
          filter.nextElementSibling.textContent =
            (ids.length === n ? n : ids.length + ' van ' + n) + ' rijen'
          prev.disabled = !st.pg
          next.disabled = start + count >= ids.length
          foot.querySelector('b').textContent =
            (ids.length ? st.pg + 1 : 0) + ' / ' + Math.ceil(ids.length / count)
          wrap.scrollTop = 0
        }
        table.onclick = (e) => {
          const b = e.target.closest('button')
          if (!b) return
          const { sort, record } = b.dataset
          if (sort != null) {
            st.dir = +sort === st.sort ? -st.dir : 1
            st.sort = +sort
            st.pg = 0
            render()
          } else if (record != null) showRecord(head, data[+record], +record + 1)
          else {
            filter.value = ''
            filter.oninput()
            filter.focus()
          }
        }
        filter.oninput = () => {
          st.q = filter.value
          st.pg = 0
          render()
        }
        prev.onclick = () => {
          st.pg--
          render()
        }
        next.onclick = () => {
          st.pg++
          render()
        }
        render()
        if (restore?.csv) {
          wrap.scrollTo(...(restore.tableScroll[0] || [0, 0]))
          window.scrollTo(0, restore.y)
        }
      },
      () => {
        if (st !== active) return
        root.querySelector('.tableFilter').textContent =
          'De tabel kon niet worden geladen. Het originele CSV-bestand is hierboven beschikbaar.'
        root.querySelector('.scroll').hidden = root.querySelector('.tableFoot').hidden = true
      },
    )
  }
  return { open, state }
})()

// Eén route per geschiedenisregel. Alleen eenvoudige waarden onthouden, geen DOM,
// beeldbestanden of canvasbuffers. Ook rechtstreeks geopende #links blijven werken.
const Navigatie = (() => {
  history.scrollRestoration = 'manual'
  const bewaard = new Map(),
    paper = $('paper')
  const status = document.createElement('span')
  status.className = 'srWiki'
  status.setAttribute('role', 'status')
  document.body.append(status)
  let id = '',
    seq = 0,
    next = null,
    via = '',
    focusLink = ''
  const fields = ['sq', 'kind', 'origin', 'local', 'dq', 'dg']
  const block = () => $(current === 'story' ? 'place' : current)
  const all = (selector, root = block()) => Array.from(root?.querySelectorAll(selector) || [])
  function save() {
    if (!id || !current) return
    const target = block()
    const data = {
      vanafStart: current === 'start' && scrollY > 0 ? $('verkennen').getBoundingClientRect().top : null,
      y: window.scrollY,
      fields: fields.map((k) => $(k).value),
      pg: sourcePage,
      tileMode,
      group: activeGroup,
      opens: all('details').map((x) => x.open),
      collapsed: all('.foldBtn').map((x) => x.ariaExpanded === 'false'),
      filters: all('.filterTray').map((x) => !x.hidden),
      tables: all('.tableFilter input').map((x) => x.value),
      tableScroll: all('.scroll').map((x) => [x.scrollLeft, x.scrollTop]),
      zoomed: !!target?.querySelector('.original.zoomed'),
      omgeving: target?.querySelector('.kaartSchakel')?.getAttribute('aria-pressed'),
      tramSide: target?.querySelector('.photoPair')?.dataset.front,
      focusLink,
      csv: Tabellen.state(),
    }
    bewaard.delete(id)
    bewaard.set(id, data)
    if (bewaard.size > 40) bewaard.delete(bewaard.keys().next().value)
    focusLink = ''
  }
  function start() {
    if (!history.state?.wiki) {
      history.replaceState(
        { wiki: Date.now().toString(36) + '-' + ++seq, vorige: history.state?.vorige },
        '',
      )
    }
    id = history.state.wiki
    $('backPage').hidden =
      !history.state.vorige ||
      ['', '#start', '#home', '#ruimtes', '#bronnen', '#onderzoek'].includes(location.hash)
    if (next) {
      fields.forEach((key, i) => ($(key).value = next.fields[i]))
      sourcePage = next.pg
      tileMode = next.tileMode
    }
    return next
  }
  function finish() {
    const data = next,
      root = block()
    next = null
    if (!root) return
    if (data) {
      all('.filterTray').forEach((el, i) => {
        el.hidden = !data.filters[i]
        el.previousElementSibling
          .querySelector('.filterToggle')
          ?.setAttribute('aria-expanded', String(!el.hidden))
      })
      for (const [i, el] of all('.foldBtn').entries())
        if (data.collapsed[i] && el.ariaExpanded === 'true') el.click()
      for (const [i, el] of all('details').entries()) if (i < data.opens.length) el.open = data.opens[i]
      if ($('expand') && current === 'story')
        $('expand').textContent = all('details').some((x) => !x.open)
          ? 'Alles uitklappen'
          : 'Alles inklappen'
      for (const [i, el] of all('.tableFilter input').entries())
        if (data.tables[i]) {
          el.value = data.tables[i]
          el.dispatchEvent(new Event('input', { bubbles: true }))
        }
      if (data.zoomed && current === 'story') $('enlarge')?.click()
      const schakel = root.querySelector('.kaartSchakel')
      if (schakel && data.omgeving && data.omgeving !== schakel.getAttribute('aria-pressed'))
        schakel.click()
      if (data.tramSide === '1') root.querySelector('.pairMobile button:last-child')?.click()
      for (const [i, el] of all('.scroll').entries())
        if (data.tableScroll[i]) el.scrollTo(...data.tableScroll[i])
      // De registertellers en paginakeuze werken na een mutatie in dezelfde microtaak.
      const token = id
      queueMicrotask(() => {
        if (id !== token) return
        // Na de eerste bezochte plek komt de rij ‘Recent bekeken’ erbij.
        const y =
          current === 'start' && data.vanafStart != null
            ? window.scrollY + $('verkennen').getBoundingClientRect().top - data.vanafStart
            : data.y
        window.scrollTo(0, y)
      })
    }
    const keyboard = document.documentElement.dataset.input === 'keyboard'
    if (via) {
      status.textContent = document.title
      const dest =
        data?.focusLink && all('a[href]').find((a) => a.getAttribute('href') === data.focusLink)
      if (keyboard && via !== 'film' && via !== 'tab') {
        const head = dest || root.querySelector('h1') || root
        if (!head.matches('a,button')) head.tabIndex = -1
        head.focus({ preventScroll: true })
      }
      if (!data && !keyboard && via !== 'film' && current !== 'spatial' && current !== 'atlas') {
        const content =
          current === 'story'
            ? root.querySelector('.roomContent')
            : root.querySelector('.reading,#directory,#documents,#sources,#deelInhoud')
        if (content)
          Finesse.animate(
            content,
            [
              { opacity: 0.78, transform: 'translateY(3px)' },
              { opacity: 1, transform: 'none' },
            ],
            145,
          )
      }
    }
    via = ''
    updateProgress()
  }
  function navigate(source, hash) {
    save()
    if (hash) history.pushState({ vorige: id }, '', hash)
    via = source
    next = bewaard.get(history.state?.wiki)
    for (const dlg of document.querySelectorAll('dialog[open]')) dlg.close()
    route()
  }
  function fromHistory() {
    if (id && history.state?.wiki === id) return
    navigate('history')
  }
  window.addEventListener('popstate', fromHistory)
  window.addEventListener('hashchange', fromHistory)
  document.addEventListener('click', (e) => {
    if (e.defaultPrevented || e.button !== 0 || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return
    const link = e.target.closest('a[href^="#"]:not([target]):not([download])')
    if (!link || !link.hash) return
    e.preventDefault()
    if (link.hash === location.hash || (current === 'start' && link.hash === '#start')) {
      document.querySelectorAll('dialog[open]').forEach((x) => x.close())
      const herhaal = link.closest('#phoneNav') && !matchMedia('(prefers-reduced-motion:reduce)').matches
      window.scrollTo({ top: 0, left: 0, behavior: herhaal ? 'smooth' : 'instant' })
      return
    }
    focusLink = link.getAttribute('href')
    const tab = link.closest('.roomTabs,.deelTabs,#browseModes')
    const running = link.closest('.deelBladen') || tab?.matches('.deelTabs')
    const links = running && $('building').querySelector('.deelTabs')
    const y = window.scrollY
    // De plakkende tabs schuiven mee. De kop behoudt zijn plek in de pagina.
    const begin = links
      ? Math.max(
          0,
          links.previousElementSibling.getBoundingClientRect().bottom +
            y +
            parseFloat(getComputedStyle(links).marginTop) -
            $('bookbar').getBoundingClientRect().height,
        )
      : 0
    navigate(link.closest('.film') ? 'film' : tab ? 'tab' : 'link', link.hash)
    if (links) window.scrollTo(0, tab ? Math.min(begin, y) : begin)
  })
  const progress = document.createElement('span')
  progress.id = 'readProgress'
  progress.ariaHidden = 'true'
  $('bookbar').append(progress)
  const brand = $('bookbar').querySelector('.wordmark')
  let scheduled = 0
  function paintProgress() {
    scheduled = 0
    const readable = current === 'story' || current === 'reader'
    const max = readable ? document.documentElement.scrollHeight - innerHeight : 0
    const y = window.scrollY
    const label =
      readable && y > 135
        ? current === 'story'
          ? C[chosen].title
          : $('reader').querySelector('h1')?.textContent
        : ''
    const title = label || 'Stationswiki'
    if (brand.textContent !== title) {
      brand.textContent = title
      brand.ariaLabel = label ? 'Terug naar boven · ' + label : 'Station Nijmegen, naar de startpagina'
    }
    const hash = label ? location.hash : '#start'
    if (brand.getAttribute('href') !== hash) brand.setAttribute('href', hash)
    progress.style.transform = 'scaleX(' + (max > 200 ? Math.min(1, Math.max(0, y / max)) : 0) + ')'
  }
  function updateProgress() {
    if (!scheduled) scheduled = requestAnimationFrame(paintProgress)
  }
  new ResizeObserver(updateProgress).observe(paper)
  addEventListener('scroll', updateProgress, { passive: true })
  return { start, finish, navigate }
})()

// Apparaten met een aanraakscherm houden hun eigen toetsenbord, zoom en
// teruggebaar. Alleen de vensters zelf reageren op horizontaal wegvegen.
const Telefoon = (() => {
  const smal = matchMedia('(max-width:930px)')
  const toets = $('backPage'),
    balk = $('bookbar'),
    zoek = $('find')
  toets.onclick = () => history.back()
  const merk = document.querySelector('#mast .brand svg').cloneNode(true)
  merk.id = 'stationMerk'
  balk.querySelector('.wordmark').before(merk)
  for (const el of document.querySelectorAll('input[type="search"],#q,#sq,#dq,#locate')) {
    el.enterKeyHint = 'search'
    el.spellcheck = false
    el.setAttribute('autocapitalize', 'none')
    el.setAttribute('autocorrect', 'off')
  }
  // Safari verschuift het zichtbare venster. Op Android krimpt soms ook
  // innerHeight. Meet daarom ook de hoogte vóór de gebruiker gaat typen.
  const venster = window.visualViewport,
    veld = $('q'),
    weg = $('toetsenWeg')
  let hoogte = innerHeight,
    breedte = innerWidth,
    frame = 0
  function pasAan() {
    frame = 0
    if (!smal.matches || venster?.scale > 1.01) return
    const h = Math.round(venster?.height || innerHeight)
    const invoer = document.activeElement?.matches('input:not([type=checkbox],[type=radio]),textarea')
    if (breedte !== innerWidth) {
      breedte = innerWidth
      hoogte = innerHeight
    }
    if (!invoer && !zoek.open) hoogte = innerHeight
    const toetsen = !!invoer && Math.max(hoogte, innerHeight) - h > 100
    document.documentElement.classList.toggle('toetsen', toetsen)
    if (!zoek.open) return
    zoek.style.setProperty('--zicht', h + 'px')
    zoek.style.setProperty('--boven', Math.max(0, Math.round(venster?.offsetTop || 0)) + 'px')
    zoek.toggleAttribute('data-kort', h < 285)
    zoek.toggleAttribute('data-laag', h < 192)
    weg.hidden = !(document.activeElement === veld && (toetsen || h < 290))
  }
  function plan() {
    if (!frame) frame = requestAnimationFrame(pasAan)
  }
  function opruimen() {
    zoek.style.removeProperty('--zicht')
    zoek.style.removeProperty('--boven')
    zoek.removeAttribute('data-laag')
    zoek.removeAttribute('data-kort')
    weg.hidden = true
    document.documentElement.classList.remove('toetsen')
  }
  venster?.addEventListener('resize', plan, { passive: true })
  venster?.addEventListener(
    'scroll',
    () => {
      if (zoek.open) plan()
    },
    { passive: true },
  )
  window.addEventListener('resize', plan, { passive: true })
  document.addEventListener('focusin', plan)
  document.addEventListener('focusout', plan)
  zoek.addEventListener('beforetoggle', (e) => {
    if (e.newState === 'open') {
      hoogte = innerHeight
      plan()
    }
  })
  zoek.addEventListener('close', opruimen)
  smal.addEventListener('change', () => {
    opruimen()
    plan()
  })
  // De gewone klik en het teruggebaar van de browser blijven beschikbaar.
  function veeg(dlg, omlaag = false) {
    let begin,
      onderdruk = false
    function herstel() {
      begin = null
      dlg.classList.remove('meeschuiven')
      dlg.style.removeProperty('translate')
    }
    dlg.addEventListener('pointerdown', (e) => {
      onderdruk = false
      if (!e.isPrimary) {
        herstel()
        return
      }
      if (
        e.pointerType !== 'touch' ||
        !smal.matches ||
        e.target === dlg ||
        e.target.closest('input,select,textarea')
      )
        return
      // Alleen de kop verplaatst het onderblad. De lijst behoudt zijn eigen veeggedrag.
      if (omlaag && (!dlg.firstElementChild?.contains(e.target) || e.target.closest('button,a'))) return
      begin = { x: e.clientX, y: e.clientY, id: e.pointerId, t: e.timeStamp }
    })
    const afstand = (e) => (omlaag ? e.clientY - begin.y : e.clientX - begin.x)
    dlg.addEventListener('pointermove', (e) => {
      if (e.pointerId !== begin?.id) return
      const dx = afstand(e),
        dy = Math.abs(omlaag ? e.clientX - begin.x : e.clientY - begin.y)
      if (!begin.sleep) {
        if ((dy > 8 && dy > dx) || dx < -9) {
          herstel()
          return
        }
        if (dx < 10 || dx < dy * 1.35) return
        begin.sleep = true
        dlg.setPointerCapture(e.pointerId)
        dlg.classList.add('meeschuiven')
      }
      const stap = Math.max(0, dx - 8) + 'px'
      dlg.style.translate = omlaag ? '0 ' + stap : stap + ' 0'
    })
    dlg.addEventListener('pointerup', (e) => {
      if (e.pointerId !== begin?.id) return
      if (begin.sleep) {
        onderdruk = true
        const dx = afstand(e),
          grens = omlaag ? Math.min(140, dlg.offsetHeight * 0.29) : dlg.offsetWidth * 0.32
        if (dx > grens || (dx > 36 && dx / Math.max(1, e.timeStamp - begin.t) > 0.5)) dlg.close()
      }
      herstel()
    })
    dlg.addEventListener(
      'click',
      (e) => {
        if (onderdruk && e.detail) {
          e.preventDefault()
          e.stopImmediatePropagation()
        }
        onderdruk = false
      },
      true,
    )
    // De aangeraakte link staat de vinger af aan het paneel. Zijn eigen
    // lostpointercapture borrelt ook naar het paneel en is geen annulering.
    dlg.addEventListener('lostpointercapture', (e) => {
      if (e.target === dlg) herstel()
    })
    for (const event of ['pointercancel', 'close']) dlg.addEventListener(event, herstel)
  }
  veeg($('navigationTray'))
  veeg($('outlineTray'))
  for (const id of ['readingPrefs', 'beeldKeuze', 'record', 'mapHelp']) {
    const blad = $(id)
    veeg(blad, true)
    blad.addEventListener('click', (e) => {
      if (e.target !== blad) return
      const r = blad.getBoundingClientRect()
      if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)
        blad.close()
    })
  }
})()

route()
