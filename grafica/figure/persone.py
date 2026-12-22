"""Persone, mani, teste e cuori. Le figure umane sono sagome lisce, adulte e senza lineamenti: testa, capelli, veste."""
from _forme import *

# ---------- attrezzi ----------
def B(d, f, w=1.4): return f'<path d="{d}" fill="{f}" stroke="o" stroke-width="{w}" stroke-linejoin="round"/>'   # pezzo con il suo filo d'oro: stacca due pezzi dello stesso colore
def G(d, f, w=.8): return f'<path d="{d}" fill="{f}" stroke="{f}" stroke-width="{w}" stroke-linejoin="round"/>'     # pezzo un filo più largo: copre bene quello che ha sotto quando i due bordi coincidono
def L(d, f, w, g=1.1): return S(d, "o", w + 2 * g) + S(d, f, w)                                                     # linea spessa (braccio, dito) con il filo d'oro attorno
def ovale(x, y, a, b): return f"M{x-a} {y} a{a} {b} 0 1 0 {2*a} 0 a{a} {b} 0 1 0 {-2*a} 0 Z"                        # il giro di un ovale, da usare in S
def dentro(forma, *pezzi): return f'<clipPath id="k">{forma}</clipPath><g clip-path="url(#k)">{"".join(pezzi)}</g>'  # ritaglia; il taglio va poi coperto con un filo d'oro
def stringi(pezzi, k, dx=0, dy=0): return [sposta("".join(pezzi), round(50 - 50 * k + dx, 2), round(50 - 50 * k + dy, 2), k)]  # rimpicciolisce attorno al centro
def _n(*v): return " ".join(f"{a:.1f}" for a in v)

def testa(x, y, r, cap, verso=0, pelle="s", lunghi=False):
    """testa liscia con i capelli. verso: 0 di fronte, 1 guarda a destra, -1 a sinistra, 2 di spalle"""
    if verso == 2:
        return E(x - r * .92, y + r * .14, r * .28, r * .36, pelle) + E(x + r * .92, y + r * .14, r * .28, r * .36, pelle) + P(f"M{_n(x-r*.92, y-r*.1)} A{_n(r*.92, r*1.04)} 0 0 1 {_n(x+r*.92, y-r*.1)} Q{_n(x+r*.92, y+r*.84, x+r*.48, y+r*1.02)} Q{_n(x, y+r*1.16, x-r*.48, y+r*1.02)} Q{_n(x-r*.92, y+r*.84, x-r*.92, y-r*.1)} Z", cap)
    if verso == 0:
        chioma = P(f"M{_n(x-r*1.2, y)} A{_n(r*1.2, r*1.3)} 0 0 1 {_n(x+r*1.2, y)} Q{_n(x+r*1.25, y+r, x+r*1.5, y+r*1.5)} H{x-r*1.5:.1f} Q{_n(x-r*1.25, y+r, x-r*1.2, y)} Z", cap) if lunghi else ""
        return chioma + E(x, y, r * .92, r * 1.06, pelle) + P(f"M{_n(x-r*1.1, y-r*.02)} A{_n(r*1.1, r*1.2)} 0 0 1 {_n(x+r*1.1, y-r*.02)} Q{_n(x+r*.62, y-r*.12, x+r*.3, y-r*.44)} Q{_n(x-r*.3, y-r*.05, x-r*1.1, y-r*.02)} Z", cap)
    q = E(x + r * .06, y, r * .94, r * 1.06, pelle) + P(f"M{_n(x+r*.8, y-r*.74)} A{_n(r*1.1, r*1.16)} 0 0 0 {_n(x-r*.62, y+r*.98)} Q{_n(x-r*.05, y+r*.62, x-r*.1, y+r*.02)} Q{_n(x+r*.3, y-r*.2, x+r*.8, y-r*.74)} Z", cap)
    return q if verso == 1 else specchia(q, x)

FIGURE = {}

# ---------- una, due, tre, tante persone ----------
FIGURE["figura-sola"] = ("Figura sola", [
    C(50, 50, 44, "n"), P("M8.5 42 Q42 34 71.5 11.5 A44 44 0 0 1 84 22 Q56 46 7 57 A44 44 0 0 1 8.5 42 Z", "a"), P("M14 75 Q50 64 86 75 A44 44 0 0 1 14 75 Z", "v"),
    P("M45.8 53 Q39.8 55 39 64 L36 84 Q50 88 64 84 L61 64 Q60.2 55 54.2 53 Z", "r"), S("M43.4 57 Q50 64.5 56.6 57", "o", 2), R(47.4, 50, 5.2, 7, "s"), testa(50, 46.4, 6.8, "m", 2),
    stella(33, 24, 7, "l"), stella(66, 26, 5.4, "l"), stella(76, 47, 6.4, "l"), stella(22, 65, 5, "l"), stella(53, 14, 4.4, "b", 6), stella(74, 65, 4.4, "b", 6), stella(27, 46, 4.6, "b", 6)])

