// Ploča za pretragu: mjesta i ulice grada (public/mapa/mjesta.json) i mjesta po općini (slojevi.json).
import type { Mjesto } from './slojevi';

// p = tačka u gradu (koordinate projekcije); id = mjesto općine (položaj daje slojevi.json)
export type Cilj = { n: string; k: string; p?: [number, number, number]; id?: string };

const KATEGORIJE: [string, string][] = [
  ['znamenitost', 'Znamenitosti'], ['priroda', 'Priroda'], ['spomen', 'Spomen-mjesta'], ['vjera', 'Vjerski objekti'],
  ['obrazovanje', 'Škole'], ['sport', 'Sport'], ['zdravlje', 'Zdravlje'], ['ugostiteljstvo', 'Jelo i piće'], ['usluge', 'Trgovine i usluge'],
];
const OPIS: Record<string, string> = {
  znamenitost: 'Znamenitost', priroda: 'Priroda', spomen: 'Spomen-mjesto', vjera: 'Vjerski objekat', obrazovanje: 'Obrazovanje',
  sport: 'Sport', zdravlje: 'Zdravlje', ugostiteljstvo: 'Jelo i piće', usluge: 'Trgovina i usluge', naselje: 'Naselje', ulica: 'Ulica', ostalo: 'Objekat',
};
// prvo što se ponudi dok se ništa ne traži
const ISTAKNUTO = ['Gradski most', 'Hamza-begova džamija', 'Vodopad Blihe', 'Stari grad Kamengrad', 'Dabarska pećina', 'Memorijalni kompleks Šušnjar'];

function kategorijaOpcine(naziv: string) {
  const n = naziv.toLowerCase();
  if (/spomen|spomenik|mezarje|jama|glavica/.test(n)) return 'spomen';
  if (/škola/.test(n)) return 'obrazovanje';
  if (/stadion/.test(n)) return 'sport';
  if (/vodopad|pećina|izvor|vrelo|slapovi|oko|mulež|korčanica/.test(n)) return 'priroda';
  return 'znamenitost';
}

// poređenje bez kvačica: "dzamija" nalazi "džamija"
const bez = (s: string) => s.toLowerCase().replace(/đ/g, 'dj').normalize('NFD').replace(/[̀-ͯ]/g, '');

export function postaviPretragu(grad: Cilj[], opcina: Mjesto[], izaberi: (c: Cilj) => void) {
  const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
  const ploca = el('kt-ploca'), unos = el<HTMLInputElement>('kt-unos'), popis = el<HTMLUListElement>('kt-rezultati'), filteri = el('kt-kategorije');
  const izOpcine: Cilj[] = opcina.filter((m) => m.id !== 'grad').map((m) => ({ n: m.naziv, k: kategorijaOpcine(m.naziv), id: m.id }));
  const svi = [...izOpcine, ...grad];
  let kategorija = '', prikazani: Cilj[] = [], oznacen = -1;

  const sazmi = (da: boolean) => {
    ploca.classList.toggle('kt-sazeta', da);
    el('kt-sazmi').setAttribute('aria-expanded', String(!da));
  };
  function nadji(): Cilj[] {
    const q = bez(unos.value.trim());
    if (!q && !kategorija) return ISTAKNUTO.map((n) => svi.find((c) => c.n === n)).filter((c): c is Cilj => !!c);
    const lista = svi.filter((c) => (!kategorija || c.k === kategorija) && (!q || bez(c.n).includes(q)));
    // prvo ona koja počinju upitom, pa ostala po abecedi
    lista.sort((a, b) => Number(!bez(a.n).startsWith(q)) - Number(!bez(b.n).startsWith(q)) || a.n.localeCompare(b.n, 'bs'));
    return lista.slice(0, 60);
  }
  function crtaj() {
    prikazani = nadji(); oznacen = -1;
    popis.replaceChildren(...prikazani.map((c) => {
      const li = document.createElement('li'), b = document.createElement('button'), naziv = document.createElement('span'), vrsta = document.createElement('small');
      naziv.textContent = c.n; vrsta.textContent = OPIS[c.k] ?? OPIS.ostalo;
      b.append(naziv, vrsta); b.onclick = () => uzmi(c); li.append(b);
      return li;
    }));
    el('kt-nema').hidden = prikazani.length > 0;
  }
  function uzmi(c: Cilj) {
    unos.blur();
    if (matchMedia('(max-width: 700px)').matches) sazmi(true);
    izaberi(c);
  }

  for (const [id, naziv] of KATEGORIJE) {
    if (!svi.some((c) => c.k === id)) continue;
    const b = document.createElement('button');
    b.textContent = naziv; b.setAttribute('aria-pressed', 'false');
    b.onclick = () => {
      kategorija = kategorija === id ? '' : id;
      filteri.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', String(x === b && !!kategorija)));
      crtaj();
    };
    filteri.append(b);
  }
  unos.addEventListener('input', () => { sazmi(false); crtaj(); });
  unos.addEventListener('focus', () => sazmi(false));
  unos.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') { unos.value = ''; crtaj(); unos.blur(); return; }
    if (e.key === 'Enter' && prikazani.length) { uzmi(prikazani[Math.max(0, oznacen)]); return; }
    if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return;
    e.preventDefault();
    oznacen = Math.max(0, Math.min(prikazani.length - 1, oznacen + (e.key === 'ArrowDown' ? 1 : -1)));
    popis.querySelectorAll('button').forEach((b, n) => b.classList.toggle('kt-izbor', n === oznacen));
    popis.children[oznacen]?.scrollIntoView({ block: 'nearest' });
  });
  el('kt-sazmi').onclick = () => sazmi(!ploca.classList.contains('kt-sazeta'));
  addEventListener('keydown', (e) => { if (e.key === '/' && document.activeElement !== unos) { e.preventDefault(); unos.focus(); } });
  sazmi(matchMedia('(max-width: 700px)').matches);
  crtaj();
}
