// Voor de openbare stationswiki. Draai met Node, zonder netwerk of extra pakketten.
import { readFileSync, readdirSync } from 'node:fs'
import { runInNewContext } from 'node:vm'
import assert from 'node:assert/strict'

const root = new URL('./', import.meta.url)
const read = (file) => readFileSync(new URL(file, root), 'utf8')
const files = readdirSync(root)
const scripts = [...read('index.html').matchAll(/<script src="([^"]+)"/g)].map((m) => m[1])
assert.deepEqual(scripts, ['register.js', 'kaart.js', 'wiki.js'])
assert.deepEqual(
  files.filter((f) => !['index.html', 'wiki.css', 'controle.mjs', 'README.md', ...scripts].includes(f)),
  [],
)
for (const file of ['index.html', 'wiki.css', ...scripts]) {
  assert.doesNotMatch(
    read(file),
    /\/Users\/|file:\/\/|127\.0\.0\.1|localhost:|AGENTS\.md|Werkkaarten\/|Werknotities\/|\.toml\b|station-proef-|data:image\/(?:jpeg|png|webp)|(?:ghp_|github_pat_)[a-zA-Z0-9_]+/i,
  )
}

const elements = {}
let frame
const paths = new Map()
const element = () => ({
  value: '',
  options: [{}],
  add() {},
  replaceChildren() {},
  append() {},
  appendChild() {},
  setAttribute(key, value) {
    if (key === 'transform' || key === 'd') this[key] = value
    if (key === 'data-station') frame = this.transform
    if (key === 'data-room' && this.d) paths.set(value, this.d)
  },
  getBoundingClientRect() {
    return { width: 920 }
  },
  addEventListener() {},
})
const env = {
  URL,
  location: { href: root.href },
  window: { addEventListener() {} },
  document: {
    createElementNS: element,
    getElementById(id) {
      return (elements[id] ??= element())
    },
    addEventListener() {},
  },
  Option: function (text, value) {
    return { text, value }
  },
}
const code = scripts.map(read).join('\n')
assert.ok(code.trim().endsWith('route()'))
runInNewContext(
  code.slice(0, code.lastIndexOf('route()')) +
    `
this.app={C,S,D,entries,canonical,has,prose,byTerm,allText,sourcesMatching,norm,publicSite,floors,levelsFor,isLayer,
 rooms(level,detail){
   view.value=detail
   view.selectedIndex=0
   mode.value='recon'
   return [...render(level,'',isLayer(level,detail))]
 },
 render(id,tab){
   chosen=id
   section=tab
   renderCard()
   return $('card').innerHTML
 }}
`,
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
  render,
} = env.app
assert.ok(publicSite)
assert.equal(entries.length, 215)
assert.equal(entries.filter((d) => d.grades.recon === 'r').length, 24)
assert.equal(entries.filter((d) => d.grades.extra === 'r').length, 4)
const { floors, levelsFor, rooms } = env.app
const mapped = new Set()
const layers = new Set()
rooms('overzicht', 'all')
const baseFrame = frame
assert.match(baseFrame, /^translate\(.+\) scale\(.+\)$/)
const ground = new Map(paths)
for (const [level, meta] of Object.entries(floors)) {
  if (!meta.views) continue
  for (const k of meta.sources) assert.ok(has(S, k), k)
  for (const k of meta.extra || []) assert.ok(has(C, k), k)
  const found = new Set()
  for (const detail of Object.keys(meta.views)) {
    if (detail === 'plein') continue
    frame = undefined
    paths.clear()
    const ids = rooms(level, detail)
    assert.ok(ids.length, detail)
    if (env.app.isLayer(level, detail)) {
      assert.equal(frame, baseFrame, 'Verschoven kaart bij ' + level + '/' + detail)
      for (const id of ids) layers.add(id)
      if (level === 'torens') assert.equal(ids.length, 3)
      if (level === 'ondergronds') {
        for (const id of ['B3-04', 'B3-06', 'D2-19', 'D3-09', 'C4-03', 'C4-06', 'C5-01', 'C5-06']) {
          assert.ok(ground.has(id), id)
          assert.equal(paths.get(id), ground.get(id), 'Verschoven opgang ' + id)
        }
      }
    }
    for (const id of ids) {
      assert.ok(levelsFor(id).includes(level), id + ' op ' + level)
      found.add(id)
      mapped.add(id)
    }
  }
  for (const d of entries.filter((d) => d.grades.recon && levelsFor(d.id).includes(level))) {
    assert.ok(found.has(d.id), d.id + ' ontbreekt op ' + level)
  }
}
assert.equal(mapped.size, 156)
assert.deepEqual(layers, mapped)
assert.ok(!rooms('begane-grond', 'all').includes('C4-04'))
assert.ok(rooms('ondergronds', 'tunnels').includes('C4-04'))
assert.equal(rooms('torens', 'torenplan').length, 12)
assert.deepEqual([...levelsFor('B1-06')], ['begane-grond'])
assert.deepEqual([...levelsFor('C4-03')], ['begane-grond', 'ondergronds'])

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
    if (page === 'lees') {
      assert.ok(has(D, part), url)
      if (part === 'tramfotos' && detail?.startsWith('paar-')) {
        const ids = detail.slice(5).split('-')
        assert.equal(ids.length, 2, url)
        assert.ok(ids.every((k) => D[part].album.includes(k)), url)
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
    links(render(d.id, tab))
    count++
  }
}
for (const [k, d] of Object.entries(D)) links(prose(d.body, k))
for (const src of Object.values(S)) {
  assert.ok(src.url.startsWith('https://') || boek.test(src.url), src.code)
  if (src.paper) assert.ok(D[src.paper].tab)
  if (src.audio) assert.ok(src.audio.startsWith('https://upload.wikimedia.org/') && !src.img)
  if (src.img)
    assert.ok(
      [
        'commons.wikimedia.org',
        'studiezaal.nijmegen.nl',
        'collectie.spoorwegmuseum.nl',
        'images.memorix.nl',
        'preserve2.archieven.nl',
        'zoeken.nvbs.com',
        'rtm-ouddorp.nl',
        'www.maas-buurtspoorweg.nl',
      ].includes(new URL(src.img).hostname),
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
const selected = (anchor) => [...pair(anchor).matchAll(/<option value="([^"]+)" selected/g)].map((m) => m[1])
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
assert.doesNotMatch(pair(), /<img [^>]+src="https:\/\/(?:nvbs\.com|www\.noviomagus\.nl|www\.gemeentetramnijmegen\.nl)\//)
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
// Bezoekers moeten de kaartmodi in de uitleg kunnen terugvinden.
const markup = read('index.html')
const help = markup.match(/id="mapHelp" href="#lees\/([^"]+)"/)[1]
const modes = markup.match(/<select id="mode"[^>]*>([\s\S]*?)<\/select>/)[1]
assert.equal([...modes.matchAll(/<option /g)].length, 4)
for (const [, title] of modes.matchAll(/<option [^>]+>([^<]+)<\/option>/g)) {
  assert.ok(D[help].body.includes('**' + title + '**'), title + ' ontbreekt in de kaartuitleg')
}
assert.match(render('B1-05', 'foto'), /Andere stations/)
assert.match(render('B1-05', 'materiaal'), /Andere bronnen/)
assert.match(render('B1-05', ''), /Mogelijke reconstructie/)
console.log(
  entries.length,
  'kaarten,',
  canonical.length,
  'broncodes,',
  Object.keys(D).length,
  'hoofdstukken en',
  count,
  'kaartweergaven gecontroleerd.',
)
