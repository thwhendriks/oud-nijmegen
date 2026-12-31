// Rekent het licht van het hele model uit met stralen op de videokaart (Metal), en controleert het model op fouten die je in de
// kijker ziet: dubbele vlakken, naden en plekken waar je door het gebouw heen kijkt.
//
//   licht dubbel <map> [marge in mm] [monsters per m2]     vlakken die op (bijna) dezelfde plek liggen
//   licht kijk <map> <kijklijnen.json>                     kijklijnen, zoals de kijker tekent (zonder achterkanten)
//   licht kanten <map> <ogen.json> [stralen per oog]      welke driehoeken een bezoeker van voren en van achteren ziet
//   licht bak <map> [stralen] [rondes] [delen van namen]   het licht per texel en per hoekpunt, naar licht_<groep>.bin:
//                                                          8 x f16 per plek: hemellicht (3), geldig, weerkaatst zonlicht (3), ruis
//
// <map> komt van licht_vorm.mjs. Assen zoals in de kijker: x langs de gevel, y omhoog, z naar het plein.
import Foundation
import Metal
import simd

struct Groep {
  var kleur: (Float, Float, Float) = (0, 0, 0), soort: UInt32 = 0
  var door: (Float, Float, Float) = (1, 1, 1), strooi: Float = 0
  var gloed: (Float, Float, Float) = (0, 0, 0), eerste: UInt32 = 0
  var cel: UInt32 = 0, px: UInt32 = 0, punt0: UInt32 = 0, vlag: UInt32 = 0
  var glans: (Float, Float, Float) = (0, 0, 0), ruw: Float = 1
}
struct Regel {
  var zon: (Float, Float, Float) = (0, 1, 0), zonHoek: Float = 0
  var zonKleur: (Float, Float, Float) = (0, 0, 0), van: UInt32 = 0
  var start: UInt32 = 0, groepjes: UInt32 = 8, zaad: UInt32 = 0, laatste: UInt32 = 0
  var aantalDrie: UInt32 = 0, vast: UInt32 = 0, extra0: UInt32 = 0, extra1: UInt32 = 0
  var bodem: (Float, Float, Float, Float) = (0, 0, 0, 0), diep: Float = 0, leeg: (Float, Float, Float) = (0, 0, 0)
}
struct Cel { var eerste: UInt32, aantal: UInt32, nummer: UInt32 }
struct Punt { var drie: UInt32, u: Float, v: Float }
struct Lamp { var p: (Float, Float, Float), r: Float, gloed: (Float, Float, Float), rest: Float = 0 }
struct Som { var hemel: (Float, Float, Float), n: Float, zon: (Float, Float, Float), weg: Float, h2: Float, z2: Float }
struct Veeg { var hemel: (Float, Float, Float) = (0, 0, 0), vh: Float = -1, zon: (Float, Float, Float) = (0, 0, 0), vz: Float = 0 }
struct Info { let naam, zone, mat, soort: String; let px, nv, ni: Int; let pos, nor, uv, idx, kl: Int; let kleur, echt, glans, gloed: [Float]; let ruw: Float }

func stop(_ s: String) -> Never { FileHandle.standardError.write((s + "\n").data(using: .utf8)!); exit(1) }
func drie(_ a: [Float]) -> (Float, Float, Float) { (a[0], a[1], a[2]) }
let t00 = Date()
func meld(_ s: String) { print(String(format: "%6.1f s  ", Date().timeIntervalSince(t00)) + s); fflush(stdout) }

// Wat elk soort glas doorlaat, zoals in de bak van Blender (uitvoer.maak_ramen_doorlatend en materialen.lichtdoorlatend).
// Het tweede getal is het deel dat verstrooid wordt en dus geen rechte zonnestraal meer is.
let GLAS: [String: ([Float], Float)] = [
  "cel_glas": ([0.84, 0.86, 0.86], 0),  // E5.3, één vlak per heldere ruit, als blank gevelglas
  "glas": ([0.84, 0.86, 0.86], 0), "glas_lood": ([0.73, 0.76, 0.71], 0), "uurglas": ([0.84, 0.86, 0.82], 0), "matglas": ([0.55, 0.55, 0.45], 0),
  "portaalglas": ([0.8, 0.82, 0.8], 0), "glas_loket": ([0.84, 0.86, 0.86], 0), "ruit": ([0.8, 0.82, 0.8], 0), "kapglas": ([0.644, 0.68, 0.668], 0.38)]
let BLAD: Set<String> = ["loof", "heester", "naaldgroen", "noord_loof", "noord_naald"]
// Wat licht van de achterkant doorlaat: het deel daarvan, in achtsten. Een blad kaatst iets meer terug dan het doorlaat; dunne tule laat
// ongeveer de helft door.
let DOOR: [String: Float] = ["loof": 0.375, "heester": 0.375, "naaldgroen": 0.25, "noord_loof": 0.375, "noord_naald": 0.25, "vitrage": 0.5]
let LUM = SIMD3<Float>(0.2126, 0.7152, 0.0722)
let LIN: [Float] = (0..<256).map { let c = Float($0) / 255; return c <= 0.04045 ? c / 12.92 : pow((c + 0.055) / 1.055, 2.4) }

final class Model {
  let dev: MTLDevice, rij: MTLCommandQueue, lib: MTLLibrary, map: String, vorm: Data
  var info: [Info] = [], G: [Groep] = [], vast = 0
  var nV = 0, nD = 0, nCel = 0
  var bG, bP, bN, bU, bI, bDG: MTLBuffer!
  var dicht: MTLAccelerationStructure!, glas: MTLAccelerationStructure!
  var regel = Regel(), gpu = 0.0
  var hemel: MTLTexture!

