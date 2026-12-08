// Odakle se čitaju pločice i podaci karte. Lokalno su uz stranicu; za objavu se pri izgradnji zada
// VITE_PLOCICE (adresa hostinga pločica), pa stranica ostaje mala, a slike dolaze s te adrese.
const zadano: string | undefined = import.meta.env.VITE_PLOCICE;
export const BAZA = zadano ? zadano.replace(/\/?$/, '/') : './';
export const sDruge = !!zadano;   // druga domena: slike se traže s CORS zaglavljima
export const uz = (ime: string) => BAZA + ime;
