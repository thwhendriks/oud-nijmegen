// Volgt geluid door het volledige model op de videokaart: miljoenen driehoeken, tienduizenden stralen per plek. Zie klank.metal voor wat er gebeurt en
// videokaart.mjs voor wie het aanroept.
//
//   klankprog <vorm.bin> <opdracht.json> <uitmap>
//
// vorm.bin: kop in JSON met daarachter hoekpunten, driehoeken en per driehoek de stof.
import Foundation
import Metal

func stop(_ s: String) -> Never { FileHandle.standardError.write((s + "\n").data(using: .utf8)!); exit(1) }
let A = CommandLine.arguments
guard A.count > 3 else { stop("gebruik: klankprog <vorm.bin> <opdracht.json> <uitmap>") }
let t0 = Date()
func meld(_ s: String) { FileHandle.standardError.write(String(format: "%6.1f s  %@\n", Date().timeIntervalSince(t0), s).data(using: .utf8)!) }
guard let dev = MTLCreateSystemDefaultDevice(), dev.supportsRaytracing else { stop("deze videokaart kan geen stralen volgen") }
let rij = dev.makeCommandQueue()!

func json(_ d: Data) -> [String: Any] { (try? JSONSerialization.jsonObject(with: d)) as? [String: Any] ?? [:] }
func getallen(_ a: Any?) -> [Float] { (a as? [NSNumber])?.map { $0.floatValue } ?? [] }

// ---- de vorm
let vorm = try! Data(contentsOf: URL(fileURLWithPath: A[1]), options: .alwaysMapped)
let kopL = Int(vorm.withUnsafeBytes { $0.loadUnaligned(fromByteOffset: 0, as: UInt32.self) })
let kop = json(vorm.subdata(in: 4..<(4 + kopL)))
let nV = (kop["punten"] as! NSNumber).intValue, nD = (kop["driehoeken"] as! NSNumber).intValue, begin = 4 + kopL
func stuk(_ van: Int, _ n: Int) -> MTLBuffer { vorm.withUnsafeBytes { dev.makeBuffer(bytes: $0.baseAddress! + van, length: n, options: .storageModeShared)! } }
let bP = stuk(begin, nV * 12), bI = stuk(begin + nV * 12, nD * 12), bV = stuk(begin + nV * 12 + nD * 12, nD)
meld("\(nD) driehoeken")

let lib: MTLLibrary
do { lib = try dev.makeLibrary(source: String(contentsOfFile: (A[0] as NSString).deletingLastPathComponent + "/klank.metal", encoding: .utf8), options: nil) } catch { stop("\(error)") }
func pijp(_ n: String) -> MTLComputePipelineState { do { return try dev.makeComputePipelineState(function: lib.makeFunction(name: n)!) } catch { stop("\(n): \(error)") } }

let geo = MTLAccelerationStructureTriangleGeometryDescriptor()
geo.vertexBuffer = bP; geo.vertexStride = 12; geo.vertexFormat = .float3; geo.indexBuffer = bI; geo.indexType = .uint32; geo.triangleCount = nD; geo.opaque = true
let desc = MTLPrimitiveAccelerationStructureDescriptor(); desc.geometryDescriptors = [geo]
let maten = dev.accelerationStructureSizes(descriptor: desc)
guard let boom = dev.makeAccelerationStructure(size: maten.accelerationStructureSize), let werk = dev.makeBuffer(length: maten.buildScratchBufferSize, options: .storageModePrivate) else { stop("te weinig geheugen voor de boom") }
do {
  let c = rij.makeCommandBuffer()!, e = c.makeAccelerationStructureCommandEncoder()!
  e.build(accelerationStructure: boom, descriptor: desc, scratchBuffer: werk, scratchBufferOffset: 0); e.endEncoding(); c.commit(); c.waitUntilCompleted()
  if let f = c.error { stop("boom: \(f)") }
}
meld("boom klaar, \(maten.accelerationStructureSize >> 20) MB")

