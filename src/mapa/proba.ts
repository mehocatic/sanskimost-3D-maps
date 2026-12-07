// Proba slojeva: pregled općine, preko njega detaljni grad i vodopad. Podatke daje generator/opcina/slojevi.py.
import OpenSeadragon from 'openseadragon';
import '@fontsource-variable/dm-sans/wght.css';
import './proba.css';

type Sloj = { id: string; dzi: string; x: number; y: number; sirina: number; visina: number; izrez?: [number, number][] };
type Pogled = { azimut: number; dzi: string; sirina: number; visina: number; m_po_pikselu: number; slojevi: Sloj[]; oznake: Record<string, [number, number]> };
type Mjesto = { id: string; naziv: string; ugao: number | null; detaljno: boolean };
type Karta = { mjesta: Mjesto[]; pogledi: Pogled[]; atribucija: string };

const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
// najbliži zum u metrima po pikselu ekrana: unutar detaljnog sloja i izvan njega
const ZUM_DETALJ = 0.2, ZUM_PREGLED = 2.2;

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

  function otvori(novi: number, nakon?: () => void) {
    i = novi;
    const p = karta.pogledi[i];
    viewer.addOnceHandler('open', () => {
      for (const s of p.slojevi) {
        viewer.addTiledImage({
          tileSource: `./${s.dzi}`, x: s.x / p.sirina, y: s.y / p.sirina, width: s.sirina / p.sirina,
          success: (e: any) => { if (s.izrez) e.item.setCroppingPolygons([s.izrez.map(([x, y]) => new OpenSeadragon.Point(x, y))]); },
        });
      }
      ogranici();
      nakon?.();
    });
    viewer.open(`./${p.dzi}`);
  }

  // izvan detaljnih slojeva zum je ograničen, da gruba podloga ne izgleda mutno
  function ogranici() {
    const p = karta.pogledi[i], c = viewer.viewport.getCenter(true);
    const x = c.x * p.sirina, y = c.y * p.sirina;
    const detalj = p.slojevi.some((s) => x > s.x + s.sirina * 0.12 && x < s.x + s.sirina * 0.88 && y > s.y + s.visina * 0.12 && y < s.y + s.visina * 0.88);
    viewer.viewport.maxZoomLevel = zumZa(p, detalj ? ZUM_DETALJ : ZUM_PREGLED);
    el('kt-stanje').textContent = detalj ? 'detaljni sloj' : 'pregledni sloj';
  }
  viewer.addHandler('animation', ogranici);

  function idi(m: Mjesto) {
    const leti = () => {
      const p = karta.pogledi[i], [px, py] = p.oznake[m.id];
      viewer.viewport.maxZoomLevel = zumZa(p, ZUM_DETALJ);
      viewer.viewport.panTo(uVidu(p, px, py));
      viewer.viewport.zoomTo(zumZa(p, m.id === 'grad' ? 1.0 : m.detaljno ? 0.4 : ZUM_PREGLED));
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