def dilato(manto, tunica, cap, pelle="s", su=0):
    """in piedi, di lato: guarda a destra e parla con la mano (è la metà sinistra del quadro)"""
    return [P("M24 32 Q15 35 14.5 49 L13 86 H31 L30 52 Q31 42 33 36 Q30 31 24 32 Z", manto), P("M33 36 Q37 43 36.5 56 L40 86 H31 L30 52 Q31 42 33 36 Z", tunica), S("M30.4 57.4 H36.6", "o", 3),
            gira(E(45, 46.5, 4.6, 2.9, pelle, -14) + S("M43.5 46 L45 42.4", pelle, 2.6) + B("M21 41 Q26 36.5 31 40 L34 48 L41.5 44 L43.6 50.6 L33.5 57 Q29 59 26.5 54.5 Z", tunica, 1), su, 26, 44), testa(27, 22.6, 8.8, cap, 1, pelle)]
FIGURE["due-persone"] = ("Due persone", dilato("r", "l", "n") + [specchia("".join(dilato("a", "b", "g", "m", 12)))])

def collare(x, s, f): return P(f"M{x-6} {s:.1f} Q{x} {s-3:.1f} {x+6} {s:.1f} Q{x+4} {s+6:.1f} {x} {s+6.4:.1f} Q{x-4} {s+6:.1f} {x-6} {s:.1f} Z", f)
def orlo(x, base, b, f): return G(f"M{x-b+.5:.1f} {base-6} Q{x} {base-3} {x+b-.5:.1f} {base-6} L{x+b} {base} Q{x} {base+3} {x-b} {base} Z", f)
def difronte(x, y, base, veste, collo, cap, r=6.8, a=11, b=13.5, pelle="s", lunghi=False):
    """in piedi, di fronte, con le mani raccolte: y = centro della testa, a = mezze spalle, b = mezzo orlo"""
    s = y + r * 1.2; v = s + 24
    return [P(f"M{x-4} {s:.1f} Q{x-a} {s+1.5:.1f} {x-a-.6} {s+13:.1f} L{x-b} {base} Q{x} {base+3} {x+b} {base} L{x+a+.6} {s+13:.1f} Q{x+a} {s+1.5:.1f} {x+4} {s:.1f} Z", veste), orlo(x, base, b, collo),
            S(f"M{x-a+3.4} {s+9:.1f} Q{x-a+3} {v-1:.1f} {x-3} {v:.1f} M{x+a-3.4} {s+9:.1f} Q{x+a-3} {v-1:.1f} {x+3} {v:.1f}", "o", 1.6), E(x, v + .6, 4.2, 3, pelle), testa(x, y, r, cap, 0, pelle, lunghi), collare(x, s, collo)]
FIGURE["tre-persone"] = ("Tre persone", [S("M50 33 L26 34.6 M50 33 L74 34.6", "r", 7.4)] + difronte(24.5, 25, 82, "v", "l", "g", lunghi=True) + difronte(75.5, 25, 82, "a", "b", "n", pelle="m") + [
    P("M46 27.4 Q37.5 28.4 38.1 38.4 L38.9 47.4 L34 88 Q50 91 66 88 L61.1 47.4 L61.9 38.4 Q62.5 28.4 54 27.4 Z", "r"), orlo(50, 88, 16, "b"), S("M39.1 47.4 Q50 51.4 60.9 47.4", "o", 3), testa(50, 18.5, 7.4, "m"), collare(50, 27.4, "b"),
    E(16.4, 37.4, 5, 3.4, "s", -40), E(83.6, 37.4, 5, 3.4, "s", 40)])

def dallalto(veste, cap, pelle):
    """uno del cerchio, visto da sopra il centro: piedi verso il centro, testa in fuori, mani ai vicini"""
    return P("M44 20.4 Q50 17 56 20.4 Q58.4 21.6 60 22 L66.4 23 L64.6 30 L57.6 29.6 L55.6 43 H44.4 L42.4 29.6 L35.4 30 L33.6 23 L40 22 Q41.6 21.6 44 20.4 Z", veste) + testa(50, 11.8, 7.2, cap, 0, pelle)
FIGURE["cerchio-persone"] = ("Persone in cerchio", stringi(
    [gira(dallalto(*q), 60 * i) for i, q in enumerate([("r", "n", "s"), ("b", "m", "s"), ("a", "n", "m"), ("l", "m", "s"), ("v", "g", "s"), ("t", "n", "m")])] + [gira(C(64.8, 25.6, 4.2, "s"), 60 * i) for i in range(6)] + [C(50, 50, 9, "o"), C(50, 50, 7.4, "l")], .96))

def busto(x, y, f, cap="m", k=1, giu=34):
    """testa e spalle"""
    p = lambda a, b: f"{x+a*k:.1f} {y+b*k:.1f}"
    return B(f"M{p(-14,giu)} V{y+18*k:.1f} Q{p(-13.5,10.5)} {p(-5,8.6)} Q{p(0,11)} {p(5,8.6)} Q{p(13.5,10.5)} {p(14,18)} V{y+giu*k:.1f} Z", f) + testa(x, y, 7.6 * k, cap)
FIGURE["folla"] = ("Folla", [dentro('<circle cx="50" cy="49" r="46"/>', *[busto(x, 19, "p", c, .92) for x, c in ((28, "n"), (50, "m"), (72, "n"))], *[busto(x, 36, "p", c, .92, 60) for x, c in ((18.5, "m"), (39.5, "n"), (60.5, "m"), (81.5, "n"))],
    *[busto(x, 55, "p", c, .96, 45) for x, c in ((25.5, "m"), (74.5, "n"))], busto(50, 55, "r", "n", 1.12, 45)), S(arco(50, 49, 45.6, 15.5, 164.5), "o", 1.8)])

