// Stranica /mapa: samo karta preko cijelog ekrana. Pločice po uglovima pogleda daje generator (generator/).
import OpenSeadragon from 'openseadragon';
import '@fontsource-variable/dm-sans/wght.css';
import './mapa.css';
import { crtajSvjetla, pripremiPut, type Svjetla } from './svjetla';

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
  const odgovor = await fetch(`./${OKVIR}.json`);
  if (!odgovor.ok) throw new Error('nema podataka karte');
  const karta: Karta = await odgovor.json();
  el('kt-atribucija').textContent = karta.atribucija;
  let i = 0, ucitava = true;
  // dan / noć: iste kamere, druge pločice (noćne imaju "-noc" u imenu); izbor se pamti
  const izUrl = new URLSearchParams(location.search).get('noc');
  let noc = !!karta.noc && (izUrl ? izUrl === '1' : localStorage.getItem('kt-noc') === '1');
  let trajanje = 320;
  const izvorPlocica = (p: Pogled) => `./${noc ? p.dzi.replace(`${OKVIR}-`, `${OKVIR}-noc-`) : p.dzi}`;
  const oznaciDoba = () => {
    document.body.classList.toggle('kt-nocna', noc);
    const dugme = el('kt-doba'), opis = noc ? 'Uključi dan' : 'Uključi noć';
    dugme.textContent = noc ? '☀' : '☾'; dugme.title = `${opis} (N)`; dugme.setAttribute('aria-label', opis);
    dugme.setAttribute('aria-pressed', String(noc));
  };
  el('kt-doba').hidden = !karta.noc;
  oznaciDoba();
  // najveće uvećanje: jedan piksel ekrana nikad ne pokriva manje od zum_m_po_pikselu metara
  const najvise = (p: Pogled) => p.m_po_pikselu / karta.zum_m_po_pikselu;
  const viewer = OpenSeadragon({
    element: el('kt-karta'),
    tileSources: izvorPlocica(karta.pogledi[0]),
    showNavigationControl: false,
    drawer: 'canvas',   // za animaciju okretanja treba slika trenutnog pogleda
    maxZoomPixelRatio: najvise(karta.pogledi[0]),
    visibilityRatio: 0.6,
    constrainDuringPan: true,
    gestureSettingsMouse: { clickToZoom: false, dblClickToZoom: false },
    gestureSettingsTouch: { clickToZoom: false },
    animationTime: 0.9,
    springStiffness: 8,
  });

  let vratiNa: { tacka: Vektor; mpp: number } | null = null;
  let animacija: { stara: HTMLCanvasElement; zaokret: number } | null = null;
  let red = 0;   // koraci okretanja koji čekaju da završi prethodni
  viewer.addHandler('open', () => {
    if (!vratiNa) { ucitava = false; return; }
    const p = karta.pogledi[i], [px, py] = naSliku(p, vratiNa.tacka);
    viewer.viewport.zoomTo(viewer.viewport.imageToViewportZoom(p.m_po_pikselu / vratiNa.mpp), undefined, true);
    viewer.viewport.panTo(viewer.viewport.imageToViewportCoordinates(px, py), true);
    vratiNa = null;
    animiraj();
  });
  // okretanje: drugi unaprijed renderovan ugao, ista tačka u sredini i ista razmjera
  function okreni(korak: number) {
    if (ucitava) { red = Math.max(-3, Math.min(3, red + korak)); return; }
    prikazi((i + korak + karta.pogledi.length) % karta.pogledi.length, 320);
  }
  // paljenje i gašenje svjetala: isti pogled se polako pretopi u noćni (ili dnevni)
  function promijeniDoba() {
    if (!karta.noc || ucitava) return;
    noc = !noc; localStorage.setItem('kt-noc', noc ? '1' : '0'); oznaciDoba();
    prikazi(i, 1100);
  }
  function prikazi(novi: number, ms: number) {
    trajanje = ms;
    const p = karta.pogledi[i], c = viewer.viewport.viewportToImageCoordinates(viewer.viewport.getCenter(true));
    vratiNa = { tacka: naTlo(p, c.x, c.y, karta.tlo), mpp: p.m_po_pikselu / viewer.viewport.viewportToImageZoom(viewer.viewport.getZoom(true)) };
    i = novi;
    ucitava = true;
    // slika starog pogleda ostaje preko karte dok se novi ne učita
    const izvor: HTMLCanvasElement = viewer.drawer.canvas, stara = document.createElement('canvas');
    stara.width = izvor.width; stara.height = izvor.height; stara.className = 'kt-okret';
    stara.getContext('2d')!.drawImage(izvor, 0, 0);
    el('kt-karta').appendChild(stara);
    animacija = { stara, zaokret: ((karta.pogledi[i].azimut - p.azimut + 540) % 360) - 180 };
    viewer.maxZoomPixelRatio = najvise(karta.pogledi[i]);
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
    const nova = viewer.world.getItemAt(0), cekaOd = performance.now();
    let pocetak = 0;
    const korak = (sada: number) => {
      // pričekaj pločice novog pogleda (najviše 1,2 s)
      if (!pocetak) {
        if (!nova.getFullyLoaded() && sada - cekaOd < 1200) { requestAnimationFrame(korak); return; }
        pocetak = sada; stara.style.visibility = 'hidden';
      }
      const t = Math.min(1, (sada - pocetak) / trajanje), e = 1 - (1 - t) ** 3;
      ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
      ctx.fillStyle = noc ? '#0f1830' : '#c9d3bd'; ctx.fillRect(0, 0, platno.width, platno.height);
      crtaj(viewer.drawer.canvas, zaokret * (1 - e), 1);
      crtaj(slika, -zaokret * e, 1 - e);
      if (t < 1) requestAnimationFrame(korak); else kraj();
    };
    requestAnimationFrame(korak);
  }

  // živa svjetla (rotacije i policijski auto): posebno platno preko karte, crta se u svakoj slici
  const sv: Svjetla | null = await fetch('./svjetla.json').then((r) => (r.ok ? r.json() : null)).catch(() => null);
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
      if (ucitava || !viewer.world.getItemAt(0)) return;
      const p = karta.pogledi[i];
      // slika -> ekran je ravna preslikavanja, dovoljne su dvije tačke
      const a = viewer.viewport.imageToViewerElementCoordinates(new OpenSeadragon.Point(0, 0));
      const b = viewer.viewport.imageToViewerElementCoordinates(new OpenSeadragon.Point(1000, 0));
      const k = (b.x - a.x) / 1000;
      crtajSvjetla(ctx, {
        noc, pogled: i, desno: p.desno, gore: p.gore, mjerilo: k / p.m_po_pikselu,
        naEkran: (t) => { const [x, y] = naSliku(p, t); return [a.x + x * k, a.y + y * k]; },
      }, sv, put, sada / 1000, mirno);
    };
    requestAnimationFrame(crtaj);
  }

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
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key.toLowerCase() === 'q') okreni(1);
    if (e.key.toLowerCase() === 'e') okreni(-1);
    if (e.key.toLowerCase() === 'n') promijeniDoba();
  });
  const uvecaj = (f: number) => { viewer.viewport.zoomBy(f); viewer.viewport.applyConstraints(); };
  el('kt-doba').onclick = promijeniDoba;
  el('kt-lijevo').onclick = () => okreni(1);
  el('kt-desno').onclick = () => okreni(-1);
  el('kt-plus').onclick = () => uvecaj(1.6);
  el('kt-minus').onclick = () => uvecaj(1 / 1.6);
}
pokreni().catch((e) => { el('kt-karta').textContent = 'Karta se nije učitala: ' + e; });