  init(_ map: String, _ bron: String) {
    self.map = map
    vorm = try! Data(contentsOf: URL(fileURLWithPath: map + "/vorm.bin"), options: .alwaysMapped)
    dev = MTLCreateSystemDefaultDevice()!; rij = dev.makeCommandQueue()!
    let o = MTLCompileOptions(); o.languageVersion = .version3_1
    do { lib = try dev.makeLibrary(source: String(contentsOfFile: bron, encoding: .utf8), options: o) } catch { stop("\(error)") }
    let j = try! JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: map + "/vorm.json"))) as! [String: Any]
    let lijst = (j["groepen"] as! [[String: Any]]).map { d -> Info in
      let g = { (k: String) in (d[k] as! NSNumber).intValue }, f = { (k: String) in (d[k] as! [NSNumber]).map { $0.floatValue } }
      return Info(naam: d["naam"] as! String, zone: d["zone"] as! String, mat: d["mat"] as! String, soort: d["soort"] as! String, px: g("px"), nv: g("nv"), ni: g("ni"), pos: g("pos"), nor: g("nor"), uv: g("uv"), idx: g("idx"), kl: g("kl"), kleur: f("kleur"), echt: f("echt"), glans: f("glans"), gloed: f("gloed"), ruw: (d["ruw"] as! NSNumber).floatValue)
    }
    info = lijst.filter { $0.soort != "glas" } + lijst.filter { $0.soort == "glas" }
    vast = lijst.filter { $0.soort != "glas" }.count
    nV = info.reduce(0) { $0 + $1.nv }; nD = info.reduce(0) { $0 + $1.ni } / 3
    func buf(_ n: Int) -> MTLBuffer { dev.makeBuffer(length: max(16, n), options: .storageModeShared)! }
    bP = buf(nV * 12); bN = buf(nV * 12); bU = buf(nV * 8); bI = buf(nD * 12); bDG = buf(nD * 4); bG = buf(info.count * MemoryLayout<Groep>.stride)
    let I = bI.contents().bindMemory(to: UInt32.self, capacity: nD * 3), DG = bDG.contents().bindMemory(to: UInt32.self, capacity: nD)
    var v0 = 0, d0 = 0
    vorm.withUnsafeBytes { (ruw: UnsafeRawBufferPointer) in
      for (k, g) in info.enumerated() {
        memcpy(bP.contents() + v0 * 12, ruw.baseAddress! + g.pos, g.nv * 12); memcpy(bN.contents() + v0 * 12, ruw.baseAddress! + g.nor, g.nv * 12)
        if g.uv >= 0 { memcpy(bU.contents() + v0 * 8, ruw.baseAddress! + g.uv, g.nv * 8) }
        let i = (ruw.baseAddress! + g.idx).assumingMemoryBound(to: UInt32.self)
        for q in 0..<g.ni { I[d0 * 3 + q] = i[q] + UInt32(v0) }
        for q in 0..<g.ni / 3 { DG[d0 + q] = UInt32(k) }
        var q = Groep(); q.kleur = drie(g.echt); q.glans = drie(g.glans); q.ruw = g.ruw; q.gloed = drie(g.gloed); q.eerste = UInt32(d0); q.punt0 = UInt32(v0); q.cel = UInt32(nCel)
        q.soort = g.soort == "lm" ? 1 : g.soort == "glas" ? 2 : 0; q.px = UInt32(g.px); q.vlag = BLAD.contains(g.mat) ? 1 : 0
        if let x = GLAS[g.mat], q.soort == 2 { q.door = drie(x.0); q.strooi = x.1 } else if q.soort == 2 { meld("onbekend glas \(g.mat)") }
        if q.soort != 2 { q.strooi = DOOR[g.mat] ?? 0 }
        G.append(q)
        if q.soort == 1 { nCel += g.px * g.px } else if q.soort == 0 { nCel += g.nv }
        v0 += g.nv; d0 += g.ni / 3
      }
    }
    memcpy(bG.contents(), G, G.count * MemoryLayout<Groep>.stride)
    let zon = j["zon"] as! [String: Any], r = (zon["richting"] as! [NSNumber]).map { $0.floatValue }, k = (zon["kleur"] as! [NSNumber]).map { $0.floatValue }, s = (zon["sterkte"] as! NSNumber).floatValue
    let n = simd_normalize(SIMD3(r[0], r[1], r[2]))
    regel.zon = (n.x, n.y, n.z); regel.zonKleur = (k[0] * s, k[1] * s, k[2] * s); regel.zonHoek = 0.6 * .pi / 180; regel.vast = UInt32(vast); regel.aantalDrie = UInt32(nD)
    // Het grondvlak: alles wat laag bij de grond ligt. Een straal die daaronder uit het model valt, valt in de aarde.
    var van = SIMD3<Float>(repeating: 1e9), tot = -van
    for i in 0..<nV { let p = punt(i); if p.y < 1 { van = simd_min(van, p); tot = simd_max(tot, p) } }
    regel.bodem = (van.x, tot.x, van.z, tot.z); regel.diep = van.y - 0.1
    let td = MTLTextureDescriptor.texture2DDescriptor(pixelFormat: .rgba32Float, width: 1024, height: 512, mipmapped: false); td.usage = .shaderRead; td.storageMode = .shared
    hemel = dev.makeTexture(descriptor: td)!
    let lucht = try! Data(contentsOf: URL(fileURLWithPath: map + "/hemel.bin"))
    lucht.withUnsafeBytes { hemel.replace(region: MTLRegionMake2D(0, 0, 1024, 512), mipmapLevel: 0, withBytes: $0.baseAddress!, bytesPerRow: 1024 * 16) }
    dicht = boom(0..<vast); glas = boom(vast..<info.count)
    meld("\(info.count) groepen, \(nD) driehoeken, \(nV) punten; \(dicht.size / 1_000_000) MB zoekboom")
  }

  func boom(_ welke: Range<Int>) -> MTLAccelerationStructure {
    let d = MTLPrimitiveAccelerationStructureDescriptor()
    d.geometryDescriptors = welke.map { k in
      let g = MTLAccelerationStructureTriangleGeometryDescriptor()
      g.vertexBuffer = bP; g.vertexStride = 12; g.vertexFormat = .float3; g.indexBuffer = bI; g.indexType = .uint32; g.indexBufferOffset = Int(G[k].eerste) * 12; g.triangleCount = info[k].ni / 3; g.opaque = true
      return g
    }
    let m = dev.accelerationStructureSizes(descriptor: d), a = dev.makeAccelerationStructure(size: m.accelerationStructureSize)!, werk = dev.makeBuffer(length: m.buildScratchBufferSize, options: .storageModePrivate)!
    let c = rij.makeCommandBuffer()!, e = c.makeAccelerationStructureCommandEncoder()!
    e.build(accelerationStructure: a, descriptor: d, scratchBuffer: werk, scratchBufferOffset: 0); e.endEncoding(); c.commit(); c.waitUntilCompleted()
    if let f = c.error { stop("zoekboom: \(f)") }
    return a
  }

  func pijp(_ naam: String) -> MTLComputePipelineState { do { return try dev.makeComputePipelineState(function: lib.makeFunction(name: naam)!) } catch { stop("\(naam): \(error)") } }

  /// Draait een programma over n plekken. De gedeelde tabellen staan altijd op dezelfde nummers.
  /// Loopt een ander programma op de videokaart vast, dan breekt macOS ook deze opdrachten af ("innocent victim"): dan nog eens.
  func draai(_ p: MTLComputePipelineState, _ n: Int, _ r: Regel, _ extra: [(Int, MTLBuffer)], vlak: Bool = false) {
    for poging in 1...6 {
      let c = rij.makeCommandBuffer()!, e = c.makeComputeCommandEncoder()!
      var q = r
      e.setComputePipelineState(p); e.setBytes(&q, length: MemoryLayout<Regel>.stride, index: 0)
      for (i, b) in [(1, bG), (2, bP), (3, bN), (4, bU), (5, bI), (10, bDG)] { e.setBuffer(b, offset: 0, index: i) }
      for (i, b) in extra { e.setBuffer(b, offset: 0, index: i) }
      e.setAccelerationStructure(dicht, bufferIndex: 11); e.setAccelerationStructure(glas, bufferIndex: 12); e.setTexture(hemel, index: 0)
      if vlak { e.dispatchThreads(MTLSize(width: n, height: n, depth: 1), threadsPerThreadgroup: MTLSize(width: 8, height: 8, depth: 1)) }
      else { e.dispatchThreads(MTLSize(width: n, height: 1, depth: 1), threadsPerThreadgroup: MTLSize(width: min(64, p.maxTotalThreadsPerThreadgroup), height: 1, depth: 1)) }
      e.endEncoding(); c.commit(); c.waitUntilCompleted()
      guard let f = c.error else { gpu += c.gpuEndTime - c.gpuStartTime; return }
      if poging == 6 { stop("\(f)") }
      meld("videokaart: \(f.localizedDescription); nog eens (\(poging + 1))")
      Thread.sleep(forTimeInterval: Double(poging) * 2)
    }
  }
  func buf<T>(_ a: [T]) -> MTLBuffer { a.withUnsafeBytes { dev.makeBuffer(bytes: $0.baseAddress!, length: max(16, $0.count), options: .storageModeShared)! } }
  func leeg(_ n: Int) -> MTLBuffer { dev.makeBuffer(length: max(16, n), options: .storageModeShared)! }
  func punt(_ i: Int) -> SIMD3<Float> { let p = bP.contents().assumingMemoryBound(to: Float.self); return SIMD3(p[i * 3], p[i * 3 + 1], p[i * 3 + 2]) }
}

