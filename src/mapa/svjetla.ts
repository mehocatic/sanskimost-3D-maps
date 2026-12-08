// Živa svjetla preko karte: rotacije na vatrogasnim, policijskim i hitnim vozilima trepću, a policijski
// auto se vozi ulicom pored stanice. Mjesta daje generator (public/mapa/svjetla.json), u istim
// koordinatama kao projekcija pogleda; "vidi" kaže u kojim pogledima tačku ne zaklanja kuća ni drvo.
type Vektor = [number, number, number];
type Treptaj = { p: Vektor; boja: 'plava' | 'crvena'; faza: number; vidi: number };
type Tacka = [number, number, number, number];   // x, y, z, vidi
type Logo = { p: Vektor; vidi: number };
export type Svjetla = { treptaji: Treptaj[]; logo?: Logo[]; voznja: { brzina: number; put: Tacka[] } };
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

function svjetlo(ctx: CanvasRenderingContext2D, s: Stanje, p: Vektor, boja: 'plava' | 'crvena', upaljeno: number, vidljivo: boolean) {
  const [x, y] = s.naEkran(p), [tx, ty] = s.naEkran([p[0], p[1], p[2] - 2.2]), m = s.mjerilo, nagib = s.gore[2] > 0 ? 0.62 : 1;
  const slabije = vidljivo ? 1 : 0.3;
  // odsjaj na tlu, oreol i sama lampa
  sjaj(ctx, tx, ty, Math.max(4, (s.noc ? 9 : 4) * m), Math.max(2.5, (s.noc ? 9 : 4) * m * nagib), BOJE[boja], (s.noc ? 0.75 : 0.3) * upaljeno * slabije);
  sjaj(ctx, x, y, Math.max(3, (s.noc ? 3 : 1.6) * m), Math.max(3, (s.noc ? 3 : 1.6) * m), BOJE[boja], (s.noc ? 1 : 0.75) * upaljeno * slabije);
  if (vidljivo && upaljeno > 0.5) sjaj(ctx, x, y, Math.max(1.4, 0.7 * m), Math.max(1.4, 0.7 * m), '255,255,255', s.noc ? 0.95 : 0.7);
}

// ---------------------------------------------------------------------------------- policijski auto
type Put = { tacke: Tacka[]; duzine: number[]; ukupno: number };
export function pripremiPut(tacke: Tacka[]): Put | null {
  if (tacke.length < 2) return null;
  const duzine = [0];
  for (let i = 1; i <= tacke.length; i++) {
    const a = tacke[i - 1], b = tacke[i % tacke.length];
    duzine.push(duzine[i - 1] + Math.hypot(b[0] - a[0], b[1] - a[1]));
  }
  return { tacke, duzine, ukupno: duzine[tacke.length] };
}
function naPutu(put: Put, s: number): { p: Vektor; vidi: number } {
  s = ((s % put.ukupno) + put.ukupno) % put.ukupno;
  let i = 1;
  while (put.duzine[i] < s) i++;
  const a = put.tacke[i - 1], b = put.tacke[i % put.tacke.length];
  const t = (s - put.duzine[i - 1]) / Math.max(1e-6, put.duzine[i] - put.duzine[i - 1]);
  return { p: [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t], vidi: t < 0.5 ? a[3] : b[3] };
}

