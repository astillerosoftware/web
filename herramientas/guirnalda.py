"""Genera la guirnalda de Navidad de la web (navidad/guirnalda.svg y navidad/luces-a.svg / luces-b.svg).
Ramas de pino en ondas, piñas, bayas y bolas; las luces van aparte para hacerlas parpadear con CSS.
Uso: python3 herramientas/guirnalda.py   (desde la raíz del repositorio)"""
import math, random
random.seed(7)
W, H = 480, 96          # una onda completa; se repite en horizontal sin costuras
Y0, CAIDA = 14, 30      # altura en los extremos y cuánto cuelga en el centro

def cuerda(x):
    return Y0 + CAIDA * math.sin(math.pi * x / W)
def tangente(x):
    return math.atan2(CAIDA * math.pi / W * math.cos(math.pi * x / W), 1)

VERDES_OSC = ["#0d2014", "#10261a", "#132b1d", "#163021"]
VERDES_MED = ["#1b3a26", "#1f412b", "#24492f", "#284f33", "#22443a"]
VERDES_CLA = ["#30603a", "#376a40", "#3f7446", "#4a7e4e"]
f = lambda v: f"{v:.1f}"

def aguja(px, py, cx_, cy_, ex, ey, col, w):
    return f'<path d="M{f(px)} {f(py)}Q{f(cx_)} {f(cy_)} {f(ex)} {f(ey)}" stroke="{col}" stroke-width="{w:.2f}"/>'

def agujas():
    capas = {0: [], 1: [], 2: [], 3: []}
    x = -20
    while x < W + 20:
        cx, cy, ang = x, cuerda(x), tangente(x)
        for _ in range(10):
            off = max(-11, min(11, random.gauss(0, 5.5)))
            px = cx - math.sin(ang) * off + random.uniform(-1.5, 1.5)
            py = cy + math.cos(ang) * off
            lado = random.choice([-1, 1])
            a = ang + lado * random.uniform(0.45, 1.35) + random.uniform(-.15, .35)
            L = random.uniform(7, 12.5)
            ex, ey = px + math.cos(a) * L, py + math.sin(a) * L * 0.85 + random.uniform(0, 2.2)
            qx, qy = (px + ex) / 2 + random.uniform(-1.2, 1.2), (py + ey) / 2 + random.uniform(0, 1.4)
            capa = 0 if off > 2.5 else (2 if off < -3 else 1)
            col = random.choice([VERDES_OSC, VERDES_MED, VERDES_CLA][capa])
            w = random.uniform(1.05, 1.6)
            for d in (0, -W, W):
                if d == 0 or (d < 0 and px > W - 24) or (d > 0 and px < 24):
                    capas[capa].append(aguja(px + d, py, qx + d, qy, ex + d, ey, col, w))
                    # escarcha: solo en algunas puntas de la cara de arriba
                    if capa == 2 and random.random() < .10:
                        capas[3].append(f'<path d="M{f(ex+d-(ex-qx)*.35)} {f(ey-(ey-qy)*.35)}L{f(ex+d)} {f(ey)}" stroke="#e8f1ee" stroke-width="{w*.9:.2f}" opacity=".55"/>')
        x += 2.0
    return capas

def lazo(cx, cy):
    return (f'<g transform="translate({f(cx)} {f(cy)})">'
            '<path d="M-1 2C-6 10-8 18-11 24l4-1 2 3c2-7 4-14 6-22z" fill="url(#terciopeloOsc)"/>'
            '<path d="M1 2C6 10 8 18 11 24l-4-1-2 3C3 19 1 12-1 4z" fill="url(#terciopeloOsc)"/>'
            '<path d="M-2 0C-10-9-20-8-19 0c1 7 11 6 17 2z" fill="url(#terciopelo)"/>'
            '<path d="M2 0C10-9 20-8 19 0c-1 7-11 6-17 2z" fill="url(#terciopelo)"/>'
            '<path d="M-16-2c3-3 8-3 11 0" stroke="#ff9a8a" stroke-width=".9" fill="none" opacity=".55"/>'
            '<path d="M5-2c3-3 8-3 11 0" stroke="#ff9a8a" stroke-width=".9" fill="none" opacity=".45"/>'
            '<rect x="-3.6" y="-3.4" width="7.2" height="7" rx="2.2" fill="url(#terciopelo)" stroke="#5a0f0c" stroke-width=".5"/>'
            '</g>')

