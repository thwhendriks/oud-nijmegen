// Licht en kijklijnen door het hele model, met stralen op de videokaart. Hoort bij licht.swift, dat dit bestand bij het starten vertaalt.
#include <metal_stdlib>
#include <metal_raytracing>
using namespace metal;
using namespace raytracing;

struct Groep {
  packed_float3 kleur; uint soort;        // soort: 0 licht per hoekpunt, 1 lichtkaart, 2 glas
  packed_float3 door; float strooi;       // glas: wat erdoorheen gaat, en welk deel daarvan verstrooid wordt. Blad en vitrage: het deel van
                                          // het licht dat van de achterkant komt, in achtsten
  packed_float3 gloed; uint eerste;       // eerste: plek van de eerste driehoek
  uint cel, px, punt0, vlag;              // cel: eerste cel van het licht; vlag 1: van twee kanten te zien (blad)
  packed_float3 glans; float ruw;         // wat het vlak recht van voren spiegelt, en de ruwheid
};
struct Cel { uint eerste; uint aantal; uint nummer; };          // welke monsterpunten, en in welke cel het licht komt
struct Punt { uint drie; float u, v; };                         // driehoek en plek daarin
struct Regel {
  packed_float3 zon; float zonHoek;       // richting en straal (rad)
  packed_float3 zonKleur; uint van;       // licht op een vlak recht naar de zon
  uint start, groepjes, zaad, laatste;    // welke monsters nu; laatste: tel op in som in plaats van direct in licht
  uint aantalDrie, vast, extra0, extra1;
  float bx0, bx1, bz0, bz1, diep, leeg0, leeg1, leeg2;      // het grondvlak van het model en de diepste vloer: daaronder is aarde
};
struct Licht { packed_half3 hemel; half geldig; packed_half3 zon; half rest; };
struct Lamp { packed_float3 p; float r; packed_float3 gloed; float rest; };      // een brandende lampbol
struct Som { packed_float3 hemel; float n; packed_float3 zon; float weg; float h2, z2; };      // h2, z2: kwadraten per setje, voor de ruis

typedef primitive_acceleration_structure Boom;
constant float TWEEPI = 6.28318530718;

// ---------------------------------------------------------------- toevalsreeksen: Sobol met Owen-verstrooiing (Burley 2020)
static uint hak(uint x) { x ^= x >> 16; x *= 0x21f0aaadu; x ^= x >> 15; x *= 0x735a2d97u; x ^= x >> 15; return x; }
static uint hak2(uint a, uint b) { return hak(a ^ (hak(b) + 0x9e3779b9u + (a << 6) + (a >> 2))); }
static uint owen(uint x, uint zaad) {
  x = reverse_bits(x); x += zaad; x ^= x * 0x6c50b47cu; x ^= x * 0xb82f1e52u; x ^= x * 0xc7afe638u; x ^= x * 0x8d22f6e6u;
  return reverse_bits(x);
}
static float2 reeks(uint i, uint zaad) {
  uint s = owen(i, hak(zaad)), x = reverse_bits(s), y = 0, v = 1u << 31;
  for (; s; s >>= 1, v ^= v >> 1) if (s & 1) y ^= v;
  return float2(owen(x, hak2(zaad, 1)), owen(y, hak2(zaad, 2))) * 2.3283064365386963e-10;
}
static float2 los(thread uint &t) { t = hak(t + 0x9e3779b9u); uint a = t; t = hak(t + 0x9e3779b9u); return float2(a, t) * 2.3283064365386963e-10; }

static void assen(float3 n, thread float3 &t, thread float3 &b) {
  float s = n.z < 0 ? -1.0 : 1.0, a = -1.0 / (s + n.z), c = n.x * n.y * a;
  t = float3(1.0 + s * n.x * n.x * a, s * c, -s * n.x); b = float3(c, s + n.y * n.y * a, -n.y);
}
static float3 bol(float3 n, float2 r) {                          // cosinus-verdeeld over de halve bol
  float3 t, b; assen(n, t, b);
  float w = sqrt(r.x), h = TWEEPI * r.y;
  return normalize(t * (w * cos(h)) + b * (w * sin(h)) + n * sqrt(max(0.0, 1.0 - r.x)));
}

struct Wereld {
  Boom dicht, glas;
  device const Groep *G; device const packed_float3 *P; device const packed_float3 *N; device const float2 *U; device const uint *I;
  device const Licht *L; device const packed_half3 *D; texture2d<float> hemel; constant Regel &R;
};

static float3 lucht(thread const Wereld &w, float3 d) {
  constexpr sampler s(filter::linear, s_address::repeat, t_address::clamp_to_edge);
  return w.hemel.sample(s, float2(atan2(d.x, -d.z) / TWEEPI + 0.5, 0.5 - asin(clamp(d.y, -1.0, 1.0)) / 3.14159265359), level(0)).rgb;
}

