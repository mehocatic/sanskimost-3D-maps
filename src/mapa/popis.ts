// Ploča s mjestima: samo dugmad. Prvo glavna mjesta, a "Otkrij" teme pokazuju svoja.

// p = tačka u koordinatama projekcije; id = mjesto općine (položaj daje slojevi.json)
export type Cilj = {
  n: string; p?: [number, number, number]; id?: string;
  kartica?: string;   // naziv objekta čija se kartica otvara
  ugao?: number; m?: number;   // ugao pogleda i metri po pikselu
};

const M: Record<string, Cilj> = {
  centar: { n: 'Centar', p: [-173.2, -208.1, 1.6], m: 0.9 },
  most: { n: 'Gradski most', p: [-95.5, -190.8, -4.9], kartica: 'Gradski most' },
  hamzibegova: { n: 'Hamza-begova džamija', p: [-168.8, -319.7, 3.7], kartica: 'Hamza-begova džamija' },
  stanica: { n: 'Željeznička stanica', p: [387.7, -111.2, 1.5], kartica: 'Stara željeznička stanica' },
  korzo: { n: 'Korzo', p: [-397, -74, 2.1], m: 0.5 },
  venecija: { n: 'Mala Venecija', p: [-440, -314, 2.5] },
  pravoslavna: { n: 'Hram sv. Petra i Pavla', p: [72.4, -318.2, -2.4], kartica: 'Hram Svetih apostola Petra i Pavla' },
  katolicka: { n: 'Crkva Uznesenja BDM', p: [468.6, 244.3, 0.3], kartica: 'Crkva Uznesenja Blažene Djevice Marije' },
  sasina: { n: 'Crkva Rođenja BDM u Sasini', p: [5642.2, 3573.5, 92.9], kartica: 'Crkva u Sasini' },
  rimski: { n: 'Rimski most', p: [-4896.4, 6800, 37.1], ugao: 135 },
  susnjar: { n: 'Šušnjar', p: [1316.6, -498.9, 16.9], kartica: 'Memorijalni kompleks Šušnjar' },
  kamengrad: { n: 'Stari grad Kamengrad', id: 'tvrdjava-kamengrad', kartica: 'Stari grad Kamengrad' },
  musala: { n: 'Kamengrad i musala', id: 'kamengrad', kartica: 'Musala u Kamengradu' },
  blihe: { n: 'Vodopad Blihe', id: 'blihe', kartica: 'Vodopad Blihe' },
  sanica: { n: 'Slapovi Sanice', id: 'slapovi-sanice', kartica: 'Slapovi Sanice' },
  dabarska: { n: 'Dabarska pećina', id: 'dabarska', kartica: 'Dabarska pećina' },
  hrustovacka: { n: 'Hrustovačka pećina', id: 'hrustovacka', kartica: 'Hrustovačka pećina' },
  kerkezova: { n: 'Kerkezova pećina', id: 'kerkezova', kartica: 'Kerkezova pećina' },
  dvogrla: { n: 'Pećina Dvogrla', id: 'dvogrla', kartica: 'Pećina Dvogrla' },
  celic: { n: 'Čelić pećina', id: 'celic', kartica: 'Čelić pećina' },
  oko: { n: 'Bobijaško oko', id: 'bobijasko-oko', kartica: 'Bobijaško oko' },
  japra: { n: 'Izvor Japre', id: 'japra-izvor', kartica: 'Izvor Japre' },
  kljevac: { n: 'Kljevačko vrelo', id: 'kljevacko-vrelo' },
  mulez: { n: 'Via ferrata Mulež', id: 'mulez', kartica: 'Via ferrata Mulež' },
  korcanica: { n: 'Korčanica', id: 'korcanica', kartica: 'Korčanica' },
  zvecarka: { n: 'Jama Zvečarka', id: 'jama-zvecarka', kartica: 'Jama Zvečarka' },
  glavica: { n: 'Hrastova glavica', id: 'hrastova-glavica', kartica: 'Hrastova glavica' },
  izletiste: { n: 'Izletište Vrše', id: 'izletiste-vrse', kartica: 'Izletište Vrše' },
  hrustovo: { n: 'Spomen-obilježje u Hrustovu', id: 'hrustovo', kartica: 'Spomen-obilježje u Hrustovu' },
  vrhpolje: { n: 'Spomenik u Vrhpolju', id: 'vrhpolje', kartica: 'Spomenik u Vrhpolju' },
  vrhpoljeMost: { n: 'Spomenik na mostu u Vrhpolju', id: 'vrhpolje-most', kartica: 'Spomenik na mostu u Vrhpolju' },
  spomenikKamengrad: { n: 'Spomenik osmanskim šehidima', id: 'kamengrad', p: [-7699, 1826, 90], kartica: 'Spomenik osmanskim šehidima u Kamengradu' },
  mezarje: { n: 'Šehidsko mezarje Vrhpolje', id: 'vrhpolje-mezarje', kartica: 'Šehidsko mezarje Vrhpolje' },
  hrustovoSport: { n: 'Sportski centar Hrustovo', id: 'hrustovo-sport' },
  deponija: { n: 'Deponija', id: 'deponija' },
  kopMajdan: { n: 'Kop kod Starog Majdana', id: 'kop-majdan' },
  usorci: { n: 'Škola Usorci', id: 'usorci' },
  pancic: { n: 'Škola „Josif Pančić“', id: 'pancic' },
};

