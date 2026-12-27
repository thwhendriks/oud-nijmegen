// Volgt geluid door het volledige model, met alle driehoeken, op de videokaart (klank.swift). Hieruit komt de galm van de kijker.
//
// Geluid legt dezelfde weg af van bron naar oor als van oor naar bron. De stralen beginnen daarom bij het oor: een keer rekenen zegt dan hoe elk ander
// deel van het station op die plek klinkt.
#include <metal_stdlib>
#include <metal_raytracing>
using namespace metal;
using namespace raytracing;

constant uint B = 7;                                                            // octaven: 125 tot 8000 Hz
constant uint SECTOREN = 9;                                                     // acht windrichtingen laag boven de horizon, en de hemel daarboven
struct Stof { float op[7]; float door[7]; float strooi; float laat; };          // laat: 0, of welk deel van een straal er vanzelf doorheen gaat (ruit, deur; 1 bij een gordijn)
typedef primitive_acceleration_structure Boom;

struct Kans {                                                                   // PCG
  uint s;
  Kans(uint a, uint b) { s = a * 1664525u + b * 22695477u + 1013904223u; f(); f(); }
  float f() { s = s * 747796405u + 2891336453u; uint w = ((s >> ((s >> 28u) + 4u)) ^ s) * 277803737u; return float((w >> 22u) ^ w) * 2.3283064365386963e-10f; }
};
static float3 bol(thread Kans &k) { float z = 1 - 2 * k.f(), a = 6.283185307f * k.f(), r = sqrt(max(0.f, 1 - z * z)); return float3(r * cos(a), z, r * sin(a)); }
static float3 driehoek(device const packed_float3 *P, device const uint *I, uint d) { float3 a = P[I[d * 3]], b = P[I[d * 3 + 1]], c = P[I[d * 3 + 2]]; return normalize(cross(b - a, c - a)); }
static void tel(device atomic_float *U, uint k, float v) { atomic_fetch_add_explicit(&U[k], v, memory_order_relaxed); }

// ---- losse stralen: wat raken ze het eerst?
struct Straal { packed_float3 p; float ver; packed_float3 d; float x; };
struct Raak { float t; uint stof; packed_float3 n; };                            // stof: plus 256 als de straal de achterkant raakt, 255 als hij niets raakt
kernel void raak(uint id [[thread_position_in_grid]], device const Straal *S [[buffer(0)]], device Raak *U [[buffer(1)]], device const packed_float3 *P [[buffer(2)]],
                 device const uint *I [[buffer(3)]], device const uchar *V [[buffer(4)]], Boom A [[buffer(5)]]) {
  intersector<triangle_data> z; z.assume_geometry_type(geometry_type::triangle); z.force_opacity(forced_opacity::opaque);
  float3 d = float3(S[id].d);
  auto h = z.intersect(ray(float3(S[id].p), d, 1e-4f, S[id].ver), A);
  if (h.type == intersection_type::none) { U[id].t = -1; U[id].stof = 255; U[id].n = packed_float3(0); return; }
  float3 n = driehoek(P, I, h.primitive_id);
  U[id].t = h.distance; U[id].stof = V[h.primitive_id] + (dot(n, d) > 0 ? 256 : 0); U[id].n = packed_float3(dot(n, d) > 0 ? -n : n);
}

// ---- een luisterplek
struct Vast {
  float snelheid, bakV, bakL, tot;        // m/s; tijdvakken voor vroeg en laat (s); tot wanneer vroeg telt (s)
  float verst, bolstraal, doorgaan, dun;  // m; m; kans om door de eerste ruit of deur te gaan; dikte van een wand (m)
  float cel, grond; uint vakV, vakL;      // m: blokje van de zonekaart; hoogte van de grond buiten het model; aantal tijdvakken
  uint zones, stralen, zaad, grondstof;
  packed_int3 N; float schoon;            // blokjes van de zonekaart; 1: alles in een doos, geen grond eromheen (voor de toetsen)
  packed_float3 van; float genoeg;        // genoeg: een straal met minder dan dit deel over valt er volgens het lot uit
  float lucht[7], golf[7];                // demping per meter; halve golflengte (m)
  uint dozen;                             // zoveel dozen met spullen zijn er
};
// Een doos met spullen, voor een gebouw dat in het model van binnen leeg is ([inrichting] in geluid.toml). dicht: m2 oppervlak per m3 ruimte
struct Spullen { packed_float3 van; float dicht; packed_float3 tot; float stof; };
/** Welk stuk van een straal ligt in deze doos? */
static float2 binnen(constant Spullen &s, float3 p, float3 d, float ver) {
  float3 w = 1 / select(d, float3(1e-9f), abs(d) < 1e-9f), t0 = (float3(s.van) - p) * w, t1 = (float3(s.tot) - p) * w, lo = min(t0, t1), hi = max(t0, t1);
  return float2(max(0.f, max(lo.x, max(lo.y, lo.z))), min(ver, min(hi.x, min(hi.y, hi.z))));
}
// bron: waar het geluid vandaan komt voor het vroege deel, meestal de plek zelf. bol: straal van de bol om je oor waarin de late galm wordt gemeten (m), of 0
// voor de hele zone. perM3: 1 gedeeld door de inhoud van die bol, voor zover je hem vanaf de plek ziet
struct Plek { packed_float3 p; uint zone; packed_float3 bron; float bol; float perM3; float x; };