// ---------------------------------------------------------------- dubbele vlakken
struct Dubbel { var g: UInt32, afstand: Float, p: SIMD3<Float>, zicht: UInt32, ander: UInt32 }
/// Een plek waar twee vlakken binnen de marge van elkaar liggen (voor voorrang.py): twee driehoeken en hoe ver de andere erachter ligt (m).
struct Paar { var drie: UInt32, ander: UInt32, afstand: Float, zicht: UInt32, opp: Float, x: Float, y: Float, z: Float }
let ZELFDE: Float = 0.00025                          // m: dichter bij elkaar is hetzelfde vlak
func dubbel(_ m: Model, marge: Float, dichtheid: Float) {
  let I = m.bI.contents().assumingMemoryBound(to: UInt32.self), DG = m.bDG.contents().assumingMemoryBound(to: UInt32.self)
  var toeval = SystemRandomNumberGenerator()
  var Q: [Punt] = [], opp: [Float] = []
  for d in 0..<Int(m.G[m.vast - 1].eerste) + m.info[m.vast - 1].ni / 3 {
    let a = m.punt(Int(I[d * 3])), b = m.punt(Int(I[d * 3 + 1])), c = m.punt(Int(I[d * 3 + 2])), o = simd_length(simd_cross(b - a, c - a)) / 2
    if BLAD.contains(m.info[Int(DG[d])].mat) { continue }
    let n = max(1, Int(o * dichtheid + Float.random(in: 0..<1, using: &toeval)))          // elke driehoek minstens een keer
    for _ in 0..<min(n, 4000) { var u = Float.random(in: 0..<1, using: &toeval), v = Float.random(in: 0..<1, using: &toeval); if u + v > 1 { u = 1 - u; v = 1 - v }; Q.append(Punt(drie: UInt32(d), u: u, v: v)); opp.append(o / Float(min(n, 4000))) }
  }
  meld("\(Q.count) monsterpunten")
  let p = m.pijp("dubbel"), uit = m.leeg(Q.count * MemoryLayout<Dubbel>.stride), bQ = m.buf(Q)
  let blok = 400_000, tussen = m.leeg(blok * MemoryLayout<Dubbel>.stride)
  for van in stride(from: 0, to: Q.count, by: blok) {
    var r = m.regel; r.van = UInt32(van); r.extra0 = marge.bitPattern
    let n = min(blok, Q.count - van)
    m.draai(p, n, r, [(7, bQ), (8, tussen)])
    memcpy(uit.contents() + van * MemoryLayout<Dubbel>.stride, tussen.contents(), n * MemoryLayout<Dubbel>.stride)
  }
  let R = uit.contents().assumingMemoryBound(to: Dubbel.self)
  var som: [String: (Float, Int, [String: Float], Float, Float)] = [:]
  var lijst: [Paar] = []
  for i in 0..<Q.count where R[i].g != ~0 {
    lijst.append(Paar(drie: Q[i].drie, ander: R[i].ander, afstand: R[i].afstand, zicht: R[i].zicht, opp: opp[i], x: R[i].p.x, y: R[i].p.y, z: R[i].p.z))
    if R[i].zicht < 4 || abs(R[i].afstand) > ZELFDE { continue }
    let a = m.info[Int(DG[Int(Q[i].drie)])].naam, b = m.info[Int(R[i].g)].naam, s = a < b ? a + " + " + b : b + " + " + a
    let k = String(format: "%.0f/%.0f/%.0f", R[i].p.x / 4, R[i].p.y / 4, R[i].p.z / 4)
    var t = som[s] ?? (0, 0, [:], 1, -1)
    t.0 += opp[i]; t.1 += 1; t.2[k, default: 0] += opp[i]; let v = a < b ? R[i].afstand : -R[i].afstand; t.3 = min(t.3, v); t.4 = max(t.4, v)
    som[s] = t
  }
  print("  m2    aantal  afstand (mm)     groepen                                   waar (x, hoogte, z naar het plein; blokken van 4 m)")
  for (s, t) in som.sorted(by: { $0.value.0 > $1.value.0 }).prefix(60) {
    let waar = t.2.sorted { $0.value > $1.value }.prefix(4).map { k, v in "(" + k.split(separator: "/").map { String(Int($0)! * 4) }.joined(separator: ", ") + String(format: "): %.1f", v) }.joined(separator: "  ")
    print(String(format: "%7.2f %6d  %5.2f..%5.2f   ", t.0, t.1, t.3 * 1000, t.4 * 1000) + s.padding(toLength: 58, withPad: " ", startingAt: 0) + waar)
  }
  lijst.withUnsafeBytes { FileManager.default.createFile(atPath: m.map + "/dubbel.bin", contents: Data($0)) }
}