FIGURE["abbraccio"] = ("Abbraccio", [
    P("M39 32 Q24 34 21.5 51 L18 87 H50 V38 Q46 32 39 32 Z", "a"), P("M61 32 Q76 34 78.5 51 L82 87 H50 V38 Q54 32 61 32 Z", "r"), G("M18.6 81 H50 V87 H18 Z", "l"), G("M81.4 81 H50 V87 H82 Z", "b"),
    P("M68 57.6 Q77 54.6 81 58 Q84 61.6 79.6 64.6 L71 67.6 Z", "s"), S("M75.6 61.4 L81.4 60.4", "o", 1.2), P("M40 58 Q58 65 69.6 57.6 L72.4 66 Q58 75.5 40 70 Z", "a"), S("M50 61.8 Q60 63.6 69.6 57.6 L72.4 66 Q62 72.8 50 72", "o", 1.5),
    P("M34 42.6 Q24 40.4 20 44 Q16.4 48 20.6 51.6 L31 54.4 Z", "m"), S("M25.4 47.2 L19 46.4", "o", 1.2), P("M67 37 Q52 45.5 32 43 L30.4 53 Q50 62 69 54 Z", "r"), S("M64 39 Q50 45.4 32 43 L30.4 53 Q50 62 67 54.8", "o", 1.5),
    testa(41.4, 23.4, 8.8, "n", 1), testa(58.6, 22.4, 8.8, "g", -1, "m")])

def dimano(veste, collo, cap, pelle="s", lunghi=False):
    """la persona di sinistra: una mano scende al fianco, l'altra va verso il centro"""
    return [C(15.4, 58, 3.6, pelle), B("M22.6 31 Q15.5 36 12.2 53.4 L18.8 55.4 L25.6 42 Z", veste, 1), B("M34 32 Q43 41 49.6 53 L44 58 L31.6 44 Z", veste, 1),
            P("M25 28.6 Q19 30 19.6 40 L21 51 L14.4 87 Q29 90 43.6 87 L37 51 L38.4 40 Q39 30 33 28.6 Z", veste), G("M15.4 81 Q29 84 42.6 81 L43.6 87 Q29 90 14.4 87 Z", collo), S("M20.7 51.6 Q29 55 37.3 51.6", "o", 3), testa(29, 19.6, 7.4, cap, 0, pelle, lunghi), collare(29, 29, collo)]
FIGURE["mano-nella-mano"] = ("Mano nella mano", dimano("t", "b", "m", "s", True) + [specchia("".join(dimano("r", "l", "n", "m"))), E(50, 57.4, 5.4, 4.8, "s")])

# ---------- mani ----------
FIGURE["stretta-mano"] = ("Stretta di mano", [
    P("M95 38 L80 33 L75 67 L89 75 Z", "r"), P("M82 31 L74.5 30 L69.5 67 L76.5 70 Z", "b"), P("M75.5 34 Q60 25 44 30 Q34 34 36 46 L38 66 Q52 74 71 65 Z", "m"),
    P("M5 38 L20 33 L25 67 L11 75 Z", "a"), P("M18 31 L25.5 30 L30.5 67 L23.5 70 Z", "b"), P("M26 36 Q38 34 50 39 L73 46.5 Q78 50 74.5 54 Q76.5 59 70.5 61 Q70 66.5 63 66 Q60 71 53.5 68.5 L30 63.5 Z", "s"),
    S("M52 47 L73.5 54.3 M50 54 L69.5 61.3 M48 61 L62 66.2", "o", 1.7), L("M70 42 Q58 33 47 36.5", "m", 6.4)])

FIGURE["mano-aperta"] = ("Mano che dona", [
    P("M8 60 L28 58 V86 L10 82 Z", "r"), P("M27 56 H33 V87 H27 Z", "o"),
    P("M33 63 Q40 58 48 59 H60 Q65.5 60 65 64.5 Q66 67 68 66 Q76 60 82 53 Q87 49 90 52.5 Q92.5 56 89 61 Q80 74 70 81 Q66 84 58 84 H33 Z", "s"), S("M50 68.5 H61 Q64.5 68 65 64.5", "o", 2),
    C(56, 33, 16.5, "o"), C(56, 33, 12, "b"), stella(56, 33, 9.6, "o", 8, .5)])

def coppa():
    """la mano sinistra di una coppa, quattro dita accostate; l'altra è la stessa allo specchio"""
    return P("M49.3 88 H33 Q32 82 27 78 Q12 66 9.5 48 Q9 42.5 12.5 42 Q15.6 42 16.4 45 Q15.6 36 19.4 35.4 Q23 35.2 24 40 Q23.6 33 27.4 32.6 Q31 32.6 31.8 38 Q32.4 35.4 35.6 36 Q38.4 37 38.6 42 Q39.6 55 49.3 62 Z", "s") + S("M16.4 45 Q18.4 58 29 67 M24 40 Q25.4 53 34 62 M31.8 38 Q32.4 49 39 57", "o", 1.7) + P("M30.5 85 H49.3 V94 H29 Z", "r")
FIGURE["mani-coppa"] = ("Mani a coppa", [coppa(), specchia(coppa()), C(50, 39, 12, "b"), stella(50, 39, 10.4, "l", 8, .5), S("M50 21.4 V12.6 M38.4 25 L33.2 18.2 M61.6 25 L66.8 18.2", "o", 3.4)])