function crtajAuto(ctx: CanvasRenderingContext2D, s: Stanje, put: Put, predjeno: number, vrijeme: number) {
  const { p, vidi } = naPutu(put, predjeno);
  const naprijed = naPutu(put, predjeno + 3).p, nazad = naPutu(put, predjeno - 3).p;
  const duz = Math.hypot(naprijed[0] - nazad[0], naprijed[1] - nazad[1]) || 1;
  const u = [(naprijed[0] - nazad[0]) / duz, (naprijed[1] - nazad[1]) / duz];
  const K = 1.7;                                                    // malo veći od stvarnog, da se vidi
  const tacka = (du: number, dv: number, z: number): Vektor => [p[0] + (u[0] * du - u[1] * dv) * K, p[1] + (u[1] * du + u[0] * dv) * K, p[2] + z * K];
  const d = s.desno, g = s.gore;
  const kKameri: Vektor = [d[1] * g[2] - d[2] * g[1], d[2] * g[0] - d[0] * g[2], d[0] * g[1] - d[1] * g[0]];
  const vidljivo = (vidi >> s.pogled) & 1;
  ctx.save();
  ctx.globalAlpha = vidljivo ? 1 : 0.22;
  const ploha = (tacke: Vektor[], boja: string) => {
    ctx.beginPath();
    tacke.forEach((t, i) => { const [x, y] = s.naEkran(t); if (i) ctx.lineTo(x, y); else ctx.moveTo(x, y); });
    ctx.closePath(); ctx.fillStyle = boja; ctx.fill();
  };
  // kvadar po osi auta; crtaju se samo strane okrenute kameri, svaka svojom nijansom
  const kvadar = (u0: number, u1: number, sirina: number, z0: number, z1: number, rgb: [number, number, number], pomak = 0) => {
    const v0 = pomak - sirina / 2, v1 = pomak + sirina / 2;
    const strane: [number, number, Vektor[]][] = [
      [u[0], u[1], [tacka(u1, v0, z0), tacka(u1, v1, z0), tacka(u1, v1, z1), tacka(u1, v0, z1)]],
      [-u[0], -u[1], [tacka(u0, v0, z0), tacka(u0, v1, z0), tacka(u0, v1, z1), tacka(u0, v0, z1)]],
      [-u[1], u[0], [tacka(u0, v1, z0), tacka(u1, v1, z0), tacka(u1, v1, z1), tacka(u0, v1, z1)]],
      [u[1], -u[0], [tacka(u0, v0, z0), tacka(u1, v0, z0), tacka(u1, v0, z1), tacka(u0, v0, z1)]],
    ];
    const tamnije = s.noc ? 0.45 : 1;
    const boja = (f: number) => `rgb(${rgb.map((c) => Math.round(c * f * tamnije)).join(',')})`;
    for (const [nx, ny, t] of strane) if (nx * kKameri[0] + ny * kKameri[1] > 0) ploha(t, boja(nx * d[0] + ny * d[1] > 0 ? 0.82 : 0.66));
    ploha([tacka(u0, v0, z1), tacka(u1, v0, z1), tacka(u1, v1, z1), tacka(u0, v1, z1)], boja(1));
  };
  // sjena, farovi noću, točkovi, karoserija s plavom trakom, kabina i rotacija
  ploha([tacka(-2.4, -1.1, 0.02), tacka(2.4, -1.1, 0.02), tacka(2.4, 1.1, 0.02), tacka(-2.4, 1.1, 0.02)], 'rgba(0,0,0,.28)');
  if (s.noc) {
    const [x, y] = s.naEkran(tacka(6.5, 0, 0.1));
    sjaj(ctx, x, y, Math.max(4, 6 * s.mjerilo), Math.max(2.5, 3.8 * s.mjerilo), '255,236,180', vidljivo ? 0.55 : 0.15);
  }
  for (const du of [-1.4, 1.4]) kvadar(du - 0.38, du + 0.38, 1.98, 0, 0.55, [32, 33, 36]);
  kvadar(-2.15, 2.15, 1.86, 0.28, 0.95, [240, 240, 236]);
  kvadar(-2.17, 2.17, 1.9, 0.52, 0.74, [31, 74, 156]);
  kvadar(-1.3, 0.75, 1.72, 0.95, 1.5, [86, 106, 124]);
  kvadar(-1.2, 0.6, 1.66, 1.5, 1.6, [244, 244, 240]);
  kvadar(-0.5, -0.1, 0.62, 1.6, 1.84, bljesak(vrijeme, 0) > 0.5 ? [80, 150, 255] : [22, 40, 100], 0.35);
  kvadar(-0.5, -0.1, 0.62, 1.6, 1.84, bljesak(vrijeme, 1) > 0.5 ? [255, 70, 50] : [100, 24, 20], -0.35);
  ctx.restore();
  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  svjetlo(ctx, s, tacka(-0.3, 0.35, 1.9), 'plava', bljesak(vrijeme, 0), !!vidljivo);
  svjetlo(ctx, s, tacka(-0.3, -0.35, 1.9), 'crvena', bljesak(vrijeme, 1), !!vidljivo);
  ctx.restore();
}