// ---------------------------------------------------------------- kijklijnen
struct Blik { var oog: (Float, Float, Float), ver: Float, richting: (Float, Float, Float), g: UInt32, drie: UInt32, glas: UInt32, achterG: UInt32, achterVer: Float }
/// In: {"reeksen": [{"naam", "oog": [[x,y,z]...], "doel": [[x,y,z]...]}]}: van elk oog naar elk doel. Uit: per straal de groep en de plek.
func kijk(_ m: Model, _ pad: String) {
  let j = try! JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: pad))) as! [String: Any], p = m.pijp("kijk")
  var uit: [[String: Any]] = []
  for r in j["reeksen"] as! [[String: Any]] {
    let naar = { (k: String) in (r[k] as! [[NSNumber]]).map { SIMD3($0[0].floatValue, $0[1].floatValue, $0[2].floatValue) } }
    var B: [Blik] = []
    let ogen = naar("oog"), doelen = naar("doel"), los = r["los"] as? Bool ?? false
    for (i, o) in ogen.enumerated() { for d in los ? [doelen[i]] : doelen { let n = simd_normalize(d - o); B.append(Blik(oog: (o.x, o.y, o.z), ver: 0, richting: (n.x, n.y, n.z), g: 0, drie: 0, glas: 0, achterG: 0, achterVer: 0)) } }
    let b = m.buf(B), blok = 1_000_000
    for van in stride(from: 0, to: B.count, by: blok) {
      let n = min(blok, B.count - van), stuk = m.leeg(n * MemoryLayout<Blik>.stride)
      memcpy(stuk.contents(), b.contents() + van * MemoryLayout<Blik>.stride, n * MemoryLayout<Blik>.stride)
      m.draai(p, n, m.regel, [(8, stuk)])
      memcpy(b.contents() + van * MemoryLayout<Blik>.stride, stuk.contents(), n * MemoryLayout<Blik>.stride)
    }
    let R = b.contents().assumingMemoryBound(to: Blik.self)
    let ruw = Data(bytes: R, count: B.count * MemoryLayout<Blik>.stride), naam = r["naam"] as! String
    try! ruw.write(to: URL(fileURLWithPath: m.map + "/kijk_\(naam).bin"))
    uit.append(["naam": naam, "aantal": B.count])
    meld("\(naam): \(B.count) kijklijnen")
  }
  try! JSONSerialization.data(withJSONObject: ["reeksen": uit, "groepen": m.info.map { $0.naam }, "vast": m.vast]).write(to: URL(fileURLWithPath: m.map + "/kijk.json"))
}