FIGURE["mano-alzata"] = ("Mano alzata", [C(50, 50, 43, "b"), C(50, 50, 37, "r"), P("M34 74 H66 L70 91 H30 Z", "a"), R(33, 70, 34, 6, "o", 2),
    S("M37.2 50 L33.5 31", "s", 7.2), S("M45.4 48 L44 22", "s", 7.4), S("M53.8 48 L54.6 20", "s", 7.4), S("M62 50 L65 27", "s", 7.2), S("M64 60 L76 45", "s", 7.4),
    P("M33.4 48 Q34 46 36 46 H63 Q66 46 66 50 V58 Q64 66 60 70 H40 Q33.5 64 33.4 56 Z", "s")])

def giunte():
    """mezza coppia di mani giunte, viste di fronte: le dita dietro, il mignolo davanti, il polsino, la manica (le due maniche si toccano: la base è chiusa)"""
    return P("M49.4 9 Q44.8 9 43.8 17 L40.4 37 Q39 45 35.6 50 Q30.6 57 33 67 L49.4 72 Z", "s") + S("M49.4 24 Q45.6 24 45.2 30 L44.2 50 Q43.8 60 42 69", "o", 1.5) + P("M30.4 63.6 Q39.4 69.4 49.4 69.6 V76.4 Q37.6 76 27.6 69.6 Z", "o") + P("M27.6 69.6 Q37.6 76 49.4 76.4 V85.6 Q44 92.6 33 91.4 Q19.4 89.6 14.6 81 Q20 74.4 27.6 69.6 Z", "r")
FIGURE["mani-preghiera"] = ("Mani giunte", [giunte(), specchia(giunte())])

def dorso(pelle, manica):
    """una mano di dorso che arriva dal basso"""
    return P("M39 82 H61 L63 96 H37 Z", manica) + R(38.4, 77, 23.2, 6, "o", 2) + S("M42.6 58 L40.8 43", pelle, 5) + S("M47.8 56 L46.8 36", pelle, 5.2) + S("M53.2 56 L53.4 35", pelle, 5.2) + S("M58.4 58 L59.8 40", pelle, 5) + S("M41 67 L31.6 56.6", pelle, 6) + P("M40.2 57 Q40.6 53.6 43.6 53.6 H57.6 Q60.8 53.6 60.8 57 L60 68 Q59 74 58 78 H42 Q41.6 73 38.8 68 Z", pelle)
FIGURE["mani-unite"] = ("Mani unite", stringi([gira(dorso(p, m), a) for p, m, a in (("m", "l", 180), ("s", "v", 270), ("g", "a", 0), ("b", "r", 90))], .95))

# ---------- figure in un gesto ----------
FIGURE["figura-ginocchio"] = ("In ginocchio", stringi([
    R(10, 85, 78, 6, "p", 2), E(15, 82, 6, 3.4, "m"), P("M50 31 Q36 34 33 49 L31 64 Q26 72 17 78.5 L15 85 H67 Q73 84 71.4 77 L63 58 Q61 49 64 41 Q63 32 57 31 Z", "t"), G("M17.4 78.5 L15.4 84.6 H67 Q72.6 84 71 77 L69 72.6 Q46 81 21 75.6 Z", "l"),
    S("M32 58.4 Q48 63.4 62.6 57", "o", 3), E(79.4, 37.6, 3.4, 7.4, "s", 32), B("M44.6 41 Q49.6 35 56.4 39 L61.6 49 L72.4 39.6 L77.6 46.4 L64 60 Q58.6 63.4 54 58.6 Z", "b", 1), gira(testa(56.4, 22, 8.4, "m", 1), 14, 56.4, 22)], .96, 0, -1.5))

FIGURE["viandante"] = ("Viandante", [S("M45 72 L34 88 H40", "n", 6), S("M57 70 L65 88 H71.6", "n", 6), P("M54 29.6 Q63 33 63 46 L66.4 74 Q56 78.6 45 76 L52 44 Z", "b"), P("M54 29.6 Q40 29 35 45 Q30 62 18.6 75 Q32 82.6 50.4 79 L55.4 46 Q58 36 54 29.6 Z", "v"),
    S("M78 19 L73.6 91", "o", 3.8), E(75.8, 47, 4.4, 3.6, "s"), B("M49.6 38 Q55 34 59.6 38.4 L62.6 47.6 L71.4 43.4 L73.4 50.6 L61.6 56.8 Q57 58 54.6 53.6 Z", "b", 1), testa(54.4, 21, 8, "n", 1),
    P("M44.6 16.4 Q45.4 5.6 55 5.6 Q64 5.6 64.8 16.4 Z", "m"), S("M38 18.6 Q55 12.4 71.6 18.6", "m", 4.4), S("M57 31.6 L38 55", "o", 2.6), B("M29 53 L43.6 57 L40.6 70.6 L26 66.6 Z", "r", 1.2), S("M28 58.6 L42.4 62.6", "o", 1.8)])
def passo(manto, tunica, cap, pelle="s"):
    """un viandante più stretto, per il gruppo"""
    return "".join([S("M46 72 L36 88 H42", "n", 6.4), S("M56 70 L63 88 H69.6", "n", 6.4), P("M55 29.6 Q63 33 63 46 L65.6 74 Q56 78.6 46 76 L53 44 Z", tunica), P("M55 29.6 Q42 29 38.6 45 Q36 62 29.6 75 Q39 81.6 51.4 79 L56.4 46 Q59 36 55 29.6 Z", manto),
                    S("M75 24 L73 91", "o", 4), E(74, 46.6, 4.6, 3.8, pelle), B("M50.6 38 Q56 34 60.6 38.4 L62.6 46.6 L70.4 43 L72 50.6 L61.6 56.2 Q57 57.6 55 53.6 Z", tunica, 1.2), testa(55, 20.6, 8.4, cap, 1, pelle)])
