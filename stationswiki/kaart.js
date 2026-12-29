// Geometrie uit de reconstructieplattegrond. Maten zijn schematisch.
function teken() {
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
  const ns = 'http://www.w3.org/2000/svg'
  function el(parent, tag, attrs = {}, text) {
    const e = document.createElementNS(ns, tag)
    for (const [key, val] of Object.entries(attrs)) e.setAttribute(key, val)
    if (text !== undefined) e.textContent = text
    parent.appendChild(e)
    return e
  }
  let visible = new Set(),
    serial = 0
  function render(level = 'overzicht', mark = chosen, aligned = false) {
    const w = Math.round(sheet.getBoundingClientRect().width) || 680
    visible = new Set()
    serial = 0
    sheet.replaceChildren()
    const compact = w < 540,
      mid = w < 665
    function plate(x1, x2, yt, yb, above = 30, below = 31, stretch = 1, cap = 410) {
      const pad = 7,
        scale = (w - pad * 2) / (x2 - x1),
        sy = Math.min(scale * stretch, cap / (yt - yb))
      const px = (x) => pad + (x - x1) * scale,
        py = (y) => above + (yt - y) * sy
      const height = Math.ceil(above + below + (yt - yb) * sy)
      const svg = el(sheet, 'svg', {
        width: w,
        height,
        viewBox: [0, 0, w, height].join(' '),
        role: 'img',
        'aria-label':
          view.options[view.selectedIndex].textContent +
          ' · schematische plattegrond met reconstructiemogelijkheden',
      })
      const id = 'recon' + ++serial,
        def = el(svg, 'defs')
      for (const [k, size] of [
        ['b', 6],
        ['y', 5],
        ['r', 6],
      ]) {
        const pat = el(def, 'pattern', {
          id: id + k,
          width: size / scale,
          height: size / sy,
          patternUnits: 'userSpaceOnUse',
          viewBox: '0 0 ' + size + ' ' + size,
          preserveAspectRatio: 'none',
        })
        el(pat, 'rect', {
          width: size + 0.1,
          height: size + 0.1,
          fill: k === 'b' ? 'var(--similar)' : k === 'y' ? 'var(--part)' : 'var(--poor)',
        })
        if (k === 'b')
          el(pat, 'path', { d: 'M0 3H6', stroke: 'var(--shade)', 'stroke-width': 0.8, opacity: 0.6 })
        else if (k === 'r')
          el(pat, 'path', {
            d: 'M-1 1L1 -1 M-1 7L7 -1 M5 7L7 5',
            stroke: 'var(--sign)',
            'stroke-width': 1.15,
            opacity: 0.84,
          })
        else el(pat, 'circle', { cx: 2.5, cy: 2.5, r: 0.65, fill: 'var(--fine)', opacity: 0.6 })
      }
      const g = el(svg, 'g', {
        transform: 'translate(' + px(0) + ' ' + py(0) + ') scale(' + scale + ' ' + -sy + ')',
      })
      const stamps = [],
        labels = []
      const draw = (d, cls = 'inside', attrs = {}) => el(g, 'path', { d, class: cls, ...attrs })
      const box = (x, y, r, t) => 'M' + x + ' ' + y + 'H' + r + 'V' + t + 'H' + x + 'Z'
      const points = (arr) => 'M' + arr.map((v) => v.join(' ')).join('L') + 'Z'
      const shape = (key, path) => {
        if (level === 'begane-grond' && ['C4-04', 'C4-05', 'C4-07', 'C5-02', 'C5-03'].includes(key))
          return
        if (!facts[key]) throw new Error(key)
        visible.add(key)
        const status = grade(key)
        const e = draw(path, 'space cursor-interaction', {
          fill:
            status === 'n'
              ? '#eeeDE6'
              : status === 'g'
                ? 'var(--known)'
                : status === 'x'
                  ? 'var(--andere-gebouwen)'
                  : 'url(#' + id + status + ')',
          'data-room': key,
          'data-tooltip': facts[key][0] + ' · ' + grades[status],
        })
        el(e, 'title', {}, key + ' · ' + facts[key][0])
        if (key === mark || zones[mark]?.[0].includes(key)) stamps.push(path)
        return e
      }
      const r = (key, x, y, X, Y) => shape(key, box(x, y, X, Y))
      const poly = (key, arr) => shape(key, points(arr))
      const wall = (d) => draw(d, 'wall')
      function line(x, y, xx, yy, cls = 'inside', attr = {}) {
        draw('M' + x + ' ' + y + 'L' + xx + ' ' + yy, cls, attr)
      }
      function circle(x, y, rad, fill = 'var(--wall)') {
        el(g, 'circle', {
          cx: x,
          cy: y,
          r: rad,
          fill,
          stroke: 'var(--wall)',
          'stroke-width': 0.8,
          'vector-effect': 'non-scaling-stroke',
          'pointer-events': 'none',
        })
      }
      const oct = (x, y, rad) =>
        Array.from({ length: 8 }, (_, i) => [
          x + rad * Math.cos(((i + 0.5) * Math.PI) / 4),
          y + rad * Math.sin(((i + 0.5) * Math.PI) / 4),
        ])
      function spiral(x, y, rad) {
        circle(x, y, rad, 'none')
        for (let i = 0; i < 11; i++) {
          let a = i * 0.52
          line(x, y, x + rad * Math.cos(a), y + rad * Math.sin(a))
        }
        circle(x, y, rad * 0.13)
      }
      function steps(x, y, xx, yy, n, across = false) {
        for (let i = 1; i < n; i++) {
          const t = i / n
          if (across) line(x + (xx - x) * t, y, x + (xx - x) * t, yy)
          else line(x, y + (yy - y) * t, xx, y + (yy - y) * t)
        }
      }
      function textAt(k, label, x, y, opt = {}) {
        const sz = opt.size || (compact ? 11.2 : 12.4),
          lines = label.split('|')
        const grp = el(svg, 'g', k ? { 'data-room': k, class: 'cursor-interaction' } : {})
        const ty = y - ((lines.length - 1) * (sz + 2)) / 2
        const t = el(grp, 'text', {
          'font-size': sz,
          'text-anchor': opt.anchor || 'middle',
          class: opt.muted ? 'context' : '',
        })
        lines.forEach((v, i) => el(t, 'tspan', { x, y: ty + i * (sz + 2) + sz * 0.33 }, v))
        const measure = Math.max(...lines.map((v) => v.length)) * sz * 0.57
        labels.push({ k, x, y, measure })
      }
      function inside(k, label, x, y, limit = 0, sz) {
        if (w >= limit) textAt(k, label, px(x), py(y), { size: sz })
      }
      function note(k, label, x, y, toX, toY, min = 0) {
        if (w < min) return
        const a = px(x),
          b = py(y),
          size = compact ? 11.1 : 12.3,
          dy = toY < b ? 1 : -1
        const gap = label.includes('|') ? 17 : 10
        const end = toY + gap * dy
        el(svg, 'path', {
          d: 'M' + a + ' ' + b + 'L' + a + ' ' + (b + (end - b) * 0.44) + 'L' + toX + ' ' + end,
          class: 'lead',
        })
        el(svg, 'circle', { cx: a, cy: b, r: 1.9, fill: 'var(--wall)', 'pointer-events': 'none' })
        textAt(k, label, toX, toY, { size })
      }
      const top = (k, label, x, y, f, min = 0) => note(k, label, x, y, f * w, above * 0.37, min)
      const low = (k, label, x, y, f, min = 0) => note(k, label, x, y, f * w, height - below * 0.36, min)
      function finish() {
        stamps.forEach((d) => draw(d, zones[chosen] ? 'selected zone' : 'selected'))
      }
      return {
        svg,
        g,
        r,
        poly,
        shape,
        wall,
        draw,
        box,
        steps,
        spiral,
        circle,
        oct,
        line,
        inside,
        textAt,
        top,
        low,
        note,
        px,
        py,
        scale,
        sy,
        height,
        finish,
      }
    }
    function main(p, zone = 'whole') {
      const { r, poly, wall, draw, shape, box, spiral, circle, oct, steps, line } = p
      if (zone !== 'east') {
        r('B2-01', -58, 0.3, -47.5, 15.4)
        r('B3-02', -47.5, 11.3, -41, 15.4)
        r('B3-01', -47.5, 4.4, -41, 11.3)
        r('B3-03', -44.3, 1.3, -41, 4.4)
        r('Z-01', -47.5, 0.4, -44.3, 4.4)
        r('B4-01', -41, 1.3, -31, 15.4)
        r('B5-01', -31, 1.3, -21.3, 15.4)
        r('B6-01', -21.3, 8.5, -15, 15.4)
        r('B6-02', -21.3, 1.3, -15, 8.5)
        wall('M-15 1.3H-44.3V.4H-58V15.4H-15')
        for (const x of [-54.2, -50.9]) for (const y of [4.8, 11]) circle(x, y, 0.23)
        draw(
          'M-49.15 4.5V11.4H-47.5 M-41 4.5H-39V11.4H-41 M-47.5 5.3H-46V10.6H-47.5 M-41 5.3H-42.5V10.6H-41',
        )
        poly('B3-04', oct(-47.55, 4.6, 1.01))
        spiral(-47.55, 4.6, 0.79)
        spiral(-45.9, 2.38, 1.31)
        r('B3-06', -53.6, -0.85, -49.6, 0.3)
        steps(-52.4, -0.85, -49.6, 0.3, 7, true)
        for (let i = 0; i < 9; i++) {
          const x = -42.7 + i * 3.23
          line(x - 0.65, 1.3, x + 0.65, 1.3, 'inside', {
            stroke: 'var(--background)',
            'stroke-width': 1.4,
          })
        }
      }
      if (zone === 'whole') {
        r('B1-04', -15, 0, 15, 15.4)
        shape('B1-05', 'M-5 15.4V10.7Q-5 9.55 -3.8 9.55H3.8Q5 9.55 5 10.7V15.4Z')
        r('B1-01', -5.08, -1.7, -1.7, 1.1)
        poly('B1-02', [
          [-1.7, -1.7],
          [1.7, -1.7],
          [1.7, 1.3],
          [1.1, 2.05],
          [-1.1, 2.05],
          [-1.7, 1.3],
        ])
        r('B1-03', 1.7, -1.7, 5.08, 1.1)
        wall('M-15 15.4H15V0H5.08V-1.7H-5.08V0H-15Z')
        for (const x of [-5.7, 5.7]) for (const y of [4.3, 10.1]) circle(x, y, 0.34)
        for (let i = -2; i <= 2; i++) {
          const x = i * 1.46
          line(x, 9.45, x, 8.42)
        }
        for (const x of [-3.4, 0, 3.4]) {
          draw(box(x - 1.2, -2.62, x + 1.2, -1.7))
          steps(x - 1.2, -2.62, x + 1.2, -1.7, 3)
        }
        line(-15, 11.2, -5.7, 11.2, 'inside', { 'stroke-dasharray': '2 2' })
        line(5.7, 11.2, 15, 11.2, 'inside', { 'stroke-dasharray': '2 2' })
      }
      if (zone !== 'west') {
        r('B8-01', 15, 7.8, 24.8, 15.4)
        r('B8-02', 24.8, 7.8, 27.8, 15.4)
        r('B8-03', 27.8, 7.8, 31.2, 15.4)
        r('B8-04', 31.2, 7.8, 40.9, 15.4)
        r('B8-06', 40.9, 7.8, 44.2, 15.4)
        r('B8-05', 31.2, 7.8, 40.9, 9)
        steps(31.2, 7.8, 40.9, 9, 6, true)
        draw('M27.8 9H31.2 M29.5 9V7.8 M40.9 9H44.2 M42.6 9V7.8')
        r('B7-01', 15, 3.7, 20.5, 7.8)
        r('B7-03', 20.5, 3.7, 21.7, 7.8)
        line(20.5, 5.8, 21.7, 5.8)
        r('B7-02', 15, 1.3, 21.7, 3.7)
        r('B8-07', 21.7, 1.3, 27.8, 7.8)
        r('B9-01', 27.8, 1.3, 31.2, 4.15)
        r('B9-02', 27.8, 4.15, 31.2, 7.8)
        r('B9-05', 31.2, 1.3, 37.4, 7.8)
        r('B9-06', 37.4, 1.3, 44.2, 7.8)
        line(37.4, 1.3, 37.4, 7.8, 'inside', { 'stroke-dasharray': '2 2', stroke: 'var(--background)' })
        r('B10-01', 44.2, 0.3, 51, 15.4)
        r('B10-02', 51, 10.2, 54.55, 15.4)
        r('B10-03', 51, 7.25, 54.55, 10.2)
        r('N-01', 51, 3.6, 56, 7.25)
        steps(51.5, 5.42, 55, 7.25, 8, true)
        steps(53, 3.6, 55, 5.42, 5, true)
        r('B10-04', 51, 0.3, 54.55, 3.6)
        wall('M15 15.4H54.55V7.25H56V3.6H54.55V.3H44.2V1.3H15Z')
        poly('A4-01', oct(16.55, 0.2, 1.91))
        spiral(16.55, 0.2, 1.3)
        for (let x = 19; x < 44; x += 3.17)
          line(x - 0.64, 1.3, x + 0.64, 1.3, 'inside', {
            stroke: 'var(--background)',
            'stroke-width': 1.4,
          })
      }
    }
    function douane(p) {
      const { r, wall, draw, line, steps } = p
      r('D1-01', -91.27, 15.71, -68, 28.64)
      r('D1-03', -95.54, 22.95, -91.27, 28.64)
      r('D1-04', -95.54, 18.3, -91.27, 22.95)
      r('D1-05', -95.54, 15.71, -91.27, 18.3)
      r('D1-06', -91.27, 8.77, -84.53, 15.71)
      r('D1-07', -78, 12.05, -74.7, 15.71)
      r('D1-08', -74.7, 12.05, -71, 15.71)
      r('D1-09', -71, 12.05, -64.7, 15.71)
      r('D1-02', -68, 15.71, -58, 22.52)
      r('D1-10', -68, 26.1, -65.45, 28.64)
      r('D1-11', -68, 22.52, -65.45, 26.1)
      r('D1-13', -65.45, 25.6, -60.65, 28.64)
      r('D1-14', -65.45, 22.52, -60.65, 25.6)
      r('D1-12', -65.45, 27.45, -64.35, 28.64)
      r('D1-15', -60.65, 25.6, -58, 28.64)
      r('D1-16', -60.65, 22.52, -58, 25.6)
      draw('M-71.3 25.1H-84.9A3 3 0 0 1 -84.9 19.1H-71.3V20.1H-84.9A2 2 0 0 0 -84.9 24.1H-71.3Z')
      wall('M-95.54 28.64H-58V15.71H-64.7V12.05H-78V15.71H-84.53V8.77H-91.27V15.71H-95.54Z')
      line(-65.45, 23.72, -60.65, 23.72)
      steps(-65.45, 22.52, -60.65, 23.72, 4, true)
      line(-65.45, 27.45, -60.65, 27.45)
      steps(-64.35, 27.45, -60.65, 28.64, 3, true)
    }
    function goederen(p) {
      const { r, poly, wall, line, circle, steps } = p
      r('D2-01', 54.56, 25.7, 61.1, 28.64)
      r('D2-02', 54.56, 22.35, 56.5, 25.7)
      r('D2-03', 56.5, 22.35, 58.8, 25.7)
      r('D2-04', 58.8, 22.35, 61.1, 25.7)
      line(56.5, 23.5, 61.1, 23.5)
      steps(56.5, 22.35, 61.1, 23.5, 4, true)
      r('D2-05', 61.1, 26.2, 63.4, 28.64)
      r('D2-06', 61.1, 22.35, 63.4, 26.2)
      steps(62.65, 22.35, 63.4, 26.2, 5)
      r('D2-07', 54.56, 15.71, 60.1, 22.35)
      r('D2-09', 60.1, 19.1, 63.4, 22.35)
      r('D2-08', 60.1, 15.71, 63.4, 19.1)
      poly('D2-10', [
        [63.4, 15.71],
        [65.4, 15.71],
        [65.4, 21.3],
        [66, 21.3],
        [66, 28.64],
        [63.4, 28.64],
      ])
      line(63.4, 18.55, 65.4, 18.55, 'wall')
      poly('D2-11', [
        [65.4, 15.71],
        [81.3, 15.71],
        [81.3, 17.65],
        [84.25, 17.65],
        [84.25, 28.64],
        [66, 28.64],
        [66, 21.3],
        [65.4, 21.3],
      ])
      r('D2-12', 84.25, 22.25, 88.95, 28.64)
      r('D2-13', 84.25, 15.71, 88.95, 22.25)
      r('D2-14', 81.3, 14.4, 84.25, 17.65)
      r('D2-15', 81.3, 11.9, 84.25, 14.4)
      r('D2-16', 81.3, 8.77, 86.55, 11.9)
      r('D2-17', 86.55, 8.77, 88.95, 9.75)
      r('D2-21', 86.55, 9.75, 88.95, 11.9)
      steps(86.55, 9.75, 87.6, 11.9, 5)
      r('D2-18', 84.25, 11.9, 88.95, 15.71)
      r('D2-19', 84.25, 13.85, 87.3, 15.71)
      steps(84.25, 13.85, 87.3, 15.71, 8, true)
      for (let x of [70.25, 77.55]) circle(x, 22.3, 0.24)
      wall('M54.56 28.64H88.95V8.77H81.3V15.71H54.56Z')
    }
    function ketel(p) {
      const { r, wall, box, circle, draw, spiral, steps } = p
      r('D3-01', 94.76, 18.4, 105.22, 28.64)
      r('D3-03', 105.22, 18.4, 112.1, 28.64)
      r('D3-04', 105.22, 18.4, 106.9, 19.9)
      r('D3-05', 94.76, 15.25, 97.8, 18.4)
      r('D3-06', 97.8, 15.25, 105.22, 18.4)
      r('D3-07', 94.76, 8.77, 101.75, 15.25)
      r('D3-08', 101.75, 8.77, 105.22, 15.25)
      r('D3-09', 92.4, 16, 94.76, 18.4)
      spiral(93.58, 17.22, 0.84)
      r('D3-10', 92.4, 13.2, 94.76, 16)
      r('D3-11', 92.4, 15, 93.65, 16)
      r('D3-12', 92.4, 8.77, 94.76, 13.2)
      draw(box(96, 9, 100.95, 9.78))
      draw(box(96.65, 20, 103.1, 23.8))
      draw(box(97.65, 25.25, 102.7, 27.35))
      steps(97, 14.6, 100.6, 15.23, 4, true)
      circle(107.84, 27, 1.35, 'none')
      circle(107.84, 27, 0.88, 'none')
      wall('M94.76 28.64H105.22V8.77H92.4V18.4H94.76Z')
    }
    function sporen(p) {
      const { r, shape, poly, line, steps, draw, box } = p
      const x1 = -58,
        x2 = 55
      r('C2-01', x1, 15.71, x2, 28.64)
      const start = aligned || view.value === 'all' ? -98 : -62,
        end = aligned || view.value === 'all' ? 114 : 66
      for (let y of [31.3, 38.2, 46.6]) {
        line(start, y - 0.7, end, y - 0.7, 'rails')
        line(start, y + 0.7, end, y + 0.7, 'rails')
        line(start, y, end, y, 'rails', {
          'stroke-dasharray': '1 5',
          'stroke-width': Math.min(7, p.sy * 2.35),
        })
      }
      draw(box(start, 49.5, end, 65.4), 'rails', { fill: 'var(--muted)' })
      r('C4-04', -0.5, 26, 4.5, 58.5)
      poly('C4-05', [
        [5.5, 19],
        [12, 19],
        [12, 36.7],
        [9, 36.7],
        [9, 58],
        [5.5, 58],
      ])
      r('C4-07', 4.5, 24.3, 5.5, 26.7)
      r('C4-01', -41.3, 24.1, 2, 28.1)
      r('C4-02', -26.1, 21.5, -22.2, 24.1)
      steps(-26.1, 21.5, -22.2, 24.1, 5)
      r('C4-03', -1, 19, 4.5, 24.1)
      steps(-1, 19, 4.5, 24.1, 9)
      r('C4-06', 6.25, 19.6, 11.2, 22)
      r('C5-02', -57.8, 56.3, -0.5, 59.7)
      r('C5-03', 4.5, 56.3, 61.5, 59.7)
      r('C5-04', -33.8, 54.45, -24.73, 60.55)
      r('C5-05', -17.24, 54.45, -8.2, 60.55)
      r('C5-01', -8.2, 56.3, -0.5, 60)
      steps(-8.2, 56.3, -0.5, 60, 8, true)
      r('C5-06', 5.41, 54.27, 11.91, 55.88)
      r('C5-07', -1.1, 54.3, 4.5, 56.2)
      poly('C5-08', [
        [14.7, 54.9],
        [16, 53.6],
        [18.2, 53.6],
        [19.5, 54.9],
        [19.5, 60.1],
        [18.2, 61.4],
        [16, 61.4],
        [14.7, 60.1],
      ])
      r('C5-09', 24.8, 54.45, 34.1, 60.55)
      r('C5-10', 24.8, 54.45, 28.2, 56.1)
      r('C5-11', 30.7, 54.45, 34.1, 56.1)
      r('C5-12', 26.55, 59.05, 32.3, 60.55)
      steps(26.55, 59.05, 32.3, 60.55, 7, true)
      steps(24.8, 54.45, 28.2, 56.1, 3, true)
      steps(30.7, 54.45, 34.1, 56.1, 3, true)
    }
    function woningZ(p) {
      const { r, poly, wall, spiral, line, steps } = p
      r('Z-06', -58, 9.2, -47.6, 15.4)
      r('Z-07', -54.5, 9.2, -50.5, 10)
      steps(-54.5, 9.2, -50.5, 10, 3, true)
      r('Z-11', -58, 5.4, -52.25, 9.2)
      r('Z-12', -58, 0.3, -51.1, 5.4)
      r('Z-13', -51.1, 0.3, -47.6, 5.4)
      r('Z-05', -52.25, 5.4, -43.8, 9.2)
      r('Z-08', -47.6, 9.2, -43.8, 15.4)
      r('Z-09', -47.6, 9.5, -46.8, 11)
      r('Z-10', -43.8, 9.2, -40.85, 15.4)
      r('Z-17', -43.8, 7.85, -40.85, 9.2)
      poly('Z-16', [
        [-44.65, 1.3],
        [-40.85, 1.3],
        [-40.85, 7.85],
        [-43.8, 7.85],
        [-43.8, 3.8],
        [-44.65, 3],
      ])
      r('Z-14', -47.6, 3.98, -46.5, 5.4)
      poly('Z-15', [
        [-45.35, 3.98],
        [-44.75, 3.98],
        [-43.8, 4.7],
        [-43.8, 5.4],
        [-45.35, 5.4],
      ])
      r('Z-02', -46.5, 3.98, -45.35, 5.4)
      poly('Z-01', [
        [-47.6, 1.42],
        [-46.55, 0.4],
        [-45.2, 0.4],
        [-44.15, 1.4],
        [-44.15, 2.95],
        [-45.2, 3.98],
        [-46.55, 3.98],
        [-47.6, 2.95],
      ])
      spiral(-45.87, 2.19, 1.49)
      r('Z-18', -40.85, 1.3, -37.4, 15.4)
      line(-51.5, 1.1, -51.5, 4.85)
      line(-57.55, 1.1, -57.55, 4.85)
      wall('M-37.4 15.4H-58V.3H-47.6V1.42 M-44.15 1.3H-37.4')
    }
    function woningN(p) {
      const { r, wall, steps, line } = p
      r('N-14', 40, 1.3, 44.3, 15.4)
      r('N-07', 44.3, 10.05, 50.7, 15.4)
      r('N-06', 50.7, 10.05, 54.55, 15.4)
      r('N-08', 44.3, 6.6, 48.4, 10.05)
      r('N-09', 43.2, 7.7, 44.35, 8.85)
      steps(43.2, 7.7, 44.35, 8.85, 3, true)
      r('N-05', 48.4, 6.6, 52.65, 10.05)
      r('N-12', 52.65, 8.35, 54.55, 10.05)
      r('N-13', 52.65, 6.6, 54.55, 8.35)
      r('N-10', 44.3, 0.3, 50.7, 6.6)
      r('N-11', 50.7, 0.3, 54.55, 3.45)
      r('N-02', 50.7, 3.45, 55.95, 6.6)
      steps(52.2, 5.1, 55.7, 6.6, 8, true)
      steps(52.2, 3.45, 55.7, 5.1, 8, true)
      line(52.2, 5.1, 55.7, 5.1)
      wall('M40 1.3H44.3V.3H54.55V3.45H55.95V6.6H54.55V15.4H40')
    }
    function bijschrift(p, t) {
      p.textAt('', t, w / 2, p.height - 10, { muted: true, size: 11.2 })
    }
    const mode = view.value
    if (aligned) {
      stationPlan(
        level,
        plate,
        w,
        { main, douane, goederen, ketel, sporen, woningZ, woningN },
        view.value,
      )
    } else if (level !== 'overzicht' && level !== 'begane-grond') {
      drawFloor(level, mode, plate, w, woningZ, woningN)
    } else if (mode === 'all') {
      const p = plate(-99, 115, 66, -4, 40, 67, compact ? 1.54 : 1.24, 285)
      sporen(p)
      douane(p)
      goederen(p)
      ketel(p)
      main(p)
      const { top, px, py, note, inside, textAt, height } = p
      top('C5-04', 'Wachthuisjes', -29, 58, compact ? 0.29 : 0.345)
      top('C5-08', 'Seinhuis', 17, 58, 0.55)
      top('C5-09', 'Toiletten', 29, 58, 0.73, 510)
      textAt('', 'N →', w - 8, 15, { muted: true, size: 11, anchor: 'end' })
      inside('', 'Middenperron', -74, 57.5, 530, 11.8)
      inside('', 'Hoofdperron', 31, 22.3, 540, 11.8)
      if (level === 'overzicht') inside('C4-04', 'Tunnel', -9, 43, 570, 11.2)
      if (level === 'overzicht' && w >= 570) p.line(-3, 43, -0.5, 43)
      if (w >= 448) {
        const x = compact ? 33 : 26
        const y = 42.2
        inside('', compact ? 'Liften?' : 'Liftopeningen', x, y, 0, 11.3)
        for (const target of [55.1, 20.8]) {
          const start = x - (compact ? 20 : 39) / p.scale
          p.line(8.5, target, start, y, 'lead', { stroke: 'var(--sign)' })
          p.circle(8.5, target, 1.7 / p.scale, 'var(--sign)')
        }
        note('D2-10', 'Twee vakken', 64.6, 26.8, px(68), py(42.2))
        note('D3-09', 'Spiltrap', 93.6, 17.1, px(96), py(42.2), 575)
      }
      const foot = (key, label, x, y, f, min = 0) => note(key, label, x, y, f * w, height - 42, min)
      foot('D1-01', 'Douane', -80, 22, 0.079)
      foot('B2-01', compact ? 'III' : 'Wachtzaal III', -53, 7, compact ? 0.224 : 0.209)
      foot('B4-01', 'Restauratie', -36, 6, 0.338, 633)
      foot('B1-04', 'Hal', 0, 6, 0.464)
      foot('B9-06', 'Post', 40, 5, 0.64)
      foot('D2-11', compact ? 'Loods' : 'Goederenloods', 72, 21, 0.794)
      foot('D3-01', 'Ketelhuis', 100, 26, 0.938, 540)
      bijschrift(p, 'STATIONSPLEIN')
      p.finish()
    } else if (mode === 'ground') {
      const p = plate(-60, 58, 16, -3, 58, 61, compact ? 1.82 : 1.32)
      main(p)
      p.top('B3-02', 'Buffetkamer', -44, 13, 0.125, 515)
      p.top('B6-01', 'Damessalon', -18, 12, 0.322, 490)
      p.top('B1-05', 'Loketten', 0, 13, w < 478 ? 0.437 : 0.51)
      p.top('B8-01', 'Telegraaf', 20, 13, w < 478 ? 0.686 : 0.675)
      p.top('B8-04', 'Conducteurs', 35, 13, 0.851, 478)
      p.low('Z-01', 'Zuidtoren', -46, 2, 0.095)
      p.low('B4-01', 'Restauratie', -36, 3, 0.235, 515)
      p.low('B6-02', 'Kapper', -18, 4, 0.359)
      p.low('A4-01', 'Traptoren', 16.5, 0.5, 0.606)
      p.low('B8-07', 'Chef', 25, 4, 0.729, 516)
      p.low('B9-06', 'Post', 40, 5, 0.844)
      p.inside('B2-01', compact ? 'III' : 'Wacht|III', -53, 7.9, 0, compact ? 11 : 12)
      p.inside('B5-01', 'I/II', -26, 8)
      p.inside('B1-04', 'Hal', 0, 5.82)
      p.inside('B10-01', 'Sort.', 47.6, 8, 565, 11)
      p.textAt('', 'N →', w - 9, 20, { anchor: 'end', size: 11, muted: true })
      p.textAt('', 'PLEIN', p.px(0), p.height - 9, { size: 11, muted: true })
      p.finish()
    } else if (mode === 'west') {
      const p = plate(-59, -14, 16, -1.7, 43, 53)
      main(p, 'west')
      p.inside('B2-01', 'Wachtzaal|III', -52.9, 7.86)
      p.inside('B4-01', compact ? 'Rest.' : 'Restauratie', -36, 7.86, 0, 12)
      p.inside('B5-01', 'Wachtzaal|I/II', -26.15, 7.86)
      p.inside('B3-01', 'Buffet', -44.2, 7.8, 520)
      p.top('B3-02', 'Buffetkamer', -44.1, 13, 0.325)
      p.top('B6-01', 'Damessalon', -18.2, 12, 0.845)
      p.low('B3-06', 'Keldertrap', -52, -0.65, 0.115)
      p.low('Z-01', 'Zuidtoren', -46.1, 2.4, 0.345)
      p.low('B3-03', 'Kamer', -42.6, 2.6, 0.495, 485)
      p.low('B6-02', 'Kapper', -18.1, 4.4, 0.88)
      p.finish()
    } else if (mode === 'east') {
      const p = plate(14, 57, 16, -2, 49, 46)
      main(p, 'east')
      p.inside('B8-01', compact ? 'Teleg.' : 'Telegraaf', 19.85, 11.6)
      p.inside('B8-07', 'Chef', 24.75, 4.6)

      p.inside('B9-06', 'Post', 40.75, 4.5)
      p.inside('B10-01', compact ? 'Sort.' : 'Sortering', 47.55, 8.3, 0, 11.4)
      p.top('B8-02', 'Gang', 26.3, 13, 0.232, 540)
      p.top('B8-03', 'Adjunct', 29.5, 13, compact ? 0.258 : 0.36)
      p.top('B8-04', 'Conducteurs', 36.05, 13, 0.515, 0)
      p.top('B8-06', 'Treinsmid', 42.5, 13, 0.691, 540)
      p.top('B10-02', 'Postdienst', 52.6, 13, 0.89)
      p.low('A4-01', 'Toren', 16.55, 0.15, 0.075)
      p.low('B7-01', 'Garderobe', 18, 5.7, 0.227, 495)
      p.low('B9-05', 'Wachtkamer', 34.2, 4.5, 0.477)
      p.low('N-01', 'Woningtrap', 54, 5.1, 0.865)
      p.finish()
    } else if (mode === 'upper') {
      const p = plate(-59.2, -18.6, 16, -0.5, 36, 37)
      woningZ(p)
      p.top('Z-06', 'Keuken', -52.8, 12, 0.17)
      p.top('Z-08', 'Provisie', -45.5, 12, 0.388, 450)
      p.low('Z-12', 'Voorkamers', -54, 2, 0.17)
      p.low('Z-01', 'Zuidtoren', -46, 2.3, 0.4, 415)
      const off = -75.3
      const shifted =
        (fn, indices) =>
        (...args) => {
          for (const i of indices) args[i] += off
          return fn(...args)
        }
      const alter = {
        r: shifted(p.r, [1, 3]),
        steps: shifted(p.steps, [0, 2]),
        line: shifted(p.line, [0, 2]),
        wall: (d) => p.draw(d, 'wall', { transform: 'translate(' + off + ' 0)' }),
      }
      woningN(alter)
      p.top('N-07', 'Perronkamer', 47.5 + off, 12.5, 0.755)
      p.top('N-06', 'Keuken', 52.6 + off, 12.6, 0.924, 510)
      p.low('N-09', 'Zoldertrap', 43.9 + off, 8.25, 0.641)
      p.low('N-02', 'Noordtoren', 54.7 + off, 5, 0.884)
      p.inside('Z-05', 'Portaal', -49, 7.3, 495, 11.5)
      p.inside('N-10', 'Kamer', 47.5 + off, 3.4, 482)
      p.inside('N-08', 'Kamer', 46.45 + off, 8.25, 577, 11.2)
      p.inside('N-11', 'Kabinet', 52.6 + off, 1.9, 595, 11.4)
      p.inside('Z-18', 'Zolder', -39, 11.8, 640, 11.2)
      p.inside('N-14', 'Zolder', 42 + off, 11.8, 500, 11.2)
      p.finish()
      const a = plate(-58, 55, 15.4, 0, 34, 10, 1, 132)
      a.r('Z-18', -40.85, 1.3, -15, 15.4)
      a.r('N-14', 15, 1.3, 44.3, 15.4)
      a.r('Z-19', -58, 0.3, -40.85, 15.4)
      a.r('N-15', 44.3, 0.3, 54.55, 15.4)
      a.inside('Z-19', 'Kap', -49.4, 8.3, 0, 11.3)
      a.inside('N-15', 'Kap', 49.4, 8.3, 0, 11.3)
      a.r('B1-11', -15, 0, 15, 15.4)
      a.r('B1-09', -15, 14.1, 15, 15.4)
      a.r('B1-10', -15, 0, 15, 1)
      for (let x of [-5.7, 5.7]) a.line(x, 1, x, 14.1)
      a.inside('Z-18', 'Zuidzolder', -28, 8.3)
      a.inside('B1-11', 'Halkap', 0, 8.3)
      a.inside('N-14', 'Noordzolder', 29.5, 8.3)
      a.top('B1-09', 'Gaanderij', 0, 14.5, 0.513)
      a.finish()
    } else if (mode === 'towers') {
      const p = plate(-1, 30, 9, 0, 37, 9, 1, 160)
      for (const [x, k, name] of [
        [6.2, 'Z', 'Zuidtoren'],
        [15.5, 'A4', 'Traptoren'],
        [24.7, 'N', 'Noordtoren'],
      ]) {
        p.textAt('', name, p.px(x), 16, { size: 12 })
        for (let i = 0; i < 3; i++) {
          const y = [1.55, 4.5, 7.45][i]
          const key = k + '-' + ['01', '02', '03'][i]
          p.poly(key, p.oct(x, y, 1.48))
          if (i === 2) p.circle(x, y, 0.99, 'none')
          if (i < 2 && k !== 'N') p.spiral(x, y, 1.05)
          if (i < 2 && k === 'N') p.steps(x - 0.93, y - 0.78, x + 0.93, y + 0.78, 7, true)
        }
      }
      for (const [y, label] of [
        [1.55, 'Voet'],
        [4.5, 'Bordes'],
        [7.45, 'Boven'],
      ])
        p.textAt('', label, 2, p.py(y), { anchor: 'start', size: 11.2 })
      p.finish()
      const a = plate(-2, 30, 9, -1.2, 44, 37, 1, 155)
      a.r('B3-07', 0, 5.4, 9.6, 9)
      a.r('B3-05', 0, 0.1, 9.6, 5.4)
      a.r('B3-06', 3.3, -1.1, 7.3, 0.1)
      a.r('B3-08', 9.6, 2.3, 15.8, 9)
      a.poly('B3-04', a.oct(9.6, 2.5, 1))
      a.spiral(9.6, 2.5, 0.8)
      for (let x of [3.2, 6.5]) {
        a.circle(x, 2.7, 0.23)
        a.line(x, 5.4, x, 6.85, 'wall')
      }
      a.steps(4.4, -1.1, 7.3, 0.1, 7, true)
      a.top('B3-07', 'Onder III', 4.7, 7.4, 0.19)
      a.top('B3-08', 'Onder buffet', 12.6, 7.4, 0.465)
      a.low('B3-06', 'Keldertrap', 4.1, -0.3, 0.182)
      a.low('B3-04', 'Spiltrap', 9.6, 2.4, 0.414)
      a.textAt('', 'Kapspitsen', a.px(23), 17, { size: 12 })
      for (const [x, k, n] of [
        [20.1, 'Z', 'Z'],
        [23.6, 'A4', 'M'],
        [27.1, 'N', 'N'],
      ]) {
        a.poly(k + '-04', a.oct(x, 5, 1.67))
        a.inside(k + '-04', n, x, 5)
      }
      a.textAt('', 'Zuid · midden · noord', a.px(23.1), a.height - 16, { size: 11 })
      a.finish()
    } else if (mode === 'customs') {
      const p = plate(-96.4, -57.25, 29.4, 8.1, 40, 41)
      douane(p)
      p.inside('D1-01', 'Visitatiezaal', -79.7, 22.1, 0, compact ? 11.2 : 14)
      p.inside('D1-02', 'Portaal', -63, 19.1)
      p.top('D1-03', 'Ontvanger', -93.4, 26.8, 0.11)
      p.top('D1-13', 'Sanitair', -63.45, 26.5, 0.795)
      p.top('D1-15', 'Bewaarster', -59.38, 27.1, 0.925, 600)
      p.low('D1-06', 'Pakketpost', -88, 10.5, 0.212)
      p.low('D1-07', 'Berging', -76.3, 13.5, 0.46)
      p.low('D1-08', 'Kommiezen', -72.8, 13.5, 0.62, 552)
      p.low('D1-09', 'Controleur', -67.8, 13.5, 0.808)
      p.inside('D1-04', 'Visiteurs', -93.42, 20.65, 600, 11)
      p.inside('D1-05', 'Lijfvisitatie', -93.42, 16.95, 712, 11)
      p.finish()
    } else if (mode === 'goods') {
      const p = plate(53.8, 89.7, 29.35, 8.3, 41, 40)
      goederen(p)
      p.inside('D2-11', compact ? 'Loods' : 'Snelgoederenloods', 75.1, 24.8, 0, compact ? 12 : 14)
      p.top('D2-01', 'Stationschef', 57.4, 27.2, 0.123)
      p.top('D2-06', 'Sanitair', 62.3, 24.9, 0.314, 436)
      p.top('D2-12', 'Werklieden', 86.42, 26.95, 0.876)
      p.low('D2-07', 'Verzending', 57, 17, 0.128)
      p.low('D2-08', 'Publiek', 61.45, 17, 0.307, 467)
      p.low('D2-16', 'Afgifte', 83.7, 10.2, 0.798)
      p.inside('D2-13', 'Seinwezen', 86.55, 18.75, 537, 11)
      p.inside('D2-14', 'Opslag', 82.75, 16, 672, 11)
      p.inside('D2-15', 'Publiek', 82.75, 13.18, 685, 11)
      p.inside('D2-18', 'Trap', 87.5, 12.87, 444, 11)
      p.finish()
    } else if (mode === 'flat') {
      const p = plate(-0.35, 16.3, 8.5, -0.35, 41, 43, 1, 325)
      p.textAt('', 'Woning · plan uit 1892', p.px(3.75), 16, { size: compact ? 11.2 : 12.4 })
      p.textAt('', 'Zolder · 1937', p.px(12.45), 16, { size: compact ? 11.2 : 12.4 })
      p.r('M-02', 0, 3.8, 3.8, 7.3)
      p.r('M-03', 0, 7.3, 2.52, 8.18)
      p.poly('M-04', [
        [3.8, 3.8],
        [7.6, 3.8],
        [7.6, 7.3],
        [5.06, 7.3],
        [5.06, 6.51],
        [3.8, 6.51],
      ])
      p.r('M-05', 0, 0, 5.04, 3.8)
      p.r('M-01', 5.04, 0, 7.6, 3.8)
      p.r('M-06', 8.65, 0, 16.25, 7.3)
      p.draw(
        'M5.04 0H6.06V2.54H5.04 M5.06 6.7H7.6 M6.8 7.3V6.7 M6.36 3.8V4.41H7.6 M5.04 1.3H4.57V2.41H5.04',
      )
      p.steps(5.04, 1.05, 6.06, 2.54, 8)
      for (let i = 0; i < 5; i++) {
        const t = (i * Math.PI) / 10
        p.line(6.06, 1.05, 6.06 - 1.02 * Math.cos(t), 1.05 - 1.02 * Math.sin(t))
      }
      p.inside('M-02', 'Kamer', 1.9, 5.53)
      p.inside('M-03', 'Alkoof', 1.26, 7.74, 0, 11)
      p.inside('M-04', 'Keuken?', 5.7, 5.51)
      p.inside('M-05', 'Voorkamer', 2.24, 1.88)
      p.inside('M-01', 'Overloop', 6.39, 3, 452, 11.3)
      p.inside('M-06', 'Indeling|onbekend', 12.45, 3.65)
      p.textAt('', 'Kamerindeling na de brand van 1934 onzeker', w / 2, p.height - 17, {
        size: compact ? 11.2 : 12.3,
      })
      p.finish()
    } else if (mode === 'engine') {
      const p = plate(91.4, 113, 29.2, 8.35, 25, 32, 1, 334)
      ketel(p)
      p.inside('D3-01', 'Ketelhuis', 99.8, 24.5)
      p.inside('D3-03', 'Kolenpark', 108.76, 23.5)
      p.inside('D3-05', 'Accu’s', 96.25, 16.7, 385, 11)
      p.inside('D3-06', 'Schaftlokaal', 101.5, 16.77, 0, 11.5)
      p.inside('D3-07', 'Smederij', 98.35, 12.1)
      p.inside('D3-08', 'Hoog-|spanning', 103.5, 12.1, 367, 11.1)
      p.low('D3-12', 'Bankwerker', 93.62, 10, 0.134)
      p.top('D3-09', 'Spiltrap', 93.6, 17.1, 0.11)
      p.finish()
    } else {
      const p = plate(-62, 65, 66, 14.65, 44, 43, 1, 339)
      sporen(p)
      p.top('C5-04', 'Wacht I/II', -29, 58, 0.198)
      p.top('C5-05', 'Wacht III', -13, 58, 0.353, 470)
      p.top('C5-01', 'Trap', -4, 58, 0.458, 500)
      p.top('C5-07', 'Loket', 1.8, 55, 0.52, 604)
      p.top('C5-08', 'Seinhuis P', 17, 59, 0.626)
      p.top('C5-09', 'Privaten', 29, 58, 0.789, 432)
      p.low('C4-01', 'Helling', -35, 25, 0.142)
      p.low('C4-02', 'Zijtrap', -24, 22.6, 0.327, 450)
      p.low('C4-03', 'Hoofdtrap', 1.5, 21, 0.46)
      p.low('C4-06', 'Liftgat', 8.5, 20.5, 0.594, 420)
      p.inside('C2-01', 'Hoofdperron', 35.5, 22.5)
      if (level === 'overzicht') p.inside('C4-04', 'Reizigers', -13.2, 41.7, 417, 11.6)
      if (level === 'overzicht') p.inside('C4-05', 'Bagage', 20, 41.7, 417, 11.6)
      if (level === 'overzicht' && w >= 417) {
        p.line(-6.5, 41.7, 0.6, 41.7)
        p.line(8, 41.7, 14, 41.7)
      }
      p.finish()
    }
    for (const [k, [parents]] of Object.entries(zones)) {
      if (
        !(level === 'begane-grond' && ['D2-20', 'D3-02'].includes(k)) &&
        parents.every((p) => visible.has(p))
      )
        visible.add(k)
    }

    return visible
  }
  return { render, zones }
}

