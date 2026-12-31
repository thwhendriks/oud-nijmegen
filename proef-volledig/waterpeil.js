// Eén horizontale opname. Vind het dominante natte vlak in het zichtbare
// model, ook boven de straat, onder een luifel of op een ander peil.
// De CPU leest alleen de diepte van zichtbare natte punten uit de bestaande lichtmeting.
import { omgekeerd } from './wiskunde.js?v=mybj6n21';

export class Waterpeil {
  deel = 0;
  // Inverse van de eigen camera van de dieptemeting, inclusief de
  // verschuiving binnen de pixel. Nul is de lucht (omgekeerde diepte).
  meet({ vp, diep, maat, water }, [w, h]) {
    const m = omgekeerd(vp), stemmen = new Map();
    const midden = (i, n, px) => (Math.floor((i + 0.5) * px / n) + 0.5) * 2 / px - 1;
    for (let i = 0; i < diep.length; i++) {
      const d = diep[i];
      if (d <= 0 || !water[i] || Math.abs(d - water[i]) > d * 1e-5) continue;
      const u = midden(i % w, w, maat[0]), v = -midden(Math.floor(i / w), h, maat[1]);
      const a = 1 / (m[3] * u + m[7] * v + m[11] * d + m[15]);
      const y = (m[1] * u + m[5] * v + m[9] * d + m[13]) * a;
      const peil = Math.round(y * 100) / 100;
      stemmen.set(peil, (stemmen.get(peil) || 0) + 1);
    }
    // Tel ook de naburige peilen mee bij de schatting van het werk.
    // Een vijver en twee delen van het plein kunnen in één beeld zitten.
    let aantal = 0, score = 2, doel;
    for (const [peil, n] of stemmen) {
      aantal += n;
      const gewicht = n * (peil === this.hoogte ? 1.5 : 1);
      if (gewicht > score) { score = gewicht; doel = peil; }
    }
    this.punten = stemmen;
    this.aandeel = aantal / (w * h);
    // Verschillende grenzen voorkomen dat de opnamefrequentie bij een
    // deuropening om de paar beelden heen en weer springt.
    this.klein = this.aandeel < (this.klein ? 0.045 : 0.03);
    return doel;
  }
  stap(meting, maat, dt, sprong) {
    if (!meting) {
      this.punten = undefined;
      this.aandeel = 0; this.klein = false;
      this.laatst = this.doel = this.hoogte = undefined;
      this.deel = 0;
      return null;
    }
    if (meting.nr !== this.laatst) {
      this.laatst = meting.nr;
      this.doel = this.meet(meting, maat);
    }
    if (sprong) this.deel = 0;
    if (!this.deel) this.hoogte = this.doel;
    // Geen oud beeld op de nieuwe hoogte. Eerst naar de omgevingskaart.
    const aan = this.doel === this.hoogte && this.hoogte !== undefined;
    this.deel = sprong ? Number(aan) : Math.max(0, Math.min(1, this.deel + (aan ? dt : -dt) / 0.18));
    return this.deel ? { hoogte: this.hoogte, ruw: 0.56, deel: this.deel, klein: this.klein } : null;
  }
}
