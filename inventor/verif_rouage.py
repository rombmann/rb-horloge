# Vérification du cahier des charges RB-26 : échelle des tuiles et rapports du rouage.
# Lancer :  py inventor\verif_rouage.py
import math, sys
sys.path.insert(0, 'tools')
from fractions import Fraction as Fr

# ---- 1. Échelle : unités d'affichage de dial.py -> mm ----
# Boîte : rayon 129 unités (dial.py) = 22,00 mm  -> 1 unité = 22/129 mm
U = 22.0 / 129
print(f"1 unite dial.py = {U:.5f} mm ; champ 260 u = {260*U:.2f} mm ; 1 px a 1170 px = {260*U/1170*1000:.2f} um")
C = (130, 130)
def mm(x, y): return ((x - C[0]) * U, (C[1] - y) * U)
for nom, (x, y), r in [('sous-cadran', (130, 84), 50), ('tourbillon', (130, 182), 42), ('cage', (130, 182), 28.5),
                       ('lune', (58, 172), 20), ('reserve', (210, 96), 30)]:
    X, Y = mm(x, y); print(f"  {nom:12s} centre ({X:+6.2f} ; {Y:+6.2f}) mm  rayon {r*U:5.2f} mm")

# ---- 2. Rouage de finissage ----
z_bar, z_c, p_c, z_m, p_m, p_s = 80, 80, 12, 75, 10, 10
r_cs = Fr(z_c, p_m) * Fr(z_m, p_s)
print(f"\nCentre -> seconde : ({z_c}/{p_m}) x ({z_m}/{p_s}) = {z_c/p_m:g} x {z_m/p_s:g} = {r_cs}")
print(f"Barillet : 1 tr / ({p_c}/{z_bar} h) = {float(Fr(z_bar, p_c)):.4f} tr/h de centre par tr de barillet -> 1 tr / {Fr(z_bar,p_c)} h = 6 h 40")
m = 0.20
e1 = m * (z_c + p_m) / 2; e2 = m * (z_m + p_s) / 2; e0 = m * (z_bar + p_c) / 2
print(f"Entraxes m{m}: centre-moyenne {e1:.2f} mm, moyenne-seconde {e2:.2f} mm, barillet-centre {e0:.2f} mm")
yc, ys = 7.84, -8.87; d = yc - ys
a = (e1**2 - e2**2 + d**2) / (2 * d); h = math.sqrt(e1**2 - a**2)
print(f"Roue moyenne : ({h:+.3f} ; {yc - a:+.3f}) mm")

# ---- 3. Tourbillon ----
z_fix, p_e, z_ech = 96, 8, 15
rel = Fr(z_fix, p_e)
print(f"\nPignon d'echappement / cage : {z_fix}/{p_e} = {rel} tr par tour de cage -> {rel} tr/min")
alt = rel * z_ech * 2
print(f"Alternances : {rel} x {z_ech} x 2 = {alt}/min = {alt*60}/h = {alt*60/7200} Hz")
m2 = 0.08; e_t = m2 * (z_fix + p_e) / 2
print(f"Entraxe roue fixe - pignon d'echappement : {e_t:.2f} mm ; cage r 4.86 -> rayon max roue d'echappement {4.86 - e_t:.2f} mm")

# ---- 4. Minuterie ----
r_min = Fr(30, 10) * Fr(32, 8)
print(f"\nMinuterie : (30/10) x (32/8) = {r_min}   entraxes m0.1 : {0.1*(10+30)/2:.2f} / {0.1*(8+32)/2:.2f} mm")