// Wat glas doorlaat tussen o en o + d * ver. Verstrooiend glas (de kap) laat bij een rechte lijn alleen het heldere deel door.
static float3 doorGlas(thread const Wereld &w, float3 o, float3 d, float ver, bool recht) {
  float3 t = 1.0; float van = 0.001;
  intersector<triangle_data> z; z.assume_geometry_type(geometry_type::triangle);
  for (int k = 0; k < 6; k++) {
    auto r = z.intersect(ray(o, d, van, ver), w.glas);
    if (r.type == intersection_type::none) break;
    device const Groep &g = w.G[w.R.vast + r.geometry_id];
    t *= float3(g.door) * (recht ? 1.0 - g.strooi : 1.0);
    van = r.distance + 0.004;                                    // een ruit heeft soms een voor- en een achterkant: tel hem één keer
    if (van >= ver) break;
  }
  return t;
}

static float3 zonOp(thread const Wereld &w, float3 p, float3 n, float2 r) {
  float3 s = float3(w.R.zon), t, b; assen(s, t, b);
  float a = sqrt(r.x) * w.R.zonHoek, h = TWEEPI * r.y;
  float3 d = normalize(s + (t * cos(h) + b * sin(h)) * a);
  float c = dot(n, d);
  if (c <= 0) return 0;
  intersector<triangle_data> z; z.assume_geometry_type(geometry_type::triangle); z.accept_any_intersection(true);
  if (z.intersect(ray(p, d, 0.001, 1000.0), w.dicht).type != intersection_type::none) return 0;
  return float3(w.R.zonKleur) * c * doorGlas(w, p, d, 1000.0, true);
}

struct Raak { uint g, drie; float2 uv; float3 p, n; bool voor; };
static Raak raak(thread const Wereld &w, float3 o, float3 d, uint g, uint prim, float2 uv, float t) {
  Raak r; r.g = g; r.drie = w.G[g].eerste + prim; r.uv = uv; r.p = o + d * t;
  uint3 i = uint3(w.I[r.drie * 3], w.I[r.drie * 3 + 1], w.I[r.drie * 3 + 2]);
  float3 a = w.P[i.x], b = w.P[i.y], c = w.P[i.z];
  r.n = normalize(cross(b - a, c - a));
  // de kant volgt de normalen van het model: de volgorde van de hoeken klopt daar altijd mee, op een enkel klein vlak na
  float3 m = float3(w.N[i.x]) + float3(w.N[i.y]) + float3(w.N[i.z]);
  if (dot(m, r.n) < 0) r.n = -r.n;
  r.voor = dot(r.n, d) < 0;
  return r;
}

// Het licht dat al bekend is op de geraakte plek. Eén van de vier texels of drie hoekpunten, met de kans die bij de plek hoort.
static bool bekend(thread const Wereld &w, thread const Raak &r, float2 q, thread float3 &h, thread float3 &z, thread uint &c) {
  device const Groep &g = w.G[r.g];
  uint3 i = uint3(w.I[r.drie * 3], w.I[r.drie * 3 + 1], w.I[r.drie * 3 + 2]);
  float a = 1 - r.uv.x - r.uv.y;
  float2 uv = w.U[i.x] * a + w.U[i.y] * r.uv.x + w.U[i.z] * r.uv.y, x = uv * g.px - 0.5;
  uint eerst = q.x < a ? 0 : q.x < a + r.uv.x ? 1 : 2;
  // Valt de keus op een plek zonder licht (net naast het stuk op de lichtkaart, of een hoekpunt onder de vloer), neem dan een buur. Anders
  // kaatst elke rand zwart terug.
  for (uint k = 0; k < 4; k++) {
    if (g.soort == 1) {
      bool2 op = (fract(x) + q >= 1.0) != bool2(k & 1, k & 2);
      int2 t = clamp(int2(floor(x)) + int2(op), int2(0), int2(g.px - 1));
      c = g.cel + t.y * g.px + t.x;
    } else c = g.cel + i[(eerst + k) % 3] - g.punt0;
    device const Licht &l = w.L[c];
    if (l.geldig <= 0) continue;
    h = float3(half3(l.hemel)); z = float3(half3(l.zon));
    return true;
  }
  return false;
}