// ----------------------------------------------------------------------- znak Hotela Centar na krovu
// crvena oznaka (kao pin na karti) vrti se oko uspravne ose i svijetli; vrh pina je na tački p
const JARBOL = 0.92;   // vrh pina je toliko iznad krova
function crtajLogo(ctx: CanvasRenderingContext2D, s: Stanje, l: Logo, vrijeme: number, mirno: boolean) {
  const R = 1.5, D = 3.0, vis = D + R;                       // polumjer glave, njen centar iznad vrha, ukupna visina
  const ugao = mirno ? 0.6 : vrijeme * 1.1;                   // oko jedan krug u 6 s
  const c = Math.cos(ugao), sn = Math.sin(ugao), plohe = Math.abs(c);
  const sjajnost = mirno ? 0.8 : 0.82 + 0.18 * Math.sin(vrijeme * 2.4);   // blago pulsira
  const stoj = (a: number, h: number): [number, number] => s.naEkran([l.p[0] + c * a, l.p[1] + sn * a, l.p[2] + h]);
  const [sx, sy] = s.naEkran([l.p[0], l.p[1], l.p[2] + D]);   // sredina glave
  const m = s.mjerilo;
  // obris: vrh, pa luk glave
  const beta = Math.acos(R / D), obris: [number, number][] = [stoj(0, 0)];
  for (let k = 0; k <= 28; k++) {
    const f = -Math.PI / 2 + beta + ((Math.PI * 2 - 2 * beta) * k) / 28;
    obris.push(stoj(R * Math.cos(f), D + R * Math.sin(f)));
  }
  const rupa: [number, number][] = [];
  for (let k = 0; k < 24; k++) { const f = (Math.PI * 2 * k) / 24; rupa.push(stoj(R * 0.46 * Math.cos(f), D + R * 0.46 * Math.sin(f))); }
  const staza = (t: [number, number][]) => { t.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.closePath(); };
  // odsjaj na krovu i oreol; noću je jači
  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  const noc = s.noc ? 1 : 0.55, v = ((l.vidi >> s.pogled) & 1) ? 1 : 0.35;
  const [tx, ty] = s.naEkran([l.p[0], l.p[1], l.p[2] - JARBOL]);
  sjaj(ctx, tx, ty, Math.max(5, 3.6 * m), Math.max(2.5, 3.6 * m * (s.gore[2] > 0 ? 0.62 : 1)), '255,40,28', 0.14 * noc * sjajnost * v);
  sjaj(ctx, sx, sy, Math.max(8, (s.noc ? 6.5 : 4.2) * m), Math.max(8, (s.noc ? 6.5 : 4.2) * m), '255,205,90', 0.6 * noc * sjajnost * v);
  ctx.restore();
  // crveno postolje: ravan disk na krovu ispod pina, i kratki jarbol do vrha pina
  const disk: [number, number][] = [];
  for (let k = 0; k < 32; k++) { const f = (Math.PI * 2 * k) / 32; disk.push(s.naEkran([l.p[0] + 1.9 * Math.cos(f), l.p[1] + 1.9 * Math.sin(f), l.p[2] - JARBOL])); }
  ctx.save();
  ctx.beginPath(); staza(disk); ctx.fillStyle = `rgb(${Math.round(150 * (0.7 + 0.3 * sjajnost))},10,12)`; ctx.fill();
  ctx.globalCompositeOperation = 'lighter';
  ctx.lineWidth = Math.max(1, 0.2 * m); ctx.strokeStyle = `rgba(255,50,36,${0.45 * sjajnost})`; ctx.stroke();
  ctx.globalCompositeOperation = 'source-over';
  ctx.beginPath(); staza([s.naEkran([l.p[0], l.p[1], l.p[2] - JARBOL]), s.naEkran(l.p)]);
  ctx.lineWidth = Math.max(1, 0.22 * m); ctx.strokeStyle = '#9aa0a6'; ctx.stroke();
  ctx.restore();
  // tijelo: zlatnožuto, svjetlije kad je okrenuto licem prema kameri; središnji krug je prozračan
  ctx.save();
  const kroz = 0.55 + 0.45 * plohe, ton = (a: number) => Math.round(a * (s.noc ? 1 : 0.9) * kroz * sjajnost);
  const g = ctx.createLinearGradient(sx, sy - vis * m * 0.5, sx, sy + vis * m * 0.9);
  g.addColorStop(0, `rgb(${ton(255)},${ton(236)},${ton(150)})`); g.addColorStop(1, `rgb(${ton(226)},${ton(160)},${ton(38)})`);
  ctx.beginPath(); staza(obris); staza(rupa);
  ctx.fillStyle = g; ctx.fill('evenodd');
  ctx.lineWidth = Math.max(1, 0.12 * m); ctx.strokeStyle = `rgba(255,244,200,${0.6 * sjajnost})`;
  ctx.beginPath(); staza(obris); ctx.stroke();
  ctx.restore();
  // užareno jezgro prstena
  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  ctx.beginPath(); staza(rupa); ctx.lineWidth = Math.max(1, 0.18 * m); ctx.strokeStyle = `rgba(255,248,215,${0.7 * sjajnost * (0.6 + 0.4 * plohe)})`; ctx.stroke();
  ctx.restore();
  // mala crvena tačka u sredini pina koja blago svijetli
  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  sjaj(ctx, sx, sy, Math.max(3, 1.5 * m), Math.max(3, 1.5 * m), '255,40,28', 0.55 * sjajnost * (0.6 + 0.4 * plohe) * v);
  ctx.restore();
  ctx.beginPath(); ctx.arc(sx, sy, Math.max(1, 0.32 * m), 0, Math.PI * 2); ctx.fillStyle = `rgba(235,30,26,${0.95 * sjajnost})`; ctx.fill();
}

export function crtajSvjetla(ctx: CanvasRenderingContext2D, s: Stanje, sv: Svjetla, put: Put | null, vrijeme: number, mirno: boolean) {
  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  for (const t of sv.treptaji) {
    // svako vozilo treperi malo drugačije, da sva ne bljeskaju u isti čas
    const kasni = ((Math.abs(Math.round(t.p[0] / 6) * 13 + Math.round(t.p[1] / 6) * 7) % 10) / 10);
    svjetlo(ctx, s, t.p, t.boja, mirno ? 0.6 : bljesak(vrijeme + kasni, t.faza), !!((t.vidi >> s.pogled) & 1));
  }
  ctx.restore();
  for (const l of sv.logo ?? []) crtajLogo(ctx, s, l, vrijeme, mirno);
  if (put) crtajAuto(ctx, s, put, mirno ? 0 : vrijeme * sv.voznja.brzina, mirno ? 0 : vrijeme);
}
