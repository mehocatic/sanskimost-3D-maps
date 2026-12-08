# Zajednički dijelovi za module Ključke ulice (nije modul): kuća po tlocrtu s uličnim pročeljem.
# Mjesta na pročelju zadaju se udjelom t od 0 (lijevo) do 1 (desno), kako se vidi s ulice.
import math
from mathutils import Vector
from dijelovi import *
from krovovi import krov_nad, prozori

# osa ulice od Gradskog mosta prema OŠ "Hasan Kikić" (x, z)
OSA = [B(p) for p in ((-8, 199), (-6, 205), (7, 232), (9, 236), (38, 298), (42, 306), (48, 318), (134, 506))]

BIJELO = boja('#ebe8df'); STAKLO = boja('#44535f'); TAMNO = boja('#33302e'); SOKL = boja('#8a8279')
CIGLA = boja('#a5705f'); CRIJEP = boja('#a4503d'); CRIJEP_T = boja('#7d4a3d'); LIM = boja('#77736d')

def na_osi(p):
    """najbliža tačka ose"""
    naj = None
    for a, b in zip(OSA, OSA[1:]):
        d = b - a
        q = a + d * max(0.0, min(1.0, (p - a).dot(d) / d.length_squared))
        if naj is None or (p - q).length < (p - naj).length: naj = q
    return naj

