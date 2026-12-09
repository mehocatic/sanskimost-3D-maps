// Stranica /mapa: samo karta preko cijelog ekrana. Pločice po uglovima pogleda daje generator (generator/).
import OpenSeadragon from 'openseadragon';
import '@fontsource-variable/dm-sans/wght.css';
import './mapa.css';
import { crtajSvjetla, pripremiPut, type Svjetla } from './svjetla';
import { ZUM_DETALJ, ZUM_PREGLED, citajSlojeve, citajVarijante, dodajSlojeve, imaDetalja, uVarijanti, type Mjesto } from './slojevi';
import { IKONE, postaviIkone } from './ikone';
import { postaviPopis, type Cilj } from './popis';
import { sDruge, uz } from './izvor';
import { postaviOdabir, type Objekat } from './odabir';

type Vektor = [number, number, number];
type Pogled = { azimut: number; dzi: string; sirina: number; visina: number; m_po_pikselu: number; centar: Vektor; desno: Vektor; gore: Vektor; u0: number; v1: number };
type Karta = { noc?: boolean; okvir: string; tlo: number; zum_m_po_pikselu: number; atribucija: string; pogledi: Pogled[] };

const OKVIR = new URLSearchParams(location.search).get('okvir') || 'grad';
const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const skalar = (a: Vektor, b: Vektor) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

// piksel slike -> tačka na tlu (visina z), i obratno; kamera je ortografska
function naTlo(p: Pogled, px: number, py: number, z: number): Vektor {
  const u = px * p.m_po_pikselu + p.u0, v = p.v1 - py * p.m_po_pikselu, d = p.desno, g = p.gore;
  const smjer: Vektor = [g[1] * d[2] - g[2] * d[1], g[2] * d[0] - g[0] * d[2], g[0] * d[1] - g[1] * d[0]];
  const t = (z - (p.centar[2] + d[2] * u + g[2] * v)) / smjer[2];
  return [0, 1, 2].map((i) => p.centar[i] + d[i] * u + g[i] * v + smjer[i] * t) as Vektor;
}
function naSliku(p: Pogled, t: Vektor): [number, number] {
  const r = t.map((x, i) => x - p.centar[i]) as Vektor;
  return [(skalar(r, p.desno) - p.u0) / p.m_po_pikselu, (p.v1 - skalar(r, p.gore)) / p.m_po_pikselu];
}