// Een monsterpunt van een cel: ergens binnen de texel, of op een van de driehoeken rond het hoekpunt. De kijker vult het licht tussen de
// hoekpunten in. Daarom telt elke plek mee met het gewicht dat het hoekpunt daar heeft: bij het punt zelf helemaal, aan de overkant niet.
// Alleen vlak bij het punt kijken gaat fout als daar een spant zit of een hoek: dan wordt de hele plaat ertussen te donker.
struct Plek { float3 p, vlak, n; };
static Plek plek(device const Groep *G, device const packed_float3 *P, device const packed_float3 *N, device const float2 *U, device const uint *I, device const uint *DG, Punt q, float2 j) {
  uint3 i = uint3(I[q.drie * 3], I[q.drie * 3 + 1], I[q.drie * 3 + 2]);
  device const Groep &g = G[DG[q.drie]];
  float3 pa = P[i.x], pb = P[i.y], pc = P[i.z], nm;
  float2 uv = float2(q.u, q.v);
  if (g.soort == 1) {                                            // schuif binnen de texel, zolang dat op deze driehoek blijft
    float2 e = (U[i.y] - U[i.x]) * g.px, f = (U[i.z] - U[i.x]) * g.px, s = j - 0.5;
    float det = e.x * f.y - e.y * f.x;
    if (abs(det) > 1e-9) {
      float2 m = uv + float2(s.x * f.y - s.y * f.x, e.x * s.y - e.y * s.x) / det;
      if (m.x >= 0 && m.y >= 0 && m.x + m.y <= 1) uv = m;
    }
    nm = float3(N[i.x]) * (1 - uv.x - uv.y) + float3(N[i.y]) * uv.x + float3(N[i.z]) * uv.y;
  } else {                                                       // vanaf het hoekpunt (l = 1) naar de overkant (l = 0), met kans l (1 - l)
    float3 w = float3(1 - uv.x - uv.y, uv.x, uv.y);
    nm = float3(N[w.x > 0.5 ? i.x : w.y > 0.5 ? i.y : i.z]);
    float2 over = w.x > 0.5 ? float2(j.y, 1 - j.y) : w.y > 0.5 ? float2(0, 1 - j.y) : float2(j.y, 0);
    uv = mix(over, uv, clamp(0.5 - sin(asin(clamp(1 - 2 * j.x, -1.0, 1.0)) / 3), 0.004, 0.996));
  }
  Plek r;
  float3 m = float3(N[i.x]) + float3(N[i.y]) + float3(N[i.z]), k = cross(pb - pa, pc - pa); float groot = length(k);
  // Een driehoek zonder oppervlak heeft zelf geen richting: dan telt die van zijn hoekpunten. Zonder deze regel komt er "geen getal" uit,
  // en dat wordt een plek die duizenden keren te fel is en zijn omgeving verlicht.
  r.p = pa * (1 - uv.x - uv.y) + pb * uv.x + pc * uv.y; r.vlak = groot > 1e-12 ? k / groot : length_squared(m) > 1e-6 ? normalize(m) : float3(0, 1, 0);
  if (dot(m, r.vlak) < 0) r.vlak = -r.vlak;
  nm = length_squared(nm) > 1e-6 ? normalize(nm) : r.vlak;
  if (dot(nm, r.vlak) < 0.2) { nm += r.vlak; nm = length_squared(nm) > 1e-4 ? normalize(nm) : r.vlak; }
  r.n = nm;
  return r;
}

// Welk monsterpunt van een cel nu aan de beurt is. Rond een hoekpunt telt een grote driehoek zwaarder dan een kleine.
static uint kiesPunt(device const Groep *G, device const packed_float3 *P, device const uint *I, device const uint *DG, device const Punt *Q, Cel c, float r) {
  uint n = min(c.aantal, 8u);
  if (n < 2 || G[DG[Q[c.eerste].drie]].soort == 1) return c.eerste + min(c.aantal - 1, uint(r * c.aantal));
  float O[8], som = 0;
  for (uint k = 0; k < n; k++) {
    uint d = Q[c.eerste + k].drie * 3; float3 a = P[I[d]];
    som += O[k] = length(cross(float3(P[I[d + 1]]) - a, float3(P[I[d + 2]]) - a));
  }
  r *= som;
  for (uint k = 0; k < n; k++) { r -= O[k]; if (r <= 0) return c.eerste + k; }
  return c.eerste + n - 1;
}

// Het licht dat recht van de lampbollen komt: naar elke bol één straal, ergens binnen de rand.
static float3 vanLampen(thread const Wereld &w, device const Lamp *K, uint aantal, float3 p, float3 n, thread uint &toeval) {
  intersector<triangle_data> z; z.assume_geometry_type(geometry_type::triangle); z.accept_any_intersection(true);
  float3 E = 0;
  for (uint i = 0; i < aantal; i++) {
    float3 naar = float3(K[i].p) - p, L = float3(K[i].gloed); float d2 = length_squared(naar), r2 = K[i].r * K[i].r, s2 = min(r2 / max(d2, 1e-6), 0.98);
    if (max3(L.x, L.y, L.z) * s2 < 5e-5) continue;               // zo ver weg telt hij niet meer mee
    float2 q = los(toeval); float smal = sqrt(1 - s2), c = mix(smal, 1.0, q.x), s = sqrt(max(0.0, 1 - c * c)), h = TWEEPI * q.y;
    float3 as = naar / sqrt(max(d2, 1e-6)), t, b; assen(as, t, b);
    float3 d = normalize(as * c + (t * cos(h) + b * sin(h)) * s);
    float co = dot(n, d); if (co <= 0) continue;
    float langs = dot(naar, d), ver = langs - sqrt(max(0.0, langs * langs - d2 + r2)) - 0.03;       // tot net voor het glas en het net eromheen
    if (ver > 0.002 && z.intersect(ray(p, d, 0.001, ver), w.dicht).type != intersection_type::none) continue;
    E += L * (co * TWEEPI * (1 - smal)) * (ver > 0.002 ? doorGlas(w, p, d, ver, false) : float3(1.0));
  }
  return E;
}