FIGURE["gruppo-cammino"] = ("In cammino insieme", [sposta(passo(*q), x, y, .78) for q, x, y in ((("t", "l", "m", "s"), -17.4, 9), (("r", "b", "n", "m"), 8.6, 14.6), (("v", "l", "g", "s"), 34.6, 9))])

FIGURE["maestro"] = ("Maestro", stringi([
    P("M31 30.6 Q19 33 18 48 L15 88 Q32 91.4 49 88 L46 48 Q45.6 33 35 30.6 Z", "v"), orlo(32, 88, 17, "l"),
    E(63.6, 26.4, 3.8, 5.6, "s", 14), B("M35.6 35.6 Q41 32.4 45.4 37 L51.6 43.4 L59.6 30.4 L66.4 34 L56 52.4 Q51.6 56 47 52.6 L36.6 44.6 Z", "l", 1), testa(33.4, 21, 8.4, "m", 1),
    R(69, 60, 7, 25, "m"), R(57, 84, 31, 6.4, "m", 2), P("M52 62 L90 47 L92.4 53 L54.4 68 Z", "m"), P("M54.6 57.8 Q60 46.6 71 51.4 Q75 41.4 87.4 45 L89.4 48 L54.4 61.8 Z", "b"), S("M71 51.4 L72.6 54.6", "o", 1.8)], .96, -1.5))

def dietro(x, y, veste, cap, k=1):
    """testa e spalle di chi ascolta, vista di spalle"""
    p = lambda a, b: f"{x+a*k:.1f} {y+b*k:.1f}"
    return R(x - 3.6 * k, y + 5 * k, 7.2 * k, 9 * k, "s") + B(f"M{x-17*k:.1f} 99 V{y+23*k:.1f} Q{p(-16,13.6)} {p(-5,11.4)} Q{p(0,15)} {p(5,11.4)} Q{p(16,13.6)} {p(17,23)} V99 Z", veste, 1.2) + testa(x, y, 8.3 * k, cap, 2)
FIGURE["maestro-allievi"] = ("Maestro e allievi", stringi([
    P("M46 20.6 Q33 22.6 32 35 L31 48 H69 L68 35 Q67 22.6 54 20.6 Z", "a"), testa(50, 11.4, 7.6, "m"), collare(50, 21, "l"), P("M45.4 50 H54.6 V70 H45.4 Z", "m"),
    P("M30 42 Q40 35.6 50 41.4 Q60 35.6 70 42 L71 48.4 H29 Z", "b"), S("M50 41.4 V47", "o", 1.8), P("M27 47 H73 L69.4 54.4 H30.6 Z", "m"),
    dentro('<circle cx="50" cy="48" r="45.6"/>', dietro(20, 57, "v", "n", .94), dietro(80, 57, "r", "g", .94), dietro(50, 65, "l", "n", 1.06)), S(arco(50, 48, 45.2, 30, 150), "o", 1.8)], .95, 0, 2))

FIGURE["lettore"] = ("Chi legge", [
    S("M23 64 L18.6 34", "m", 5), S("M24 67 V88 M50 67 V88", "m", 5), P("M18 63 H56 V69.6 H18 Z", "m"), E(68, 87, 8, 3.6, "n"), P("M36 29.6 Q24.4 32 24 46 L23.6 65 L54 68 L57 87 H72.4 L71.6 66 Q71 56.4 61 56 L49.4 55 Q51 40 43 29.6 Z", "r"),
    gira(P("M52 38 Q61.6 31 70.4 37 Q79.2 31 88.8 38 V57 Q79.2 51 70.4 57.6 Q61.6 51 52 57 Z", "a") + P("M55 36.4 Q62.6 31.4 69.6 37.6 V53.6 Q62.6 48.4 55 52.4 Z", "b") + P("M85.8 36.4 Q78.2 31.4 71.2 37.6 V53.6 Q78.2 48.4 85.8 52.4 Z", "b"), -10, 70, 45),
    E(62, 52.6, 4.4, 3.6, "s"), B("M32.6 38 Q38 34 42.6 38.6 L47.4 49.6 L58.4 48.4 L59.4 56 L46.6 59.6 Q41 60.4 38.6 55.6 Z", "l", 1), gira(testa(40.4, 20.4, 8.4, "n", 1), 12, 40, 20)])

FIGURE["chi-bussa"] = ("Chi bussa", stringi([
    P("M50 88 V41 Q50 12 70.4 12 Q90.6 12 90.6 41 V88 Z", "p"), P("M55.6 88 V42 Q55.6 18 70.4 18 Q85 18 85 42 V88 Z", "m"), S("M65.4 20.4 V87 M75.4 20.4 V87", "o", 1.5), S("M84 42 H71 M84 70 H71", "o", 3.6), S(arco(61, 62, 3.6, 0, 359), "o", 2.4), R(8, 87, 86, 5, "p", 1.5),
    P("M25 33 Q14.6 36 14 50 L11.6 87 H29.6 L29.4 53 Q30.6 43 33 37 Q30 32 25 33 Z", "a"), P("M33 37 Q37 44 36.4 56 L39.4 87 H29.6 L29.4 53 Q30.6 43 33 37 Z", "l"), S("M30 59 H36.6", "o", 2.6),
    C(55.4, 40.6, 4.4, "s"), B("M22 42 Q27 37.4 32 40.6 L39 46.6 L49.6 37.4 L54 43.6 L41.6 55.4 Q37.6 58 33.4 55 L24.6 49.6 Z", "l", 1), testa(28, 24, 8, "n", 1)], .92, -.5, -1.5))

