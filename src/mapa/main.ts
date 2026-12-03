// Stranica /mapa: izometrijska karta iz cjevovoda (pipeline/), Deep Zoom pločice u public/mapa/.
import OpenSeadragon from 'openseadragon';
import '@fontsource-variable/dm-sans/wght.css';
import './mapa.css';

type Oznaka = { ime: string; vrsta: string | null; px: number; py: number };
type Karta = { okvir: string; sirina: number; visina: number; m_po_pikselu: number; atribucija: string; oznake: Oznaka[] };

const TRAZENI = new URLSearchParams(location.search).get('okvir');
const REDOSLIJED = TRAZENI ? [TRAZENI] : ['grad', 'proba-trg-ljiljana'];   // cijeli grad, ako je izgrađen
const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;

async function pokreni() {
  let OKVIR = '', karta: Karta | null = null;
  for (const ime of REDOSLIJED) {
    const r = await fetch(`./${ime}.json`);
    if (r.ok && (r.headers.get('content-type') || '').includes('json')) { OKVIR = ime; karta = await r.json(); break; }
  }
  if (!karta) throw new Error('nema podataka karte');
  el('kt-atribucija').textContent = karta.atribucija;
  const pod = document.querySelector('.kt-edition');
  if (pod) pod.textContent = 'Minijatura grada · ' + (OKVIR === 'grad' ? 'cijeli grad (3 × 3 km)' : 'okvir ' + OKVIR);
  const viewer = OpenSeadragon({
    element: el('kt-karta'),
    tileSources: `./${OKVIR}.dzi`,
    showNavigationControl: false,
    showNavigator: true,
    navigatorPosition: 'BOTTOM_RIGHT',
    maxZoomPixelRatio: 2.5,
    visibilityRatio: 0.6,
    constrainDuringPan: true,
    gestureSettingsMouse: { clickToZoom: false },
    animationTime: 0.9,
    springStiffness: 8,
  });

  // oznake: znamenitosti uvijek, ostale tačke tek kad se dovoljno uveća
  const elementi: { o: Oznaka; d: HTMLElement }[] = [];
  const lista = el<HTMLUListElement>('kt-lista');
  viewer.addHandler('open', () => {
    for (const o of karta.oznake) {
      const d = document.createElement('div');
      const znam = o.vrsta === 'znamenitost';
      d.className = znam ? 'kt-pin kt-znam' : 'kt-pin';
      d.innerHTML = `<span>${o.ime}</span>`;
      d.title = o.ime;
      viewer.addOverlay({ element: d, location: viewer.viewport.imageToViewportCoordinates(o.px, o.py), placement: 'BOTTOM' });
      elementi.push({ o, d });
      if (znam) {
        const li = document.createElement('li'); const b = document.createElement('button');
        b.textContent = o.ime; b.onclick = () => idi(o);
        li.appendChild(b); lista.appendChild(li);
      }
    }
    osvjezi();
  });
  function idi(o: Oznaka) {
    const p = viewer.viewport.imageToViewportCoordinates(o.px, o.py);
    viewer.viewport.panTo(p); viewer.viewport.zoomTo(viewer.viewport.imageToViewportZoom(1.0));
  }
  let pokazi = true;
  function osvjezi() {
    // uvećanje u odnosu na početni prikaz: znamenitosti od ~2x, ostale tačke tek izbliza
    const rel = viewer.viewport.getZoom(true) / viewer.viewport.getHomeZoom();
    const z = viewer.viewport.viewportToImageZoom(viewer.viewport.getZoom(true));
    for (const { o, d } of elementi) {
      const vidljiva = pokazi && (o.vrsta === 'znamenitost' ? rel > 1.8 || z > 0.12 : z > 0.55);
      d.classList.toggle('kt-skriven', !vidljiva);   // OpenSeadragon sam postavlja display, pa skrivamo klasom
    }
  }
  viewer.addHandler('update-viewport', osvjezi);
  el('kt-plus').onclick = () => viewer.viewport.zoomBy(1.6);
  el('kt-minus').onclick = () => viewer.viewport.zoomBy(1 / 1.6);
  el('kt-dom').onclick = () => viewer.viewport.goHome();
  const dugme = el('kt-oznake');
  dugme.onclick = () => { pokazi = !pokazi; dugme.setAttribute('aria-pressed', String(pokazi)); osvjezi(); };
  const ld = el('kt-lista-dugme'), side = document.querySelector('.kt-side')!;
  ld.onclick = () => { const o = side.classList.toggle('otvoreno'); ld.setAttribute('aria-expanded', String(o)); };
  lista.addEventListener('click', () => { side.classList.remove('otvoreno'); ld.setAttribute('aria-expanded', 'false'); });
  el<HTMLInputElement>('kt-trazi').oninput = (e) => {
    const q = (e.target as HTMLInputElement).value.trim().toLowerCase();
    lista.innerHTML = '';
    const nadjene = karta.oznake.filter((o) => (q ? o.ime.toLowerCase().includes(q) : o.vrsta === 'znamenitost')).slice(0, 40);
    for (const o of nadjene) {
      const li = document.createElement('li'); const b = document.createElement('button');
      b.textContent = o.ime; b.onclick = () => idi(o); li.appendChild(b); lista.appendChild(li);
    }
  };
}
pokreni().catch((e) => { el('kt-karta').textContent = 'Karta se nije učitala: ' + e; });