// Welk deel een vlak spiegelt als je er onder deze hoek op kijkt (benadering van Karis, 2014).
static float3 spiegelt(float3 f0, float ruw, float mu) {
  float4 r = ruw * float4(-1.0, -0.0275, -0.572, 0.022) + float4(1.0, 0.0425, 1.04, -0.04);
  float a = min(r.x * r.x, exp2(-9.28 * mu)) * r.x + r.y;
  return f0 * (r.z - 1.04 * a) + min(1.0, 25.0 * f0.y) * (r.w + 1.04 * a);
}
// Een richting waarin een ruw vlak de blik v terugkaatst (GGX; Dupuy en Benyoub 2023).
static float3 kaats(float3 v, float3 n, float a, float2 r) {
  float3 t, b; assen(n, t, b);
  float3 w = float3(dot(v, t), dot(v, b), dot(v, n)), s = normalize(float3(w.xy * a, w.z));
  float h = TWEEPI * r.x, z = (1 - r.y) * (1 + s.z) - s.z, q = sqrt(max(0.0, 1 - z * z));
  float3 m = float3(q * cos(h), q * sin(h), z) + s; m = normalize(float3(m.xy * a, m.z));
  float3 d = 2 * dot(w, m) * m - w;
  return t * d.x + b * d.y + n * d.z;
}
// De weerschijn van de zon zelf op een ruw vlak: deel per steradiaal, naar v.
static float zonGlans(float f0, float ruw, float3 n, float3 v, float3 l) {
  float nl = dot(n, l), nv = dot(n, v); if (nl < 0.02 || nv < 0.02) return 0;
  float3 h = normalize(l + v); float nh = saturate(dot(n, h)), a = max(ruw, 0.3), a2 = a * a * a * a, q = nh * nh * (a2 - 1) + 1;
  return (f0 + (1 - f0) * pow(1 - saturate(dot(v, h)), 5.0) * min(1.0, 25 * f0)) * a2 / (3.14159265359 * q * q) * 0.5 / (nl * sqrt(a2 + (1 - a2) * nv * nv) + nv * sqrt(a2 + (1 - a2) * nl * nl));
}

// Glas onderweg, tot de eerste dichte treffer. Matglas (de strook tussen de perronkappen) licht zelf op: een deel van de stralen gaat daar niet
// rechtdoor maar begint opnieuw, aan de andere kant van de ruit en alle kanten op, en daar telt ook de zon die op het glas schijnt.
static bool langsGlas(thread const Wereld &w, thread float3 &o, thread float3 &d, float ver, thread uint &toeval, thread float3 &kracht, thread float3 &Z) {
  float van = 0.001;
  intersector<triangle_data> z; z.assume_geometry_type(geometry_type::triangle);
  for (int k = 0; k < 6 && van < ver; k++) {
    auto x = z.intersect(ray(o, d, van, ver), w.glas);
    if (x.type == intersection_type::none) break;
    uint nr = w.R.vast + x.geometry_id; device const Groep &g = w.G[nr];
    kracht *= float3(g.door);
    if (g.strooi > 0 && los(toeval).x < g.strooi) {
      Raak r = raak(w, o, d, nr, x.primitive_id, x.triangle_barycentric_coord, x.distance);
      float3 n = r.voor ? -r.n : r.n;
      o = r.p + n * 0.006; Z += kracht * zonOp(w, o, n, los(toeval)) / 3.14159265359; d = bol(n, los(toeval));
      return true;
    }
    van = x.distance + 0.004;                                    // een ruit heeft soms een voor- en een achterkant: tel hem één keer
  }
  return false;
}

// Volgt een straal: uit de lucht komt hemellicht, van een vlak het licht dat daar al bekend is. Van een achterkant is niets bekend; dan gaat de
// straal van daar verder. Dat doet ook het deel dat een vlak spiegelt: zo komt het licht van buiten via de perronvloer onder de kap.
static bool volg(thread const Wereld &w, float3 o, float3 d, thread uint &toeval, thread float3 &H, thread float3 &Z) {
  intersector<triangle_data> zoek; zoek.assume_geometry_type(geometry_type::triangle);
  float3 kracht = 1.0; bool achter = false;
  for (int stap = 0; stap < 5; stap++) {
    auto x = zoek.intersect(ray(o, d, 0.0005, 1000.0), w.dicht);
    bool mis = x.type == intersection_type::none;
    if (langsGlas(w, o, d, mis ? 1000.0 : x.distance, toeval, kracht, Z)) continue;
    if (mis) {                                                   // onder het model is aarde, geen lucht
      if (d.y < 0) { float3 q = o + d * ((w.R.diep - o.y) / d.y); if (q.x > w.R.bx0 && q.x < w.R.bx1 && q.z > w.R.bz0 && q.z < w.R.bz1) return achter || stap == 0; }
      H += kracht * lucht(w, d); return achter;
    }
    Raak r = raak(w, o, d, x.geometry_id, x.primitive_id, x.triangle_barycentric_coord, x.distance);
    device const Groep &g = w.G[r.g];
    H += kracht * float3(g.gloed);
    float3 h, z; uint c;
    if (r.voor || (g.vlag & 1)) {
      if (!bekend(w, r, los(toeval), h, z, c)) return achter;
      if (!(g.vlag & 1)) {
        float3 f = spiegelt(float3(g.glans), g.ruw, -dot(r.n, d)); float deel = f.y;
        Z += kracht * float3(half3(w.D[c])) * zonGlans(g.glans.y, g.ruw, r.n, -d, float3(w.R.zon));
        if (los(toeval).x < deel) {
          kracht *= f / deel; d = kaats(-d, r.n, g.ruw * g.ruw, los(toeval)); o = r.p + r.n * 0.002;
          if (dot(d, r.n) <= 0) return achter;
          continue;
        }
      }
      kracht *= float3(g.kleur); H += kracht * h / 3.14159265359; Z += kracht * z / 3.14159265359;
      return achter;
    }
    kracht *= float3(g.kleur);
    if (stap == 0) achter = true;
    if (max3(kracht.x, kracht.y, kracht.z) < 0.004) return achter;
    o = r.p - r.n * 0.002; d = bol(-r.n, los(toeval));
  }
  return achter;
}