FIGURE["chi-porta"] = ("Chi sorregge", stringi([
    S("M82.6 46 L87 89", "m", 4.6), S("M77.4 47.4 L87.6 45", "m", 4.6), S("M57 72 L55.4 87 H50.6", "s", 6.4), S("M66.6 72 L71.4 81.6", "l", 7), S("M71.6 81.6 L76 81", "s", 5.4),
    P("M33 29 Q20.6 31 19.6 45 L15 87.4 Q30 90.6 45 87.4 L47.4 45 Q46 31 39 29 Z", "v"), orlo(30, 87.4, 15, "l"), S("M20 52 Q33 56.4 46.6 52", "o", 3),
    P("M57 35 Q47 37 45.6 49 L45 76 Q59 80.6 73 75 L71.6 50 Q71 37 63.4 35 Z", "b"), S("M45.6 57 Q58 60.6 71.6 56.4", "o", 3), E(69, 53.6, 4.8, 3.6, "m", -16), L("M69.4 41 L80 53.4", "b", 6.6, 1), C(81.8, 55.8, 4, "s"),
    L("M55 38 Q42 37.4 29.6 33.6", "b", 6.6, 1), E(24.6, 34.6, 4.4, 4.6, "s"), testa(38, 20, 8, "n", 0, "m"), gira(testa(58.6, 25.4, 8, "p"), -12, 58.6, 25.4)], .96, -1, -.5))

FIGURE["al-letto"] = ("Accanto al malato", stringi([
    P("M58 32 Q47 34 46.4 46 V62 H79 V46 Q78 34 66 32 Z", "v"), P("M9.6 42 Q9.6 37.6 13.4 37.6 Q17.4 37.6 17.4 42 V87 H9.6 Z", "m"), P("M83 54 Q83 50.2 86.8 50.2 Q90.6 50.2 90.6 54 V87 H83 Z", "m"), R(17, 74, 67, 7, "m"), R(17, 64, 67, 10.6, "b"),
    P("M17.4 55 Q28 50 41 57.6 L42 65 H17.4 Z", "b"), gira(E(31, 49.4, 8, 8.8, "s") + G("M22.6 48.4 A8.8 9.8 0 0 1 39.6 48.4 Q35 44.4 31 44.6 Q26 44.4 22.6 48.4 Z", "p"), -68, 31, 49.4), P("M41 57.4 Q53 52 65 55.4 Q77 57 83.6 63 V75.6 H38.6 Z", "r"), G("M41 57.4 Q45.4 55.2 49.6 54.6 L48 75.6 H38.6 Z", "l"),
    E(44.6, 54, 4.8, 3.6, "s", -20), L("M57.6 42 L55 51.6 L49.4 53.4", "v", 7, 1), testa(60.6, 23, 8.2, "n", -1)], .97))

FIGURE["scala-persona"] = ("Chi sale", stringi([
    S("M44.4 84 H62 M49.2 71 H66.8 M54 58 H71.6 M58.8 45 H76.4 M63.6 32 H81.2 M68.4 19 H86", "o", 4.2), S("M59 92 L90 8", "m", 5.6), S("M41.4 92 L72.4 8", "m", 5.6),
    L("M34 58 L33 74 L43.6 84", "n", 7, .9), L("M36 58 L51.6 61 L50 71", "n", 7, .9), P("M46 82 L38.6 82.2 Q36.2 85.6 39.2 87.6 H50.4 Q51 83.4 46 82 Z", "m"), P("M53 69 L46.4 69 Q44 72.6 47 74.6 H57.8 Q58.4 70.4 53 69 Z", "m"),
    P("M43 31 Q32 33 29 46 L25.6 60 Q35 66.6 46 63 L49 50 Q53.6 40 50.4 33.6 Q47 30.4 43 31 Z", "t"), S("M29 51 Q39 56 48.6 52.4", "o", 3), E(65.6, 27.4, 4.6, 4, "s"), E(60.4, 42, 4.6, 4, "s"), L("M43.6 38 L52.4 45.4 L57 42.8", "t", 6.6, .9), L("M46.6 36.6 L62 29.6", "t", 6.6, .9), gira(testa(45.6, 21.6, 8.6, "n", 1), -12, 45.6, 21.6)], .95, -5))