// ---------------------------------------------------------------- het licht
/// Voor elke texel die een driehoek raakt (of er hoogstens een texel naast ligt): welke driehoek en waar daarin.
func texels(_ m: Model, _ k: Int) -> ([Cel], [Punt]) {
  let g = m.info[k], q = m.G[k], px = g.px, U = m.bU.contents().assumingMemoryBound(to: SIMD2<Float>.self), I = m.bI.contents().assumingMemoryBound(to: UInt32.self)
  var beste = [Float](repeating: .infinity, count: px * px), P = [Punt](repeating: Punt(drie: 0, u: 0, v: 0), count: px * px)
  let P1 = Float(px)
  func dichtst(_ x: SIMD2<Float>, _ a: SIMD2<Float>, _ b: SIMD2<Float>, _ c: SIMD2<Float>) -> (Float, Float, Float) {
    let e = b - a, f = c - a, d = x - a, det = e.x * f.y - e.y * f.x
    if abs(det) > 1e-12 { let u = (d.x * f.y - d.y * f.x) / det, v = (e.x * d.y - e.y * d.x) / det; if u >= 0 && v >= 0 && u + v <= 1 { return (0, u, v) } }
    var r: (Float, Float, Float) = (.infinity, 0, 0)
    func rand(_ s: SIMD2<Float>, _ t: SIMD2<Float>, _ us: SIMD2<Float>, _ ut: SIMD2<Float>) {
      let l = t - s, w = max(0, min(1, simd_dot(x - s, l) / max(1e-12, simd_dot(l, l)))), h = s + l * w, a2 = simd_length_squared(x - h), uv = us + (ut - us) * w
      if a2 < r.0 { r = (a2, uv.x, uv.y) }
    }
    rand(a, b, SIMD2(0, 0), SIMD2(1, 0)); rand(b, c, SIMD2(1, 0), SIMD2(0, 1)); rand(c, a, SIMD2(0, 1), SIMD2(0, 0))
    return r
  }
  for d in Int(q.eerste)..<Int(q.eerste) + g.ni / 3 {
    let a = U[Int(I[d * 3])] * P1 - 0.5, b = U[Int(I[d * 3 + 1])] * P1 - 0.5, c = U[Int(I[d * 3 + 2])] * P1 - 0.5
    let lo = simd_min(a, simd_min(b, c)) - 1.01, hi = simd_max(a, simd_max(b, c)) + 1.01
    let x0 = max(0, Int(lo.x.rounded(.up))), x1 = min(px - 1, Int(hi.x.rounded(.down))), y0 = max(0, Int(lo.y.rounded(.up))), y1 = min(px - 1, Int(hi.y.rounded(.down)))
    if x0 > x1 || y0 > y1 { continue }
    for y in y0...y1 { for x in x0...x1 {
      let r = dichtst(SIMD2(Float(x), Float(y)), a, b, c), i = y * px + x
      if r.0 <= 1.02 && r.0 < beste[i] { beste[i] = r.0; P[i] = Punt(drie: UInt32(d), u: r.1, v: r.2) }
    } }
  }
  var C: [Cel] = [], Q: [Punt] = []
  for i in 0..<px * px where beste[i] < .infinity { C.append(Cel(eerste: UInt32(Q.count), aantal: 1, nummer: q.cel + UInt32(i))); Q.append(P[i]) }
  return (C, Q)
}
/// Voor elk hoekpunt: de driehoeken die eraan vastzitten (hoogstens acht).
func hoekpunten(_ m: Model, _ k: Int) -> ([Cel], [Punt]) {
  let g = m.info[k], q = m.G[k], I = m.bI.contents().assumingMemoryBound(to: UInt32.self), v0 = Int(q.punt0)
  var tel = [UInt32](repeating: 0, count: g.nv + 1)
  for h in Int(q.eerste) * 3..<Int(q.eerste) * 3 + g.ni { tel[Int(I[h]) - v0 + 1] += 1 }
  for i in 0..<g.nv { tel[i + 1] += tel[i] }
  var vul = tel, bij = [UInt32](repeating: 0, count: g.ni)
  for h in Int(q.eerste) * 3..<Int(q.eerste) * 3 + g.ni { let i = Int(I[h]) - v0; bij[Int(vul[i])] = UInt32(h); vul[i] += 1 }
  var C: [Cel] = [], Q: [Punt] = []
  for i in 0..<g.nv {
    let a = Int(tel[i]), b = Int(tel[i + 1]), n = min(8, b - a)
    C.append(Cel(eerste: UInt32(Q.count), aantal: UInt32(n), nummer: q.cel + UInt32(i)))
    for s in 0..<n { let h = Int(bij[a + s * (b - a) / n]), w = h % 3; Q.append(Punt(drie: UInt32(h / 3), u: w == 1 ? 1 : 0, v: w == 2 ? 1 : 0)) }
  }
  return (C, Q)
}

// ---------------------------------------------------------------- achterkanten
/// Telt vanaf alle ogen naar alle kanten welke driehoeken je ziet. Uit: kanten.bin, per driehoek twee u32: van voren en van achteren.
func kanten(_ m: Model, _ pad: String, stralen: Int) {
  let O = (try! JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: pad))) as! [[NSNumber]]).map { ($0[0].floatValue, $0[1].floatValue, $0[2].floatValue) }
  let p = m.pijp("kanten"), T = m.leeg(m.nD * 8), S = m.leeg(O.count * 4)
  memset(T.contents(), 0, T.length); memset(S.contents(), 0, S.length)
  func ronde(_ ogen: [(Float, Float, Float)], _ n: Int, _ begin: Int, proef: Bool) {
    let b = ogen.withUnsafeBufferPointer { m.dev.makeBuffer(bytes: $0.baseAddress!, length: ogen.count * 12, options: .storageModeShared)! }
    let blok = max(1, 4_000_000 / n)
    for van in stride(from: 0, to: ogen.count, by: blok) {
      var r = m.regel; r.van = UInt32(van); r.groepjes = UInt32(n); r.start = UInt32(begin); r.extra0 = proef ? 1 : 0
      m.draai(p, min(blok, ogen.count - van) * n, r, [(7, b), (8, T), (9, S)])
    }
  }
  ronde(O, 1024, 0, proef: true)
  let s = S.contents().assumingMemoryBound(to: UInt32.self), goed = O.indices.filter { s[$0] < 256 }.map { O[$0] }
  meld("\(goed.count) van de \(O.count) ogen staan vrij")
  let per = 65536
  memset(S.contents(), 0, S.length)
  for begin in stride(from: 0, to: stralen, by: per) { ronde(goed, min(per, stralen - begin), begin, proef: false) }
  try! Data(bytes: T.contents(), count: m.nD * 8).write(to: URL(fileURLWithPath: m.map + "/kanten.bin"))
  try! JSONSerialization.data(withJSONObject: ["groepen": m.info.map { ["naam": $0.naam, "drie": $0.ni / 3] as [String: Any] }, "ogen": goed.enumerated().map { [$1.0, $1.1, $1.2, Float(s[$0]) / Float(stralen)] }, "stralen": stralen]).write(to: URL(fileURLWithPath: m.map + "/kanten.json"))
  meld("\(goed.count * stralen / 1_000_000) miljoen kijklijnen; videokaart \(Int(m.gpu)) s")
}