// U, na elkaar:
//   vroeg  3 x B x vakV        wat er van een bron op die plek terugkomt na twee of meer kaatsen: gestrooid en gespiegeld. Het derde deel is wat na een
//                              kaats aankomt; dat rekent de kijker zelf uit, precies voor waar je staat
//   laat   B x vakL            hoe sterk het geluid daarna is: gemiddeld in een bol om je oor, of over de hele zone
//   zones  B x zones           hoe sterk het geluid in elke andere zone is; zonder het rechtstreekse deel en zonder wat alleen via de vloer komt
//   ver    SECTOREN x (B + 3)  wat er van heel ver komt, per windrichting, met de richting waaruit je het hoort (1000 Hz)
//   kant   4                   uit welke richting de late galm komt (1000 Hz): x, y, z en het totaal
//   weg    3                   ontsnapte stralen, kaatsen, meters
kernel void plek(uint id [[thread_position_in_grid]], constant Vast &R [[buffer(0)]], constant Stof *T [[buffer(1)]], device const packed_float3 *P [[buffer(2)]],
                 device const uint *I [[buffer(3)]], device const uchar *V [[buffer(4)]], Boom A [[buffer(5)]], device atomic_float *U [[buffer(6)]],
                 device const uchar *Z [[buffer(7)]], constant float *inhoud [[buffer(8)]], constant Plek &Q [[buffer(9)]], constant uint &eerste [[buffer(10)]], constant Spullen *D [[buffer(11)]]) {
  intersector<triangle_data> z; z.assume_geometry_type(geometry_type::triangle); z.force_opacity(forced_opacity::opaque);
  intersector<triangle_data> schim; schim.assume_geometry_type(geometry_type::triangle); schim.force_opacity(forced_opacity::opaque); schim.accept_any_intersection(true);
  const uint oV = 0, oL = 3 * B * R.vakV, oZ = oL + B * R.vakL, oF = oZ + B * R.zones, oK = oF + SECTOREN * (B + 3), oW = oK + 4, nr = id + eerste;
  Kans k(nr, R.zaad);
  float h0 = 1 - 2 * (float(nr) + k.f()) / float(R.stralen), a0 = 6.283185307f * (fract(float(nr) * 0.61803399f) + k.f() / sqrt(float(R.stralen))), r0 = sqrt(max(0.f, 1 - h0 * h0));
  float3 d(r0 * cos(a0), h0, r0 * sin(a0)), d0 = d, x = Q.p, bron = Q.bron, vorig[7], van = R.van;
  float e[7], L = 0, wand = -1, laatst = R.tot * R.snelheid, inhoudBol = 1 / (4.18879020f * R.bolstraal * R.bolstraal * R.bolstraal);
  uint rij[7];
  for (uint j = 0; j < B; j++) { e[j] = 1 / float(R.stralen); vorig[j] = float3(1e6f); rij[j] = 0; }
  bool spiegel = false, vloer = false, doek = false; uint kaats = 0, ruit = 0;
  float3 rand = float3(int3(R.N)) * R.cel;
  for (uint i = 0; i < 4000; i++) {
    auto h = z.intersect(ray(x, d, 1e-4f, 1000), A);
    bool raak = h.type != intersection_type::none, plat = false;
    float t = raak ? h.distance : 1000;
    if (!raak && R.schoon == 0 && d.y < -2e-3f && x.y > R.grond) { float g = (R.grond - x.y) / d.y; if (g < 400) { t = g; raak = plat = true; } }     // buiten het model ligt een vlakke grond
    // Tussen spullen raakt een straal gemiddeld om de 4 / dicht meter iets, waar precies is toeval
    int spul = -1;
    for (uint j = 0; j < R.dozen; j++) { float2 s = binnen(D[j], x, d, t); if (s.y > s.x) { s.x -= log(1 - k.f()) * 4 / D[j].dicht; if (s.x < s.y) { t = s.x; raak = true; plat = false; spul = j; } } }

    if (kaats > 1 || (kaats == 1 && !(vloer && R.schoon == 0))) {               // welk stuk van deze straal ligt in een zone? Een willekeurig punt erop telt voor het hele stuk
      float3 o = x - van, w = 1 / select(d, float3(1e-9f), abs(d) < 1e-9f), t0 = -o * w, t1 = (rand - o) * w, lo = min(t0, t1), hi = max(t0, t1);
      float a = max(0.f, max(lo.x, max(lo.y, lo.z))), b = min(t, min(hi.x, min(hi.y, hi.z)));
      if (b > a) {
        float s = a + (b - a) * k.f(); int3 c = int3((o + d * s) / R.cel);
        if (all(c >= 0) && all(c < int3(R.N))) {
          uint zone = Z[(uint(c.y) * uint(R.N.z) + uint(c.z)) * uint(R.N.x) + uint(c.x)];
          if (zone < R.zones) {
            float g = (b - a) * inhoud[zone], tijd = (L + s) / R.snelheid; uint v = uint(tijd / R.bakL); bool hier = zone == Q.zone && Q.bol == 0;
            for (uint j = 0; j < B; j++) { float q = e[j] * g * exp(-R.lucht[j] * s); tel(U, oZ + zone * B + j, q); if (hier && v < R.vakL) tel(U, oL + j * R.vakL + v, q); }
            if (hier && tijd > 0.08f) { float q = e[3] * g * exp(-R.lucht[3] * s); tel(U, oK, q * d0.x); tel(U, oK + 1, q * d0.y); tel(U, oK + 2, q * d0.z); tel(U, oK + 3, q); }
          }
        }
      }
    }
    if (Q.bol > 0 && kaats > 0) {                                               // en welk stuk ligt er in de bol om je oor?
      float3 m = float3(Q.p) - x; float mid = dot(m, d), q = dot(m, m) - mid * mid, r2 = Q.bol * Q.bol;
      if (q < r2) {
        float half_ = sqrt(r2 - q), a = max(0.f, mid - half_), b = min(t, mid + half_);
        if (b > a) {
          float s = a + (b - a) * k.f(), tijd = (L + s) / R.snelheid; uint v = uint(tijd / R.bakL);
          if (v < R.vakL) for (uint j = 0; j < B; j++) tel(U, oL + j * R.vakL + v, e[j] * (b - a) * Q.perM3 * exp(-R.lucht[j] * s));
          if (tijd > 0.08f) { float w = e[3] * (b - a) * Q.perM3 * exp(-R.lucht[3] * s); tel(U, oK, w * d0.x); tel(U, oK + 1, w * d0.y); tel(U, oK + 2, w * d0.z); tel(U, oK + 3, w); }
        }
      }
    }
    if (spiegel && L < laatst) {                                                // gaat dit stuk vlak langs de bron? Tel dan de lengte binnen een bol eromheen
      float3 m = bron - x; float mid = dot(m, d), q = dot(m, m) - mid * mid, r2 = R.bolstraal * R.bolstraal;
      if (q < r2) {
        float half_ = sqrt(r2 - q), a = max(0.f, mid - half_), b = min(t, mid + half_);
        if (b > a) { uint v = uint((L + (a + b) / 2) / R.snelheid / R.bakV); if (v < R.vakV) for (uint j = 0; j < B; j++) tel(U, oV + (B * (kaats == 1 ? 2 : 1) + j) * R.vakV + v, e[j] * (b - a) * inhoudBol * exp(-R.lucht[j] * (a + b) / 2)); }
      }
    }
    if (!raak) {                                                                // de verte in
      uint s = d.y > 0.2588f ? 8 : uint(floor(atan2(d.z, d.x) / 0.785398163f + 8.5f)) % 8;
      for (uint j = 0; j < B; j++) tel(U, oF + s * (B + 3) + j, e[j]);
      for (uint j = 0; j < 3; j++) tel(U, oF + s * (B + 3) + B + j, e[3] * d0[j]);
      tel(U, oW, 1 / float(R.stralen)); return;
    }
    float3 p = x + d * t, n = plat ? float3(0, 1, 0) : spul >= 0 ? normalize(bol(k) * 0.9999f - d) : driehoek(P, I, h.primitive_id);       // spullen: een willekeurige kant
    if (dot(n, d) > 0) n = -n;
    L += t;
    for (uint j = 0; j < B; j++) e[j] *= exp(-R.lucht[j] * t);
    constant Stof &S = T[plat ? R.grondstof : spul >= 0 ? uint(D[spul].stof) : uint(V[h.primitive_id])];
    float laat = spul >= 0 ? 0 : S.laat;
    if (laat > 0 && L < wand && doek == (laat >= 1)) { x = p + d * 1e-3f; continue; }          // de andere kant van een ruit, deur of gordijn waar hij net doorheen ging
    tel(U, oW + 1, 1); tel(U, oW + 2, t);
    // Bij een ruit gaat een deel van de stralen erdoorheen en kaatst de rest, met een gewicht dat het weer goedmaakt. Bij de eerste twee ruiten in een ruimte
    // gaan er meer door dan in het echt, zodat ook de ruimte erachter genoeg stralen krijgt. Daarna niet meer: anders wordt een straal bij elke ruit zwaarder,
    // en bepaalt hij op den duur in zijn eentje de uitkomst
    float gaat = laat > 0 ? (ruit < 2 ? max(laat, R.doorgaan) : laat) : 0;
    if (laat > 0) ruit++;
    if (laat >= 1 || (laat > 0 && k.f() < gaat)) {                           // erdoorheen
      for (uint j = 0; j < B; j++) e[j] *= S.door[j] / gaat;
      x = p + d * 1e-3f; wand = L + R.dun; ruit = 0; doek = laat >= 1;
      continue;
    }
    float over = 1 / (1 - gaat);
    // Kaatsen binnen een halve golf van elkaar zijn voor het geluid een en dezelfde: een lijst of een ribbel is dan ruwheid, geen extra wand. Hoogstens vier op
    // rij, anders blijft een straal in een smalle spouw eeuwig rondgaan
    for (uint j = 0; j < B; j++) { if (spul >= 0) e[j] *= 1 - S.op[j]; else if (distance(p, vorig[j]) >= R.golf[j] || ++rij[j] > 4) { e[j] *= 1 - S.op[j]; vorig[j] = p; rij[j] = 0; } e[j] *= over; }
    if (spul >= 0 && kaats == 0) kaats = 1;                                      // de eerste kaats rekent de kijker zelf uit, maar van spullen weet hij niets
    x = p + n * 1e-3f; if (++kaats == 1) vloer = n.y > 0.9f && p.y < Q.p[1];
    float3 q = bron - p; float r2 = dot(q, q), r = sqrt(r2), cs = dot(q, n) / r;
    if (cs > 0 && r > 0.02f && L + r < laatst) {                                 // hoort de bron deze kaats?
      uint v = uint((L + r) / R.snelheid / R.bakV);
      if (v < R.vakV && schim.intersect(ray(x, q / r, 0, r - 2e-3f), A).type == intersection_type::none) {
        float w = S.strooi * cs / (M_PI_F * max(r2, 0.01f));
        for (uint j = 0; j < R.dozen; j++) { float2 s = binnen(D[j], x, q / r, r); if (s.y > s.x) w *= exp((s.x - s.y) * D[j].dicht / 4); }       // er staat vaak iets tussen
        for (uint j = 0; j < B; j++) tel(U, oV + ((kaats == 1 ? 2 * B : 0) + j) * R.vakV + v, e[j] * w * exp(-R.lucht[j] * r));
      }
    }
    if (L > R.verst) return;
    // Een straal die bijna op is valt er volgens het lot uit. Wie overblijft telt zoveel zwaarder dat het gemiddelde gelijk blijft
    float rest = 0; for (uint j = 0; j < B; j++) rest = max(rest, e[j] * float(R.stralen));
    if (rest < R.genoeg) { if (k.f() * R.genoeg >= rest) return; for (uint j = 0; j < B; j++) e[j] *= R.genoeg / rest; }
    if (k.f() < S.strooi) { d = normalize(n + bol(k) * 0.9999f); spiegel = false; } else { d = normalize(d - 2 * dot(d, n) * n); spiegel = true; }
    if (dot(d, n) < 1e-4f) d = normalize(d + n * 1e-3f);
  }
}
