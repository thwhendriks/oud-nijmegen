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
const element = () => ({
  value: '',
  options: [{}],
  add() {},
  replaceChildren() {},
  append() {},
  appendChild() {},
  setAttribute() {},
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
this.app={C,S,D,entries,canonical,has,prose,byTerm,allText,sourcesMatching,norm,publicSite,floors,levelsFor,
 rooms(level,detail){
   view.value=detail
   view.selectedIndex=0
   mode.value='recon'
   return [...render(level,'')]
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
for (const [level, meta] of Object.entries(floors)) {
  if (!meta.views) continue
  for (const k of meta.sources) assert.ok(has(S, k), k)
  for (const k of meta.extra || []) assert.ok(has(C, k), k)
  const found = new Set()
  for (const detail of Object.keys(meta.views)) {
    if (detail === 'plein') continue
    const ids = rooms(level, detail)
    assert.ok(ids.length, detail)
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
assert.ok(!rooms('begane-grond', 'all').includes('C4-04'))
assert.ok(rooms('ondergronds', 'tunnels').includes('C4-04'))
assert.equal(rooms('torens', 'torenplan').length, 12)
assert.deepEqual([...levelsFor('B1-06')], ['begane-grond'])
assert.deepEqual([...levelsFor('C4-03')], ['begane-grond', 'ondergronds'])

function links(markup) {
  assert.doesNotMatch(markup, /undefined|<iframe|Kopieer voor agent|href=""/)
  for (const [, url] of markup.matchAll(/(?:href|src)="([^"]*)"/g)) {
    if (url.startsWith('https://')) {
      const u = new URL(url)
      assert.ok(u.hostname && !u.username && !u.password)
      continue
    }
    assert.ok(url.startsWith('#'), url)
    const [page, part, detail, id] = url.slice(1).split('/').map(decodeURIComponent)
    if (page === 'lees') assert.ok(has(D, part), url)
    else if (page === 'niveau') {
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
  assert.match(src.url, /^https:\/\//)
  if (src.img)
    assert.ok(
      [
        'commons.wikimedia.org',
        'studiezaal.nijmegen.nl',
        'collectie.spoorwegmuseum.nl',
        'images.memorix.nl',
        'preserve2.archieven.nl',
      ].includes(new URL(src.img).hostname),
    )
  for (const id of src.cards) assert.ok(has(C, id))
}
assert.equal(sourcesMatching(norm('F86868')).length, 1)
assert.ok(byTerm('F86868', allText).includes('NOORD'))
assert.ok(byTerm('F86868', allText).includes('X-06'))
assert.match(render('NOORD', '15'), /Het rode dak/)
assert.match(render('B1-04', 'foto'), /F65730/)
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