class Kuca:
    def __init__(self, m, col, tlo, H, zid, bok=None, sokl=SOKL, etaze=2, bocni=True):
        self.m, self.col, self.H, self.zid = m, col, H, zid
        self.bok = bok or zid
        P = self.P = tlocrt(tlo)
        self.z0 = min(zt(p.x, p.y) for p in P)
        def ulicnost(i):
            a, b = P[i], P[(i + 1) % len(P)]; s = (a + b) / 2
            k = na_osi(s) - s
            return (normala(P, i).dot(k.normalized()) * min((b - a).length, 30.0)) - k.length * 0.3
        self.pr = max(range(len(P)), key=ulicnost)
        for i in range(len(P)):
            L, u, n, blok, ploha, tacka = lice(P, m, i, self.z0)
            ploha(0, L, -0.8, 0.45, sokl)
            ploha(0, L, 0.45, H, zid if i == self.pr else self.bok)
            if bocni and i != self.pr and L > 4.0:
                for f in range(etaze):
                    z = f * H / etaze
                    prozori(ploha, 0.8, L - 0.8, 3.4, 1.0, z + 1.1, z + min(2.4, H / etaze - 0.5), BIJELO, STAKLO)
        self.L, self.u, self.n, self.blok, self.ploha, self.tacka = lice(P, m, self.pr, self.z0)

    # ------------------------------------------------------------------ otvori na pročelju
    def pojas(self, za, zb, rgb, van=0.03, od=0.0, do=1.0):
        self.ploha(od * self.L, do * self.L, za, zb, rgb, van)

    def prozor(self, t, sir, za, zb, okvir=BIJELO, staklo=STAKLO, roleta=None, precke=1):
        s = t * self.L
        self.ploha(s - sir / 2 - 0.12, s + sir / 2 + 0.12, za - 0.12, zb + 0.12, okvir, 0.07)
        self.ploha(s - sir / 2, s + sir / 2, za, zb, staklo, 0.1)
        for j in range(1, precke + 1):
            x = s - sir / 2 + sir * j / (precke + 1)
            self.ploha(x - 0.035, x + 0.035, za, zb, okvir, 0.12)
        if roleta: self.ploha(s - sir / 2, s + sir / 2, zb - (zb - za) * roleta[0], zb, roleta[1], 0.13)

    def vrata(self, t, sir, vis, okvir=BIJELO, krilo=STAKLO):
        s = t * self.L
        self.ploha(s - sir / 2 - 0.1, s + sir / 2 + 0.1, 0.0, vis + 0.1, okvir, 0.07)
        self.ploha(s - sir / 2, s + sir / 2, 0.1, vis, krilo, 0.1)
        self.ploha(s - 0.03, s + 0.03, 0.1, vis, okvir, 0.12)
        self.blok(s, 0.0, sir + 0.4, 0.45, 0.14, SOKL, 0.0)

    def izlog(self, od, do, za, zb, okvir=BIJELO, staklo=STAKLO, polja=3, gore=0.7):
        a, b = od * self.L, do * self.L
        self.ploha(a - 0.1, b + 0.1, za - 0.1, zb + 0.1, okvir, 0.07)
        self.ploha(a, b, za, zb, staklo, 0.1)
        for j in range(1, polja):
            x = a + (b - a) * j / polja
            self.ploha(x - 0.04, x + 0.04, za, zb, okvir, 0.12)
        if gore: self.ploha(a, b, zb - gore - 0.04, zb - gore + 0.04, okvir, 0.12)

    def natpis(self, t, z, rijec, vel, sir, rgb=BIJELO, podloga=None, ime=None):
        s = t * self.L
        if podloga is not None: self.ploha(s - sir / 2 - 0.15, s + sir / 2 + 0.15, z - vel * 0.8, z + vel * 0.8, podloga, 0.15)
        tekst(self.col, 'Natpis ' + (ime or rijec), rijec, self.tacka(s, z, 0.2), self.n, vel, sir, tuple(rgb), 0.6)

    def balkon(self, t, sir, z, dub, ploca, ograda, stubici=0.18, puna=False):
        s = t * self.L
        self.blok(s, z - 0.18, sir, dub, 0.18, ploca, 0.0)
        if puna:
            self.blok(s, z, sir, 0.14, 1.0, ograda, dub - 0.14)
            for k in (-1, 1): self.blok(s + k * (sir / 2 - 0.07), z, 0.14, dub - 0.14, 1.0, ograda, 0.0)
            return
        br = int(sir / stubici)
        for j in range(br + 1):
            self.blok(s - sir / 2 + sir * j / br, z, 0.07, 0.07, 0.95, ograda, dub - 0.09)
        self.blok(s, z + 0.95, sir, 0.14, 0.1, ograda, dub - 0.14)
        for k in (-1, 1): self.blok(s + k * (sir / 2 - 0.05), z + 0.95, 0.1, dub, 0.1, ograda, 0.0)

    def klima(self, t, z):
        self.blok(t * self.L, z, 0.85, 0.32, 0.55, boja('#d8d8d4'), 0.05)
        self.blok(t * self.L - 0.16, z + 0.09, 0.36, 0.04, 0.36, boja('#6c6e70'), 0.38)

    def oluk(self, t, rgb=LIM, vis=None):
        self.blok(t * self.L, 0.2, 0.14, 0.14, (vis or self.H) - 0.2, rgb, 0.08)

    def vijenac(self, z, vis, rgb, van=0.18):
        self.blok(self.L / 2, z, self.L + 0.1, van, vis, rgb, 0.0)

    # ------------------------------------------------------------------ krovovi
    def okvir_krova(self):
        u, n = self.u, self.n
        uu = [p.dot(u) for p in self.P]; nn = [p.dot(n) for p in self.P]
        c = u * (min(uu) + max(uu)) / 2 + n * (min(nn) + max(nn)) / 2
        return c, max(uu) - min(uu), max(nn) - min(nn), math.degrees(math.atan2(u.y, u.x))

    def dvovodni(self, vis, rgb=CRIJEP, pre=0.4):
        """sljeme uz ulicu, zabati na bokovima"""
        c, duz, sir, kut = self.okvir_krova()
        krov_nad(self.m, (c.x, -c.y), kut, duz, sir, self.z0 + self.H, vis, rgb, zabat=self.bok, pre=pre)

    def cetverovodni(self, vis, rgb=CRIJEP, pre=0.5):
        c, duz, sir, kut = self.okvir_krova()
        krov_nad(self.m, (c.x, -c.y), kut, duz, sir, self.z0 + self.H, vis, rgb, pre=pre)

    def ravni(self, rgb=LIM, streha=0.5, boja_strehe=TAMNO):
        ploha_krova(self.m, self.P, self.z0 + self.H + 0.28, rgb)
        for i in range(len(self.P)):
            L, u, n, blok, ploha, tacka = lice(self.P, self.m, i, self.z0)
            van = streha if i == self.pr else 0.15
            blok(L / 2, self.H, L + 0.2, van, 0.3, boja_strehe, 0.0)

    def dimnjak(self, t, dubina, z, rgb=CIGLA):
        p = Vector(self.tacka(t * self.L, 0, -dubina)[:2])
        ang = math.atan2(self.u.y, self.u.x)
        self.m.kutija(p.x, p.y, self.z0 + self.H, 0.55, 0.5, z, ang, rgb)
        self.m.kutija(p.x, p.y, self.z0 + self.H + z, 0.7, 0.65, 0.12, ang, SOKL)

    # ------------------------------------------------------------------ pločnik od pročelja do kolovoza
    def plocnik(self, rgb=boja('#a8776a'), od_ose=3.5):
        a, b = self.P[self.pr], self.P[(self.pr + 1) % len(self.P)]
        def rub(p):
            q = na_osi(p); d = p - q
            return q + d.normalized() * min(od_ose, d.length - 0.1)
        Q = smjer_ccw([a, rub(a), rub(b), b])
        ocisti_zelenilo(lambda t: unutra(Q, t))
        ploha_po_terenu(self.m, Q, lambda p: zt(p.x, p.y) + 0.09, rgb, 1.0)