// De niveaus zijn leeslagen. Een plaats in de kap is geen bewijs voor een vloer.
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
function drawFloor(level, mode, plate, w, woningZ, woningN) {
  const context = (p, x, y, X, Y) => p.draw(p.box(x, y, X, Y), 'outline')
  const head = (p, t) => p.textAt('', t, 12, 10, { anchor: 'start', size: 12.3, muted: true })
  const north = (p) => p.textAt('', 'N →', w - 10, 10, { anchor: 'end', size: 11.5, muted: true })
  const cut = (p, x) => p.line(x, 0, x, 10, 'divider')
  if (level === 'ondergronds') {
    if (mode !== 'kelders') {
      const p = plate(-62, 65, 66, 14, 74, 49, 1, 266)
      head(p, 'ONDER DE PERRONS')
      north(p)
      context(p, -61, 49.5, 64, 65.4)
      context(p, -58, 15.71, 55, 28.64)
      for (const y of [31.3, 38.2, 46.6]) p.line(-61, y, 64, y, 'rails', { 'stroke-dasharray': '4 4' })
      p.r('C4-04', -0.5, 26, 4.5, 58.5)
      p.poly('C4-05', [
        [5.5, 19],
        [12, 19],
        [12, 36.7],
        [9, 36.7],
        [9, 58],
        [5.5, 58],
      ])
      p.r('C4-07', 4.5, 24.3, 5.5, 26.7)
      p.r('C4-01', -41.3, 24.1, 2, 28.1)
      p.r('C4-02', -26.1, 21.5, -22.2, 24.1)
      p.steps(-26.1, 21.5, -22.2, 24.1, 5)
      p.r('C4-03', -1, 19, 4.5, 24.1)
      p.steps(-1, 19, 4.5, 24.1, 9)
      p.r('C5-02', -57.8, 56.3, -0.5, 59.7)
      p.r('C5-03', 4.5, 56.3, 61.5, 59.7)
      p.r('C5-01', -8.2, 56.3, -0.5, 60)
      p.steps(-8.2, 56.3, -0.5, 60, 8, true)
      p.r('C4-06', 6.25, 19.6, 11.2, 22)
      p.r('C5-06', 5.41, 54.27, 11.91, 55.88)
      p.inside('C5-02', 'Zuidelijke helling', -33, 58)
      p.inside('C5-03', 'Noordelijke helling', 35, 58)
      p.inside('C4-01', 'Helling', -32, 26.1)
      p.top('C5-01', 'Perrontrap', -4.1, 58, 0.38)
      p.top('C5-06', 'Liftopening', 9, 55, 0.63)
      p.inside('C4-04', 'Reizigerstunnel', -16, 40)
      p.line(-6, 40, 0, 40, 'lead')
      p.inside('C4-05', 'Bagagetunnel', 24, 40)
      p.line(9, 40, 15, 40, 'lead')
      p.low('C4-02', 'Zijtrap', -24, 22, 0.22)
      p.low('C4-03', 'Hoofdtrap', 1.8, 21, 0.41)
      p.low('C4-06', 'Liftopening', 8.5, 20.8, 0.61)
      p.note('C4-07', 'Verbindingsdeur', 5, 25.6, p.px(29), p.py(23))
      p.finish()
    }
    if (mode !== 'tunnels') {
      const p = plate(-1, 37, 10, -1.5, 53, 44, 1, 204)
      head(p, 'WACHTKAMER III EN BUFFET')
      p.r('B3-07', 0, 5.4, 9.6, 9)
      p.r('B3-05', 0, 0.1, 9.6, 5.4)
      p.r('B3-06', 3.3, -1.1, 7.3, 0.1)
      p.r('B3-08', 9.6, 2.3, 15.8, 9)
      p.poly('B3-04', p.oct(9.6, 2.5, 1))
      p.spiral(9.6, 2.5, 0.8)
      for (const x of [3.2, 6.5]) {
        p.circle(x, 2.7, 0.23)
        p.line(x, 5.4, x, 6.85, 'wall')
      }
      p.steps(4.4, -1.1, 7.3, 0.1, 7, true)
      p.inside('B3-07', 'Onderbouw III?', 4.8, 7.5)
      p.inside('B3-08', 'Onder het|buffet?', 12.7, 5.6)
      p.inside('B3-05', 'Kelder', 4.8, 3.8)
      p.low('B3-06', 'Keldertrap', 5.3, -0.4, 0.15)
      p.low('B3-04', 'Spiltrap', 9.6, 2.4, 0.33)
      cut(p, 17.1)
      p.textAt('', 'LOODS EN KETELHUIS', p.px(18.5), 10, { anchor: 'start', size: 12.3, muted: true })
      // Markeer de bekende opgangen. Geen omtrek of verbindingsgang suggereren.
      p.textAt('', 'Ligging bij de trappen · omvang onzeker', p.px(27.15), p.py(9.6), { size: 11.4 })
      for (const [x, id, trap, naam] of [
        [22.5, 'D2-20', 'D2-19', 'Loodskelder'],
        [31.5, 'D3-02', 'D3-09', 'Bij het ketelhuis'],
      ]) {
        p.poly(id, p.oct(x, 6.8, 1.3))
        p.inside(id, '?', x, 6.8)
        p.inside(id, naam, x, 4.65)
        if (trap === 'D2-19') {
          p.r(trap, x - 1.6, 0.6, x + 1.6, 2.45)
          p.steps(x - 1.6, 0.6, x + 1.6, 2.45, 8, true)
        } else {
          p.r(trap, x - 1.2, 0.35, x + 1.2, 2.75)
          p.spiral(x, 1.55, 0.88)
        }
        p.low(trap, trap === 'D2-19' ? 'Keldertrap' : 'Spiltrap', x, 1.5, p.px(x) / w)
      }
      p.finish()
    }
  }
  if (level === 'verdieping') {
    const south = mode === 'zuid',
      northEnd = mode === 'noord',
      gallery = mode === 'galerij'
    if (mode !== 'machinist') {
      const [left, right] = south
        ? [-59, -36.5]
        : northEnd
          ? [39, 57]
          : gallery
            ? [-16.5, 19.5]
            : [-59.5, 57.5]
      const p = plate(left, right, 16, -2, 80, 51, mode === 'boven' ? 1.5 : 1, 324)
      head(
        p,
        south
          ? 'RESTAURATEURSWONING'
          : northEnd
            ? 'BEAMBTENWONING'
            : gallery
              ? 'GAANDERIJEN'
              : 'HOOFDGEBOUW',
      )
      north(p)
      if (south || mode === 'boven') {
        woningZ(p)
        p.top('Z-06', 'Keuken', -52.8, 12, south ? 0.23 : 0.14)
        p.low('Z-02', 'Zuidtoren', -45.93, 4.7, south ? 0.64 : 0.13)
        if (south) {
          p.top('Z-08', 'Provisie', -45.5, 12, 0.59)
          p.top('Z-10', 'Vertrek', -42.5, 12, 0.76)
          p.inside('Z-12', 'Voorkamer', -54.5, 2.8)
          p.inside('Z-13', 'Kamer', -49.4, 2.8)
          p.inside('Z-11', 'Middenkamer', -55, 7.3)
          p.inside('Z-05', 'Portaal', -49, 7.3)
          p.inside('Z-16', 'Berging', -42.5, 4.9)
          p.inside('Z-18', 'Zolder', -39, 7.3)
          p.low('Z-14', 'Kast', -47.1, 4.7, 0.47)
          p.low('Z-15', 'Privaat', -44.65, 4.9, 0.8)
        }
      }
      if (northEnd || mode === 'boven') {
        woningN(p)
        p.top('N-07', 'Perronkamer', 47.55, 13, northEnd ? 0.49 : 0.84)
        p.low('N-02', 'Noordtoren', 54, 5, northEnd ? 0.85 : 0.91)
        if (northEnd) {
          p.inside('N-06', 'Keuken', 52.6, 12.6)
          p.inside('N-05', 'Portaal', 50.5, 8.2)
          p.inside('N-10', 'Voorkamer', 47.5, 3.7)
          p.inside('N-11', 'Kabinet', 52.6, 1.9)
          p.inside('N-08', 'Kamer', 46.45, 8.25)
          p.inside('N-14', 'Zolder', 42, 12)
          p.low('N-09', 'Zoldertrap', 43.8, 8.2, 0.18)
        }
      }
      if (!south && !northEnd) {
        if (mode === 'boven') {
          p.r('Z-18', -37.4, 1.3, -15, 15.4)
          p.r('N-14', 15, 1.3, 40, 15.4)
          p.inside('Z-18', 'Zuidzolder', -27.9, 8.2)
          p.inside('N-14', 'Noordzolder', 29, 8.2)
        }
        context(p, -15, 0, 15, 15.4)
        p.r('B1-09', -15, 14.1, 15, 15.4)
        p.r('B1-10', -15, 0, 15, 1)
        p.poly('A4-02', p.oct(16.55, 0.2, 1.91))
        p.spiral(16.55, 0.2, 1.3)
        p.inside('', 'Open hal', 0, 7.6)
        p.top('B1-09', 'Perrongaanderij', 0, 14.8, 0.49)
        p.low('B1-10', 'Pleingaanderij', 0, 0.5, 0.44)
        p.low('A4-02', 'Traptoren', 16.5, 0.25, gallery ? 0.87 : 0.68)
      }
      p.finish()
    }
    if (mode === 'boven' || mode === 'machinist') {
      const p = plate(
        -0.6,
        mode === 'boven' ? 20 : 8.2,
        8.4,
        -0.3,
        38,
        22,
        1,
        mode === 'boven' ? 193 : 302,
      )
      head(p, 'MACHINISTENWONING · ONTWERP 1892')
      p.r('M-02', 0, 3.8, 3.8, 7.3)
      p.r('M-03', 0, 7.3, 2.52, 8.18)
      p.poly('M-04', [
        [3.8, 3.8],
        [7.6, 3.8],
        [7.6, 7.3],
        [5.06, 7.3],
        [5.06, 6.51],
        [3.8, 6.51],
      ])
      p.r('M-05', 0, 0, 5.04, 3.8)
      p.r('M-01', 5.04, 0, 7.6, 3.8)
      p.draw(
        'M5.04 0H6.06V2.54H5.04 M5.06 6.7H7.6 M6.8 7.3V6.7 M6.36 3.8V4.41H7.6 M5.04 1.3H4.57V2.41H5.04',
      )
      p.steps(5.04, 1.05, 6.06, 2.54, 8)
      p.inside('M-02', 'Kamer', 1.9, 5.53)
      p.inside('M-03', 'Alkoof', 1.26, 7.74, 0, 11)
      p.inside('M-04', 'Keuken?', 5.7, 5.51)
      p.inside('M-05', 'Voorkamer', 2.24, 1.88)
      p.inside('M-01', 'Overloop', 6.39, 3, 0, 11.3)
      if (mode === 'boven') {
        p.inside('', 'Boven de snelgoederenloods', 14, 5.4)
        p.inside('', 'Indeling na de brand van 1934 onzeker', 14, 4.1, 0, 11.8)
        p.inside('', 'De trap is nog vermeld in 1937.', 14, 2.9, 0, 11.8)
      }
      p.finish()
    }
  }
  if (level === 'kap') {
    if (mode !== 'loodskap') {
      const p = plate(-59, 56, 16, -0.6, 80, 52, 1.55, 210)
      head(p, 'HOOFDGEBOUW')
      north(p)
      p.r('Z-18', -40.85, 1.3, -15, 15.4)
      p.r('N-14', 15, 1.3, 44.3, 15.4)
      p.r('Z-19', -58, 0.3, -40.85, 15.4)
      p.r('N-15', 44.3, 0.3, 54.55, 15.4)
      p.r('B1-11', -15, 0, 15, 15.4)
      p.top('Z-19', 'Kap zuidwoning', -49, 12, 0.17)
      p.top('N-15', 'Kap noordwoning', 49, 12, 0.83)
      p.inside('Z-18', 'Zuidzolder', -28, 8.3)
      p.inside('N-14', 'Noordzolder', 29.5, 8.3)
      p.inside('B1-11', 'Halkap', 0, 8.3)
      p.low('B1-11', 'Gevelklok · toegang onzeker', 0, 1, 0.51)
      p.finish()
    }
    if (mode !== 'vleugels') {
      const p = plate(-1, 12, 8, -0.4, 39, 22, 1, 163)
      head(p, 'SNELGOEDERENLOODS · 1937')
      p.r('M-06', 1, 0, 10, 7.3)
      p.inside('M-06', 'Zolder boven de loods|Indeling onbekend', 5.5, 3.65)
      p.finish()
    }
  }
  if (level === 'torens') {
    const rows = [
      ['voet', 'Voet en trap'],
      ['bordes', 'Bordes'],
      ['bovenbouw', 'Bovenbouw'],
      ['spits', 'Spits'],
    ]
    const all = mode === 'torenplan'
    const p = plate(0, 32, all ? 14 : 4, 0, 43, 12, 1, all ? 362 : 128)
    for (const [x, key, name] of [
      [9, 'Z', 'Zuidtoren'],
      [18, 'A4', 'Hoge traptoren'],
      [27, 'N', 'Noordtoren'],
    ]) {
      p.textAt('', name, p.px(x), 19, { size: 13 })
      for (const [i, [slug, label]] of rows.entries()) {
        if (!all && slug !== mode) continue
        const y = all ? 1.8 + i * 3.48 : 2,
          k = key + '-0' + (i + 1)
        if (x === 9) p.textAt('', label, 7, p.py(y), { anchor: 'start', size: 12.5 })
        p.poly(k, p.oct(x, y, 1.52))
        if (i === 2) p.circle(x, y, 0.99, 'none')
        if (i === 3) p.inside(k, '?', x, y)
        if (i < 2 && key !== 'N') p.spiral(x, y, 1.05)
        if (i < 2 && key === 'N') p.steps(x - 0.93, y - 0.78, x + 0.93, y + 0.78, 7, true)
        p.inside(k, k, x + 2.7, y, 0, 11.8)
      }
    }
    p.finish()
  }
}

