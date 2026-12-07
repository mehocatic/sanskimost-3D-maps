// Proba slojeva: pregled općine, preko njega detaljni grad i vodopad. Podatke daje generator/opcina/slojevi.py.
import OpenSeadragon from 'openseadragon';
import '@fontsource-variable/dm-sans/wght.css';
import './proba.css';

type Sloj = { id: string; dzi: string; popis?: string; x: number; y: number; sirina: number; visina: number; izrez?: [number, number][] };
// popis pločica oštrog sloja: po nivou i redu parovi [prva, zadnja] kolona koja postoji
type Popis = { sirina: number; visina: number; plocica: number; preklop: number; nivoi: Record<string, Record<string, number[]>> };
type Pogled = { azimut: number; dzi: string; sirina: number; visina: number; m_po_pikselu: number; slojevi: Sloj[]; oznake: Record<string, [number, number]> };
type Mjesto = { id: string; naziv: string; ugao: number | null; detaljno: boolean };
type Karta = { mjesta: Mjesto[]; pogledi: Pogled[]; atribucija: string };

const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
// najbliži zum u metrima po pikselu ekrana: unutar detaljnog sloja i izvan njega
const ZUM_DETALJ = 0.18, ZUM_PREGLED = 2.2;

function postoji(popis: Popis, nivo: number, x: number, y: number) {
  const r = popis.nivoi[nivo]?.[y];
  if (!r) return false;
  for (let n = 0; n < r.length; n += 2) if (x >= r[n] && x <= r[n + 1]) return true;
  return false;
}

