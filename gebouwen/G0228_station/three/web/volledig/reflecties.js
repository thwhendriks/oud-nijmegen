// Gedeelde materiaalafspraken voor de volledige kijker en de inpakker.
// IOR is de brekingsindex ten opzichte van lucht. Ruwheid is perceptueel,
// zoals in de normale- en ruwheidskaart. Geen helderheid of camerapositie
// per gebouw. De oude glasnamen bewaren de op het station getoetste waarden.
export const F0 = ior => ((ior - 1) / (ior + 1)) ** 2;
export const WATER_F0 = F0(1.333);
const GLAS = { ior: 1.46, ruw: 0.05, golf: 0.0024, door: 0.94, strooi: 0.015,
  dikte: false, lood: false, kap: false, tweede: false };
const PROFIEL = {
  vast: { vijverwater: { water: true } },
  glas: {
    glas_lood: { lood: true },
    matglas: { lood: true },
    portaalglas: { dikte: true, golf: 0.0007 },
    glas_loket: { dikte: true, golf: 0.0036 },
    kapglas: { kap: true, golf: 0, ruw: 0.35, door: 0.42, strooi: 0.08 },
    uurglas: { tweede: true, golf: 0, ruw: 0.28, door: 0.1, strooi: 0.8 },
  },
};

// Optionele afwijkingen in materialen[mat].reflectie. De algemene ruwheid
// in een oude glasexport is vaak de Blender-reservewaarde 0,6.
export function oppervlak(info, materiaal = {}) {
  const glas = info.soort === 'glas', naam = info.mat;
  const tabel = glas ? PROFIEL.glas : PROFIEL.vast;
  const p = glas ? { ...GLAS } : { ior: 1.5, nat: info.zone !== 'binnen', water: false };
  const specifiek = Object.hasOwn(tabel, naam) ? tabel[naam] : {};
  const opties = materiaal.reflectie;
  if (opties != null && (typeof opties !== 'object' || Array.isArray(opties))) {
    throw new Error(naam + ' heeft een ongeldig reflectieprofiel');
  }
  const afwijking = { ...specifiek, ...opties };
  for (const [k, waarde] of Object.entries(afwijking)) {
    if (!Object.hasOwn(p, k) || (Object.hasOwn(opties ?? {}, k) && (k === 'kap' || k === 'tweede')) ||
        (typeof p[k] === 'boolean' ? typeof waarde !== 'boolean'
          : !Number.isFinite(waarde) || waarde < (k === 'ior' ? 1 : 0) ||
            waarde > (k === 'ior' ? 3 : k === 'golf' ? 0.05 : 1))) {
      throw new Error(naam + ' heeft een ongeldige reflectie-instelling voor ' + k);
    }
    p[k] = waarde;
  }
  if (p.water) {
    p.ior = 1.333;
    p.nat = false;  // Permanent water heeft geen plassenkaart.
  }
  return { ...p, glas, f0: F0(p.ior), scherp: glas && p.ruw < 0.2,
    plassen: !glas && p.nat && !!info.licht?.nat };
}

// Vergelijk ook kleur, richting, mist en natte straat. Twee luchten
// kunnen evenveel groen licht geven en toch andere schaduwen hebben.
// Bewaar geen verwijzing naar het elke stap herschreven weerbuffer.
export function lichtstand(L) {
  const w = L.weer;
  return { zon: [...L.zon], kanalen: [...L.hemelDeel, ...L.zonKleur.map(x => x * L.zonDeel)],
    mist: w?.[15] || 0, nat: w?.[36] || 0, plas: w?.[37] ?? 1, regen: w?.[38] || 0 };
}
export function lichtverschil(a, b, hemelFractie = 0) {
  if (!a || !b) return 0;
  let verschil = Math.max(100 * Math.abs(a.mist - b.mist), Math.abs(a.nat - b.nat),
    0.5 * Math.abs(a.plas - b.plas), 0.25 * Math.abs(a.regen - b.regen));
  if (a.kanalen[4] > 0.001 && b.kanalen[4] > 0.001) {
    // De koorde is bij kleine verschillen vrijwel de hoek in radialen.
    verschil = Math.max(verschil, 5.73 * Math.hypot(a.zon[0] - b.zon[0], a.zon[1] - b.zon[1], a.zon[2] - b.zon[2]));
  }
  // Een wolk kan de directe zon bijna geheel wegnemen. Voor de
  // aanvullende kaart telt die rest naar verhouding van het hemellicht.
  const bodem = hemelFractie * Math.min(a.kanalen[1], b.kanalen[1]);
  for (let i = 0; i < 6; i++) {
    const vloer = 0.001 + (i >= 3 ? bodem : 0);
    verschil = Math.max(verschil, Math.abs(Math.log2((a.kanalen[i] + vloer) / (b.kanalen[i] + vloer))));
  }
  return verschil;
}