// Gemeenschappelijk assenstelsel van de schematische atlas. De voorgevel van de hal
// ligt op y=0. Het midden van de hal ligt op x=0. Noord is rechts op alle kaarten.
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
const firstLayer = (fl) => (fl === 'overzicht' ? 'all' : Object.keys(floors[fl].views)[0])
const isLayer = (fl, id) => id === firstLayer(fl) || (fl === 'torens' && Object.hasOwn(stages, id))
function stationPlan(level, plate, w, parts, stage) {
  const { main, douane, goederen, ketel, sporen, woningZ, woningN } = parts
  // Op alle lagen dezelfde marge en een gelijke schaal voor x en y.
  const p = plate(-100, 116, 67, -5, 36, 55, 1, 1e6)
  const { px, py, inside, note, height } = p
  const alignedGroup = p.g
  p.svg.setAttribute('data-aligned', 'true')
  alignedGroup.setAttribute('data-station', '')
  const top = (k, label, x, y, f) => note(k, label, x, y, w * f, 14)
  const bottom = (k, label, x, y, f) => note(k, label, x, y, w * f, height - 32)
  const label = (k, t, x, y, l, m) => note(k, t, x, y, px(l), py(m))
  const context = (x, y, X, Y) => p.draw(p.box(x, y, X, Y), 'trace')
  p.textAt('', 'N →', w - 10, 15, { muted: true, size: 11, anchor: 'end' })
  p.textAt('', 'STATIONSPLEIN', px(0), height - 9, { size: 11.2, muted: true })
  // De begane grond blijft als lichtgrijze onderlegger herkenbaar. Deze lijnen
  // zijn geen onderdelen van de actieve laag en ontvangen geen klik of focus.
  const trace = {
    ...p,
    r: (_, x, y, X, Y) => context(x, y, X, Y),
    poly: (_, points) => p.draw('M' + points.map((pt) => pt.join(' ')).join('L') + 'Z', 'trace'),
    shape: (_, d) => p.draw(d, 'trace'),
    draw() {},
    wall() {},
    steps() {},
    line() {},
    circle() {},
    spiral() {},
  }
  const ground = level === 'overzicht' || level === 'begane-grond'
  if (ground) {
    sporen(p)
    douane(p)
    goederen(p)
    ketel(p)
    main(p)
    top('C5-04', 'Wachthuisjes', -29, 58, 0.32)
    top('C5-08', 'Seinhuis', 17, 58, 0.55)
    top('C5-09', 'Toiletten', 29, 58, 0.74)
    inside('', 'Middenperron', -74, 57.5, 0, 11.8)
    inside('', 'Hoofdperron', 31, 22.3, 0, 11.8)
    if (level === 'overzicht') {
      inside('C4-04', 'Tunnel', -11, 42.2, 0, 11.5)
      p.line(-3, 42.2, -0.5, 42.2)
    }
    inside('', 'Liftopeningen', 26, 42.2, 0, 11.5)
    for (const target of [55.1, 20.8]) {
      p.line(8.5, target, 26 - 41 / p.scale, 42.2, 'lead')
      p.circle(8.5, target, 1.7 / p.scale, 'var(--sign)')
    }
    label('D2-10', 'Tussenruimte', 64.6, 26.8, 66, 42.2)
    label('D3-09', 'Wenteltrap', 93.6, 17.1, 97, 42.2)
    bottom('D1-01', 'Douane', -80, 22, 0.074)
    bottom('B2-01', 'Wachtzaal 3e kl.', -53, 7, 0.21)
    bottom('B4-01', 'Restauratie', -36, 6, 0.35)
    bottom('B1-04', 'Hal', 0, 6, 0.465)
    bottom('B9-06', 'Post', 40, 5, 0.641)
    bottom('D2-11', 'Goederenloods', 72, 21, 0.794)
    bottom('D3-01', 'Ketelhuis', 100, 26, 0.94)
  } else {
    context(-98, 49.5, 114, 65.4)
    context(-58, 15.71, 55, 28.64)
    for (const y of [31.3, 38.2, 46.6]) {
      for (const a of [-0.7, 0.7]) p.line(-98, y + a, 114, y + a, 'faintRail')
    }
    main(trace)
    douane(trace)
    goederen(trace)
    ketel(trace)
    inside('', 'Middenperron', -74, 57.5, 0, 11.6)
    if (level !== 'ondergronds') inside('', 'Hoofdperron', 29, 22, 0, 11.6)
  }
  if (level === 'ondergronds') {
    // Hergebruik de oorspronkelijke perronassen, trappen en hellingen zonder de opstallen.
    const underground = { ...trace }
    for (const method of ['r', 'poly', 'shape']) {
      underground[method] = (id, ...coords) => {
        if (levelsFor(id).includes('ondergronds')) p[method](id, ...coords)
      }
    }
    sporen(underground)
    p.steps(-26.1, 21.5, -22.2, 24.1, 5)
    p.steps(-1, 19, 4.5, 24.1, 9)
    p.steps(-8.2, 56.3, -0.5, 60, 8, true)
    top('C5-02', 'Zuidhelling', -33, 58, 0.24)
    top('C5-01', 'Perrontrap', -4, 58, 0.39)
    top('C5-06', 'Liftopening', 9, 55, 0.55)
    top('C5-03', 'Noordhelling', 37, 58, 0.72)
    label('C4-01', 'Helling', -32, 26, -54, 40)
    label('C4-04', 'Reizigers', 1.8, 38, -17, 40)
    label('C4-05', 'Bagage', 7, 38, 23, 40)
    label('C4-06', 'Liftopening', 8.5, 20.5, 30, 7)
    // 3202 en 3203. De keldertrap en spiltrap geven de plek aan, niet de
    // begaanbaarheid van de vakken aan de perronzijde of onder het buffet.
    p.r('B3-05', -58, 0.3, -47.5, 9.1)
    p.r('B3-07', -58, 9.1, -47.5, 15.4)
    p.r('B3-08', -47.5, 4.4, -41, 15.4)
    p.r('B3-06', -53.6, -0.85, -49.6, 0.3)
    p.steps(-52.4, -0.85, -49.6, 0.3, 7, true)
    p.poly('B3-04', p.oct(-47.55, 4.6, 1.01))
    p.spiral(-47.55, 4.6, 0.79)
    for (const x of [-54.2, -50.9]) p.circle(x, 4.8, 0.22)
    bottom('B3-05', 'Kelder wachtzaal', -54, 5, 0.16)
    bottom('B3-08', 'Onder buffet?', -44.3, 8, 0.33)
    bottom('C4-03', 'Tunneltrap', 1.5, 21, 0.49)
    // De loodskelder en de overwelving zijn gelokaliseerd bij de trappen.
    // Een vraagteken als verwijzing voorkomt een verzonnen plattegrond.
    p.r('D2-19', 84.25, 13.85, 87.3, 15.71)
    p.steps(84.25, 13.85, 87.3, 15.71, 8, true)
    p.r('D3-09', 92.4, 16, 94.76, 18.4)
    p.spiral(93.58, 17.22, 0.84)
    for (const [id, x, y, f, t] of [
      ['D2-20', 85.8, 14.8, 0.75, 'Loodskelder?'],
      ['D3-02', 93.58, 17.22, 0.91, 'Ketelhuis?'],
    ]) {
      const symbol = p.poly(id, p.oct(x, y, 3.05))
      symbol.setAttribute('data-locator', '')
      bottom(id, t, x, y, f)
    }
  }
  if (level === 'verdieping') {
    woningZ(p)
    woningN(p)
    p.r('Z-18', -37.4, 1.3, -15, 15.4)
    p.r('N-14', 15, 1.3, 40, 15.4)
    p.r('B1-09', -15, 14.1, 15, 15.4)
    p.r('B1-10', -15, 0, 15, 1)
    p.poly('A4-02', p.oct(16.55, 0.2, 1.91))
    p.spiral(16.55, 0.2, 1.3)
    inside('', 'Open hal', 0, 7.6, 0, 11.6)
    label('Z-06', 'Keuken', -52.8, 12, -60, 40)
    label('B1-09', 'Perrongaanderij', 0, 14.75, 0, 40)
    label('N-07', 'Perronkamer', 47.55, 13, 51, 40)
    bottom('Z-01', 'Zuidtoren', -45.87, 2.19, 0.18)
    bottom('Z-18', 'Zuidzolder', -28, 8, 0.32)
    bottom('B1-10', 'Pleingaanderij', 0, 0.5, 0.456)
    bottom('A4-02', 'Traptoren', 16.55, 0.2, 0.585)
    bottom('N-14', 'Noordzolder', 29, 8, 0.71)
    // 3213. Het ontwerp van 1892 staat bij de uitbouw van D2. De opgemeten
    // trap uit 1937 geeft een aanknopingspunt, geen bewijs voor de oude indeling.
    const x = 81.3,
      y = 8.77
    p.r('M-02', x, y + 3.8, x + 3.8, y + 7.3)
    p.r('M-03', x, y + 7.3, x + 2.52, y + 8.18)
    p.poly(
      'M-04',
      [
        [3.8, 3.8],
        [7.6, 3.8],
        [7.6, 7.3],
        [5.06, 7.3],
        [5.06, 6.51],
        [3.8, 6.51],
      ].map(([u, v]) => [x + u, y + v]),
    )
    p.r('M-05', x, y, x + 5.04, y + 3.8)
    p.r('M-01', x + 5.04, y, x + 7.6, y + 3.8)
    p.steps(x + 5.04, y + 1.05, x + 6.06, y + 2.54, 8)
    bottom('M-01', 'Woning · 1892', x + 6.4, y + 2, 0.895)
  }
  if (level === 'kap') {
    p.r('Z-18', -40.85, 1.3, -15, 15.4)
    p.r('N-14', 15, 1.3, 44.3, 15.4)
    p.r('Z-19', -58, 0.3, -40.85, 15.4)
    p.r('N-15', 44.3, 0.3, 54.55, 15.4)
    p.r('B1-11', -15, 0, 15, 15.4)
    label('Z-19', 'Kap zuidwoning', -49, 12, -57, 40)
    label('B1-11', 'Halkap', 0, 12, 0, 40)
    label('N-15', 'Kap noordwoning', 49, 12, 54, 40)
    bottom('Z-18', 'Zuidzolder', -28, 8, 0.32)
    bottom('N-14', 'Noordzolder', 29, 8, 0.625)
    bottom('B1-11', 'Gevelklok', 0, 0, 0.465)
    // Alleen de loods als zoekgebied. De zoldervloer en schotten zijn niet ingemeten.
    p.r('M-06', 54.56, 15.71, 88.95, 28.64).setAttribute('data-locator', '')
    bottom('M-06', 'Loods · zolderzone', 72, 21, 0.83)
  }
  if (level === 'torens') {
    const i = Object.keys(stages).indexOf(stage)
    for (const [prefix, x, y, r, t] of [
      ['Z', -45.87, 2.19, 1.76, 'Zuidtoren'],
      ['A4', 16.55, 0.2, 1.91, 'Hoge traptoren'],
      ['N', 53.5, 5.4, 2.1, 'Noordtoren'],
    ]) {
      const k = prefix + '-0' + (i + 1)
      if (i === 0 && prefix === 'N') p.r(k, 51, 3.6, 56, 7.25)
      else if (i === 0 && prefix === 'Z') p.r(k, -47.5, 0.4, -44.3, 4.4)
      else p.poly(k, p.oct(x, y, r))
      if (i < 2 && prefix !== 'N') p.spiral(x, y, 1.3)
      if (i < 2 && prefix === 'N') p.steps(52.2, 4.1, 55, 6.6, 7, true)
      if (i === 2) p.circle(x, y, r * 0.75, 'none')
      bottom(k, t, x, y, px(x) / w)
      label(k, stages[stage] + ' · ' + k, x, y, x, 40)
    }
  }
  p.finish()
}

