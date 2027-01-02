// Controleer de webeditie met Node, zonder internet, browser of extra pakketten.
import { readFileSync, readdirSync } from 'node:fs'
import { runInNewContext, Script } from 'node:vm'
import { createHash } from 'node:crypto'
import assert from 'node:assert/strict'
const root = new URL('./', import.meta.url)
const read = (file) => readFileSync(new URL(file, root), 'utf8')
const markup = read('index.html')
const assets = [...markup.matchAll(/(?:src|href)="([\w.]+)\?v=([0-9a-f]{12})"/g)]
assert.deepEqual(
  assets.map((m) => m[1]),
  ['wiki.css', 'register.js', 'kaart.js', 'wiki.js'],
)
const files = ['index.html', ...assets.map((m) => m[1])]
assert.deepEqual(
  readdirSync(root)
    .filter((f) => !['controle.mjs', 'README.md'].includes(f))
    .sort(),
  files.sort(),
)
for (const [, file, hash] of assets) {
  assert.equal(createHash('sha256').update(read(file)).digest('hex').slice(0, 12), hash, file)
  if (file.endsWith('.js')) new Script(read(file), { filename: file })
}
for (const file of files) {
  assert.doesNotMatch(
    read(file),
    /\/Users\/|file:\/\/|127\.0\.0\.1|localhost:|AGENTS\.md|Werkkaarten\/|Werknotities\/|\.toml\b|station-proef-|data:image\/(?:jpeg|png|webp)|(?:ghp_|github_pat_)[a-zA-Z0-9_]+|Station-(?:interieur|bijgebouwen|wiki)\/|Kopieer werkinstructies/i,
  )
}
const env = {
  Path2D: class {
    rect() {}
    moveTo() {}
    lineTo() {}
    closePath() {}
    arcTo() {}
    arc() {}
    addPath() {}
  },
  requestAnimationFrame() {},
  document: {
    getElementById() {
      return { replaceChildren() {}, addEventListener() {} }
    },
    addEventListener() {},
  },
  Option: function (t, v) {
    return { text: t, value: v }
  },
}
// Voer de echte functies voor kaartgegevens, paginainhoud en zoeken uit.
// De browser bedient de maquette en de navigatie in een afzonderlijke proef.
const code = read('wiki.js')
const deel = (start, end) => {
  const i = code.indexOf(start),
    j = code.indexOf(end, i + 1)
  assert.ok(i >= 0 && j > i, start)
  return code.slice(i, j)
}
runInNewContext(
  [
    read('register.js'),
    read('kaart.js'),
    deel("'use strict'", 'const K = (() =>'),
    deel('const emblemen =', 'const Gebouwdelen ='),
    deel('Object.assign(emblemen', 'const Lezer ='),
    `
this.app={C,S,D,entries,canonical,has,prose,byTerm,allText,sourcesMatching,norm,publicSite,floors,levelsFor,
 atlas:atlasData(Reiskaart.indeling(Reiskaart.ruimten)),versie:Reiskaart.versie,
 render(id,tab){
  chosen=id
  section=tab
  const d=C[id]
  const n=d.uses.findIndex(u=>u.slot===Number(tab))
  const beelden=Plek.beelden(d)
  const i=beelden.includes(n)?n:beelden[0],j=beelden.find(v=>v!==i)
  if(tab==='foto'||tab==='materiaal')return material()
  if(tab==='vergelijk'&&j!==undefined)return vergelijk(d,i,j,-1,0)
  return Plek.kern(d,'')+verhaal(d,i,j,n,d.guide?docLink(d.guide):'','')
 },
 beeld(id){
  const d=C[id],lijst=Plek.beelden(d)
  return lijst.map(i=>[i,roomLink(d,i),Plek.foto(d,i)])
 }}
`,
  ].join('\n'),
  env,
)
const {
  C,
  S,
  D,
  entries,
  canonical,
  has,
  prose,
  byTerm,
  allText,
  sourcesMatching,
  norm,
  publicSite,
  floors,
  levelsFor,
  atlas,
  render,
  beeld,
} = env.app
assert.ok(publicSite)
assert.equal(entries.length, 215)
assert.equal(new Set(entries.map((d) => d.group)).size, 23)
// Bouw de startpagina ook zonder browser, met en zonder bezoekgeschiedenis.
assert.match(markup, /id="tabStart" href="#start"/)
const mobiel = markup.match(/<nav id="phoneNav"[^>]*>([\s\S]+?)<\/nav>/)[1]
assert.deepEqual(
  [...mobiel.matchAll(/data-tab="(\w+)"/g)].map((m) => m[1]),
  ['tabStart', 'tabRooms', 'tabPlan', 'tabSources', 'tabDocs'],
)
const scherm = new Map()
env.document.getElementById = (id) => {
  if (!scherm.has(id)) scherm.set(id, { addEventListener() {}, querySelector: () => ({}) })
  return scherm.get(id)
}
env.Gebouwdelen = { delen: new Set(entries.map((d) => d.group)) }
env.Finesse = { recente: () => [] }
runInNewContext(deel('const Startpagina =', '// Navigatie en bediening') + '\nStartpagina.open()', env)
const voorblad = scherm.get('start').innerHTML
for (const doel of [
  'kaart',
  'ruimtes',
  'bronnen',
  'onderzoek',
  'lees/tram-en-trein',
  'bronnen/F45955',
  'GTN',
  'B1-04',
  'C5-01',
]) {
  assert.ok(voorblad.includes('href="#' + doel + '"'), doel)
}
for (const ref of ['F45955', 'F65730', 'F32804', 'F58063']) {
  const url = ref === 'F45955' ? S[ref].fullImage : S[ref].img
  assert.ok(url && voorblad.includes(url.replaceAll('&', '&amp;')), ref)
}
assert.ok(scherm.get('hervat').hidden)
env.Finesse.recente = () => [
  ['maps', 'B1-04'],
  ['source', 'F45955'],
  ['docs', 'tram-en-trein'],
]
runInNewContext('Startpagina.open()', env)
assert.equal(scherm.get('hervat').hidden, false)
assert.equal(scherm.get('hervat').innerHTML.match(/<a href=/g).length, 3)
assert.equal(entries.filter((d) => d.grades.recon === 'r').length, 24)
assert.equal(entries.filter((d) => d.grades.extra === 'r').length, 4)
assert.equal(env.app.versie, 'minimap-31cfe1ba405c')
assert.equal(atlas.plek.size, 170)
assert.equal(atlas.all.size, 215)
assert.equal(atlas.torens.length, 4)
for (const laag of atlas.torens) assert.equal(laag.length, 3)
for (const meta of Object.values(floors)) {
  for (const k of meta.sources || []) assert.ok(has(S, k), k)
  for (const k of meta.extra || []) assert.ok(has(C, k), k)
}
const beoordeeld = entries.filter((d) => d.grades.recon)
assert.equal(beoordeeld.length, 156)
for (const d of beoordeeld) assert.ok(atlas.plek.has(d.id), d.id)
assert.deepEqual([...levelsFor('B1-06')], ['begane-grond'])
assert.deepEqual([...levelsFor('C4-03')], ['begane-grond', 'ondergronds'])
assert.equal(atlas.plek.get('C4-04').laag, -1)
let beelden = 0
for (const d of entries) {
  const rij = beeld(d.id)
  assert.equal(rij.length, d.uses.filter((u) => S[u.ref].img).length, d.id)
  assert.equal(d.uses[rij[0][0]].origin, 'Nijmegen', d.id)
  assert.equal(new Set(d.uses.map((u) => u.slot)).size, d.uses.length)
  for (const [n, url, html] of rij) {
    assert.equal(url.split('/')[0] + '/' + url.split('/')[1], '#' + d.id + '/' + d.uses[n].slot)
    assert.doesNotMatch(html, /NaN|undefined|<iframe|file:\/\//)
    assert.ok(html.includes('data-bron="' + d.uses[n].ref + '"'))
    beelden++
  }
}

// De uitgever biedt dit hoofdstuk uitsluitend via HTTP aan. Alleen een link, geen ingesloten bestand.
const boek =
  /^http:\/\/limburgseondernemersgeschiedenis\.nl\/wp-content\/uploads\/2017\/08\/(?:2_het_bedrijf_DEF1\.pdf#page=(2|3|12|14|15|18)|1_langs_de_lijn__DEF1\.pdf#page=32)$/
function links(markup) {
  assert.doesNotMatch(markup, /undefined|<iframe|Kopieer (?:instructies )?voor agent|href=""/)
  for (const [, attr, url] of markup.matchAll(/(href|src)="([^"]*)"/g)) {
    if (attr === 'href' && boek.test(url)) continue
    if (url.startsWith('https://')) {
      const u = new URL(url)
      assert.ok(u.hostname && !u.username && !u.password)
      continue
    }
    assert.ok(url.startsWith('#'), url)
    const [page, part, detail, id] = url.slice(1).split('/').map(decodeURIComponent)
    if (page === 'ruimtes') continue
    if (page === 'lees') {
      assert.ok(has(D, part), url)
      if (part === 'tramfotos' && detail?.startsWith('paar-')) {
        const ids = detail.slice(5).split('-')
        assert.equal(ids.length, 2, url)
        assert.ok(
          ids.every((k) => D[part].album.includes(k)),
          url,
        )
      } else if (detail) {
        const ids = [...prose(D[part].body, part).matchAll(/<h[23] id="([^"]+)"/g)]
        assert.ok(
          ids.some(([, key]) => key === detail || key.startsWith(detail + '-')),
          url,
        )
      }
    } else if (page === 'niveau') {
      assert.ok(has(floors, part) && (!detail || has(floors[part].views, detail)), url)
      if (id) assert.ok(has(C, id) && levelsFor(id).includes(part), url)
    } else if (page === 'bronnen') assert.ok(!part || has(C, part) || has(S, part), url)
    else if (page !== 'onderzoek') assert.ok(has(C, page), url)
  }
}
let count = 0
for (const d of entries) {
  assert.ok(d.id && d.title && d.uses.length && d.summary.length)
  assert.ok(!d.prompt && !d.note && !d.base && !d.md)
  assert.equal(byTerm(d.id, allText)[0], d.id)
  for (const k of d.related) assert.ok(has(C, k))
  for (const u of d.uses) {
    const src = S[u.ref]
    assert.ok(src.cards.includes(d.id))
    if (u.crop.length) {
      const [x, y, w, h] = u.crop
      assert.ok(
        src.img && x >= 0 && y >= 0 && w > 0 && h > 0 && x + w <= src.size[0] && y + h <= src.size[1],
      )
    }
  }
  for (const tab of ['', 'foto', 'materiaal', 'vergelijk']) {
    if (tab === 'vergelijk' && d.uses.filter((u) => S[u.ref].img).length < 2) continue
    links(render(d.id, tab))
    count++
  }
}
for (const [k, d] of Object.entries(D)) {
  if (d.rows)
    assert.equal(d.rows.length, D['tram-en-trein'].downloads[k].trimEnd().split(/\r?\n/).length)
  else links(prose(d.body, k))
}
for (const src of Object.values(S)) {
  assert.ok(src.url.startsWith('https://') || boek.test(src.url), src.code)
  if (src.paper) assert.ok(D[src.paper].tab)
  if (src.audio) assert.ok(src.audio.startsWith('https://upload.wikimedia.org/') && !src.img)
  for (const img of [src.img, src.fullImage].filter(Boolean))
    assert.ok(
      [
        'commons.wikimedia.org',
        'studiezaal.nijmegen.nl',
        'collectie.spoorwegmuseum.nl',
        'images.memorix.nl',
        'img.hetutrechtsarchief.nl',
        'service.archief.nl',
        'preserve2.archieven.nl',
        'zoeken.nvbs.com',
        'rtm-ouddorp.nl',
        'www.maas-buurtspoorweg.nl',
      ].includes(new URL(img).hostname),
    )
  for (const id of src.cards) assert.ok(has(C, id))
}
// De registers en de verwijzingen naar scans moeten ook buiten de lokale wiki werken.
const rail = Object.keys(D).filter((k) => D[k].tab)
assert.equal(rail.length, 9)
const album = D.tramfotos.album
assert.equal(album.length, 40)
assert.equal(new Set(album).size, album.length)
for (const k of album) {
  assert.equal(S[k].kind, 'Foto', k)
  assert.equal(S[k].credit, 'Publiek domein', k)
  assert.match(S[k].img, /^https:\/\/studiezaal\.nijmegen\.nl\/HttpHandler\/icoon\.ico\?icoon=\d+$/)
  assert.equal(S[k].fullImage, S[k].img.replace('?icoon=', '?file='), k)
}
const pair = (anchor) => prose(D.tramfotos.body, 'tramfotos', anchor)
const selected = (anchor) =>
  [...pair(anchor).matchAll(/<option value="([^"]+)" selected/g)].map((m) => m[1])
assert.equal((pair().match(/<select data-tram-photo/g) || []).length, 2)
assert.equal((pair().match(/<option value=/g) || []).length, album.length * 2)
for (const [k, item] of Object.entries(S)) {
  if (item.kind === 'Foto' && !item.img && item.more.startsWith('Bekijk bij de collectie')) {
    assert.ok(pair().includes('href="' + item.url + '"'), k)
  }
}
assert.deepEqual(selected(), ['F94081', 'F56450'])
assert.deepEqual(selected('paar-F56327-F94081'), ['F56327', 'F94081'])
assert.deepEqual(selected('paar-F56327-ONBEKEND'), selected())
assert.ok(pair('paar-F56327-F94081').includes(S.F56327.fullImage))
assert.doesNotMatch(
  pair(),
  /<img [^>]+src="https:\/\/(?:nvbs\.com|www\.noviomagus\.nl|www\.gemeentetramnijmegen\.nl)\//,
)
assert.equal(C.GTN.guide, 'stadstram')
assert.equal(C.MBS.guide, 'streektram')
assert.match(read('index.html'), /id="tabRail" href="#lees\/tram-en-trein"/)
const chapters = rail.map((k) => prose(D[k].body, k)).join('\n')
const tables = D['tram-en-trein'].downloads
assert.deepEqual(
  new Set([...chapters.matchAll(/data-csv="([^"]+)"/g)].map((m) => m[1])),
  new Set(Object.keys(tables)),
)
for (const [file, count] of Object.entries({
  'Bronnen.csv': 171,
  'Ritten.csv': 40,
  'MBS-diensten.csv': 57,
  'Tekeningen.csv': 56,
  'RTM-bladen.csv': 22,
})) {
  assert.equal(tables[file].trimEnd().split(/\r?\n/).length, count + 1, file)
}
assert.doesNotMatch(tables['Bronnen.csv'], /;bestand;/)
assert.doesNotMatch(
  chapters.replace(
    /https:\/\/github\.com\/thwhendriks\/oud-nijmegen\/blob\/main\/gebouwen\/G0228_station\/boom\/E_omgeving\/E4_tram\/E4\.[14]_\w+\.md/g,
    '',
  ) + JSON.stringify(tables),
  /Vervoer\/|\.md\b|\binventaris\/\w+\.pdf|[\w.-]+@[\w.-]+\.[a-z]+/i,
)
assert.equal(Object.values(S).filter((s) => s.paper).length, 171)
assert.equal((chapters.match(/<audio /g) || []).length, 4)
for (const [, url] of chapters.matchAll(/class="listen" href="([^"]+)#t=\d+"/g)) {
  assert.ok(Object.values(S).some((s) => s.audio === url))
}
assert.match(chapters, /#t=388/)
assert.match(chapters, /pdf via HTTP/)
const start = prose(D['tram-en-trein'].body, 'tram-en-trein')
const list = start.split('id="alle-registers-downloaden"')[1]
assert.ok(list, 'Downloadlijst ontbreekt op de overzichtspagina')
assert.deepEqual(
  [...list.matchAll(/<button [^>]*data-csv="([^"]+)"/g)].map((m) => m[1]).sort(),
  Object.keys(tables).sort(),
)
for (const k of rail) {
  for (const [, target] of D[k].body.matchAll(/\]\(([^)]+)\)/g)) {
    assert.ok(target.startsWith('#') || target.startsWith('https://') || boek.test(target), target)
  }
}
assert.ok(sourcesMatching(norm('BMAT1128-703')).includes('BMAT1128-703'))
assert.equal(Object.values(S).filter((s) => s.img.includes('zoeken.nvbs.com/')).length, 12)
assert.match(prose(D.bouwtekeningen.body, 'bouwtekeningen'), /#page=34[^>]*>1\.05\.104-1/)
assert.equal(sourcesMatching(norm('F86868')).length, 1)
assert.ok(byTerm('F86868', allText).includes('NOORD'))
assert.ok(byTerm('F86868', allText).includes('X-06'))
assert.match(render('NOORD', '15'), /Het rode dak/)
assert.match(render('B1-04', 'foto'), /F65730/)
assert.match(render('B1-05', 'foto'), /Andere stations/)
assert.match(render('B1-05', 'materiaal'), /Alle soorten/)
assert.match(render('B1-05', ''), /Mogelijke reconstructie/)
assert.match(render('C5-01', ''), /F58063/)
assert.match(render('C5-01', '4'), /3217/)
assert.match(markup, /#lees\/leeswijzer/)
for (const laag of [
  'Alleen station Nijmegen',
  'Nijmegen en andere stations',
  'Beschikbare foto’s',
  'Andere gebouwen',
])
  assert.ok(D.leeswijzer.body.includes('**' + laag + '**'))
console.log(
  entries.length,
  'dossiers,',
  canonical.length,
  'broncodes,',
  Object.keys(D).length,
  'hoofdstukken en tabellen,',
  beelden,
  'beelden en',
  count,
  'weergaven gecontroleerd.',
)
