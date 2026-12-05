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

