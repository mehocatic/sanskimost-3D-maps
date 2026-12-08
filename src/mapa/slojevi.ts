// Slojevi cijele općine na glavnoj karti: gruba podloga, oštri sloj, grad i detaljna ostrva. Podatke daje generator/opcina/slojevi.py.
import OpenSeadragon from 'openseadragon';
import { uz } from './izvor';

export type Sloj = { id: string; dzi: string; popis?: string; x: number; y: number; sirina: number; visina: number };
export type PogledSlojeva = { azimut: number; sirina: number; m_po_pikselu: number; slojevi: Sloj[]; oznake: Record<string, [number, number]> };
export type Mjesto = { id: string; naziv: string; ugao: number | null; detaljno: boolean; tlo?: number };
export type Slojevi = { mjesta: Mjesto[]; pogledi: PogledSlojeva[]; atribucija: string };
// popis pločica oštrog sloja: po nivou i redu parovi [prva, zadnja] kolona koja postoji
type Popis = { sirina: number; visina: number; plocica: number; preklop: number; nivoi: Record<string, Record<string, number[]>> };

// najbliži zum u metrima po pikselu ekrana: gdje ima detalja i gdje je samo gruba podloga
export const ZUM_DETALJ = 0.18, ZUM_PREGLED = 2.2;

// pločice iste karte u drugoj varijanti ('noc', 'zima', 'zima-noc'): ime dobije dodatak ispred ugla
export function uVarijanti(ime: string, v: string) {
  if (!v) return ime;
  return ime.includes('-rub-') ? ime.replace('-rub-', `-${v}-rub-`) : ime.replace(/-(\d+)\.(dzi|json)$/, `-${v}-$1.$2`);
}
export const citajVarijante = (): Promise<string[]> =>
  fetch(uz('varijante.json'), { cache: 'no-store' }).then((r) => (r.ok ? r.json() : [])).catch(() => []);

export const citajSlojeve = (): Promise<Slojevi | null> =>
  fetch(uz('slojevi.json'), { cache: 'no-store' }).then((r) => (r.ok ? r.json() : null)).catch(() => null);

function postoji(popis: Popis, nivo: number, x: number, y: number) {
  const r = popis.nivoi[nivo]?.[y];
  if (!r) return false;
  for (let n = 0; n < r.length; n += 2) if (x >= r[n] && x <= r[n + 1]) return true;
  return false;
}

// oštri sloj ima rupe (prazni uglovi, a dok render traje i neurađene dijelove): tražimo samo ono što postoji
const popisi = new Map<string, Popis>();
async function izvor(s: Sloj, v: string): Promise<any> {
  const dzi = uVarijanti(s.dzi, v);
  if (!s.popis) return uz(dzi);
  const q: Popis = await (await fetch(uz(uVarijanti(s.popis, v)), { cache: 'no-store' })).json();
  popisi.set(s.popis, q);
  const src: any = new (OpenSeadragon as any).DziTileSource({
    width: q.sirina, height: q.visina, tileSize: q.plocica, tileOverlap: q.preklop,
    tilesUrl: uz(dzi.replace('.dzi', '_files/')), fileFormat: 'webp',
  });
  src.tileExists = (nivo: number, x: number, y: number) => postoji(q, nivo, x, y);
  return src;
}

// slojevi se slažu preko već otvorene podloge; širina podloge u viewport koordinatama je 1
export async function dodajSlojeve(viewer: any, p: PogledSlojeva, v: string) {
  const izvori = await Promise.all(p.slojevi.map((s) => izvor(s, v).catch(() => null)));
  await Promise.all(p.slojevi.map((s, n) => new Promise<void>((gotovo) => {
    if (!izvori[n]) { gotovo(); return; }
    viewer.addTiledImage({
      tileSource: izvori[n], x: s.x / p.sirina, y: s.y / p.sirina, width: s.sirina / p.sirina,
      success: () => gotovo(), error: () => gotovo(),
    });
  })));
}

// ima li na mjestu (piksel podloge) detalja, da gruba podloga ne izgleda mutno pri velikom zumu
export function imaDetalja(p: PogledSlojeva, x: number, y: number) {
  return p.slojevi.some((s) => {
    if (!s.popis) return x > s.x + s.sirina * 0.12 && x < s.x + s.sirina * 0.88 && y > s.y + s.visina * 0.12 && y < s.y + s.visina * 0.88;
    const q = popisi.get(s.popis);
    if (!q) return false;
    const nivo = Math.ceil(Math.log2(Math.max(q.sirina, q.visina))), f = q.sirina / s.sirina;
    return postoji(q, nivo, Math.floor(((x - s.x) * f) / q.plocica), Math.floor(((y - s.y) * f) / q.plocica));
  });
}