def pina(cx, cy, rot, esc=1.0):
    p = [f'<g transform="translate({f(cx)} {f(cy)}) rotate({rot}) scale({esc})">',
         '<ellipse cx="0" cy="9" rx="6.2" ry="10.5" fill="url(#pina)"/>']
    for fila in range(6):
        yy = 1 + fila * 3.2
        n = 3 if fila % 2 else 2
        for k in range(n):
            xx = (k - (n - 1) / 2) * 3.6
            p.append(f'<path d="M{f(xx-2.2)} {f(yy)}q2.2 3.2 4.4 0" fill="none" stroke="#2a1508" stroke-width=".9" opacity=".75"/>')
    p.append('<ellipse cx="-2" cy="5" rx="1.6" ry="4" fill="#d9a46a" opacity=".25"/></g>')
    return "".join(p)

def bayas(cx, cy):
    out = []
    for dx, dy, r in ((0, 0, 2.6), (3.6, 1.4, 2.3), (1.4, 3.6, 2.2)):
        out.append(f'<circle cx="{f(cx+dx)}" cy="{f(cy+dy)}" r="{r}" fill="url(#baya)"/>')
        out.append(f'<circle cx="{f(cx+dx-.8)}" cy="{f(cy+dy-.9)}" r=".7" fill="#fff" opacity=".8"/>')
    return "".join(out)

def bola(cx, cy, colores, hilo=10):
    gid = colores
    return (f'<path d="M{f(cx)} {f(cy-hilo)}V{f(cy-7.5)}" stroke="#c9a45c" stroke-width=".8"/>'
            f'<rect x="{f(cx-2.6)}" y="{f(cy-9.2)}" width="5.2" height="3.4" rx=".8" fill="url(#oroTapa)"/>'
            f'<circle cx="{f(cx)}" cy="{f(cy)}" r="8" fill="url(#{gid})"/>'
            f'<ellipse cx="{f(cx-2.8)}" cy="{f(cy-3)}" rx="2.4" ry="1.5" transform="rotate(-35 {f(cx-2.8)} {f(cy-3)})" fill="#fff" opacity=".75"/>'
            f'<circle cx="{f(cx+3)}" cy="{f(cy+3.4)}" r="1.1" fill="#fff" opacity=".25"/>')

DEFS = '''<defs>
<radialGradient id="pina" cx=".4" cy=".3" r=".8"><stop offset="0" stop-color="#9a6234"/><stop offset=".55" stop-color="#6e3f1d"/><stop offset="1" stop-color="#3b1f0c"/></radialGradient>
<radialGradient id="baya" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#ff6a5a"/><stop offset=".5" stop-color="#c3241c"/><stop offset="1" stop-color="#6d0d0a"/></radialGradient>
<radialGradient id="lacre" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#e86a58"/><stop offset=".45" stop-color="#a8322d"/><stop offset="1" stop-color="#4e1210"/></radialGradient>
<radialGradient id="oro" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#fff1c4"/><stop offset=".4" stop-color="#d9b25e"/><stop offset="1" stop-color="#6e4f17"/></radialGradient>
<radialGradient id="marino" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#6e8fb5"/><stop offset=".45" stop-color="#1f3d63"/><stop offset="1" stop-color="#0a1522"/></radialGradient>
<linearGradient id="terciopelo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d4473c"/><stop offset=".55" stop-color="#a8322d"/><stop offset="1" stop-color="#5e1411"/></linearGradient>
<linearGradient id="terciopeloOsc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8e2622"/><stop offset="1" stop-color="#4a0e0b"/></linearGradient>
<linearGradient id="oroTapa" x1="0" x2="1"><stop offset="0" stop-color="#8a6a2a"/><stop offset=".5" stop-color="#f3dc9c"/><stop offset="1" stop-color="#8a6a2a"/></linearGradient>
<filter id="sombra" x="-10%" y="-10%" width="120%" height="140%"><feDropShadow dx="0" dy="2.2" stdDeviation="1.8" flood-color="#000" flood-opacity=".35"/></filter>
</defs>'''