/// Licht per hoekpunt: neemt de ruis weg door te middelen met punten die er dichtbij liggen en dezelfde kant op kijken.
func gladPunten(_ m: Model, _ k: Int, _ A: UnsafeMutablePointer<Veeg>, straal: Float = 0.3) {
  let g = m.info[k], v0 = Int(m.G[k].punt0), P = m.bP.contents().assumingMemoryBound(to: Float.self), N = m.bN.contents().assumingMemoryBound(to: Float.self)
  func plek(_ i: Int) -> SIMD3<Float> { let q = (v0 + i) * 3; return SIMD3(P[q], P[q + 1], P[q + 2]) }
  func kant(_ i: Int) -> SIMD3<Float> { let q = (v0 + i) * 3; return SIMD3(N[q], N[q + 1], N[q + 2]) }
  func vak(_ p: SIMD3<Float>) -> SIMD3<Int32> { SIMD3<Int32>((p / straal).rounded(.down)) }
  func sleutel(_ c: SIMD3<Int32>) -> UInt32 { UInt32(truncatingIfNeeded: Int(c.x) &* 73856093 ^ Int(c.y) &* 19349663 ^ Int(c.z) &* 83492791) }
  var bits = 10; while (1 << bits) < g.nv * 2 { bits += 1 }
  let masker = UInt32((1 << bits) - 1)
  var begin = [UInt32](repeating: 0, count: (1 << bits) + 1), lijst = [UInt32](repeating: 0, count: g.nv)
  for i in 0..<g.nv { begin[Int(sleutel(vak(plek(i))) & masker) + 1] += 1 }
  for i in 0..<(1 << bits) { begin[i + 1] += begin[i] }
  var vul = begin
  for i in 0..<g.nv { let q = Int(sleutel(vak(plek(i))) & masker); lijst[Int(vul[q])] = UInt32(i); vul[q] += 1 }
  let uit = UnsafeMutablePointer<Veeg>.allocate(capacity: g.nv), stuk = 4096
  begin.withUnsafeBufferPointer { begin in lijst.withUnsafeBufferPointer { lijst in
    DispatchQueue.concurrentPerform(iterations: (g.nv + stuk - 1) / stuk) { s in
      for i in s * stuk..<min(g.nv, (s + 1) * stuk) {
        let p = plek(i), n = kant(i), c = vak(p), a = A[i], is_ = a.vh >= 0
        let lh = simd_dot(SIMD3(a.hemel.0, a.hemel.1, a.hemel.2), LUM), lz = simd_dot(SIMD3(a.zon.0, a.zon.1, a.zon.2), LUM)
        let sh = 3 * (max(a.vh, 0)).squareRoot() + 0.02 * lh + 1e-6, sz = 3 * (max(a.vz, 0)).squareRoot() + 0.02 * lz + 1e-6
        var H = SIMD3<Float>(repeating: 0), Z = H, wh: Float = 0, wz: Float = 0
        for dz in -1...1 { for dy in -1...1 { for dx in -1...1 {
          let c2 = SIMD3<Int32>(c.x + Int32(dx), c.y + Int32(dy), c.z + Int32(dz)), q = Int(sleutel(c2) & masker), van = Int(begin[q]), tot = Int(begin[q + 1])
          var x = van; let sprong = max(1, (tot - van) / 24)       // op dicht snijwerk zijn een paar buren genoeg
          while x < tot {
            let b = Int(lijst[x]); x += sprong
            let r = plek(b) - p, d2 = simd_length_squared(r)
            if d2 > straal * straal || A[b].vh < 0 || vak(plek(b)) != c2 { continue }
            let h = simd_dot(kant(b), n); if h < 0.5 { continue }
            var w = exp(-d2 / (0.32 * straal * straal)) * h * h * h * h * exp(-abs(simd_dot(r, n)) / 0.05)
            let bh = SIMD3(A[b].hemel.0, A[b].hemel.1, A[b].hemel.2), bz = SIMD3(A[b].zon.0, A[b].zon.1, A[b].zon.2)
            if b == i { w = 1 }
            let w1 = is_ ? w * exp(-abs(simd_dot(bh, LUM) - lh) / sh) : w, w2 = is_ ? w * exp(-abs(simd_dot(bz, LUM) - lz) / sz) : w
            H += w1 * bh; wh += w1; Z += w2 * bz; wz += w2
          }
        } } }
        var u = a
        if wh > 0 { H /= wh; u.hemel = (H.x, H.y, H.z); u.vh = max(a.vh, 0) }
        if wz > 0 { Z /= wz; u.zon = (Z.x, Z.y, Z.z) }
        uit[i] = u
      }
    }
  } }
  memcpy(A, uit, g.nv * MemoryLayout<Veeg>.stride); uit.deallocate()
}

/// De brandende lampbollen. Een toevallige straal raakt zo'n bol maar zelden, en dat geeft vlekken: daarom gaat er van elke plek naar elke bol
/// een eigen straal, en tellen ze niet meer mee als een straal ze raakt. Wat licht geeft en geen bol is, telt wel zo mee.
func lampen(_ m: Model) -> [Lamp] {
  var uit: [Lamp] = []
  for (k, g) in m.info.enumerated() where k < m.vast && g.gloed.contains(where: { $0 > 0 }) {
    var doos: [(SIMD3<Float>, SIMD3<Float>)] = []
    for i in 0..<g.nv {
      let p = m.punt(Int(m.G[k].punt0) + i)
      if let j = doos.firstIndex(where: { simd_distance(($0.0 + $0.1) / 2, p) < 1 }) { doos[j] = (simd_min(doos[j].0, p), simd_max(doos[j].1, p)) } else { doos.append((p, p)) }
    }
    let bol = g.nv >= 48 * doos.count && doos.allSatisfy { let d = $0.1 - $0.0; return d.max() < 1 && d.min() > 0.6 * d.max() }
    meld("\(g.naam) geeft licht: " + (bol ? "\(doos.count) lampbollen, elk met een eigen straal" : "geen bol, telt mee als een straal het raakt"))
    if !bol { continue }
    for d in doos { let c = (d.0 + d.1) / 2, r = (d.1 - d.0).max() / 2; uit.append(Lamp(p: (c.x, c.y, c.z), r: r, gloed: drie(g.gloed))) }
    m.G[k].gloed = (0, 0, 0)
  }
  memcpy(m.bG.contents(), m.G, m.G.count * MemoryLayout<Groep>.stride)
  return uit
}

