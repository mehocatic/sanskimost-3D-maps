// Živa svjetla preko karte: rotacije na vatrogasnim, policijskim i hitnim vozilima trepću, a policijski
// auto se vozi ulicom pored stanice. Mjesta daje generator (public/mapa/svjetla.json), u istim
// koordinatama kao projekcija pogleda; "vidi" kaže u kojim pogledima tačku ne zaklanja kuća ni drvo.
type Vektor = [number, number, number];
type Treptaj = { p: Vektor; boja: 'plava' | 'crvena'; faza: number; vidi: number };
type Tacka = [number, number, number, number];   // x, y, z, vidi
export type Svjetla = { treptaji: Treptaj[]; voznja: { brzina: number; put: Tacka[] } };
export type Stanje = {
  noc: boolean; pogled: number; desno: Vektor; gore: Vektor;
  naEkran: (t: Vektor) => [number, number];   // tačka u prostoru -> piksel ekrana
  mjerilo: number;                            // piksela ekrana po metru
};

const BOJE = { plava: '40,110,255', crvena: '255,40,28' };

function sjaj(ctx: CanvasRenderingContext2D, x: number, y: number, rx: number, ry: number, boja: string, jacina: number) {
  if (rx < 0.5 || jacina <= 0) return;
  ctx.save();
  ctx.translate(x, y); ctx.scale(1, ry / rx);
  const g = ctx.createRadialGradient(0, 0, 0, 0, 0, rx);
  g.addColorStop(0, `rgba(${boja},${jacina})`); g.addColorStop(0.45, `rgba(${boja},${jacina * 0.45})`); g.addColorStop(1, `rgba(${boja},0)`);
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, rx, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}

// dvostruki bljesak pa pauza, dok druga strana bljeska u pauzi (oko 1 Hz)
function bljesak(vrijeme: number, faza: number) {
  const t = (vrijeme * 1.1 + faza * 0.5) % 1;
  return t < 0.16 || (t > 0.24 && t < 0.4) ? 1 : 0.08;
}

