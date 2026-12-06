"""Recorta la ilustración de la mascota de Navidad y genera la versión con guiño.
Uso: python3 herramientas/mascota.py ORIGINAL.jpg   (desde la raíz del repositorio)
Salida: mascota-navidad.webp (sin mano), mascota-navidad-guino.webp (guiño y sonrisa) y mascota-navidad-mano.webp (la mano) (360 x 360, fondo transparente)."""
import sys, cv2, numpy as np
img = cv2.imread(sys.argv[1]); h, w = img.shape[:2]
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV); sat = hsv[:, :, 1]

# 1. Recorte con GrabCut: lo saturado (verde, rojo, piel) es seguro; el pelo del gorro, probable.
mask = np.full((h, w), cv2.GC_BGD, np.uint8)
x0, y0, x1, y1 = 195, 70, 900, 850
mask[y0:y1, x0:x1] = cv2.GC_PR_BGD
fg = sat > 60; fg[:y0] = 0; fg[y1:] = 0; fg[:, :x0] = 0; fg[:, x1:] = 0
mask[cv2.erode(fg.astype(np.uint8), np.ones((5, 5))) > 0] = cv2.GC_FGD
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
tex = cv2.GaussianBlur(np.abs(cv2.Laplacian(gray, cv2.CV_32F)), (9, 9), 0)
reg = np.zeros((h, w), bool); reg[250:470, 205:840] = True
mask[(tex > 6) & (sat < 60) & reg] = cv2.GC_PR_FGD
cv2.grabCut(img, mask, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK)
m = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
keep = np.zeros_like(m)
for i in range(1, n):
    if st[i, cv2.CC_STAT_AREA] > 1500: keep[lab == i] = 255
m = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((7, 7)))
# 2. Huecos interiores (brillos de los ojos, etc.): dentro del personaje
ff = 255 - m; msk = np.zeros((h + 2, w + 2), np.uint8); cv2.floodFill(ff, msk, (0, 0), 0)
m[ff > 0] = 255
# 3. Patitas: fuera el borde del pedestal (lo que no es verde)
ypie = 790
m[ypie:][sat[ypie:] < 60] = 0
# 4. Borde suave
m = cv2.erode(m, np.ones((3, 3))); a = cv2.GaussianBlur(m, (5, 5), 0)
ys, xs = np.where(a > 8)
bx0, bx1, by0, by1 = xs.min() - 6, xs.max() + 6, ys.min() - 6, ys.max() + 6
rgba = np.dstack([img, a])[by0:by1, bx0:bx1]
H, W = rgba.shape[:2]; L = max(H, W)
lienzo = np.zeros((L, L, 4), np.uint8); ox = (L - W) // 2; oy = L - H
lienzo[oy:oy + H, ox:ox + W] = rgba
r = cv2.resize(lienzo, (360, 360), interpolation=cv2.INTER_AREA)
cv2.imwrite("mascota-navidad.webp", r, [cv2.IMWRITE_WEBP_QUALITY, 90])

# 5. Versión con guiño: el ojo izquierdo (el que no tapa la mano) cerrado
S = 360
bgr = r[..., :3].astype(np.float32)
blanco = ((cv2.cvtColor(r[..., :3], cv2.COLOR_BGR2HSV)[..., 1] < 45) & (r[..., 2] > 170) & (r[..., 3] > 200)).astype(np.uint8)
blanco[:int(S * .5)] = 0; blanco[int(S * .75):] = 0; blanco[:, :int(S * .3)] = 0; blanco[:, int(S * .8):] = 0  # solo la cara
n, lab, st, cen = cv2.connectedComponentsWithStats(blanco)
ojos = sorted([cen[i] for i in range(1, n) if st[i, 4] > 300], key=lambda c: c[0])
cx, cy = int(ojos[0][0]) + 5, int(ojos[0][1]) + 5
ax, ay = 28, 31
yy, xx = np.mgrid[0:S, 0:S]
d = ((xx - cx) / ax) ** 2 + ((yy - cy) / ay) ** 2
hv = cv2.cvtColor(r[..., :3], cv2.COLOR_BGR2HSV)
anillo = (d > 1.6) & (d < 2.6) & (r[..., 3] > 200) & (hv[..., 0] > 30) & (hv[..., 0] < 90) & (hv[..., 1] > 60)
X = np.stack([np.ones(anillo.sum()), xx[anillo], yy[anillo], (xx[anillo] - cx) ** 2, (yy[anillo] - cy) ** 2], 1)
piel = np.zeros_like(bgr)
for c in range(3):
    coef, *_ = np.linalg.lstsq(X, bgr[..., c][anillo], rcond=None)
    piel[..., c] = coef[0] + coef[1] * xx + coef[2] * yy + coef[3] * (xx - cx) ** 2 + coef[4] * (yy - cy) ** 2