capas = agujas()
partes = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">', DEFS,
          '<g filter="url(#sombra)">',
          # cordón por debajo de las ramas
          f'<path d="M-10 {f(cuerda(-10))}' + "".join(f'L{x} {f(cuerda(x))}' for x in range(0, W + 11, 8)) + '" fill="none" stroke="#0e2014" stroke-width="5" stroke-linecap="round"/>',
          '<g fill="none" stroke-linecap="round">', *capas[0], *capas[1], *capas[2], *capas[3], '</g>',
          # adornos: en el empalme (x=0 y x=W) piñas y bola dorada; en el centro, bola lacre; bayas repartidas
          pina(-7, cuerda(0) + 3, 24, .9), pina(W - 7, cuerda(W) + 3, 24, .9),
          pina(7, cuerda(0) + 4, -22, .8), pina(W + 7, cuerda(W) + 4, -22, .8),
          lazo(0, cuerda(0) - 1), lazo(W, cuerda(W) - 1),
          bayas(W * .25, cuerda(W * .25) + 2), bayas(W * .75 - 6, cuerda(W * .75) + 1),
          bayas(W * .5 + 16, cuerda(W * .5) - 2), bayas(W * .5 - 22, cuerda(W * .5) + 1),
          '</g>',
          bola(0, cuerda(0) + 42, "oro", 22), bola(W, cuerda(W) + 42, "oro", 22),
          bola(W / 2, cuerda(W / 2) + 22, "lacre", 10),
          bola(W * .32, cuerda(W * .32) + 17, "marino", 7), bola(W * .69, cuerda(W * .69) + 17, "marino", 7),
          '</svg>']
open("navidad/guirnalda.svg", "w").write("\n".join(partes))

# luces: bombillas cálidas sobre el cordón, en dos juegos que parpadean alternos
def luces(fase):
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>'
           '<radialGradient id="halo"><stop offset="0" stop-color="#ffe6a3" stop-opacity=".95"/><stop offset=".35" stop-color="#ffc861" stop-opacity=".45"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>'
           '<radialGradient id="bombilla" cx=".4" cy=".35" r=".7"><stop offset="0" stop-color="#fffbe9"/><stop offset=".5" stop-color="#ffd98a"/><stop offset="1" stop-color="#f0a53a"/></radialGradient></defs>']
    n = 12
    for i in range(n):
        if i % 2 != fase: continue
        x = (i + .5) * W / n
        y = cuerda(x) + 3 + (2 if i % 3 == 0 else -1)
        out.append(f'<circle cx="{f(x)}" cy="{f(y+3)}" r="13" fill="url(#halo)"/>')
        out.append(f'<rect x="{f(x-1.6)}" y="{f(y-3.4)}" width="3.2" height="2.6" rx=".6" fill="#1b2a1e"/>')
        out.append(f'<ellipse cx="{f(x)}" cy="{f(y+2)}" rx="2.6" ry="3.6" fill="url(#bombilla)"/>')
    out.append('</svg>')
    return "".join(out)
open("navidad/luces-a.svg", "w").write(luces(0))
open("navidad/luces-b.svg", "w").write(luces(1))
print("ok")