# ---------- teste di profilo ----------
PROFILO = "M27 90 C31 82 31 74 27 66 C16 58 14 44 17 33 C21 17 34 10 47 10 C62 10 72 18 74 31 C74.5 36 76 39 79 44 C81 47.5 83.8 50.4 82.4 52.4 C81.4 54 78 54 76.5 55.4 C75.4 57.4 76.6 60 76 63.6 C75.4 70.4 71.6 74 65 73.6 C60 73.2 57 75.6 57 79.4 C57 84 60 88 64 90 Z"
CHIOMA = "M27 66 C16 58 14 44 17 33 C21 17 34 10 47 10 C60 10 69 16 72.6 26 Q58 26 50 36 Q46 52 38 58 Q33 64 27 66 Z"
BASE = "M24.4 90 L26.4 83.6 H58 Q60 87.6 64 90 Z"
FIGURE["profilo"] = ("Profilo", [E(50, 50, 33, 40, "n"), dentro('<ellipse cx="50" cy="50" rx="33" ry="40"/>', P("M16 96 Q22 76 40 74 L58 72 Q74 78 82 96 Z", "r"),
    sposta(P(PROFILO, "b") + C(17, 63.6, 8.4, "g") + B(CHIOMA, "g", 1.2) + S("M66 22 Q44 19 34 36 Q27 48 26.6 60 M52 13.6 Q30 14 22.6 34 Q19 46 23 57", "o", 2.4), 17.4, 14, .70)), S(ovale(50, 50, 34.2, 41.2), "o", 5.8)])
FIGURE["testa-lume"] = ("Un lume nella mente", [P(PROFILO, "b"), G(BASE, "r"), C(45, 37, 19.6, "n"), P("M45.6 19.6 Q47 27 52.6 32.6 Q57.6 38 56.6 44.4 Q54.6 53 45 53 Q35.4 53 33.6 44.4 Q32.8 38.4 37.4 33.6 Q38.6 37.4 41 37.8 Q40 28 45.6 19.6 Z", "l"), P("M45.4 35.4 Q51.6 41.4 50.6 46 Q49 51 45 51 Q41 51 39.8 46.4 Q39.6 42.4 45.4 35.4 Z", "r")])
FIGURE["testa-domanda"] = ("Una domanda", [specchia(P(PROFILO, "t") + G(BASE, "r")), C(55, 37, 19.6, "b"), S("M48 32.4 Q48 24.6 55.4 24.6 Q63 24.6 63 31.4 Q63 35.6 58.6 38 Q55.4 39.8 55.4 43", "r", 5.4), C(55.4, 50.4, 3.2, "r")])
def mezzobusto(veste, cap, pelle): return P("M8.6 84 Q8.4 70.6 19.4 65.4 L35 64 Q44.4 69 44.8 84 Z", veste) + sposta(P(PROFILO, pelle) + G(CHIOMA, cap, 1.2), -3, 10.6, .585)
FIGURE["due-profili"] = ("Due profili", [mezzobusto("a", "n", "s"), specchia(mezzobusto("r", "g", "m"))])

# ---------- maschera, specchio, ritratto, tracce ----------
MEZZA = "M50 15 Q36 10 18.6 18 Q13.6 40 19.6 58 Q27 82 50 91 Z M22.6 38.6 Q31 34.4 38.6 37.4 Q45.6 40.6 44.8 46 Q43.4 50.4 36.6 49.4 Q27.6 47.6 22.6 38.6 Z"
def mezza(f): return f'<path d="{MEZZA}" fill="{f}" fill-rule="evenodd"/>'                                        # i fori sono fori veri: dietro si vede il fondo
FIGURE["maschera"] = ("Maschera", stringi([S("M20 28 Q8 34 9 48 Q10 60 5.6 71", "r", 5.6), S("M80 28 Q92 34 91 48 Q90 60 94.4 71", "r", 5.6), mezza("b"), specchia(mezza("n")), S("M50 15 V63", "o", 3)], .96, 0, -1.5))

FIGURE["specchio"] = ("Specchio", stringi([P("M45.4 66 H54.6 L53.6 80 H46.4 Z", "o"), C(50, 86.6, 6.4, "o"), C(50, 86.6, 3.4, "r"), R(43, 73.6, 14, 4.6, "o", 2)] + [C(50 + 28.6 * sin(a * pi / 8), 37 - 30.4 * cos(a * pi / 8), 4.6, "o") for a in range(16)] + [
    E(50, 37, 24, 25.8, "t"), dentro('<ellipse cx="50" cy="37" rx="24" ry="25.8"/>', P("M55 5 L67 5 L36 72 L24 72 Z", "b"), P("M73.4 5 L78.6 5 L47.4 72 L42.2 72 Z", "b")), S(ovale(50, 37, 26.2, 28), "o", 7.2)], .96, 0, 2.2))

FIGURE["ritratto"] = ("Ritratto", stringi([R(15, 7, 70, 86, "o", 2), R(19.4, 11.4, 61.2, 77.2, "m"), R(26, 18, 48, 64, "v"), dentro('<rect x="26" y="18" width="48" height="64"/>',
    P("M26 92 Q26 66 41 62.6 L59 62.6 Q74 66 74 92 Z", "r"), R(45.4, 52, 9.2, 12, "s"), P("M40.6 61.6 Q50 57 59.4 61.6 Q57.6 70 50 71 Q42.4 70 40.6 61.6 Z", "b"), testa(50, 43, 12, "n")), S("M26.6 18.6 H73.4 V81.4 H26.6 Z", "o", 3.6)] + [C(x, y, 5.6, "o") for x in (19, 81) for y in (11, 89)], .94))

