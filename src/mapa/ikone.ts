// Ikone sučelja karte (lucide, ISC licenca): SVG tekst koji se ubaci u dugme.
import plus from 'lucide/icons/plus.svg?raw';
import minus from 'lucide/icons/minus.svg?raw';
import lijevo from 'lucide/icons/rotate-ccw.svg?raw';
import desno from 'lucide/icons/rotate-cw.svg?raw';
import kuca from 'lucide/icons/house.svg?raw';
import opcina from 'lucide/icons/map.svg?raw';
import sunce from 'lucide/icons/sun.svg?raw';
import mjesec from 'lucide/icons/moon.svg?raw';
import zatvori from 'lucide/icons/x.svg?raw';
import dolje from 'lucide/icons/chevron-down.svg?raw';
import pahulja from 'lucide/icons/snowflake.svg?raw';

export const IKONE = { plus, minus, lijevo, desno, kuca, opcina, sunce, mjesec, zatvori, dolje, pahulja };
export type Ikona = keyof typeof IKONE;

// svaki element s data-ikona dobija svoj crtež
export function postaviIkone(korijen: ParentNode = document) {
  korijen.querySelectorAll<HTMLElement>('[data-ikona]').forEach((e) => { e.innerHTML = IKONE[e.dataset.ikona as Ikona]; });
}