func bak(_ m: Model, hoogst: Int, rondes: Int, alleen: String?) {
  let lijst = lampen(m), bK = m.buf(lijst)
  // Korte opdrachten van hoogstens een kwart seconde: de videokaart moet intussen ook het scherm blijven tekenen.
  let p = m.pijp("bak"), blok = 65_536
  let L = m.leeg(m.nCel * 16), D = m.leeg(m.nCel * 6); memset(L.contents(), 0, m.nCel * 16); memset(D.contents(), 0, m.nCel * 6)
  meld("\(m.nCel) cellen, \(m.nCel * 16 / 1_000_000) MB licht")
  var deel = [([Cel], [Punt])](repeating: ([], []), count: m.vast)
  let slot = NSLock()
  DispatchQueue.concurrentPerform(iterations: m.vast) { k in let r = m.info[k].soort == "lm" ? texels(m, k) : hoekpunten(m, k); slot.lock(); deel[k] = r; slot.unlock() }
  // alles achter elkaar in één tabel
  let nC = deel.reduce(0) { $0 + $1.0.count }, nQ = deel.reduce(0) { $0 + $1.1.count }
  let bC = m.leeg(nC * MemoryLayout<Cel>.stride), bQ = m.leeg(nQ * MemoryLayout<Punt>.stride)
  let C = bC.contents().assumingMemoryBound(to: Cel.self), Q = bQ.contents().assumingMemoryBound(to: Punt.self)
  var c0 = 0, q0 = 0, begin: [Int] = []
  for d in deel { begin.append(c0); for (i, c) in d.0.enumerated() { C[c0 + i] = Cel(eerste: c.eerste + UInt32(q0), aantal: c.aantal, nummer: c.nummer) }; d.1.withUnsafeBufferPointer { if $0.count > 0 { memcpy(Q + q0, $0.baseAddress!, $0.count * MemoryLayout<Punt>.stride) } }; c0 += d.0.count; q0 += d.1.count }
  begin.append(c0); deel = []
  meld("\(nC) plekken om te berekenen, \(nQ) monsterpunten")
  let S = m.leeg(blok * MemoryLayout<Som>.stride), T = S.contents().assumingMemoryBound(to: Som.self)
  let z = m.pijp("zonop"), ruim = blok * 4
  for van in stride(from: 0, to: nC, by: ruim) { var r = m.regel; r.van = UInt32(van); r.groepjes = 8; m.draai(z, min(ruim, nC - van), r, [(6, bC), (7, bQ), (8, L), (9, D)]) }
  meld("zon op elke plek; videokaart \(Int(m.gpu)) s")
  for ronde in 0..<rondes {
    for van in stride(from: 0, to: nC, by: ruim) {
      var r = m.regel; r.van = UInt32(van); r.groepjes = 2; r.zaad = UInt32(ronde + 1); r.extra0 = UInt32(lijst.count)
      m.draai(p, min(ruim, nC - van), r, [(6, bC), (7, bQ), (8, L), (9, S), (13, D), (14, bK)])
    }
    meld("ronde \(ronde + 1): 16 stralen per plek; videokaart \(Int(m.gpu)) s")
  }
  // Een plek die feller is dan de zon zelf op een wit vlak kan niet: dat is een rekenfout, en die verlicht de hele omgeving.
  let licht = L.contents().assumingMemoryBound(to: Float16.self), felst: Float16 = 60
  for k in 0..<m.vast {
    let n = m.info[k].soort == "lm" ? m.info[k].px * m.info[k].px : m.info[k].nv, c = Int(m.G[k].cel)
    var fout = 0
    for i in c..<(c + n) where licht[i * 8 + 3] > 0 { for j in 0..<3 where !(licht[i * 8 + j] < felst) { fout += 1; break } }
    if fout > 0 { meld("LET OP: \(m.info[k].naam) heeft \(fout) plekken die onmogelijk fel zijn") }
  }
  // De laatste ronde, per groep weggeschreven. Een blok krijgt stralen tot de ruis klein genoeg is: in het daglicht is dat gauw, in de
  // hal en de tunnel duurt het langer.
  let ruimte = m.info.map { $0.soort == "lm" ? $0.px * $0.px : $0.nv }.max()!, st = MemoryLayout<Veeg>.stride
  var A = m.leeg(ruimte * st), A2 = m.leeg(ruimte * st)
  let A3 = m.leeg(ruimte * st)
  let B = m.leeg(ruimte * 32), pB = m.pijp("buren"), pV = m.pijp("veeg")
  var stralen = 0
  for k in 0..<m.vast {
    let g = m.info[k], q = m.G[k], lm = g.soort == "lm", t0 = Date(), voor = stralen
    if let a = alleen, !a.split(separator: ",").contains(where: { g.naam.contains($0) }) { continue }
    let n0 = lm ? g.px * g.px : g.nv, uit = A.contents().assumingMemoryBound(to: Veeg.self)
    for i in 0..<n0 { uit[i] = Veeg() }
    for van in stride(from: begin[k], to: begin[k + 1], by: blok) {
      let n = min(blok, begin[k + 1] - van)
      memset(S.contents(), 0, n * MemoryLayout<Som>.stride)
      var s = 0
      while s < hoogst / 8 {
        var r = m.regel; r.van = UInt32(van); r.start = UInt32(s); r.groepjes = 8; r.zaad = 1000; r.laatste = 1; r.extra0 = UInt32(lijst.count)
        m.draai(p, n, r, [(6, bC), (7, bQ), (8, L), (9, S), (13, D), (14, bK)])
        s += 8; stralen += n * 64
        if s < 16 { continue }
        var slecht = 0
        for i in 0..<n where T[i].n > 0 {
          let e = T[i].n / 8, h = simd_dot(SIMD3(T[i].hemel.0, T[i].hemel.1, T[i].hemel.2), LUM) / T[i].n, zz = simd_dot(SIMD3(T[i].zon.0, T[i].zon.1, T[i].zon.2), LUM) / T[i].n
          let v = max(T[i].h2 / e - h * h, 0) + max(T[i].z2 / e - zz * zz, 0), wil = 0.14 * (h + zz + 0.001)
          if v / e > wil * wil { slecht += 1 }
        }
        if slecht * 14 < n { break }
      }
      for i in 0..<n where T[i].n > 0 {
        let t = T[i], f = 1 / t.n, e = t.n / 8, o = Int(C[van + i].nummer - q.cel)
        let h = simd_dot(SIMD3(t.hemel.0, t.hemel.1, t.hemel.2), LUM) * f, zz = simd_dot(SIMD3(t.zon.0, t.zon.1, t.zon.2), LUM) * f
        uit[o] = Veeg(hemel: (t.hemel.0 * f, t.hemel.1 * f, t.hemel.2 * f), vh: max(t.h2 / e - h * h, 0) / max(e - 1, 1), zon: (t.zon.0 * f, t.zon.1 * f, t.zon.2 * f), vz: max(t.z2 / e - zz * zz, 0) / max(e - 1, 1))
      }
    }
    if lm {
      memset(B.contents(), 0, n0 * 32)
      var r = m.regel; r.van = UInt32(begin[k]); r.extra0 = UInt32(k)
      m.draai(pB, begin[k + 1] - begin[k], r, [(6, bC), (7, bQ), (8, B)])
      for stap in [1, 2, 4] { r.extra0 = UInt32(g.px); r.extra1 = UInt32(stap); m.draai(pV, g.px, r, [(6, B), (7, A), (8, A2)], vlak: true); swap(&A, &A2) }
    } else { gladPunten(m, k, uit) }
    let R = A.contents().assumingMemoryBound(to: Veeg.self)
    // Vuil, roet en verkleuring: hoeveel de kleur op deze plek afwijkt van het gemiddelde van het materiaal. De steen of plank zelf komt uit de
    // tegel in de kijker; hier blijven alleen de grote vegen over, dus zonder de toevallige kleur van één steen.
    let K = A2.contents().assumingMemoryBound(to: Veeg.self)
    if g.kl >= 0 {
      m.vorm.withUnsafeBytes { (ruw: UnsafeRawBufferPointer) in
        let c = (ruw.baseAddress! + g.kl).assumingMemoryBound(to: UInt8.self)
        for i in 0..<n0 {
          K[i] = c[i * 4 + 3] == 0 ? Veeg() : Veeg(hemel: (LIN[Int(c[i * 4])] / max(g.kleur[0], 0.005), LIN[Int(c[i * 4 + 1])] / max(g.kleur[1], 0.005), LIN[Int(c[i * 4 + 2])] / max(g.kleur[2], 0.005)), vh: 1e6, zon: (1, 1, 1), vz: 1e6)
        }
      }
      if lm {
        for stap in [1, 2] { var r = m.regel; r.extra0 = UInt32(g.px); r.extra1 = UInt32(stap); m.draai(pV, g.px, r, [(6, B), (7, stap == 1 ? A2 : A3), (8, stap == 1 ? A3 : A2)], vlak: true) }
      } else { gladPunten(m, k, K, straal: 0.5) }
      for i in 0..<n0 where R[i].vh >= 0 && K[i].vh >= 0 {
        let v = K[i].hemel, w = (min(v.0, 4), min(v.1, 4), min(v.2, 4))
        R[i].hemel = (R[i].hemel.0 * w.0, R[i].hemel.1 * w.1, R[i].hemel.2 * w.2); R[i].zon = (R[i].zon.0 * w.0, R[i].zon.1 * w.1, R[i].zon.2 * w.2)
      }
    }
    var half = [Float16](repeating: 0, count: n0 * 8)
    for i in 0..<n0 where R[i].vh >= 0 {
      let v = R[i], o = i * 8, x = [v.hemel.0, v.hemel.1, v.hemel.2, 1, v.zon.0, v.zon.1, v.zon.2, (v.vh + v.vz).squareRoot()]
      for c in 0..<8 { half[o + c] = Float16(min(x[c], 65000)) }
    }
    half.withUnsafeBytes { try! Data($0).write(to: URL(fileURLWithPath: m.map + "/licht_\(g.naam).bin")) }
    let duur = Date().timeIntervalSince(t0)
    if duur > 4 { meld("\(g.naam): \(begin[k + 1] - begin[k]) plekken, gemiddeld \((stralen - voor) / max(1, begin[k + 1] - begin[k])) stralen, \(Int(duur)) s") }
  }
  meld("klaar: \(stralen / 1_000_000) miljoen stralen in de laatste ronde; videokaart \(Int(m.gpu)) s")
}

let a = CommandLine.arguments
if a.count < 3 { stop("gebruik: licht dubbel|kijk|kanten|bak <map> ...") }
let bron = ProcessInfo.processInfo.environment["LICHT_METAL"] ?? URL(fileURLWithPath: a[0]).resolvingSymlinksInPath().deletingLastPathComponent().path + "/licht.metal"
let m = Model(a[2], bron)
switch a[1] {
case "dubbel": dubbel(m, marge: (a.count > 3 ? Float(a[3])! : 5) / 1000, dichtheid: a.count > 4 ? Float(a[4])! : 400)
case "kijk": kijk(m, a[3])
case "kanten": kanten(m, a[3], stralen: a.count > 4 ? Int(a[4])! : 65536)
case "bak": bak(m, hoogst: a.count > 3 ? Int(a[3])! : 1024, rondes: a.count > 4 ? Int(a[4])! : 6, alleen: a.count > 5 ? a[5] : nil)
default: stop("onbekende taak \(a[1])")
}
meld("klaar")