FIGURE["impronta"] = ("Impronta", stringi([E(50, 50, 37, 47, "n"), dentro('<ellipse cx="50" cy="50" rx="37" ry="47"/>', *[S(d, "o", 3.4) for d in (
    "M50 66 V51", "M43 74 V50 A7 7.6 0 0 1 57 50 V62 Q57 70 54 78", "M36 72 V49 A14 15 0 0 1 64 49 V60 M64 68 Q63 78 59 87", "M29 70 V48 A21 22.4 0 0 1 60 28.6 M66.4 34 Q71 40 71 48 V64 Q70.6 74 66.6 83",
    "M29.6 27.6 A28 29.6 0 0 1 78 47 V62 M22 62 V47 Q22 41 24.4 35.4", "M36.4 13.6 Q43 10.6 52 10.8 Q64 11.6 73 19.6", "M35.4 80 Q37 85 40.6 89.6 M46.6 82 Q47.4 86 50 90")]), S(ovale(50, 50, 36.8, 46.8), "o", 2)], .95))

PIEDE = P("M-3.8 10 Q-4.4 16 .2 16 Q4.8 16 4.6 10 Q4.2 4 5.8 -1 Q7 -7.6 1.6 -9.4 Q-4.6 -10.6 -5.8 -5 Q-6.2 0 -4.4 4 Q-3.4 7 -3.8 10 Z", "b") + E(-3.8, -14, 2.8, 3.4, "b") + E(1.2, -14.6, 2.1, 2.6, "b") + E(4.9, -12.8, 1.8, 2.3, "b") + E(7.7, -9.8, 1.6, 2, "b")
FIGURE["passi"] = ("Passi", [sposta(gira(p, a, 0, 0), x, y, 1.27) for p, x, y, a in ((specchia(PIEDE, 0), 31, 71.4, 27), (PIEDE, 62.6, 59.6, 33), (specchia(PIEDE, 0), 57.8, 26.6, 27))])

# ---------- cuore, orecchio, sedia ----------
CUORE = "M50 88 C20 66 9 51 9 35 C9 21 19 12 31 12 C40 12 47 17 50 25 C53 17 60 12 69 12 C81 12 91 21 91 35 C91 51 80 66 50 88 Z"
def cuore(orlo, k=.84): return P(CUORE, orlo) + f'<g transform="translate(50 47) scale({k}) translate(-50 -47.6)">{P(CUORE, "r")}</g>'
FIGURE["cuore"] = ("Cuore", [cuore("o"), S("M50 70 C38 60 24 50 25 37 C26 27 40 26 41 36 C41.4 42 34 43 33.6 38", "o", 3), S("M50 70 C62 60 76 50 75 37 C74 27 60 26 59 36 C58.6 42 66 43 66.4 38", "o", 3)])
FIGURE["cuore-fiamma"] = ("Cuore acceso", stringi([P("M50 45 Q30 41 32 23 Q37 28 40.4 27 Q38 13 50 4 Q62 13 59.6 27 Q63 28 68 23 Q70 41 50 45 Z", "l"), P("M50 43 Q40.6 38.4 43 29 Q48 28 50 16.6 Q52 28 57 29 Q59.4 38.4 50 43 Z", "r"), sposta(cuore("o"), 12.4, 30, .752)], .97))
FIGURE["cuore-spezzato"] = ("Cuore ricucito", [cuore("b", .9), S("M50 24 L43 36 L55 47 L44 60 L52 71 L50 88", "o", 4.6), S("M39 29 L51 33 M43 45.6 L55.6 39 M43 50 L56.4 56.6 M41.6 69.6 L55 63", "o", 3)])

FIGURE["orecchio"] = ("In ascolto", [P("M44 36 C42 18 56 9 69 11 C84 13.6 91 27 87 42 C84 54 75 59 71.6 70 C69 80 64 90 54 90 C45 90 41.6 82 43 74 C44 66 49 63 48 55 C47 48 44.6 44 44 36 Z", "s"),
    S("M54 34 C54 24 62 19.6 69 21.6 C77 24 79 34 75.6 42 C72 50 65 54 62.6 63", "m", 4.6), S("M56.6 46 C62 41 67 46 63.6 51.6 C60.6 56 56 57 55.6 64", "m", 4.2)] + [S(arco(46, 50, r, 180 - a, 180 + a), "l", 4.4) for r, a in ((13, 30), (23, 35), (33, 38))])

FIGURE["sedia-vuota"] = ("Il posto vuoto", stringi([S("M57 60 V88 M86.6 60 V88", "m", 6), P("M48.6 50 H95 V60.6 Q89.2 67.4 83.4 61.2 Q77.6 67.4 71.8 61.2 Q66 67.4 60.2 61.2 Q54.4 67.4 48.6 60.6 Z", "b"), S("M48.6 50.6 H95", "o", 3.6),
    P("M53.6 41.6 H69 Q68 49 61.3 49 Q54.6 49 53.6 41.6 Z", "t"), P("M76 45.4 H88 V49 H76 Z", "o"), R(78.6, 29, 6.8, 17, "b"), P("M82 28.6 Q75.6 22.6 82 11.6 Q88.4 22.6 82 28.6 Z", "l"),
    P("M14 23.6 H18.6 Q22.6 24 23 30 L23.8 46 Q23.6 50 19.8 50 H15 Z", "r"), S("M12.6 16 Q17.4 40 16 62 L12.6 88", "m", 7), S("M39.6 68 L43 88", "m", 7), P("M12.6 62 H45.6 V69.6 H12.6 Z", "m"), P("M19.6 54.6 H42 Q46.6 54.6 46.6 58.4 Q46.6 62 42 62 H19.4 Z", "r"), C(12.2, 13.6, 4, "o")], .94, -1))
