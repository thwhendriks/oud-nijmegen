'use strict'
const $ = (id) => document.getElementById(id),
  view = $('view'),
  sheet = $('sheet'),
  mode = $('mode')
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
  grades = gradesByMode.recon,
  shown = new Set(),
  mapped = false,
  tint = '',
  current = '',
  section = '',
  sourcePage = 0
const dirs = [
  'all',
  'ground',
  'west',
  'east',
  'upper',
  'towers',
  'customs',
  'goods',
  'flat',
  'engine',
  'rail',
]
const isFront = (k) => !!C[k]?.outside,
  grade = (k) => C[k].grades[mode.value] || 'n'
const frontView = (k) => (C[k].phase === 'Eerder' ? 'oud' : 'plein')
const { render, zones } = teken()
// Niveau en detailblad hebben eigen deelbare adressen. Bestaande kamercodes blijven werken.
let floor = 'overzicht',
  browsing = false,
  originalViews
const onLevel = () => floor !== 'overzicht'
const levelPath = (level, detail = '', room = '') =>
  '#niveau/' + level + (detail ? '/' + detail : '') + (room ? '/' + room : '')
function setFloor(level, detail = '') {
  keepFrame()
  if (!originalViews) originalViews = Object.fromEntries([...view.options].map((o) => [o.value, o.text]))
  const options = floors[level].views || originalViews
  $('scope').options[0].text = level === 'overzicht' ? 'Alle ruimtes en gebouwen' : 'Alles op deze kaart'
  if (level !== floor) {
    view.replaceChildren(...Object.entries(options).map(([id, t]) => new Option(t, id)))
    floor = level
  }
  view.value = has(options, detail) ? detail : Object.keys(options)[0]
  scale = isLayer(floor, view.value) ? camera.zoom : 1
  tint = ''
  mapped = false
  for (const a of $('levels').querySelectorAll('a')) {
    if (a.dataset.level === level) a.setAttribute('aria-current', 'page')
    else a.removeAttribute('aria-current')
  }
}
function initLevels() {
  $('levels').innerHTML = Object.entries(floors)
    .map(
      ([slug, f]) =>
        '<a href="' +
        levelPath(slug) +
        '" data-level="' +
        slug +
        '">' +
        (f.nr ? '<span>' + f.nr + '</span>' : '') +
        esc(f.short) +
        '</a>',
    )
    .join('')
  prepareCompare()
  setFloor('overzicht')
}
function roomLevels(id) {
  return levelsFor(id)
    .map((level) => {
      const f = floors[level]
      const detail = isFront(id)
        ? 'plein'
        : level === 'torens'
          ? towerStage(id)
          : level === floor && shown.has(id)
            ? view.value
            : Object.keys(f.views)[0]
      return (
        '<a href="' +
        levelPath(level, detail, id) +
        '" title="Toon op de kaart">' +
        (f.nr ? f.nr + ' · ' : '') +
        esc(f.short) +
        '</a>'
      )
    })
    .join('')
}
async function shareLink(text) {
  try {
    await navigator.clipboard.writeText(text)
    msg('Link gekopieerd.')
  } catch {
    const box = $('copytext')
    box.value = text
    box.hidden = false
    box.select()
    msg('Kopieer de geselecteerde link.')
  }
}
function indexOfFloor() {
  const f = floors[floor],
    first = Object.keys(f.views || originalViews)[0] === view.value
  const title =
    floor === 'torens' && isLayer(floor, view.value)
      ? f.name + ' · ' + stages[view.value]
      : first
        ? f.name
        : view.options[view.selectedIndex].text
  const visible = order.filter((k) => shown.has(k))
  const sourceLinks = (f.sources || [])
    .map((k) => '<a href="#bronnen/' + k + '">' + esc(S[k].title) + '</a>')
    .join('')
  const groupList = uniq(visible.map((k) => C[k].group))
    .map((group) => {
      const list = visible.filter((k) => C[k].group === group)
      return (
        '<section><h3>' +
        esc(group) +
        '</h3>' +
        list
          .map((k) => '<a href="#' + k + '"><span>' + k + '</span>' + esc(C[k].title) + '</a>')
          .join('') +
        '</section>'
      )
    })
    .join('')
  const extra =
    first && f.extra
      ? block(
          'Ligging nog onzeker',
          '<div class="tags">' + f.extra.map((k) => keyLink(k)).join('') + '</div>',
        )
      : ''
  const description = first
    ? f.description
    : floor === 'ondergronds' && view.value === 'kelders'
      ? 'De tekeningen tonen afzonderlijke locaties. Vraagtekens markeren een onzekere omvang of toegang.'
      : floor === 'verdieping' && view.value === 'machinist'
        ? 'Plattegrond uit 1892. De indeling na de brand van 1934 is onzeker.'
        : floor === 'torens'
          ? f.description
          : 'Kies een ruimte op de kaart of in de lijst om de bronnen te bekijken.'
  $('card').innerHTML =
    '<div class="head"><div><div class="eyebrow">Plattegrond · ' +
    visible.length +
    ' op de kaart</div><h1>' +
    esc(title) +
    '</h1></div><button class="primary" id="shareLevel">Kopieer link naar kaart</button></div><textarea hidden readonly id="copytext" aria-label="Kaartlink"></textarea><p>' +
    esc(description) +
    '</p><div class="floorlist">' +
    groupList +
    '</div>' +
    extra +
    block('Bronnen bij deze kaart', sourceLinks ? '<div class="tags">' + sourceLinks + '</div>' : '')
  $('shareLevel').onclick = () => shareLink(location.href.split('#')[0] + levelPath(floor, view.value))
}
function openFloor(level, detail, id) {
  if (level === 'torens' && id && levelsFor(id).includes('torens') && detail !== 'torenplan')
    detail = towerStage(id)
  setFloor(level, detail)
  $('scope').value = $('narrow').value = ''
  browsing = true
  section = ''
  activeGroup = ''
  unfold(true, false)
  if (id && shown.has(id)) {
    chosen = id
    browsing = false
    layout(true)
  }
  const path = levelPath(floor, view.value, browsing ? '' : chosen)
  $('tabMap').href = path
  $('items').scrollTop = 0
  sidebar(!browsing)
  if (browsing) indexOfFloor()
  else renderCard()
  document.title = $('card').querySelector('h1').textContent + ' · Station Nijmegen'
  if ($('levels').getBoundingClientRect().bottom <= 0) window.scrollTo(0, 0)
}
function floorNotice() {
  if (!onLevel()) return ''
  if (aligned && floor === 'ondergronds')
    return 'Stippellijnen bij de loods en het ketelhuis markeren de opgangen. De omvang van de kelders is onzeker.'
  if (view.value === 'plein') return 'De lichte vlakken tonen waar de gebouwen mogelijk stonden.'
  if (floor === 'torens') return 'Boven de trappen is onzeker waar vloeren en doorgangen zaten.'
  if (floor === 'kap')
    return 'Verschillende kaphoogten. De stippellijn toont waar de zolder van de loods kan hebben gelegen.'
  if (floor === 'ondergronds')
    return view.value === 'tunnels'
      ? 'Grijze contouren tonen de perrons erboven.'
      : 'Losse uitsneden. Een vraagteken markeert een onzekere ruimte.'
  if (floor === 'verdieping')
    return ['boven', 'machinist'].includes(view.value)
      ? 'Machinistenwoning volgens het ontwerp van 1892. Indeling na 1934 onzeker.'
      : 'De hoogte van de zolders verschilt van die van de woningen.'
  return 'Plein, perrons en ingangen op straatniveau.'
}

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
const urlBase = new URL('.', location.href)
function urlTo(raw, base) {
  if (publicSite && raw.startsWith('#')) return [raw, false]
  if (publicSite && !/^https?:\/\//i.test(raw)) return ['', false]
  return [raw, true]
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
const srcText = Object.fromEntries(
  codes.map((k) => [
    k,
    norm(
      [
        ...['title', 'subject', 'code', 'archive', 'info', 'kind', 'origin', 'date', 'url', 'more'].map(
          (f) => S[k][f],
        ),
        ...S[k].cards,
      ].join(' '),
    ),
  ]),
)
const titleText = (d) =>
  norm(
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
const smallText = Object.fromEntries(entries.map((d) => [d.id, titleText(d)]))
const allText = Object.fromEntries(
  entries.map((d) => [
    d.id,
    smallText[d.id] +
      ' ' +
      norm(
        [
          d.summary.join(' '),
          d.sections.flat(2).join(' '),
          ...d.uses.map((u) => u.text + ' ' + srcText[u.ref]),
        ].join(' '),
      ),
  ]),
)
const docText = Object.fromEntries(
  papers.map((k) => [k, norm([k, D[k].title, D[k].group, D[k].body || ''].join(' '))]),
)
const starts = keys.filter((k) => isFront(k) && C[k].part !== 'Eerder')
const order = [
  ...starts,
  ...keys.filter((k) => !isFront(k)),
  ...keys.filter((k) => isFront(k) && !starts.includes(k)),
]
const groupNames = uniq(order.map((k) => C[k].group))
for (const g of groupNames) $('groups').append(new Option(g, g))
const groupsOpen = new Set(['Stationsplein', 'Hal en gaanderijen'])
let filtered = []
function byTerm(q, fields) {
  q = norm(q)
  const exact = keys.filter((k) => norm(k) === q)
  if (!exact.length && exactSrc(q)) return S[exactSrc(q)].cards
  if (exact.length) return exact
  const score = (k) =>
    norm(C[k].title) === q ? 0 : norm(C[k].title).includes(q) ? 1 : match(smallText[k], q) ? 2 : 3
  const res = order.filter((k) => match(fields[k], q))
  return q ? res.sort((a, b) => score(a) - score(b)) : res
}
function sidebar(scroll = false) {
  const q = $('narrow').value,
    scope = $('scope').value
  filtered = byTerm(q, allText).filter((k) => {
    const d = C[k]
    return (
      (!scope || [d.group, d.part].includes(scope)) &&
      (!(mapped || onLevel()) || shown.has(k)) &&
      (!tint || (has(facts, k) && grade(k) === tint))
    )
  })
  const total = onLevel() ? shown.size : keys.length
  $('count').textContent = filtered.length === total ? String(total) : filtered.length + ' van ' + total
  $('mobile').replaceChildren(
    new Option('Kies een ruimte of gebouw…', ''),
    ...filtered.map((k) => new Option(k + ' · ' + C[k].title, k)),
  )
  $('mobile').value = !browsing && filtered.includes(chosen) ? chosen : ''
  let list = ''
  for (const g of uniq(filtered.map((k) => C[k].group))) {
    const ks = filtered.filter((k) => C[k].group === g)
    const opened =
      q ||
      scope ||
      mapped ||
      tint ||
      groupsOpen.has(g) ||
      (!browsing && ks.includes(chosen)) ||
      (onLevel() && shown.size < 40)
    list +=
      '<details data-group="' +
      esc(g) +
      '" ' +
      (opened ? 'open' : '') +
      '><summary>' +
      esc(g) +
      '<small>' +
      ks.length +
      '</small></summary>' +
      ks
        .map(
          (k) =>
            '<a href="#' +
            k +
            '" ' +
            (!browsing && chosen === k ? 'aria-current="page"' : '') +
            '><span class="num">' +
            k +
            '</span><span>' +
            esc(C[k].title) +
            '</span></a>',
        )
        .join('') +
      '</details>'
  }
  $('items').innerHTML =
    list ||
    (onLevel()
      ? '<p class="hint">Geen resultaat op deze kaart. <a href="#niveau/overzicht">Terug naar overzicht</a></p>'
      : '<p class="hint">Geen resultaat. Probeer een andere zoekterm of wis de filters.</p>')
  $('reset').hidden = !(q || scope || mapped || tint)
  $('mobile').disabled = !filtered.length
  if (!filtered.length) $('mobile').options[0].text = 'Geen resultaten'
  if (innerWidth <= 840 && (q || scope)) openFilters(true)
  $('onmap').textContent = onLevel()
    ? 'Terug naar overzicht'
    : mapped
      ? 'Toon de hele lijst'
      : 'Beperk lijst tot deze kaart'
  const cur = $('items').querySelector('[aria-current]')
  if (scroll && cur) {
    const box = $('items').getBoundingClientRect(),
      r = cur.getBoundingClientRect()
    if (r.top < box.top || r.bottom > box.bottom) $('items').scrollTop += r.top - box.top - 55
  }
}
$('items').addEventListener(
  'toggle',
  (e) => {
    if (
      !e.isTrusted ||
      e.target.tagName !== 'DETAILS' ||
      $('scope').value ||
      $('narrow').value ||
      tint ||
      mapped ||
      onLevel()
    )
      return
    const g = e.target.dataset.group
    if (e.target.open) groupsOpen.add(g)
    else groupsOpen.delete(g)
  },
  true,
)
function openFilters(open) {
  $('filters').setAttribute('aria-expanded', open)
  $('filtervelden').classList.toggle('open', open)
}
$('filters').onclick = () => openFilters($('filters').getAttribute('aria-expanded') !== 'true')
function resetSide() {
  mapped = false
  tint = ''
  $('scope').value = $('narrow').value = ''
  sidebar(true)
  legend()
}
$('reset').onclick = resetSide
$('scope').onchange = $('narrow').oninput = () => {
  mapped = false
  tint = ''
  sidebar()
  legend()
}
$('narrow').onkeydown = (e) => {
  if (e.key === 'Enter' && filtered.length) selectCard(filtered[0])
}
$('mobile').onchange = (e) => {
  if (e.target.value) selectCard(e.target.value)
}
$('onmap').onclick = () => {
  if (onLevel()) {
    location.hash = 'niveau/overzicht'
    return
  }
  const v = !mapped
  resetSide()
  mapped = v
  sidebar()
  if (innerWidth <= 840) $('mobile').focus()
}
function plaza(compact = false, ghost = false) {
  const historic = view.value === 'oud'
  const items = historic ? vroeger : compact ? plekken.slice(0, 5) : plekken
  let result = compact
    ? '<svg viewBox="0 195 1160 202" aria-label="Stationsplein">'
    : '<svg viewBox="0 0 1160 418" aria-label="Bijgebouwen op het Stationsplein">'
  result +=
    '<path fill="#dbe4d2" d="M153 207h95l109 71v101H153z M672 205h171v72l-137 91-34-43z"/><path fill="#e9e3d4" d="M402 221h188v125h-59l-129-78z"/>'
  result +=
    '<path d="M12 382H347Q390 382 443 392 M1156 360Q1080 360 935 338T760 395" stroke="#cbc4af" stroke-width="1.7" fill="none" stroke-dasharray="6 6"/>'
  if (!compact)
    result +=
      '<a href="#B1-04"><path fill="#e0ded0" stroke="#9e9d8b" d="M278 17h549v126h-58v-11H636v28H484v-28H336v11h-58z"/><text x="552" y="77" text-anchor="middle" letter-spacing="2">HOOFDGEBOUW</text><text x="552" y="107" text-anchor="middle">Naar de hal →</text></a><text x="540" y="197" text-anchor="middle" letter-spacing="2">STATIONSPLEIN</text><text x="1092" y="113">N →</text>'
  for (const [k, t, x, y, l, m, w, v] of items) {
    if (ghost) {
      result += '<path d="' + v + '" class="trace"/>'
      continue
    }
    shown.add(k)
    result +=
      '<a href="#' +
      k +
      '" class="' +
      (!browsing && chosen === k ? 'open' : '') +
      '" aria-label="' +
      esc(C[k].title) +
      '"><title>' +
      esc(C[k].title) +
      '</title><path d="' +
      v +
      '" class="shape" ' +
      (C[k].phase === 'Onderzoeksgebied' || k === 'STOOM' ? 'opacity=".5"' : '') +
      '/><path class="lead" d="M' +
      x +
      ' ' +
      y +
      ' L' +
      l +
      ' ' +
      m +
      '"/><rect x="' +
      (l - w / 2) +
      '" y="' +
      (m - 17) +
      '" width="' +
      w +
      '" height="34" rx="5"/><text text-anchor="middle" x="' +
      l +
      '" y="' +
      (m + 5) +
      '">' +
      t +
      '</text></a>'
  }
  $('fore').innerHTML = result + '</svg>'
  if (ghost) $('fore').querySelector('svg').setAttribute('aria-hidden', 'true')
}
function legend() {
  const front = ['plein', 'oud'].includes(view.value)
  $('modeField').hidden = $('mode').hidden = $('legendBlock').hidden = front
  $('legendTitle').textContent = legendTitles[mode.value]
  $('legend').innerHTML = front
    ? ''
    : Object.entries(grades)
        .map(([v, t]) => {
          const n = Object.keys(facts).filter(
            (k) => (!onLevel() || shown.has(k)) && grade(k) === v,
          ).length
          return (
            '<button data-tint="' +
            v +
            '" aria-pressed="' +
            (v === tint) +
            '" ' +
            (n ? '' : 'disabled') +
            '><i class="dot ' +
            v +
            '"></i>' +
            t +
            ' · ' +
            n +
            '</button>'
          )
        })
        .join('') +
      (view.value === 'all' ? '<span><i class="dot o"></i> Bijgebouwen aan het plein</span>' : '')
}
$('legend').onclick = (e) => {
  const b = e.target.closest('button')
  if (!b) return
  const v = b.dataset.tint === tint ? '' : b.dataset.tint
  resetSide()
  tint = v
  legend()
  sidebar()
  $('legend')
    .querySelector('[data-tint="' + b.dataset.tint + '"]')
    ?.focus({ preventScroll: true })
}
const viewsFor = (k) =>
  k.startsWith('D1')
    ? ['customs']
    : k.startsWith('D2')
      ? ['goods']
      : k.startsWith('D3')
        ? ['engine']
        : k.startsWith('C')
          ? ['rail']
          : k.startsWith('M')
            ? ['flat']
            : /^[ZN]-/.test(k)
              ? ['upper', 'towers']
              : /^A/.test(k)
                ? ['towers']
                : ['ground', 'west', 'east']
let scale = 1
// Bewaar het kijkvenster van de gezamenlijke kaart, onafhankelijk van een los detailblad.
const camera = { zoom: 1, x: 0.5, y: 0.5, area: 'station' }
let aligned = false,
  drag = null,
  squelch = false
function prepareCompare() {
  $('region').replaceChildren(
    ...Object.entries(cuts).map(([id, [label]]) => new Option(label, id)),
    new Option('Eigen selectie', 'custom'),
  )
  $('region').lastElementChild.disabled = true
  $('towerStages').innerHTML = Object.entries(stages)
    .map(([id, title]) => '<button data-stage="' + id + '">' + title + '</button>')
    .join('')
  $('towerStages').onclick = (e) => {
    const s = e.target.closest('button')?.dataset.stage
    if (s) location.hash = levelPath('torens', s)
  }
  $('alignBack').onclick = () => {
    location.hash = levelPath(floor)
  }
  const panel = $('mapscroll')
  panel.addEventListener('scroll', () => {
    if (!aligned || scale <= 1 || !panel.clientHeight) return
    const x = panel.scrollLeft + panel.clientWidth / 2 - camera.x * panel.scrollWidth
    const y = panel.scrollTop + panel.clientHeight / 2 - camera.y * panel.scrollHeight
    if (Math.abs(x) > 1 || Math.abs(y) > 1) {
      camera.area = 'custom'
      $('region').value = 'custom'
      keepFrame()
    }
  })
  $('region').onchange = () => {
    const area = $('region').value
    if (!cuts[area]) return
    if ($('mapbody').hidden) unfold(true, false)
    if (!aligned) {
      camera.area = area
      camera.request = area
      location.hash = levelPath(floor)
    } else frameArea(area)
  }
  panel.addEventListener(
    'click',
    (e) => {
      if (squelch) {
        e.preventDefault()
        e.stopPropagation()
        squelch = false
        return
      }
    },
    true,
  )
  panel.addEventListener('pointerdown', (e) => {
    squelch = false
    if (e.pointerType !== 'mouse' || e.button !== 0 || scale <= 1) return
    drag = { startX: e.clientX, startY: e.clientY, x: panel.scrollLeft, y: panel.scrollTop }
  })
  panel.addEventListener('pointermove', (e) => {
    if (!drag || !(e.buttons & 1)) return
    const dx = e.clientX - drag.startX,
      dy = e.clientY - drag.startY
    if (!drag.moved && Math.hypot(dx, dy) < 5) return
    if (!drag.moved) {
      panel.setPointerCapture(e.pointerId)
      drag.moved = true
      panel.classList.add('dragging')
    }
    panel.scrollLeft = drag.x - dx
    panel.scrollTop = drag.y - dy
  })
  const end = () => {
    squelch = !!drag?.moved
    if (squelch && aligned) {
      camera.area = 'custom'
      $('region').value = 'custom'
      keepFrame()
    }
    drag = null
    panel.classList.remove('dragging')
  }
  window.addEventListener('pointerup', end)
  window.addEventListener('pointercancel', end)
}
function keepFrame() {
  const panel = $('mapscroll')
  if (!aligned || !panel.clientWidth || !panel.clientHeight) return
  camera.zoom = parseFloat($('drawing').style.width) / 100 || scale
  camera.x = (panel.scrollLeft + panel.clientWidth / 2) / panel.scrollWidth
  camera.y = (panel.scrollTop + panel.clientHeight / 2) / panel.scrollHeight
}
function setZoom(next, x, y) {
  const panel = $('mapscroll')
  scale = Math.max(1, Math.min(aligned ? 7 : 4, next))
  $('drawing').style.width = scale * 100 + '%'
  $('smaller').disabled = $('fit').disabled = scale === 1
  $('bigger').disabled = scale >= (aligned ? 7 : 4)
  panel.classList.toggle('zoomed', scale > 1)
  panel.scrollLeft = x * panel.scrollWidth - panel.clientWidth / 2
  panel.scrollTop = y * panel.scrollHeight - panel.clientHeight / 2
  if (aligned) {
    keepFrame()
    labelRooms()
  }
}
function frameArea(area) {
  const [label, x, y, span, h] = cuts[area],
    panel = $('mapscroll')
  camera.area = area
  $('region').value = area
  if (area === 'station') {
    setZoom(1, 0.5, 0.5)
    return
  }
  const g = sheet.querySelector('[data-station]'),
    m = g.getScreenCTM()
  const pos = new DOMPoint(x, y).matrixTransform(m),
    r = $('drawing').getBoundingClientRect()
  const zoom = Math.min(
    (panel.clientWidth * scale) / (m.a * span),
    (panel.clientHeight * scale) / (-m.d * h),
  )
  setZoom(zoom, (pos.x - r.left) / r.width, (pos.y - r.top) / r.height)
}
const mapNames = {
  'B1-04': 'Vestibule',
  'B1-05': 'Loketten',
  'B1-09': 'Perrongaanderij',
  'B1-10': 'Pleingaanderij',
  'B1-11': 'Halkap',
  'B2-01': 'Wachtzaal 3e kl.',
  'B3-01': 'Buffet',
  'B3-02': 'Buffetkamer',
  'B3-05': 'Kelder',
  'B3-07': 'Onderbouw?',
  'B3-08': 'Buffetkelder?',
  'B4-01': 'Restauratie',
  'B5-01': 'Wachtzaal 1e/2e kl.',
  'B6-01': 'Damessalon',
  'B6-02': 'Kapper',
  'B7-01': 'Garderobe',
  'B8-01': 'Telegraaf',
  'B8-04': 'Conducteurs',
  'B8-07': 'Chef',
  'B9-05': 'Wachtkamer',
  'B9-06': 'Post',
  'B10-01': 'Sortering',
  'Z-05': 'Portaal',
  'Z-06': 'Keuken',
  'Z-08': 'Provisie',
  'Z-11': 'Middenkamer',
  'Z-12': 'Voorkamer',
  'Z-13': 'Kamer',
  'Z-16': 'Berging',
  'Z-18': 'Zuidzolder',
  'Z-19': 'Kap zuidwoning',
  'N-05': 'Portaal',
  'N-06': 'Keuken',
  'N-07': 'Perronkamer',
  'N-08': 'Kamer',
  'N-10': 'Voorkamer',
  'N-11': 'Kabinet',
  'N-14': 'Noordzolder',
  'N-15': 'Kap noordwoning',
  'D1-01': 'Visitatiezaal',
  'D1-02': 'Portaal',
  'D1-06': 'Pakketpost',
  'D2-01': 'Stationschef',
  'D2-07': 'Verzending',
  'D2-11': 'Snelgoederenloods',
  'D2-12': 'Werklieden',
  'D2-13': 'Seinwezen',
  'D3-01': 'Ketelhuis',
  'D3-03': 'Kolenpark',
  'D3-06': 'Schaftlokaal',
  'D3-07': 'Smederij',
  'M-01': 'Overloop',
  'M-02': 'Kamer',
  'M-04': 'Keuken?',
  'M-05': 'Voorkamer',
  'M-06': 'Zolderzone?',
  'C2-01': 'Perronhal',
  'C4-01': 'Helling',
  'C4-04': 'Reizigers',
  'C4-05': 'Bagage',
  'C5-02': 'Zuidhelling',
  'C5-03': 'Noordhelling',
  'C5-04': 'Wachthuis 1e/2e kl.',
  'C5-05': 'Wachthuis 3e kl.',
  'C5-08': 'Seinhuis',
}
// Bij inzoomen blijven de letters in schermpixels leesbaar. Genereer alleen
// binnenschriften die geheel in één van de zichtbare ruimtevakken passen.
function labelRooms() {
  const svg = sheet.querySelector('[data-aligned]')
  if (!svg) return
  svg.querySelector('.zoomLabels')?.remove()
  const enlarged = scale > 1.65
  svg.classList.toggle('enlarged', enlarged)
  if (!enlarged) return
  const g = svg.querySelector('[data-station]'),
    m = g.transform.baseVal.consolidate().matrix,
    px = g.getScreenCTM().a
  const size = 12.4 / svg.getScreenCTM().a
  const ns = 'http://www.w3.org/2000/svg',
    layer = document.createElementNS(ns, 'g')
  layer.classList.add('zoomLabels')
  const write = (text, x, y) => {
    const t = document.createElementNS(ns, 'text')
    t.setAttribute('x', m.a * x + m.e)
    t.setAttribute('y', m.d * y + m.f + size * 0.33)
    t.setAttribute('font-size', size)
    t.setAttribute('text-anchor', 'middle')
    t.textContent = text
    layer.append(t)
  }
  if (floor === 'verdieping' && px * 30 > 75) write('Open hal', 0, 7.6)
  const space = [...g.querySelectorAll('path.space')].reverse()
  const placed = [],
    named = new Set()
  const canvas = document.createElement('canvas').getContext('2d')
  canvas.font = '550 12.4px -apple-system, system-ui, sans-serif'
  for (const shape of space) {
    const k = shape.dataset.room,
      b = shape.getBBox()
    if (named.has(k)) continue
    if (b.width * px < 35 || b.height * px < 16 || ['D2-20', 'D3-02'].includes(k)) continue
    const label = mapNames[k] || C[k].title
    const text = [label, k].find((s) => canvas.measureText(s).width + 8 < b.width * px)
    if (!text) continue
    const half = (canvas.measureText(text).width + 5) / (2 * px),
      v = 7.5 / px
    for (const [a, d] of [
      [0.5, 0.5],
      [0.5, 0.68],
      [0.5, 0.32],
      [0.27, 0.5],
      [0.73, 0.5],
    ]) {
      const x = b.x + b.width * a,
        y = b.y + b.height * d
      if (placed.some(([i, j, r]) => Math.abs(x - i) < half + r && Math.abs(y - j) < 2 * v)) continue
      const samples = [
        [0, 0],
        [half, v],
        [half, -v],
        [-half, v],
        [-half, -v],
      ]
      if (
        !samples.every(
          ([dx, dy]) => space.find((s) => s.isPointInFill(new DOMPoint(x + dx, y + dy))) === shape,
        )
      )
        continue
      write(text, x, y)
      placed.push([x, y, half])
      named.add(k)
      break
    }
  }
  svg.append(layer)
}
function showFrame(seek) {
  const panel = $('mapscroll')
  aligned = !!sheet.querySelector('[data-station]')
  // De torenhoogtes hebben hun eigen knoppen. De lijst bevat alleen de losse bladen.
  for (const option of view.options) {
    if (!isLayer(floor, option.value)) continue
    option.hidden = aligned || option.index !== 0
    option.text = aligned ? 'Detailtekening kiezen…' : 'Terug naar de kaart'
  }
  $('alignBack').hidden = aligned
  $('fixedhint').querySelector('span').textContent = aligned
    ? 'Kies een ruimte voor foto’s en bronnen.'
    : 'Detailtekening op eigen schaal'
  $('mapHelp').hidden = !aligned
  $('towerStages').hidden = floor !== 'torens' || !aligned
  for (const button of $('towerStages').querySelectorAll('button'))
    button.setAttribute('aria-pressed', String(button.dataset.stage === view.value))
  $('region').value = camera.area
  // Meet eerst zonder zoom. Zo blijft de bovenrand van de kaart bij elk niveau gelijk.
  $('drawing').style.width = '100%'
  panel.style.height = aligned ? Math.ceil($('drawing').getBoundingClientRect().height) + 'px' : ''
  if (aligned) {
    const area = camera.request
    camera.request = ''
    if (area) frameArea(area)
    else setZoom(camera.zoom, camera.x, camera.y)
  } else {
    setZoom(scale, 0.5, 0.5)
  }
  if (seek && !browsing && scale > 1) {
    const shape = $('fore').querySelector('.open rect') || sheet.querySelector('.selected')
    if (!shape) return
    const r = shape.getBoundingClientRect(),
      v = panel.getBoundingClientRect()
    if (r.right < v.left || r.left > v.right || r.bottom < v.top || r.top > v.bottom) {
      panel.scrollLeft += r.left + r.width / 2 - v.left - v.width / 2
      panel.scrollTop += r.top + r.height / 2 - v.top - v.height / 2
      if (aligned) {
        camera.area = 'custom'
        $('region').value = 'custom'
        keepFrame()
      }
    }
  }
}
function scaleMap(next) {
  const panel = $('mapscroll')
  const x = (panel.scrollLeft + panel.clientWidth / 2) / panel.scrollWidth
  const y = (panel.scrollTop + panel.clientHeight / 2) / panel.scrollHeight
  if (aligned) {
    camera.area = next <= 1 ? 'station' : 'custom'
    $('region').value = camera.area
  }
  setZoom(next, x, y)
}
$('smaller').onclick = () => scaleMap(scale / 1.5)
$('bigger').onclick = () => scaleMap(scale * 1.5)
$('fit').onclick = () => scaleMap(1)
function layout(seek = false) {
  if ($('mapbody').hidden || $('atlas').hidden) return
  keepFrame()
  const width = $('mapscroll').clientWidth
  $('drawing').style.width = Math.max(690, width) + 'px'
  grades = gradesByMode[mode.value]
  const draw = () => {
    shown = new Set()
    sheet.replaceChildren()
    $('fore').replaceChildren()
    const layer = isLayer(floor, view.value)
    $('map').classList.toggle('aligned', layer)
    if (dirs.includes(view.value) || (onLevel() && !['plein', 'oud'].includes(view.value)))
      shown = render(floor, browsing ? '' : chosen, layer)
    if (layer) {
      sheet
        .querySelector('svg')
        .setAttribute('aria-label', floors[floor].short + ' · schematische plattegrond op vaste schaal')
      plaza(true, view.value !== 'all')
    } else if (['plein', 'oud'].includes(view.value)) plaza()
  }
  draw()
  if (seek && !browsing && onLevel() && !shown.has(chosen)) {
    const fl = levelsFor(chosen).includes(floor) ? floor : levelsFor(chosen)[0] || 'overzicht'
    setFloor(fl, isFront(chosen) ? 'plein' : fl === 'torens' ? towerStage(chosen) : '')
    draw()
  }
  if (seek && !browsing && !onLevel() && !shown.has(chosen)) {
    if (isFront(chosen)) {
      view.value = frontView(chosen)
      draw()
    } else if (has(facts, chosen)) {
      const old = view.value
      for (const v of uniq([...viewsFor(chosen), ...dirs])) {
        view.value = v
        draw()
        if (shown.has(chosen)) break
      }
      if (!shown.has(chosen)) {
        view.value = old
        draw()
      }
    }
  }
  showFrame(seek)
  const accessible = new Set()
  for (const p of sheet.querySelectorAll('path[data-room]')) {
    const k = p.dataset.room
    if (accessible.has(k)) continue
    accessible.add(k)
    p.setAttribute('tabindex', '0')
    p.setAttribute('role', 'link')
    p.setAttribute('aria-label', k + ' · ' + C[k].title)
  }
  const areas = Object.keys(zones).filter((k) => shown.has(k))
  $('areas').hidden = !areas.length
  $('areas').querySelector('summary').textContent =
    areas.length +
    ' ' +
    (areas.length === 1 ? 'plek waarvan de ligging onzeker is' : 'plekken waarvan de ligging onzeker is')
  $('uncertain').innerHTML = areas.map((k) => keyLink(k, C[k].title)).join('')
  $('mapinfo').textContent =
    (!browsing && !shown.has(chosen)
      ? 'Deze plek staat niet op deze kaart. '
      : !browsing && zones[chosen]
        ? zones[chosen][1] + ' '
        : '') +
    (onLevel()
      ? floorNotice()
      : view.value === 'oud'
        ? 'Het plein in een eerdere periode, schematisch weergegeven.'
        : view.value === 'plein'
          ? 'Van de lichtgekleurde gebouwen is de plaats onzeker.'
          : 'De aantallen per kleur gelden voor alle 156 binnenruimtes.')
  legend()
  if (mapped || onLevel()) sidebar()
}
function selectCard(k) {
  if (location.hash === '#' + k) route()
  else location.hash = k
}
sheet.onclick = (e) => {
  const el = e.target.closest('[data-room]')
  if (el) selectCard(el.dataset.room)
}
sheet.onkeydown = (e) => {
  if ((e.key === 'Enter' || e.key === ' ') && e.target.dataset.room) {
    e.preventDefault()
    selectCard(e.target.dataset.room)
  }
}
function unfold(flag, seek = true) {
  $('mapbody').hidden = !flag
  $('fold').textContent = flag ? 'Verberg kaart' : 'Toon kaart'
  $('fold').setAttribute('aria-expanded', flag)
  $('map').classList.toggle('compact', !flag)
  if (flag) layout(seek)
}
$('fold').onclick = () => unfold($('mapbody').hidden)
view.onchange = () => {
  keepFrame()
  if (onLevel() || browsing) {
    location.hash = levelPath(floor, view.value)
    return
  }
  if (!isLayer(floor, view.value)) scale = 1
  tint = ''
  mapped = false
  unfold(true, false)
  sidebar()
}
mode.onchange = () => {
  tint = ''
  unfold(true, false)
  sidebar()
}
let resized
window.addEventListener('resize', () => {
  clearTimeout(resized)
  resized = setTimeout(() => layout(false), 120)
})

let album = [],
  idx = 0,
  zoom = 1,
  full = false,
  collection = [],
  activeGroup = ''
const med = (u, whole = false, lazy = false) => {
  const s = S[u.ref],
    v = whole || !u.crop?.length ? [0, 0, ...s.size] : u.crop
  if (!s.img) return ''
  if ((lazy || publicSite) && !u.crop?.length) {
    const src = s.fullImage && (!lazy || u.compare) ? s.fullImage : s.img
    return (
      '<img loading="' +
      (lazy ? 'lazy' : 'eager') +
      '" decoding="async" alt="' +
      esc(s.title) +
      '" src="' +
      esc(src) +
      '">'
    )
  }
  return (
    '<svg viewBox="0 0 ' +
    v[2] +
    ' ' +
    v[3] +
    '" role="img" aria-label="' +
    esc(s.title) +
    '"><svg width="' +
    v[2] +
    '" height="' +
    v[3] +
    '" overflow="hidden"><image href="' +
    esc(s.img) +
    '" x="' +
    -v[0] +
    '" y="' +
    -v[1] +
    '" width="' +
    s.size[0] +
    '" height="' +
    s.size[1] +
    '"/></svg></svg>'
  )
}
document.addEventListener(
  'error',
  (e) => {
    const target = e.target
    if (!target.closest || !target.matches('img,image')) return
    const box = target.closest('.shot,#canvas')
    if (!box) return
    const ref = box.id === 'canvas' ? album[idx].ref : box.dataset.ref
    box.classList.add('unavailable')
    box.innerHTML =
      '<span>Voorbeeld niet beschikbaar. ' +
      (box.id === 'canvas' ? 'Open de bron via de link hieronder.' : 'Open de bron ↗') +
      '</span>'
    if (box.id !== 'canvas' && S[ref]?.url) {
      const a = document.createElement('a')
      a.href = S[ref].url
      a.target = '_blank'
      a.rel = 'noopener'
      a.className = box.className
      a.innerHTML = box.innerHTML
      box.replaceWith(a)
    }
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
    .join('　')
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
  const item = String(key).startsWith('@') ? { ref: key.slice(1) } : C[chosen].uses[Number(key)]
  if (!item || !S[item.ref].img) return
  album = (
    String(key).startsWith('@')
      ? collection
      : section === 'foto' || section === 'materiaal'
        ? selection()
        : C[chosen].uses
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
    '<div class="row">' +
    (s.img ? shot(u, key, true) : '') +
    '<div><div class="kind">' +
    esc(
      uniq([s.code, s.kind, originLabel(u.origin || s.origin), u.role, s.date].filter(Boolean)).join(
        ' · ',
      ),
    ) +
    '</div><h3>' +
    esc(sourceTitle(s)) +
    '</h3>' +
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
  C[chosen].uses.filter(
    (u) =>
      (section === 'foto' ? isPhoto(u) : !isPhoto(u)) &&
      (!activeGroup || activeGroup === (section === 'foto' ? u.origin : S[u.ref].kind)),
  )
function material() {
  const d = C[chosen],
    photo = section === 'foto',
    arr = d.uses.filter((u) => photo === isPhoto(u)),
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
function renderCard() {
  const d = C[chosen],
    base = '',
    uses = d.uses,
    imgs = uses.map((u, i) => (S[u.ref].img ? i : -1)).filter((i) => i >= 0)
  const index = Number(section) - 1
  const num = publicSite ? uses.findIndex((u) => u.slot === index + 1) : index,
    tab = section && isNaN(index) ? section : ''
  let first = imgs.includes(num)
    ? num
    : (imgs.find(
        (i) =>
          isPhoto(uses[i]) &&
          uses[i].origin === 'Nijmegen' &&
          ['Binnenfoto', 'Route', 'Deel in beeld'].includes(uses[i].role),
      ) ?? imgs[0])
  if (
    imgs.length &&
    !d.outside &&
    !imgs.includes(num) &&
    isPhoto(uses[first]) &&
    uses[first].origin !== 'Nijmegen'
  )
    first = imgs.find((i) => uses[i].origin === 'Nijmegen') ?? first
  const second =
    imgs.find(
      (i) => i !== first && uses[i].ref !== uses[first].ref && (d.outside || !isPhoto(uses[i])),
    ) ?? imgs.find((i) => i !== first)
  const mediaCount = uses.filter(isPhoto).length
  const tabs = [
    ['', 'Overzicht'],
    ['foto', 'Foto’s', mediaCount],
    ['materiaal', 'Andere bronnen', uses.length - mediaCount],
    ['vergelijk', 'Vergelijk beelden', imgs.length > 1 ? null : 0],
  ]
  const valid = tabs.filter(([, t, n]) => n !== 0)
  const currentTab = valid.some(([key]) => key === tab) ? tab : ''
  let content = ''
  if (currentTab === 'foto' || currentTab === 'materiaal')
    content = '<div id="mediaList">' + material() + '</div>'
  else if (currentTab === 'vergelijk')
    content =
      '<div class="duo"><figure id="a">' +
      figure('a', first) +
      '</figure><figure id="b">' +
      figure('b', second) +
      '</figure></div>'
  else {
    const focus =
      chosen === 'NOORD'
        ? '<div class="tags chips">' +
          [
            ['PG21977', 'Opschrift'],
            ['GL230321', 'Rood dak'],
            ['PG20754', 'Ligging'],
            ['PG21990', 'Advertentie'],
          ]
            .map(([nr, t]) => '<a href="' + ('#bronnen/' + nr) + '">' + t + '</a>')
            .join('') +
          '<a href="#NOORD/materiaal">Bouwvergunningen</a></div>'
        : ''
    const short = summary({ ...d, summary: d.summary.slice(0, 4) }, base)
    const selectedSource =
      publicSite && uses[num] && !imgs.includes(num) ? sourceRow(uses[num], num) : ''
    const guide = d.guide
      ? '<div class="links chips">' + docLink(d.guide, D[d.guide].title + ' →') + '</div>'
      : ''
    content =
      guide +
      focus +
      selectedSource +
      '<div class="' +
      (imgs.length ? 'columns' : '') +
      '"><div class="facts">' +
      short +
      '</div>' +
      (imgs.length ? '<figure id="a">' + figure('a', first) + '</figure>' : '') +
      '</div>'
    if (d.summary.length > 4)
      content += '<div class="facts">' + summary({ ...d, summary: d.summary.slice(4) }, base) + '</div>'
    if (!imgs.length && uses.length && !selectedSource)
      content += block('Uit het bronnenregister', sourceRow(uses[0], 0))
    content +=
      block('Verder lezen', d.links ? '<div class="prose">' + inline(d.links, base) + '</div>' : '') +
      block('Toelichting', details(d))
  }
  const related = d.related.filter((k) => isFront(k) !== isFront(chosen)),
    same = d.related.filter((k) => isFront(k) === isFront(chosen))
  const taglist = (ks) =>
    ks.length ? '<div class="tags">' + ks.map((k) => keyLink(k)).join('') + '</div>' : ''
  const rel =
    (currentTab === '' && related.length <= 3
      ? ''
      : block(
          isFront(chosen) ? 'Bijbehorende binnenruimtes' : 'Bijbehorende bijgebouwen',
          taglist(related),
        )) + block('Bekijk ook', taglist(same))
  $('card').innerHTML =
    '<div class="head"><div><div class="crumbs">' +
    esc(chosen) +
    '　/　' +
    esc(d.group) +
    '<span>' +
    esc(phaseNames[d.phase] || d.phase) +
    '</span>' +
    roomLevels(chosen) +
    '</div><h1 tabindex="-1">' +
    esc(d.title) +
    '</h1><p class="status">' +
    (has(facts, chosen) ? '<i class="dot ' + d.grades.recon + '"></i>' : '') +
    esc(cardStatus(d)) +
    '</p></div><div class="links"><button id="mapup" class="plain">Terug naar de kaart ↑</button>' +
    '<button id="share" class="primary">Kopieer link</button>' +
    '</div></div><textarea hidden readonly id="copytext" aria-label="Tekst om te kopiëren"></textarea>' +
    '<nav class="tabs" aria-label="Beschrijving, foto’s en bronnen">' +
    valid
      .map(
        ([key, t, n]) =>
          '<a href="#' +
          chosen +
          (key ? '/' + key : '') +
          '" ' +
          (key === currentTab ? 'aria-current="page"' : '') +
          '>' +
          t +
          (n ? ' <span>' + n + '</span>' : '') +
          '</a>',
      )
      .join('') +
    '</nav>' +
    (currentTab === '' && related.length && related.length <= 3
      ? '<div class="links chips">' +
        related.map((k) => keyLink(k, 'Naar ' + C[k].title + ' →')).join('') +
        '</div>'
      : '') +
    content +
    rel +
    '<div class="section links">' +
    '<a href="#bronnen/' +
    encodeURIComponent(chosen) +
    '">Alle bronnen voor deze plek</a><button class="plain" id="toMap">Terug naar de kaart ↑</button></div>'
  $('mapup').onclick = $('toMap').onclick = () => {
    unfold(true)
    window.scrollTo(0, 0)
  }
  if ($('share'))
    $('share').onclick = async () => {
      const text =
        location.href.split('#')[0] + '#' + chosen + (section ? '/' + encodeURIComponent(section) : '')
      await shareLink(location.hash.startsWith('#niveau/') ? location.href : text)
    }
}
$('card').onchange = (e) => {
  const el = e.target,
    slot = el.dataset.slot
  if (!slot) return
  const i = Number(el.value)
  $(slot).innerHTML = figure(slot, i)
  $(slot).querySelector('select').focus({ preventScroll: true })
  if (section !== 'vergelijk') {
    section = String(C[chosen].uses[i].slot || i + 1)
    history.replaceState(null, '', '#' + chosen + '/' + section)
  }
}
$('card').onclick = (e) => {
  const b = e.target.closest('[data-group-filter]')
  if (b) {
    activeGroup = b.dataset.groupFilter
    $('mediaList').innerHTML = material()
    $('mediaList').querySelector('[aria-current]')?.focus({ preventScroll: true })
  }
}

let toast
function msg(t) {
  $('message').textContent = t
  $('message').hidden = false
  clearTimeout(toast)
  toast = setTimeout(() => ($('message').hidden = true), 3200)
}
const canonical = codes.filter((k) => !k.includes('~'))
const exactSrc = (q) => q && canonical.find((k) => norm(k) === q)
function sourcesMatching(q) {
  const precise = exactSrc(q)
  if (precise) return [precise]
  return canonical.filter((k) => match(srcText[k], q))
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
    part = keys.find((k) => norm(k) === q),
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
const docKinds = ['Brononderzoek', 'Kamerhoofdstukken', 'Werkwijze']
docKinds.unshift('Tram en trein')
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
function library() {
  const q = norm($('dq').value),
    g = $('dg').value
  $('documents').innerHTML =
    docKinds
      .filter((t) => !g || t === g)
      .map((group) => {
        const found = papers.filter((k) => D[k].group === group && match(docText[k], q))
        if (!found.length) return ''
        return (
          '<h2>' +
          esc(docLabel(group)) +
          '</h2><div class="grid">' +
          found
            .map((k) => {
              const title = D[k].title,
                card = null
              return (
                '<a class="docitem" ' +
                (k.endsWith('.csv')
                  ? 'download href="' + esc(k) + '"'
                  : 'href="' + (card ? '#' + card + '/notitie' : esc(docurl(k))) + '"') +
                '>' +
                esc(title) +
                (card ? ' · ' + esc(C[card].title) : '') +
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
  const table = k.endsWith('.csv')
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
  const guide = $('mapHelp').getAttribute('href') === docurl(k)
  const mapTarget = guide
    ? levelPath(floor, view.value, !browsing && shown.has(chosen) ? chosen : '')
    : $('tabMap').getAttribute('href')
  $('reader').innerHTML =
    '<div class="links"><a href="#onderzoek">← Onderzoek</a>' +
    (d.tab
      ? keyLink('GTN', 'Tramhuisje') + keyLink('MBS', 'Wachtlokaal')
      : guide || browsing
        ? '<a href="' + esc(mapTarget) + '">Terug naar de kaart</a>'
        : keyLink(chosen, 'Terug naar ' + C[chosen].title)) +
    (publicSite ? '' : ext(u, 'Afzonderlijk openen')) +
    '</div><h1>' +
    esc(d.title) +
    '</h1>' +
    railTabs +
    (d.body
      ? '<div class="reading">' + prose(d.body.replace(/^# [^\n]+\n/, ''), k, anchor) + '</div>'
      : table
        ? '<p>' + ext(k, 'Gegevensbestand') + '</p>'
        : '<iframe title="' + esc(d.title) + '" src="' + esc(u) + '"></iframe>')
  if (anchor && d.body) {
    const el = [...$('reader').querySelectorAll('[id]')].find(
      (e) => e.id === anchor || e.id.startsWith(anchor + '-'),
    )
    if (el) el.scrollIntoView()
  }
}
function results() {
  const q = norm($('q').value)
  const found = q ? byTerm(q, allText) : ['B1-04', 'NOORD', 'D1', 'D2', 'D3', 'C4-06']
  const docs = q
    ? papers
        .filter((u) => match(docText[u], q))
        .sort((a, b) => Number(norm(D[b].title).includes(q)) - Number(norm(D[a].title).includes(q)))
    : []
  const src = q ? sourcesMatching(q) : []
  const many = (label, arr, markup, fn) =>
    arr.length
      ? '<h3>' +
        label +
        ' · ' +
        arr.length +
        '</h3>' +
        arr.slice(0, 7).map(markup).join('') +
        (arr.length > 7
          ? '<button class="plain" data-all="' +
            fn +
            '">Bekijk alle ' +
            arr.length +
            ' resultaten →</button>'
          : '')
      : ''
  const a = many(
    q ? 'Ruimtes en gebouwen' : 'Snel naar',
    found,
    (k) =>
      '<a href="#' +
      k +
      '">' +
      esc(C[k].title) +
      '<small>' +
      k +
      ' · ' +
      esc(C[k].group) +
      '</small></a>',
    'maps',
  )
  const b = many(
    'Bronnen',
    src,
    (k) =>
      '<a href="#bronnen/' +
      encodeURIComponent(k) +
      '">' +
      esc(S[k].title) +
      '<small>' +
      esc(S[k].code + ' · ' + S[k].kind + ' · ' + originLabel(S[k].origin)) +
      '</small></a>',
    'source',
  )
  $('results').innerHTML =
    (exactSrc(q) ? b + a : a + b) +
      many(
        'Onderzoek',
        docs,
        (u) =>
          '<a href="' +
          esc(docurl(u)) +
          '">' +
          esc(D[u].title) +
          '<small>' +
          esc(docLabel(D[u].group)) +
          '</small></a>',
        'docs',
      ) || '<p>Geen resultaten. Probeer een andere spelling of een bronnummer.</p>'
}
$('searchBtn').onclick = () => {
  $('find').showModal()
  $('q').value = ''
  results()
  $('q').focus()
}
$('q').oninput = results
$('find').onkeydown = (e) => {
  if (e.key === 'Enter' && e.target === $('q')) {
    $('results').querySelector('a')?.click()
    return
  }
  if (!['ArrowDown', 'ArrowUp'].includes(e.key)) return
  e.preventDefault()
  const rows = [$('q'), ...$('results').querySelectorAll('a,button')]
  rows[(rows.indexOf(e.target) + (e.key === 'ArrowDown' ? 1 : -1) + rows.length) % rows.length].focus()
}
$('results').onclick = (e) => {
  const bucket = e.target.dataset.all
  if (!bucket) return
  const q = $('q').value
  $('find').close()
  if (bucket === 'maps') {
    const k = byTerm(norm(q), allText)[0]
    resetSide()
    $('narrow').value = q
    sidebar()
    location.hash = k
  } else if (bucket === 'source') {
    clearCatalog(q)
    location.hash = 'bronnen/' + encodeURIComponent(q)
  } else {
    $('dq').value = q
    $('dg').value = ''
    library()
    location.hash = 'onderzoek'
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
    if (a.id === 'tabMap' && current === 'atlas') {
      e.preventDefault()
      unfold(true)
      window.scrollTo(0, 0)
      return
    }
    const dlg = a.closest('dialog')
    if (dlg) dlg.close()
    if (location.hash === a.getAttribute('href')) {
      e.preventDefault()
      route()
    }
  }
})
function route() {
  if (!originalViews) initLevels()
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
  const type =
    k === 'bronnen' ? 'catalog' : k === 'onderzoek' ? 'library' : k === 'lees' ? 'reader' : 'atlas'
  const old = current
  current = type
  for (const name of ['atlas', 'catalog', 'library', 'reader']) $(name).hidden = name !== type
  if (type !== 'reader') $('reader').replaceChildren()
  for (const [x, p] of [
    ['tabMap', 'atlas'],
    ['tabSources', 'catalog'],
    ['tabDocs', type === 'reader' ? 'reader' : 'library'],
  ]) {
    if (type === p) $(x).setAttribute('aria-current', 'page')
    else $(x).removeAttribute('aria-current')
  }
  if ($('tabRail')) {
    if (type === 'reader' && D[part]?.tab) {
      $('tabDocs').removeAttribute('aria-current')
      $('tabRail').setAttribute('aria-current', 'page')
    } else $('tabRail').removeAttribute('aria-current')
  }
  if (type !== 'atlas') {
    window.scrollTo(0, 0)
    if (type === 'catalog') {
      if (part) clearCatalog(part)
      else catalog(sourcePage)
    }
    if (type === 'library') library()
    if (type === 'reader') reader(part, extra)
    document.title =
      (type === 'reader' ? D[part]?.title : type === 'library' ? 'Onderzoek' : 'Foto’s en bronnen') +
      ' · Station Nijmegen'
    return
  }
  if (k === 'niveau' && has(floors, part)) {
    openFloor(part, extra, parts[3])
    return
  }
  browsing = false
  k = (k || 'B1-04').toUpperCase()
  if (!has(C, k)) {
    msg('Onbekende kaart. De hal is geopend.')
    k = 'B1-04'
    part = ''
  }
  const change = chosen !== k
  chosen = k
  section = part
  activeGroup = ''
  $('tabMap').href = '#' + chosen
  document.title = chosen + ' · ' + C[k].title + ' · Station Nijmegen'
  const possible = levelsFor(k)
  if (onLevel() && !possible.includes(floor))
    setFloor(possible[0] || 'overzicht', isFront(k) ? frontView(k) : '')
  else if (!onLevel() && !shown.has(k) && possible.length && possible[0] !== 'begane-grond')
    setFloor(possible[0])
  if (!filtered.includes(chosen)) resetSide()
  if (isFront(k) && !shown.has(k)) view.value = frontView(k)
  if (!onLevel() && !isFront(k) && !dirs.includes(view.value))
    view.value = has(facts, k) ? viewsFor(k)[0] : 'all'
  if ($('mapbody').hidden && change) unfold(true)

  layout(true)
  sidebar(true)
  renderCard()
  if (part || old === 'atlas' || (old && change) || (location.hash && change)) $('card').scrollIntoView()
  else window.scrollTo(0, 0)
}
view.options[0].text = 'Station en plein'
if (typeof navigator !== 'undefined' && !/Mac|iPhone|iPad/.test(navigator.platform))
  $('searchBtn').querySelector('kbd').textContent = 'Ctrl K'
window.addEventListener('hashchange', () => {
  document.querySelectorAll('dialog[open]').forEach((x) => x.close())
  route()
})
route()