// Hoeveel zon er recht op elke cel valt. De kijker rekent dat zelf uit met schaduwkaarten; hier telt het alleen als bron voor weerkaatst licht.
kernel void zonop(uint id [[thread_position_in_grid]], constant Regel &R [[buffer(0)]], device const Groep *G [[buffer(1)]],
                  device const packed_float3 *P [[buffer(2)]], device const packed_float3 *N [[buffer(3)]], device const float2 *U [[buffer(4)]],
                  device const uint *I [[buffer(5)]], device const Cel *C [[buffer(6)]], device const Punt *Q [[buffer(7)]],
                  device Licht *L [[buffer(8)]], device packed_half3 *D [[buffer(9)]], device const uint *DG [[buffer(10)]],
                  Boom dicht [[buffer(11)]], Boom glas [[buffer(12)]], texture2d<float> hemel [[texture(0)]]) {
  Cel c = C[R.van + id];
  if (c.aantal == 0) return;
  Wereld w = { dicht, glas, G, P, N, U, I, L, D, hemel, R };
  uint zaad = hak2(c.nummer, 5u), toeval = zaad; float3 Z = 0;
  for (uint a = 0; a < R.groepjes; a++) {
    Plek q = plek(G, P, N, U, I, DG, Q[kiesPunt(G, P, I, DG, Q, c, los(toeval).x)], reeks(a, hak2(zaad, 11)));
    float t = G[DG[Q[c.eerste].drie]].strooi;
    Z += (1 - t) * zonOp(w, q.p + q.vlak * 0.002, q.n, reeks(a, zaad)) * step(0.0, dot(q.vlak, float3(R.zon)));
    if (t > 0) Z += t * zonOp(w, q.p - q.vlak * 0.004, -q.n, reeks(a, zaad)) * step(0.0, -dot(q.vlak, float3(R.zon)));
  }
  D[c.nummer] = packed_half3(half3(Z / R.groepjes));
  L[c.nummer].zon = packed_half3(half3(Z / R.groepjes)); L[c.nummer].geldig = 1;
}