const GLAVNA = ['centar', 'most', 'hamzibegova', 'stanica', 'korzo', 'venecija', 'susnjar', 'kamengrad',
  'rimski', 'blihe', 'dabarska', 'hrustovacka', 'oko', 'zvecarka', 'glavica'];
const TEME: [string, string[]][] = [
  ['Priroda', ['blihe', 'sanica', 'oko', 'dabarska', 'hrustovacka', 'kerkezova', 'dvogrla', 'celic', 'japra', 'kljevac', 'mulez', 'korcanica', 'izletiste']],
  ['Baština', ['kamengrad', 'rimski', 'hamzibegova', 'pravoslavna', 'katolicka', 'sasina', 'musala', 'stanica']],
  ['Okolina', ['hrustovoSport', 'deponija', 'kopMajdan', 'usorci', 'pancic']],
  ['Sjećanje', ['susnjar', 'spomenikKamengrad', 'zvecarka', 'glavica', 'hrustovo', 'vrhpolje', 'vrhpoljeMost', 'mezarje']],
];

// imaOpcine: bez pločica općine nude se samo mjesta u gradu
export function postaviPopis(imaOpcine: string[], izaberi: (c: Cilj) => void) {
  const el = (id: string) => document.getElementById(id)!;
  const ploca = el('kt-ploca'), popis = el('kt-mjesta'), teme = el('kt-teme');
  const ima = (c: Cilj) => (c.id ? imaOpcine.includes(c.id) : true);
  let tema = '';

  const sazmi = (da: boolean) => {
    ploca.classList.toggle('kt-sazeta', da);
    el('kt-sazmi').setAttribute('aria-expanded', String(!da));
  };
  function crtaj() {
    const kljucevi = TEME.find(([naziv]) => naziv === tema)?.[1] ?? GLAVNA;
    popis.replaceChildren(...kljucevi.map((k) => M[k]).filter(ima).map((c) => {
      const li = document.createElement('li'), b = document.createElement('button');
      b.textContent = c.n;
      b.onclick = () => {
        if (matchMedia('(max-width: 700px)').matches) sazmi(true);
        popis.querySelectorAll('button').forEach((x) => x.setAttribute('aria-current', String(x === b)));
        izaberi(c);
      };
      li.append(b);
      return li;
    }));
    popis.scrollTop = 0;
  }
  for (const [naziv] of TEME) {
    const b = document.createElement('button');
    b.textContent = naziv; b.setAttribute('aria-pressed', 'false');
    // drugi klik na istu temu vraća glavna mjesta
    b.onclick = () => {
      tema = tema === naziv ? '' : naziv;
      teme.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', String(x === b && !!tema)));
      crtaj();
    };
    teme.append(b);
  }
  el('kt-sazmi').onclick = () => sazmi(!ploca.classList.contains('kt-sazeta'));
  sazmi(matchMedia('(max-width: 700px)').matches);
  crtaj();
}