/// Geeft hoe lang de videokaart bezig was (s), of nil als macOS de opdracht heeft afgebroken omdat hij het beeldscherm ophield.
func draai(_ p: MTLComputePipelineState, _ n: Int, _ zet: (MTLComputeCommandEncoder) -> Void) -> Double? {
  let c = rij.makeCommandBuffer()!, e = c.makeComputeCommandEncoder()!
  e.setComputePipelineState(p); zet(e)
  e.setBuffer(bP, offset: 0, index: 2); e.setBuffer(bI, offset: 0, index: 3); e.setBuffer(bV, offset: 0, index: 4); e.setAccelerationStructure(boom, bufferIndex: 5)
  e.dispatchThreads(MTLSize(width: n, height: 1, depth: 1), threadsPerThreadgroup: MTLSize(width: min(64, p.maxTotalThreadsPerThreadgroup), height: 1, depth: 1))
  e.endEncoding(); c.commit(); c.waitUntilCompleted()
  return c.status == .completed ? c.gpuEndTime - c.gpuStartTime : nil
}
/// Zoveel tegelijk dat een opdracht ongeveer een tiende seconde duurt: dan blijft het beeldscherm van de Mac gewoon werken.
var tegelijk = [String: Int](), afgebroken = 0
func verdeel(_ naam: String, _ p: MTLComputePipelineState, _ n: Int, hoogst: Int, _ zet: (MTLComputeCommandEncoder, Int) -> Void, _ klaar: (Int, Int) -> Void) {
  var van = 0
  while van < n {
    let m = min(tegelijk[naam] ?? 1024, n - van)
    if let s = draai(p, m, { zet($0, van) }) {
      klaar(van, m); van += m
      if m == (tegelijk[naam] ?? 1024) { tegelijk[naam] = min(hoogst, max(64, Int(Double(m) * min(2, max(0.5, 0.1 / max(s, 0.001)))))) }
    } else {
      afgebroken += 1; tegelijk[naam] = max(64, m / 4)
      if afgebroken > 60 { stop("de videokaart blijft weigeren") }
      Thread.sleep(forTimeInterval: 0.5)
    }
  }
}

let op = json(try! Data(contentsOf: URL(fileURLWithPath: A[2]))), uitmap = A[3]
var stoffen: [Float] = []
for s in op["stoffen"] as? [[String: Any]] ?? [] { stoffen += getallen(s["op"]) + getallen(s["door"]) + [(s["strooi"] as! NSNumber).floatValue, (s["laat"] as! NSNumber).floatValue] }
let bT = dev.makeBuffer(bytes: stoffen, length: stoffen.count * 4, options: .storageModeShared)!
let raakP = pijp("raak"), plekP = pijp("plek")
func lees(_ a: Any?) -> Data { guard let s = a as? String, let d = try? Data(contentsOf: URL(fileURLWithPath: s)) else { stop("bestand ontbreekt: \(a ?? "?")") }; return d }
func buffer(_ d: Data) -> MTLBuffer { d.withUnsafeBytes { dev.makeBuffer(bytes: $0.baseAddress!, length: d.count, options: .storageModeShared)! } }