async function pokreni() {
  const karta: Karta = await (await fetch('./slojevi.json')).json();
  el('kt-atribucija').textContent = karta.atribucija;
  let i = 0;
  const viewer = OpenSeadragon({
    element: el('kt-karta'), showNavigationControl: false, drawer: 'canvas', visibilityRatio: 0.5, constrainDuringPan: true,
    gestureSettingsMouse: { clickToZoom: false, dblClickToZoom: false }, gestureSettingsTouch: { clickToZoom: false },
    animationTime: 1.1, springStiffness: 7, maxZoomPixelRatio: 100,
  });

  // viewport: širina pregledne slike je 1
  const uVidu = (p: Pogled, px: number, py: number) => new OpenSeadragon.Point(px / p.sirina, py / p.sirina);
  const zumZa = (p: Pogled, mpp: number) => (p.sirina * p.m_po_pikselu) / (mpp * viewer.viewport.getContainerSize().x);

  // oštri sloj ima rupe (prazni uglovi slike, a dok render traje i neurađene dijelove): tražimo samo ono što postoji
  let popis: Popis | null = null;
  async function izvor(s: Sloj): Promise<any> {
    popis = await (await fetch(`./${s.popis}`, { cache: 'no-store' })).json();
    const q = popis!;
    const src: any = new (OpenSeadragon as any).DziTileSource({
      width: q.sirina, height: q.visina, tileSize: q.plocica, tileOverlap: q.preklop,
      tilesUrl: `./${s.dzi.replace('.dzi', '_files/')}`, fileFormat: 'webp',
    });
    src.tileExists = (nivo: number, x: number, y: number) => postoji(q, nivo, x, y);
    return src;
  }

  async function otvori(novi: number, nakon?: () => void) {
    i = novi;
    const p = karta.pogledi[i];
    popis = null;
    const izvori = await Promise.all(p.slojevi.map((s) => (s.popis ? izvor(s).catch(() => null) : Promise.resolve(`./${s.dzi}`))));
    if (i !== novi) return;
    viewer.addOnceHandler('open', () => {
      p.slojevi.forEach((s, n) => {
        if (!izvori[n]) return;
        viewer.addTiledImage({
          tileSource: izvori[n], x: s.x / p.sirina, y: s.y / p.sirina, width: s.sirina / p.sirina,
          success: (e: any) => { if (s.izrez) e.item.setCroppingPolygons([s.izrez.map(([x, y]) => new OpenSeadragon.Point(x, y))]); },
        });
      });
      ogranici();
      nakon?.();
    });
    viewer.open(`./${p.dzi}`);
  }

  // gdje oštrog sloja još nema, zum je ograničen, da gruba podloga ne izgleda mutno
  function ostroIma(p: Pogled, x: number, y: number) {
    const s = p.slojevi.find((q) => q.popis);
    if (!s || !popis) return false;
    const nivo = Math.ceil(Math.log2(Math.max(popis.sirina, popis.visina)));
    const f = popis.sirina / s.sirina;
    return postoji(popis, nivo, Math.floor(((x - s.x) * f) / popis.plocica), Math.floor(((y - s.y) * f) / popis.plocica));
  }
  function ogranici() {
    const p = karta.pogledi[i], c = viewer.viewport.getCenter(true);
    const x = c.x * p.sirina, y = c.y * p.sirina;
    const detalj = ostroIma(p, x, y) || p.slojevi.some((s) => !s.popis && x > s.x + s.sirina * 0.12 && x < s.x + s.sirina * 0.88 && y > s.y + s.visina * 0.12 && y < s.y + s.visina * 0.88);
    viewer.viewport.maxZoomLevel = zumZa(p, detalj ? ZUM_DETALJ : ZUM_PREGLED);
    el('kt-stanje').textContent = detalj ? 'detaljni sloj' : 'pregledni sloj';
  }
  viewer.addHandler('animation', ogranici);

  function idi(m: Mjesto) {
    const leti = () => {
      const p = karta.pogledi[i], [px, py] = p.oznake[m.id];
      viewer.viewport.maxZoomLevel = zumZa(p, ZUM_DETALJ);
      viewer.viewport.panTo(uVidu(p, px, py));
      viewer.viewport.zoomTo(zumZa(p, m.id === 'grad' ? 1.0 : 0.4));
    };
    const cilj = m.ugao === null ? i : karta.pogledi.findIndex((p) => p.azimut === m.ugao);
    if (cilj !== i) otvori(cilj, leti); else leti();
  }

  // okretanje zadržava najbliže mjesto u sredini
  function okreni(korak: number) {
    const p = karta.pogledi[i], c = viewer.viewport.getCenter(true), z = viewer.viewport.getZoom(true);
    const mpp = (p.sirina * p.m_po_pikselu) / (z * viewer.viewport.getContainerSize().x);
    let naj = karta.mjesta[0].id, d = Infinity;
    for (const m of karta.mjesta) {
      const [x, y] = p.oznake[m.id], u = Math.hypot(x / p.sirina - c.x, y / p.sirina - c.y);
      if (u < d) { d = u; naj = m.id; }
    }
    const novi = (i + korak + karta.pogledi.length) % karta.pogledi.length;
    otvori(novi, () => {
      const q = karta.pogledi[novi], [x, y] = q.oznake[naj];
      viewer.viewport.maxZoomLevel = zumZa(q, ZUM_DETALJ);
      viewer.viewport.zoomTo(zumZa(q, mpp), undefined, true);
      viewer.viewport.panTo(uVidu(q, x, y), true);
    });
  }

  // oznake: HTML dugmad koja prate kartu
  const dugmad = karta.mjesta.map((m) => {
    const b = document.createElement('button');
    b.className = m.detaljno ? 'kt-oznaka kt-detaljno' : 'kt-oznaka';
    b.textContent = m.naziv;
    b.onclick = () => idi(m);
    el('kt-oznake').appendChild(b);
    return b;
  });
  const prati = () => {
    requestAnimationFrame(prati);
    if (!viewer.world.getItemAt(0)) return;
    const p = karta.pogledi[i];
    karta.mjesta.forEach((m, n) => {
      const [x, y] = p.oznake[m.id], e = viewer.viewport.pixelFromPoint(uVidu(p, x, y), true);
      dugmad[n].style.transform = `translate(${e.x}px, ${e.y}px) translate(-50%, -100%)`;
    });
  };
  requestAnimationFrame(prati);

  el('kt-lijevo').onclick = () => okreni(1);
  el('kt-desno').onclick = () => okreni(-1);
  el('kt-sve').onclick = () => viewer.viewport.goHome();
  addEventListener('keydown', (e) => { if (e.key === 'q') okreni(1); if (e.key === 'e') okreni(-1); });
  otvori(0);
}
pokreni().catch((e) => { el('kt-karta').textContent = 'Karta se nije učitala: ' + e; });