kernel void bak(uint id [[thread_position_in_grid]], constant Regel &R [[buffer(0)]], device const Groep *G [[buffer(1)]],
                device const packed_float3 *P [[buffer(2)]], device const packed_float3 *N [[buffer(3)]], device const float2 *U [[buffer(4)]],
                device const uint *I [[buffer(5)]], device const Cel *C [[buffer(6)]], device const Punt *Q [[buffer(7)]],
                device Licht *L [[buffer(8)]], device Som *S [[buffer(9)]], device const uint *DG [[buffer(10)]],
                Boom dicht [[buffer(11)]], Boom glas [[buffer(12)]], device const packed_half3 *D [[buffer(13)]], device const Lamp *K [[buffer(14)]],
                texture2d<float> hemel [[texture(0)]]) {
  Cel c = C[R.van + id];
  if (c.aantal == 0) return;
  Wereld w = { dicht, glas, G, P, N, U, I, L, D, hemel, R };
  uint zaad = hak2(c.nummer, R.zaad), toeval = hak2(zaad, R.start + 77u);
  float3 H = 0, Z = 0; float n = 0, weg = 0, h2 = 0, z2 = 0, pi = 3.14159265359;
  // Blad en vitrage laten licht door: zoveel van de acht stralen gaan naar de achterkant. De vitrage is twee vellen op 2 mm van
  // elkaar; daarom begint zo'n straal 4 mm naar achteren.
  float t = G[DG[Q[c.eerste].drie]].strooi; uint terug = uint(t * 8 + 0.5);
  for (uint a = 0; a < R.groepjes; a++) {
    uint nr = R.start + a;
    Plek q = plek(G, P, N, U, I, DG, Q[kiesPunt(G, P, I, DG, Q, c, los(toeval).x)], reeks(nr, hak2(zaad, 11)));
    float3 h = 0, z = 0; uint achter = 0, omhoog = 0, dak = 0;
    for (uint k = 0; k < 8; k++) {
      float om = k < terug ? -1 : 1; float3 v = q.vlak * om, d = bol(q.n * om, reeks(nr * 8 + k, zaad));
      if (dot(d, v) < 0.004) d = normalize(d + v * (0.01 - dot(d, v)));
      bool mis = volg(w, q.p + v * (om < 0 ? 0.004 : 0.002), d, toeval, h, z);
      achter += mis; if (d.y > 0.05) { omhoog++; dak += mis; }
    }
    // Het punt zit in een ander stuk van het gebouw, of (bij een muur) onder de vloer: telt niet mee. De voet van een muur loopt vaak een
    // stuk door in de grond, en wat het hoekpunt daar ziet zou de kijker omhoog trekken.
    if (achter >= 6 || (abs(q.vlak.y) < 0.7 && omhoog > 1 && dak * 4 >= omhoog * 3)) { weg += 8; continue; }
    h *= pi; z *= pi;                                            // gemiddelde straling maal pi: het licht op het vlak
    h += 8 * (1 - t) * vanLampen(w, K, R.extra0, q.p + q.vlak * 0.002, q.n, toeval);
    if (t > 0) h += 8 * t * vanLampen(w, K, R.extra0, q.p - q.vlak * 0.004, -q.n, toeval);
    // de zon door het blad heen rekent de kijker niet uit: die komt bij het weerkaatste licht
    if (R.laatste && t > 0) z += 8 * t * zonOp(w, q.p - q.vlak * 0.004, -q.n, reeks(nr, zaad)) * step(0.0, -dot(q.vlak, float3(R.zon)));
    H += h; Z += z; n += 8;
    float lh = dot(h, float3(0.2126, 0.7152, 0.0722)) / 8, lz = dot(z, float3(0.2126, 0.7152, 0.0722)) / 8; h2 += lh * lh; z2 += lz * lz;
  }
  if (R.laatste) {
    device Som &s = S[id];
    s.hemel = float3(s.hemel) + H; s.zon = float3(s.zon) + Z; s.n += n; s.weg += weg; s.h2 += h2; s.z2 += z2;
  } else {
    device Licht &l = L[c.nummer];
    if (n > 0) { l.hemel = packed_half3(half3(min(H / n, 6e4))); l.zon = packed_half3(half3(min(Z / n + float3(half3(D[c.nummer])), 6e4))); l.geldig = 1; }
    else if (R.zaad == 1) l.geldig = 0;                          // later: laat staan wat een vorige ronde vond
  }
}

// ---------------------------------------------------------------- ruis wegnemen, per lichtkaart
// Rekent elke texel om tot een gewogen gemiddelde van zijn buren, met steeds grotere stappen (à trous, naar SVGF, Schied 2017). Een buur
// telt mee als hij in het gebouw ook een buur is (dezelfde kant op, in hetzelfde vlak, dichtbij) en niet meer verschilt dan de ruis.
struct Buur { packed_float3 p; float maat; packed_float3 n; uint is; };     // maat: meters per texel
struct Veeg { packed_float3 hemel; float vh; packed_float3 zon; float vz; };  // vh, vz: de geschatte ruis, als kwadraat

kernel void buren(uint id [[thread_position_in_grid]], constant Regel &R [[buffer(0)]], device const Groep *G [[buffer(1)]],
                  device const packed_float3 *P [[buffer(2)]], device const packed_float3 *N [[buffer(3)]], device const float2 *U [[buffer(4)]],
                  device const uint *I [[buffer(5)]], device const Cel *C [[buffer(6)]], device const Punt *Q [[buffer(7)]], device Buur *B [[buffer(8)]]) {
  Cel c = C[R.van + id]; Punt q = Q[c.eerste]; device const Groep &g = G[R.extra0];
  uint3 i = uint3(I[q.drie * 3], I[q.drie * 3 + 1], I[q.drie * 3 + 2]);
  float3 pa = P[i.x], pb = P[i.y], pc = P[i.z], w = float3(1 - q.u - q.v, q.u, q.v), n = float3(N[i.x]) * w.x + float3(N[i.y]) * w.y + float3(N[i.z]) * w.z;
  float2 e = (U[i.y] - U[i.x]) * g.px, f = (U[i.z] - U[i.x]) * g.px;
  device Buur &b = B[c.nummer - g.cel];
  b.p = pa * w.x + pb * w.y + pc * w.z; b.n = normalize(n + 1e-6); b.is = 1;
  b.maat = clamp(sqrt(length(cross(pb - pa, pc - pa)) / max(abs(e.x * f.y - e.y * f.x), 1e-6)), 0.001, 4.0);
}