piel += cv2.GaussianBlur(np.random.default_rng(3).normal(0, 7, (S, S)).astype(np.float32), (0, 0), .7)[..., None]
alfa = cv2.GaussianBlur(np.clip((1.3 - d) / .5, 0, 1).astype(np.float32), (0, 0), 1.5)[..., None]
out = bgr * (1 - alfa) + piel * alfa
capa = np.zeros((S, S), np.float32); cv2.ellipse(capa, (cx, cy + 1), (20, 13), 0, 180, 360, 1, -1)
out *= 1 - .05 * cv2.GaussianBlur(capa, (0, 0), 4)[..., None]
def trazo(puntos, grosor):
    l = np.zeros((S * 4, S * 4), np.uint8)
    cv2.polylines(l, [(np.array(puntos) * 4).astype(np.int32)], False, 255, grosor, cv2.LINE_AA)
    return cv2.resize(l, (S, S), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
col = np.array([26, 46, 22], np.float32)
for pts, g in (([(cx - 18 * np.cos(t), cy + 7 - 10 * np.sin(t)) for t in np.linspace(.05, np.pi - .05, 60)], 11),
               ([(cx - 17, cy + 6), (cx - 23, cy + 9.5)], 7), ([(cx + 17, cy + 6), (cx + 23, cy + 9.5)], 7)):
    l = trazo(pts, g); out = out * (1 - l) + col * l
# 6. Boca cerrada y sonriente: se tapa la boca abierta con piel y se dibuja la sonrisa
hsv = cv2.cvtColor(r[..., :3], cv2.COLOR_BGR2HSV)
verde = (hsv[..., 0] > 30) & (hsv[..., 0] < 90) & (hsv[..., 1] > 60) & (r[..., 3] > 200)
boca = (~verde) & (r[..., 3] > 200); boca[:int(S * .62)] = 0; boca[int(S * .8):] = 0
boca[:, :int(S * .42)] = 0; boca[:, int(S * .7):] = 0
n, lab, st, cen = cv2.connectedComponentsWithStats(boca.astype(np.uint8))
i = max(range(1, n), key=lambda k: st[k, 4])
bx, by, bw, bh = st[i, :4]
mx, my = bx + bw / 2, by + bh / 2; bax, bay = bw / 2 + 11, bh / 2 + 12
d2 = ((xx - mx) / bax) ** 2 + ((yy - my) / bay) ** 2
anillo = (d2 > 1.3) & (d2 < 2.4) & verde
X = np.stack([np.ones(anillo.sum()), xx[anillo], yy[anillo], (xx[anillo] - mx) ** 2, (yy[anillo] - my) ** 2], 1)
piel2 = np.zeros_like(bgr)
for c in range(3):
    coef, *_ = np.linalg.lstsq(X, bgr[..., c][anillo], rcond=None)
    piel2[..., c] = coef[0] + coef[1] * xx + coef[2] * yy + coef[3] * (xx - mx) ** 2 + coef[4] * (yy - my) ** 2
piel2 += cv2.GaussianBlur(np.random.default_rng(5).normal(0, 7, (S, S)).astype(np.float32), (0, 0), .7)[..., None]
alfa2 = cv2.GaussianBlur(np.clip((1.25 - d2) / .45, 0, 1).astype(np.float32), (0, 0), 1.5)[..., None]
out = out * (1 - alfa2) + piel2 * alfa2
# sonrisa: curva hacia abajo con hoyuelos en las comisuras, sombra debajo y brillo del labio
sw = bw * .55; arco = [(mx + sw * t, my - 6 + 15 * (1 - t * t) ** .8) for t in np.linspace(-1, 1, 80)]
l = trazo([(x, y + 3) for x, y in arco], 16); l = cv2.GaussianBlur(l, (0, 0), 2.5)[..., None] if l.ndim == 2 else cv2.GaussianBlur(l[..., 0], (0, 0), 2.5)[..., None]
out *= 1 - .22 * l
l = trazo([(x, y + 4) for x, y in arco[12:-12]], 5); out = out * (1 - .35 * l) + np.array([150, 225, 170], np.float32) * .35 * l
l = trazo(arco, 8); out = out * (1 - l) + col * l
for sx in (-1, 1):
    l = trazo([(mx + sx * (sw - 2), my - 1), (mx + sx * (sw + 5), my - 7)], 7); out = out * (1 - l) + col * l
g = r.copy(); g[..., :3] = np.clip(out, 0, 255).astype(np.uint8)
g[..., 3] = np.maximum(g[..., 3], (alfa[..., 0] * 255).astype(np.uint8) * (r[..., 3] > 0))
cv2.imwrite("mascota-navidad-guino.webp", g, [cv2.IMWRITE_WEBP_QUALITY, 90])
print("ojo cerrado en", cx, cy)

# 7. La imagen normal va sin mano: la mano solo sale al guiñar y sonreír.
#    Se quita la mano y se rehace el borde del cuerpo (círculo ajustado al contorno verde).
hsv = cv2.cvtColor(r[..., :3], cv2.COLOR_BGR2HSV)
verde = (hsv[..., 0] > 30) & (hsv[..., 0] < 90) & (hsv[..., 1] > 60) & (r[..., 3] > 200)
mano = (hsv[..., 0] < 28) & (hsv[..., 1] > 40) & (hsv[..., 2] > 120) & (r[..., 3] > 100)
mano[:int(S * .4)] = 0; mano[:, :int(S * .66)] = 0
n, lab, st, _ = cv2.connectedComponentsWithStats(mano.astype(np.uint8))
mano = (lab == max(range(1, n), key=lambda k: st[k, 4])).astype(np.uint8) * 255
mano = cv2.morphologyEx(mano, cv2.MORPH_CLOSE, np.ones((9, 9)))
mano = cv2.dilate(mano, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))) > 0
gorro = ((hsv[..., 1] < 35) & (hsv[..., 2] > 150)) | (((hsv[..., 0] < 10) | (hsv[..., 0] > 165)) & (hsv[..., 1] > 120))
gorro[int(S * .47):] = 0
mano &= ~cv2.dilate(gorro.astype(np.uint8), np.ones((3, 3))).astype(bool)
# círculo del cuerpo: borde exterior del verde por la izquierda y por abajo-derecha
cv2_cont, _ = cv2.findContours(verde.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
pts = max(cv2_cont, key=cv2.contourArea)[:, 0, :].astype(np.float64)
cx0, cy0 = pts[:, 0].mean(), pts[:, 1].mean()
ok = (pts[:, 1] > S * .55) & (pts[:, 1] < S * .82) & (~mano[pts[:, 1].astype(int), pts[:, 0].astype(int)])
ok &= np.hypot(pts[:, 0] - cx0, pts[:, 1] - cy0) > 60
P = pts[ok]
A = np.c_[2 * P[:, 0], 2 * P[:, 1], np.ones(len(P))]; bb = (P ** 2).sum(1)
(ccx, ccy, k), *_ = np.linalg.lstsq(A, bb, rcond=None); rad = np.sqrt(k + ccx ** 2 + ccy ** 2) + 1.5
dist = np.hypot(xx - ccx, yy - ccy)
banda = cv2.dilate(mano.astype(np.uint8), np.ones((31, 31))) > 0
mues = ~mano & verde & (dist < rad - 2) & (xx > ccx + 15) & (yy > S * .5) & (yy < S * .85)
X = np.stack([np.ones(mues.sum()), xx[mues], yy[mues], dist[mues], dist[mues] ** 2], 1)
rell = np.zeros_like(bgr)
for c in range(3):
    coef, *_ = np.linalg.lstsq(X, bgr[..., c][mues], rcond=None)
    rell[..., c] = coef[0] + coef[1] * xx + coef[2] * yy + coef[3] * dist + coef[4] * dist ** 2
rell += cv2.GaussianBlur(np.random.default_rng(7).normal(0, 6, (S, S)).astype(np.float32), (0, 0), .7)[..., None]
suave = cv2.GaussianBlur(mano.astype(np.float32), (0, 0), 3)[..., None]
sm = r.copy().astype(np.float32)
sm[..., :3] = sm[..., :3] * (1 - suave) + rell * suave
borde = np.clip(rad - dist + .5, 0, 1)  # alfa del círculo con borde suavizado
a_nueva = sm[..., 3] * (1 - suave[..., 0]) + 255 * borde * suave[..., 0]
sm[..., 3] = np.where(mano | (suave[..., 0] > .01), np.minimum(a_nueva, np.maximum(sm[..., 3] * (1 - suave[..., 0]), 255 * borde)), sm[..., 3])
# en todo el lado de la mano, el borde del cuerpo es el círculo (sin restos de dedos ni escalones)
gd = cv2.dilate(gorro.astype(np.uint8), np.ones((5, 5))).astype(bool)
zona = (xx > ccx + 40) & (yy > S * .38) & ((yy < S * .84) | ((yy < S * .9) & (xx > S * .74))) & ~gd
hueco = zona & (dist < rad) & (r[..., 3] < 200)
sm[..., :3][hueco] = rell[hueco]
sm[..., 3] = np.where(zona, np.where(dist < rad - 1, np.maximum(sm[..., 3], 255 * hueco), 255 * borde * (sm[..., 3] > 0) + 255 * borde * hueco), sm[..., 3])
sm[..., 3] = np.where(zona, np.minimum(sm[..., 3], 255 * borde), sm[..., 3])
cv2.imwrite("mascota-navidad.webp", np.clip(sm, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 90])
print("cuerpo", round(ccx), round(ccy), round(rad))

# 8. La cara del guiño, también sin mano; y la mano, en su propia capa para que salude
quitar = mano | (zona & (dist > rad - 8)) | hueco
g2 = np.where(quitar[..., None], np.clip(sm, 0, 255).astype(np.uint8), g)
cv2.imwrite("mascota-navidad-guino.webp", g2, [cv2.IMWRITE_WEBP_QUALITY, 90])
x0, y0, w0, h0 = cv2.boundingRect(mano.astype(np.uint8))
pm = (hsv[..., 0] < 30) & (hsv[..., 1] > 45) & (hsv[..., 2] > 70) & ~gd
caja = np.zeros_like(pm); caja[y0:y0 + h0, x0:x0 + w0] = 1; pm &= caja.astype(bool)
pm = cv2.morphologyEx(pm.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))  # fuera hebras del gorro
n, lab, st, _ = cv2.connectedComponentsWithStats(pm.astype(np.uint8))
pm = (lab == max(range(1, n), key=lambda k: st[k, 4])).astype(np.uint8) * 255
ff = 255 - pm; msk = np.zeros((S + 2, S + 2), np.uint8); cv2.floodFill(ff, msk, (0, 0), 0); pm[ff > 0] = 255
am = cv2.GaussianBlur(pm.astype(np.float32), (0, 0), .8) / 255
capa_mano = r.copy(); capa_mano[..., 3] = (r[..., 3] * am).astype(np.uint8)
cv2.imwrite("mascota-navidad-mano.webp", capa_mano, [cv2.IMWRITE_WEBP_QUALITY, 90])
ys, xs = np.where(pm > 0); mu = xs[ys > ys.max() - 6].mean()
print("muñeca (transform-origin): %.0f%% %.0f%%" % (100 * mu / S, 100 * ys.max() / S))