const plekken = [
  ['MBS', 'MBS-wachtlokaal', 178, 350, 181, 289, 174, 'M168 342h20v21h-20z'],
  ['GTN', 'Tramhuisje', 450, 260, 344, 334, 132, 'M414 253l43-29 29 43-43 29z'],
  ['CEL', 'Telefooncel', 558, 290, 555, 360, 127, 'M555 287h6v6h-6z'],
  ['NOORD', 'Rijwielstalling', 702, 268, 726, 359, 166, 'M689 224h28v18h32v60h-32v22h-28z'],
  ['HOK', 'Los hokje', 775, 260, 891, 286, 109, 'M767 255h16v11h-16z'],
  ['D1', 'Douanegebouw', 187, 49, 188, 115, 157, 'M95 17h182v63h-33v18h-68v-18h-33v34h-33v-34h-15z'],
  ['D2', 'Bestelgoederen', 908, 49, 875, 146, 164, 'M827 17h167v98h-41v-35h-126z'],
  ['D3', 'Ketelgebouw', 1048, 81, 1043, 167, 138, 'M1024 17h52v98h-64v-44h12z'],
  ['PIJP', 'Schoorsteen', 1090, 23, 1085, 217, 127, 'M1083 17h14v14h-14z'],
  ['LAAG', 'Laagbouw', 56, 60, 65, 161, 116, 'M18 29h65v76h-65z'],
  ['LOODS', 'Loods en kantoor', 61, 199, 124, 224, 175, 'M7 179h80v29h-80z'],
]
const vroeger = [
  ['REMISE', 'Remise · 1892', 913, 219, 1040, 292, 152, 'M842 221l83-72 97 28-123 113z'],
  ['BUREAU', 'Bureau · 1892', 732, 394, 873, 381, 159, 'M708 378h48v30h-48z'],
  ['STOOM', 'Oud wachthuis · zone', 212, 326, 252, 385, 216, 'M168 290h95v62h-95z'],
]