kernel void veeg(uint2 x [[thread_position_in_grid]], constant Regel &R [[buffer(0)]], device const Buur *B [[buffer(6)]],
                 device const Veeg *A [[buffer(7)]], device Veeg *uit [[buffer(8)]]) {
  int px = int(R.extra0), stap = int(R.extra1), hier = int(x.y) * px + int(x.x);
  device const Buur &b = B[hier]; Veeg a = A[hier];
  if (!b.is || a.vh < 0) { uit[hier] = a; return; }
  constexpr float3 lum = float3(0.2126, 0.7152, 0.0722);
  // de ruis zelf is ook onzeker: neem het gemiddelde van de buren
  float vh = 0, vz = 0, vn = 0;
  for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
    int2 y = int2(x) + int2(i, j); if (any(y < 0) || any(y >= px)) continue;
    device const Veeg &q = A[y.y * px + y.x]; device const Buur &c = B[y.y * px + y.x];
    if (!c.is || q.vh < 0 || distance(float3(c.p), float3(b.p)) > 3 * b.maat) continue;
    float g = (i ? 1.0 : 2.0) * (j ? 1.0 : 2.0); vh += g * q.vh; vz += g * q.vz; vn += g;
  }
  float lh = dot(float3(a.hemel), lum), lz = dot(float3(a.zon), lum), sh = 3.5 * sqrt(vh / max(vn, 1.0)) + 0.01 * lh + 1e-6, sz = 3.5 * sqrt(vz / max(vn, 1.0)) + 0.01 * lz + 1e-6;
  const float kern[3] = { 0.375, 0.25, 0.0625 };
  float3 H = 0, Z = 0; float wh = 0, wz = 0, qh = 0, qz = 0;
  for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) {
    int2 y = int2(x) + int2(i, j) * stap; if (any(y < 0) || any(y >= px)) continue;
    int d = y.y * px + y.x; device const Buur &c = B[d]; Veeg q = A[d];
    if (!c.is || q.vh < 0) continue;
    float3 r = float3(c.p) - float3(b.p); float ver = length(r), hoort = length(float2(i, j)) * stap * b.maat;
    if (ver > 1.6 * hoort + 0.5 * b.maat) continue;                                  // op de kaart naast elkaar, in het gebouw niet
    float w = kern[abs(i)] * kern[abs(j)] * pow(max(0.0, dot(float3(c.n), float3(b.n))), 32.0) * exp(-abs(dot(r, float3(b.n))) / (0.004 + 0.1 * hoort));
    float a1 = w * exp(-abs(dot(float3(q.hemel), lum) - lh) / sh), a2 = w * exp(-abs(dot(float3(q.zon), lum) - lz) / sz);
    H += a1 * float3(q.hemel); wh += a1; qh += a1 * a1 * q.vh; Z += a2 * float3(q.zon); wz += a2; qz += a2 * a2 * q.vz;
  }
  Veeg u; u.hemel = H / max(wh, 1e-9); u.vh = qh / max(wh * wh, 1e-9); u.zon = Z / max(wz, 1e-9); u.vz = qz / max(wz * wz, 1e-9);
  uit[hier] = wh > 0 ? u : a;
}

// ---------------------------------------------------------------- controles
struct Dubbel { uint g; float afstand; float3 p; uint zicht, ander; };
struct Steek { uint drie; float u, v; };

// Ligt er op (bijna) dezelfde plek een ander vlak dat dezelfde kant op kijkt? Dan vechten die twee om elke pixel.
kernel void dubbel(uint id [[thread_position_in_grid]], constant Regel &R [[buffer(0)]], device const Groep *G [[buffer(1)]],
                   device const packed_float3 *P [[buffer(2)]], device const packed_float3 *N [[buffer(3)]], device const uint *I [[buffer(5)]],
                   device const Steek *Q [[buffer(7)]], device Dubbel *uit [[buffer(8)]], device const uint *DG [[buffer(10)]], Boom dicht [[buffer(11)]]) {
  Steek q = Q[R.van + id];
  uint3 i = uint3(I[q.drie * 3], I[q.drie * 3 + 1], I[q.drie * 3 + 2]);
  float3 a = P[i.x], b = P[i.y], c = P[i.z], n = normalize(cross(b - a, c - a)), m = float3(N[i.x]) + float3(N[i.y]) + float3(N[i.z]);
  if (dot(m, n) < 0) n = -n;
  float3 p = a * (1 - q.u - q.v) + b * q.u + c * q.v;
  Dubbel r; r.g = ~0u; r.afstand = 1; r.p = p; r.zicht = 0; r.ander = 0;
  float marge = as_type<float>(R.extra0);
  intersection_params ip; ip.force_opacity(forced_opacity::non_opaque); ip.assume_geometry_type(geometry_type::triangle);
  intersection_query<triangle_data> z(ray(p + n * marge, -n, 0.0, 2 * marge), dicht, ip);
  uint eigen = DG[q.drie];
  while (z.next()) {
    uint g = z.get_candidate_geometry_id(), d = G[g].eerste + z.get_candidate_primitive_id();
    if (d == q.drie) continue;
    uint3 e = uint3(I[d * 3], I[d * 3 + 1], I[d * 3 + 2]);
    float3 x = P[e.x], y = P[e.y], w = P[e.z], f = cross(y - x, w - x);
    float l = length(f); if (l < 1e-10) continue;
    f /= l; if (dot(f, float3(N[e.x]) + float3(N[e.y]) + float3(N[e.z])) < 0) f = -f;
    if (dot(f, n) < 0.999) continue;
    float t = z.get_candidate_triangle_distance() - marge;        // > 0: het andere vlak ligt erachter
    if (g == eigen && abs(t) < 2e-5) { if (r.g == ~0u) { r.g = g; r.afstand = t; r.ander = d; } continue; }
    if (abs(t) < abs(r.afstand) || (r.g == eigen && abs(r.afstand) < 2e-5)) { r.g = g; r.afstand = t; r.ander = d; }
  }
  if (r.g != ~0u) {                                              // alleen erg als je er ook bij kunt kijken
    intersector<triangle_data> k; k.assume_geometry_type(geometry_type::triangle);
    for (uint s = 0; s < 32; s++) {
      auto x = k.intersect(ray(p + n * (marge + 0.001), bol(n, reeks(s, hak(id))), 0.0005, 60.0), dicht);
      if (x.type == intersection_type::none || x.distance > 1.5) r.zicht++;
    }
  }
  uit[id] = r;
}