for t in op["taken"] as? [[String: Any]] ?? [] {
  let naam = t["naam"] as? String ?? "?", uit = URL(fileURLWithPath: uitmap + "/" + naam + ".bin"), begin = Date()
  if t["soort"] as? String == "raak" {                                    // losse stralen: per straal 8 getallen erin, 5 eruit
    let in_ = lees(t["stralen"]), n = in_.count / 32, bS = buffer(in_), bU = dev.makeBuffer(length: n * 20, options: .storageModeShared)!
    verdeel("raak", raakP, n, hoogst: 200_000, { $0.setBuffer(bS, offset: $1 * 32, index: 0); $0.setBuffer(bU, offset: $1 * 20, index: 1) }, { _, _ in })
    try! Data(bytes: bU.contents(), count: n * 20).write(to: uit)
    meld("\(naam): \(n) stralen in \(String(format: "%.1f", Date().timeIntervalSince(begin))) s")
    continue
  }
  // luisterplekken: vast zijn de getallen uit struct Vast in klank.metal, op volgorde
  let plekken = lees(t["plekken"]), n = plekken.count / 40, bZ = buffer(lees(t["zones"])), inhoud = getallen(t["inhoud"]), v = t["vast"] as! [String: Any]
  func f(_ k: String) -> Float { guard let x = v[k] as? NSNumber else { stop("\(k) ontbreekt") }; return x.floatValue }
  func u(_ k: String) -> UInt32 { UInt32(f(k)) }
  let stralen = Int(u("stralen")), rondes = Int(u("rondes")), vV = Int(u("vakV")), vL = Int(u("vakL")), Z = Int(u("zones")), lengte = 7 * (3 * vV + vL + Z) + 90 + 7
  var R = Data()
  func plus<T>(_ x: T) { withUnsafeBytes(of: x) { R.append(contentsOf: $0) } }
  for k in ["snelheid", "bakV", "bakL", "tot", "verst", "bolstraal", "doorgaan", "dun", "cel", "grond"] { plus(f(k)) }
  for k in ["vakV", "vakL", "zones", "stralen"] { plus(u(k)) }
  let zaadPlek = R.count; plus(UInt32(0)); plus(u("grondstof"))
  for k in getallen(v["N"]) { plus(Int32(k)) }; plus(f("schoon"))
  for k in getallen(v["van"]) { plus(k) }; plus(f("genoeg"))
  for k in getallen(v["lucht"]) + getallen(v["golf"]) { plus(k) }
  let spullen = getallen(t["spullen"]), dozen = spullen.isEmpty ? [Float](repeating: 0, count: 8) : spullen
  plus(UInt32(spullen.count / 8))
  let bU = dev.makeBuffer(length: lengte * 4, options: .storageModeShared)!, U = bU.contents().assumingMemoryBound(to: Float.self)
  FileManager.default.createFile(atPath: uit.path, contents: nil)
  let doel = try! FileHandle(forWritingTo: uit)
  var zaad = u("zaad"), meld_ = Date()
  for i in 0..<n {
    let Q = [UInt8](plekken.subdata(in: (i * 40)..<(i * 40 + 40)))
    for _ in 0..<rondes {
      var som = [Double](repeating: 0, count: lengte)
      zaad += 1
      withUnsafeBytes(of: zaad) { b in R.replaceSubrange(zaadPlek..<(zaadPlek + 4), with: b) }
      let Rb = [UInt8](R)
      verdeel("plek", plekP, stralen, hoogst: 8192, { e, van in
        memset(U, 0, lengte * 4)
        var eerste = UInt32(van)
        e.setBytes(Rb, length: Rb.count, index: 0); e.setBuffer(bT, offset: 0, index: 1); e.setBuffer(bU, offset: 0, index: 6); e.setBuffer(bZ, offset: 0, index: 7)
        e.setBytes(inhoud, length: inhoud.count * 4, index: 8); e.setBytes(Q, length: 40, index: 9); e.setBytes(&eerste, length: 4, index: 10); e.setBytes(dozen, length: dozen.count * 4, index: 11)
      }, { _, _ in for k in 0..<lengte { som[k] += Double(U[k]) } })
      doel.write(som.map { Float($0) }.withUnsafeBufferPointer { Data(buffer: $0) })
    }
    if Date().timeIntervalSince(meld_) > 20 { meld_ = Date(); meld("\(naam): \(i + 1) van \(n)") }
  }
  try! doel.close()
  meld("\(naam): \(n) plekken, elk \(rondes) x \(stralen) stralen, in \(String(format: "%.1f", Date().timeIntervalSince(begin))) s\(afgebroken > 0 ? "; \(afgebroken) keer kleiner opnieuw" : "")")
}