async function pokreni() {
  postaviIkone();
  // cijela općina je glavni prikaz kad postoje njene pločice; ?okvir=grad je sam grad (s noćnim prikazom)
  const imaOpcine = await citajSlojeve();
  const op = new URLSearchParams(location.search).get('okvir') ? null : imaOpcine;
  const odgovor = await fetch(uz(`${op ? 'opcina' : OKVIR}.json`));
  if (!odgovor.ok) throw new Error('nema podataka karte');
  const karta: Karta = await odgovor.json();
  el('kt-atribucija').textContent = op ? op.atribucija : karta.atribucija;
  // pogled podloge i pogled slojeva istog ugla
  const sloj = (n: number) => op!.pogledi.find((q) => q.azimut === karta.pogledi[n].azimut)!;
  // adresa može zadati ugao (a), tačku (x, y, z) s razmjerom (m) ili mjesto općine (mjesto)
  const upit = new URLSearchParams(location.search);
  let i = Math.max(0, karta.pogledi.findIndex((q) => q.azimut === Number(upit.get('a')))), ucitava = true;
  let prvi = true;
  // dan / noć i snijeg: iste kamere, druge pločice; nudi se samo ono što je renderovano i izbor se pamti
  const spremne = await citajVarijante();
  if (!op && karta.noc) spremne.push('noc');   // noćni grad postoji i bez općine
  const ima = (n: boolean, z: boolean) => !n && !z ? true : spremne.includes([z && 'zima', n && 'noc'].filter(Boolean).join('-'));
  const zapamceno = (kljuc: string) => (upit.get(kljuc) ?? localStorage.getItem(`kt-${kljuc}`)) === '1';
  let noc = zapamceno('noc') && ima(true, false), zima = zapamceno('zima') && ima(false, true);
  if (!ima(noc, zima)) zima = false;
  const sada = () => [zima && 'zima', noc && 'noc'].filter(Boolean).join('-');
  let trajanje = 320;
  const izvorPlocica = (p: Pogled) => uz(uVarijanti(p.dzi, sada()));
  const oznaciDoba = () => {
    document.body.classList.toggle('kt-nocna', noc);
    document.body.classList.toggle('kt-zimska', zima);
    const dugme = el('kt-doba'), opis = noc ? 'Uključi dan' : 'Uključi noć';
    dugme.innerHTML = noc ? IKONE.sunce : IKONE.mjesec; dugme.title = `${opis} (N)`; dugme.setAttribute('aria-label', opis);
    dugme.setAttribute('aria-pressed', String(noc));
    const snijeg = el('kt-zima'), kako = zima ? 'Isključi snijeg' : 'Uključi snijeg';
    snijeg.title = `${kako} (S)`; snijeg.setAttribute('aria-label', kako); snijeg.setAttribute('aria-pressed', String(zima));
  };
  el('kt-doba').hidden = !ima(true, false);
  el('kt-zima').hidden = !ima(false, true);
  oznaciDoba();
  // najveće uvećanje: jedan piksel ekrana nikad ne pokriva manje od zum_m_po_pikselu metara
  const najvise = (p: Pogled) => p.m_po_pikselu / karta.zum_m_po_pikselu;
  const viewer = OpenSeadragon({
    element: el('kt-karta'),
    tileSources: izvorPlocica(karta.pogledi[i]),
    showNavigationControl: false,
    crossOriginPolicy: sDruge ? 'Anonymous' : false,
    drawer: 'canvas',   // za animaciju okretanja treba slika trenutnog pogleda
    maxZoomPixelRatio: op ? 100 : najvise(karta.pogledi[i]),
    visibilityRatio: 0.6,
    constrainDuringPan: true,
    gestureSettingsMouse: { clickToZoom: false, dblClickToZoom: false },
    gestureSettingsTouch: { clickToZoom: false },
    animationTime: 0.9,
    springStiffness: 8,
  });

  let vratiNa: { px: number; py: number; mpp: number } | null = null;
  let animacija: { stara: HTMLCanvasElement; zaokret: number } | null = null;
  let red = 0;   // koraci okretanja koji čekaju da završi prethodni
  // piksel podloge <-> viewport (širina podloge je 1) i zum za zadate metre po pikselu ekrana
  const uVidu = (p: Pogled, px: number, py: number) => new OpenSeadragon.Point(px / p.sirina, py / p.sirina);
  const zumZa = (p: Pogled, mpp: number) => (p.sirina * p.m_po_pikselu) / (mpp * viewer.viewport.getContainerSize().x);
  const sredina = () => { const c = viewer.viewport.getCenter(true); return { x: c.x * karta.pogledi[i].sirina, y: c.y * karta.pogledi[i].sirina }; };
  const mppSada = () => (karta.pogledi[i].sirina * karta.pogledi[i].m_po_pikselu) / (viewer.viewport.getZoom(true) * viewer.viewport.getContainerSize().x);
  function ogranici() {
    if (!op) return;
    const c = sredina();
    viewer.viewport.maxZoomLevel = zumZa(karta.pogledi[i], imaDetalja(sloj(i), c.x, c.y) ? ZUM_DETALJ : ZUM_PREGLED);
  }
  viewer.addHandler('animation', ogranici);
  viewer.addHandler('open', async () => {
    if (op) await dodajSlojeve(viewer, sloj(i), sada());
    const p = karta.pogledi[i];
    if (!vratiNa) {
      if (prvi) pocetniPogled();
      prvi = false; ucitava = false; kompas(); return;
    }
    viewer.viewport.zoomTo(zumZa(p, vratiNa.mpp), undefined, true);
    viewer.viewport.panTo(uVidu(p, vratiNa.px, vratiNa.py), true);
    ogranici();
    vratiNa = null;
    kompas();
    animiraj();
  });
  // centar grada, ili tačka zadana adresom
  function pocetniPogled() {
    const p = karta.pogledi[i], id = upit.get('mjesto');
    if (upit.has('x')) {
      const [px, py] = naSliku(p, [Number(upit.get('x')), Number(upit.get('y')), Number(upit.get('z'))]);
      namjesti(px, py, Number(upit.get('m')) || 1, true);
    } else if (op) {
      const m = op.mjesta.find((x) => x.id === id);
      if (m && m.id !== 'grad') { doMjesta(m); return; }
      const [px, py] = sloj(i).oznake.grad;
      namjesti(px, py, 1.0, true);
    } else if (!prvi) viewer.viewport.goHome();
  }
  // sredina ekrana na piksel podloge, uz zadate metre po pikselu ekrana
  function namjesti(px: number, py: number, mpp: number, odmah = false) {
    const p = karta.pogledi[i];
    if (op) viewer.viewport.maxZoomLevel = zumZa(p, ZUM_DETALJ);
    viewer.viewport.zoomTo(zumZa(p, mpp), undefined, odmah);
    viewer.viewport.panTo(uVidu(p, px, py), odmah);
    if (odmah) ogranici(); else viewer.viewport.applyConstraints();
  }
  // mjesto općine, po potrebi u njegovom uglu
  function doMjesta(m: Mjesto) {
    if (!op) return;
    const novi = m.ugao === null ? i : karta.pogledi.findIndex((q) => q.azimut === m.ugao);
    const [px, py] = sloj(novi).oznake[m.id], mpp = m.id === 'grad' ? 1.0 : 0.4;
    if (novi !== i) { prikazi(novi, 320, { px, py, mpp }); return; }
    namjesti(px, py, mpp);
  }
  // igla kompasa pokazuje gdje je sjever u trenutnom uglu
  function kompas() {
    const p = karta.pogledi[i];
    el('kt-igla').style.transform = `rotate(${(Math.atan2(p.desno[1], p.gore[1]) * 180) / Math.PI}deg)`;
  }
  // okretanje: drugi unaprijed renderovan ugao, ista tačka u sredini i ista razmjera
  function okreni(korak: number) {
    if (ucitava) { red = Math.max(-3, Math.min(3, red + korak)); return; }
    prikazi((i + korak + karta.pogledi.length) % karta.pogledi.length, 320);
  }
  // paljenje i gašenje svjetala: isti pogled se polako pretopi u noćni (ili dnevni)
  function promijeni(n: boolean, z: boolean) {
    // ako baš ta kombinacija još nije renderovana, ostaje ono što je upravo uključeno
    if (!ima(n, z)) { if (n !== noc) z = false; else n = false; }
    if (ucitava || !ima(n, z) || (n === noc && z === zima)) return;
    noc = n; zima = z;
    localStorage.setItem('kt-noc', noc ? '1' : '0'); localStorage.setItem('kt-zima', zima ? '1' : '0');
    oznaciDoba();
    prikazi(i, 1100);
  }
  // visina tla ispod sredine ekrana: na karti općine uzima se visina najbližeg mjesta (brda su visoka)
  function tloSada(c: { x: number; y: number }) {
    if (!op) return karta.tlo;
    const o = sloj(i).oznake;
    const naj = op.mjesta.reduce((a, b) => (Math.hypot(o[b.id][0] - c.x, o[b.id][1] - c.y) < Math.hypot(o[a.id][0] - c.x, o[a.id][1] - c.y) ? b : a));
    return naj.tlo ?? karta.tlo;
  }
  function prikazi(novi: number, ms: number, cilj?: { px: number; py: number; mpp: number }) {
    trajanje = ms;
    const p = karta.pogledi[i], c = sredina();
    const [px, py] = naSliku(karta.pogledi[novi], naTlo(p, c.x, c.y, tloSada(c)));
    vratiNa = cilj ?? { px, py, mpp: mppSada() };
    i = novi;
    ucitava = true;
    // slika starog pogleda ostaje preko karte dok se novi ne učita
    const izvor: HTMLCanvasElement = viewer.drawer.canvas, stara = document.createElement('canvas');
    stara.width = izvor.width; stara.height = izvor.height; stara.className = 'kt-okret';
    stara.getContext('2d')!.drawImage(izvor, 0, 0);
    el('kt-karta').appendChild(stara);
    animacija = { stara, zaokret: ((karta.pogledi[i].azimut - p.azimut + 540) % 360) - 180 };
    if (!op) viewer.maxZoomPixelRatio = najvise(karta.pogledi[i]);
    viewer.open(izvorPlocica(karta.pogledi[i]));
  }
  // prijelaz: stari i novi pogled se zajedno zaokrenu po ravni tla, a stari pritom izblijedi
  function animiraj() {
    const { stara, zaokret } = animacija!, p = karta.pogledi[i];
    const stisak = Math.sqrt(1 - p.gore[2] ** 2);   // sinus elevacije kamere: toliko je tlo spljošteno
    const platno = stara.cloneNode() as HTMLCanvasElement, ctx = platno.getContext('2d')!;
    const slika = document.createElement('canvas');
    slika.width = stara.width; slika.height = stara.height;
    slika.getContext('2d')!.drawImage(stara, 0, 0);
    const crtaj = (izvor: HTMLCanvasElement, stepeni: number, vidljivost: number) => {
      ctx.setTransform(1, 0, 0, 1, platno.width / 2, platno.height / 2);
      ctx.scale(1, stisak); ctx.rotate((stepeni * Math.PI) / 180); ctx.scale(1, 1 / stisak);
      ctx.globalAlpha = vidljivost;
      ctx.drawImage(izvor, -platno.width / 2, -platno.height / 2, platno.width, platno.height);
    };
    el('kt-karta').appendChild(platno); platno.className = 'kt-okret';
    const kraj = () => {
      platno.remove(); stara.remove(); animacija = null; ucitava = false;
      if (red) { const k = Math.sign(red); red -= k; okreni(k); }
    };
    const spremno = () => Array.from({ length: viewer.world.getItemCount() }, (_, n) => viewer.world.getItemAt(n)).every((s: any) => s.getFullyLoaded());
    const cekaOd = performance.now();
    let pocetak = 0;
    const korak = (sada: number) => {
      // pričekaj pločice novog pogleda (najviše 1,2 s)
      if (!pocetak) {
        if (!spremno() && sada - cekaOd < 1200) { requestAnimationFrame(korak); return; }
        pocetak = sada; stara.style.visibility = 'hidden';
      }
      const t = Math.min(1, (sada - pocetak) / trajanje), e = 1 - (1 - t) ** 3;
      ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
      ctx.fillStyle = noc ? '#0f1830' : zima ? '#d5dbe4' : '#c9d3bd'; ctx.fillRect(0, 0, platno.width, platno.height);
      crtaj(viewer.drawer.canvas, zaokret * (1 - e), 1);
      crtaj(slika, -zaokret * e, 1 - e);
      if (t < 1) requestAnimationFrame(korak); else kraj();
    };
    requestAnimationFrame(korak);
  }

  // živa svjetla (rotacije i policijski auto): posebno platno preko karte, crta se u svakoj slici
  const sv: Svjetla | null = await fetch(uz('svjetla.json')).then((r) => (r.ok ? r.json() : null)).catch(() => null);
  if (sv && OKVIR === 'grad') {
    const put = pripremiPut(sv.voznja.put), mirno = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const platno = document.createElement('canvas'), ctx = platno.getContext('2d')!;
    platno.className = 'kt-svjetla'; platno.setAttribute('aria-hidden', 'true');
    el('kt-karta').appendChild(platno);
    const crtaj = (sada: number) => {
      requestAnimationFrame(crtaj);
      const w = platno.clientWidth, h = platno.clientHeight, gustoca = Math.min(2, devicePixelRatio || 1);
      if (platno.width !== Math.round(w * gustoca) || platno.height !== Math.round(h * gustoca)) {
        platno.width = Math.round(w * gustoca); platno.height = Math.round(h * gustoca);
      }
      ctx.setTransform(gustoca, 0, 0, gustoca, 0, 0); ctx.clearRect(0, 0, w, h);
      if (ucitava || !viewer.world.getItemAt(0) || (op && mppSada() > 2)) return;
      const p = karta.pogledi[i];
      // slika -> ekran je ravna preslikavanja, dovoljne su dvije tačke
      const a = viewer.viewport.pixelFromPoint(uVidu(p, 0, 0), true);
      const b = viewer.viewport.pixelFromPoint(uVidu(p, 1000, 0), true);
      const k = (b.x - a.x) / 1000;
      crtajSvjetla(ctx, {
        noc, pogled: i, desno: p.desno, gore: p.gore, mjerilo: k / p.m_po_pikselu,
        naEkran: (t) => { const [x, y] = naSliku(p, t); return [a.x + x * k, a.y + y * k]; },
      }, sv, put, sada / 1000, mirno);
    };
    requestAnimationFrame(crtaj);
  }

  let trazeno: Cilj | null = null;   // mjesto izabrano s ploče
  el('kt-sve').hidden = !imaOpcine;
  el('kt-sve').onclick = () => { if (op) viewer.viewport.goHome(); else location.search = ''; };
  el('kt-pocetak').onclick = () => {
    if (ucitava) return;
    if (!op) { viewer.viewport.goHome(); return; }
    const [px, py] = sloj(i).oznake.grad;
    namjesti(px, py, 1.0);
  };

  // izabrano mjesto dobije oznaku koja prati kartu i kroz okretanje
  const pin = document.createElement('div');
  pin.className = 'kt-pin'; pin.hidden = true;
  pin.innerHTML = `<div><span></span><button aria-label="Ukloni oznaku">${IKONE.zatvori}</button></div><i></i><b></b>`;
  document.body.appendChild(pin);
  pin.querySelector('button')!.onclick = () => { trazeno = null; };
  const naKarti = (c: Cilj): [number, number] | null => (c.p ? naSliku(karta.pogledi[i], c.p) : op ? sloj(i).oznake[c.id!] ?? null : null);
  // objekti koji se mogu zaokružiti i otvoriti
  const citaj = (ime: string): Promise<Objekat[]> => fetch(uz(ime)).then((r) => (r.ok ? r.json() : [])).catch(() => []);
  const [osnovni, dodatni] = await Promise.all([citaj('objekti.json'), citaj('objekti-dodatni.json')]);
  // dodatni (ostrva općine, sport, trgovine, pumpe, mostovi) zamjenjuju osnovne s istim id-om
  const objekti = [...osnovni.filter((o) => !dodatni.some((d) => d.id === o.id)), ...dodatni];
  const prikaz = () => {
    if (ucitava || !viewer.world.getItemAt(0)) return null;
    const p = karta.pogledi[i];
    const a = viewer.viewport.pixelFromPoint(uVidu(p, 0, 0), true), b = viewer.viewport.pixelFromPoint(uVidu(p, 1000, 0), true);
    const k = (b.x - a.x) / 1000;
    return {
      desno: p.desno, gore: p.gore, mpp: mppSada(),
      naEkran: (t: Vektor): [number, number] => { const [x, y] = naSliku(p, t); return [a.x + x * k, a.y + y * k]; },
    };
  };
  // kartica objekta ispod popisa mjesta
  const odabir = postaviOdabir(el('kt-karta'), objekti, prikaz, () => {
    trazeno = null;
    // na malom ekranu popis se skloni da kartica stane
    if (matchMedia('(max-width: 700px), (max-height: 720px)').matches) document.getElementById('kt-ploca')!.classList.add('kt-sazeta');
  });
  viewer.addHandler('canvas-click', (e: { quick: boolean; position: { x: number; y: number } }) => {
    if (e.quick) odabir.klik(e.position.x, e.position.y);
  });
  let pinSat = 0;
  function izaberi(c: Cilj) {
    if (ucitava) return;
    if (c.id && !op) { location.search = `?mjesto=${c.id}`; return; }   // izvan grada: na kartu općine
    const [x, y, z] = c.p ?? [0, 0, 0], mpp = c.m ?? 0.35;
    // izvan grada, a gleda se samo grad: na kartu općine
    if (c.p && !op && !(x > -2500 && x < 2300 && y > -2000 && y < 2200)) { location.search = `?x=${x}&y=${y}&z=${z}&m=${mpp}`; return; }
    const objekat = c.kartica ? odabir.po(c.kartica) : null;
    odabir.otvori(objekat);
    trazeno = objekat ? null : c;
    // oznaka s imenom se na dvije sekunde pokaže pa nestane sama
    clearTimeout(pinSat); pinSat = window.setTimeout(() => { if (trazeno === c) trazeno = null; }, 2000);
    pin.querySelector('span')!.textContent = c.n;
    if (c.id) { doMjesta(op!.mjesta.find((m) => m.id === c.id)!); return; }
    const novi = c.ugao === undefined ? i : karta.pogledi.findIndex((q) => q.azimut === c.ugao);
    const [px, py] = naSliku(karta.pogledi[novi], c.p!);
    if (novi !== i) prikazi(novi, 320, { px, py, mpp }); else namjesti(px, py, mpp);
  }
  const pratiPin = () => {
    requestAnimationFrame(pratiPin);
    const t = trazeno && !ucitava && viewer.world.getItemAt(0) ? naKarti(trazeno) : null;
    pin.hidden = !t;
    if (!t) return;
    const e = viewer.viewport.pixelFromPoint(uVidu(karta.pogledi[i], t[0], t[1]), true);
    pin.style.transform = `translate(${e.x}px, ${e.y}px) translate(-50%, -100%) translateY(5px)`;
  };
  requestAnimationFrame(pratiPin);
  postaviPopis(imaOpcine?.mjesta.map((m) => m.id) ?? [], izaberi);
  // došlo se s ploče iz prikaza grada: i to mjesto dobije oznaku
  const izAdrese = op?.mjesta.find((m) => m.id === upit.get('mjesto') && m.id !== 'grad');
  if (izAdrese) { trazeno = { n: izAdrese.naziv, id: izAdrese.id }; pin.querySelector('span')!.textContent = izAdrese.naziv; }

  // desni klik i povlačenje (ili Ctrl + povlačenje): svakih POTEZ piksela jedan korak okretanja
  const karte = el('kt-karta'), POTEZ = 70;
  let potez: { id: number; x: number; koraka: number } | null = null;
  karte.addEventListener('pointerdown', (e) => {
    if (e.pointerType !== 'mouse' || !(e.button === 2 || (e.button === 0 && (e.ctrlKey || e.metaKey)))) return;
    e.preventDefault(); e.stopPropagation();   // da OpenSeadragon ne pomjera kartu
    potez = { id: e.pointerId, x: e.clientX, koraka: 0 };
    karte.setPointerCapture(e.pointerId); karte.classList.add('kt-vrti');
  }, true);
  karte.addEventListener('pointermove', (e) => {
    if (!potez || e.pointerId !== potez.id) return;
    e.stopPropagation();
    const koraka = Math.trunc((e.clientX - potez.x) / POTEZ);
    while (koraka > potez.koraka) { potez.koraka++; okreni(1); }
    while (koraka < potez.koraka) { potez.koraka--; okreni(-1); }
  }, true);
  const kraj = (e: PointerEvent) => {
    if (!potez || e.pointerId !== potez.id) return;
    e.stopPropagation(); potez = null; karte.classList.remove('kt-vrti');
  };
  karte.addEventListener('pointerup', kraj, true);
  karte.addEventListener('pointercancel', kraj, true);
  karte.addEventListener('contextmenu', (e) => e.preventDefault());

  // dodir: zaokret s dva prsta
  let prsti: number | null = null;
  const ugao = (t: TouchList) => (Math.atan2(t[1].clientY - t[0].clientY, t[1].clientX - t[0].clientX) * 180) / Math.PI;
  karte.addEventListener('touchstart', (e) => { prsti = e.touches.length === 2 ? ugao(e.touches) : null; }, { passive: true, capture: true });
  karte.addEventListener('touchmove', (e) => {
    if (prsti === null || e.touches.length !== 2) return;
    const d = ((ugao(e.touches) - prsti + 540) % 360) - 180;
    if (Math.abs(d) < 30) return;
    prsti = null; okreni(d > 0 ? -1 : 1);
  }, { passive: true, capture: true });

  // OpenSeadragon bi na R i F okretao i zrcalio samu sliku, što kod izometrije nema smisla
  viewer.addHandler('canvas-key', (e: { originalEvent: KeyboardEvent; preventDefaultAction: boolean }) => {
    if (['r', 'f'].includes(e.originalEvent.key.toLowerCase())) e.preventDefaultAction = true;
  });
  addEventListener('keydown', (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey || e.target instanceof HTMLInputElement) return;
    if (e.key.toLowerCase() === 'q') okreni(1);
    if (e.key.toLowerCase() === 'e') okreni(-1);
    if (e.key.toLowerCase() === 'n') promijeni(!noc, zima);
    if (e.key.toLowerCase() === 's') promijeni(noc, !zima);
  });
  const uvecaj = (f: number) => { viewer.viewport.zoomBy(f); viewer.viewport.applyConstraints(); };
  el('kt-doba').onclick = () => promijeni(!noc, zima);
  el('kt-zima').onclick = () => promijeni(noc, !zima);
  el('kt-lijevo').onclick = () => okreni(1);
  el('kt-desno').onclick = () => okreni(-1);
  el('kt-kompas').onclick = () => okreni(-1);
  el('kt-plus').onclick = () => uvecaj(1.6);
  el('kt-minus').onclick = () => uvecaj(1 / 1.6);
}
pokreni().catch((e) => { el('kt-karta').textContent = 'Karta se nije učitala: ' + e; });