// Kijklijnen zoals de kijker ze tekent: achterkanten bestaan niet. Geeft de eerste treffer en of de straal het gebouw door is.
struct Blik { packed_float3 oog; float ver; packed_float3 richting; uint g; uint drie; uint glas; uint achterG; float achterVer; };
kernel void kijk(uint id [[thread_position_in_grid]], constant Regel &R [[buffer(0)]], device const Groep *G [[buffer(1)]],
                 device const packed_float3 *P [[buffer(2)]], device const packed_float3 *N [[buffer(3)]], device const uint *I [[buffer(5)]],
                 device Blik *B [[buffer(8)]], Boom dicht [[buffer(11)]], Boom glas [[buffer(12)]]) {
  device Blik &b = B[id];
  float3 o = b.oog, d = b.richting; float van = 0.05;
  intersector<triangle_data> z; z.assume_geometry_type(geometry_type::triangle);
  b.g = ~0u; b.ver = 1e4; b.drie = 0; b.glas = 0; b.achterG = ~0u; b.achterVer = 1e4;
  for (int k = 0; k < 24; k++) {
    auto x = z.intersect(ray(o, d, van, 1000.0), dicht);
    if (x.type == intersection_type::none) break;
    uint drie = G[x.geometry_id].eerste + x.primitive_id;
    uint3 e = uint3(I[drie * 3], I[drie * 3 + 1], I[drie * 3 + 2]);
    float3 pa = P[e.x], f = cross(float3(P[e.y]) - pa, float3(P[e.z]) - pa);
    if (dot(f, float3(N[e.x]) + float3(N[e.y]) + float3(N[e.z])) < 0) f = -f;
    if (dot(f, d) < 0 || (G[x.geometry_id].vlag & 1)) { b.g = x.geometry_id; b.ver = x.distance; b.drie = drie; break; }
    if (b.achterG == ~0u) { b.achterG = x.geometry_id; b.achterVer = x.distance; }
    van = x.distance + 1e-4;
  }
  float gv = 0.05;
  for (int k = 0; k < 8; k++) {
    auto x = z.intersect(ray(o, d, gv, b.ver), glas);
    if (x.type == intersection_type::none) break;
    b.glas++; gv = x.distance + 0.004;
  }
}

// Welke vlakken ziet een bezoeker, en van welke kant? Telt per driehoek hoe vaak een kijklijn hem als eerste raakt: van voren (even
// plekken) en van achteren (oneven plekken). Per oog ook hoeveel lijnen binnen een meter op een achterkant stuiten: zo'n oog zit in een muur.
kernel void kanten(uint id [[thread_position_in_grid]], constant Regel &R [[buffer(0)]], device const Groep *G [[buffer(1)]],
                   device const packed_float3 *P [[buffer(2)]], device const uint *I [[buffer(5)]], device const packed_float3 *O [[buffer(7)]],
                   device atomic_uint *T [[buffer(8)]], device atomic_uint *S [[buffer(9)]], Boom dicht [[buffer(11)]]) {
  uint nr = R.van + id / R.groepjes, k = id % R.groepjes;
  float2 u = reeks(R.start + k, hak2(nr, 21));
  float h = 1 - 2 * u.x, b = sqrt(max(0.0, 1 - h * h)), a = TWEEPI * u.y;
  float3 o = O[nr], d = float3(b * cos(a), h, b * sin(a));
  intersector<triangle_data> z; z.assume_geometry_type(geometry_type::triangle);
  auto x = z.intersect(ray(o, d, 0.02, 1000.0), dicht);
  if (x.type == intersection_type::none) return;
  uint drie = G[x.geometry_id].eerste + x.primitive_id;
  float3 pa = P[I[drie * 3]], f = cross(float3(P[I[drie * 3 + 1]]) - pa, float3(P[I[drie * 3 + 2]]) - pa);
  bool achter = dot(f, d) > 0 && !(G[x.geometry_id].vlag & 1);
  if (achter && (!R.extra0 || x.distance < 1)) atomic_fetch_add_explicit(&S[nr], 1, memory_order_relaxed);
  if (R.extra0) return;
  atomic_fetch_add_explicit(&T[drie * 2 + (achter ? 1 : 0)], 1, memory_order_relaxed);
}
