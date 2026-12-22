"""Bulles corrigées à la main : efface tout le texte sombre de la bulle (au point donné) et écrit la traduction."""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, '@RACINE@'); import bulles
def corriger(src, dst, px, py, fr, t_max=34):
    im = Image.open(src).convert('RGBA'); a = np.array(im); rgb = a[..., :3].copy(); al = a[..., 3]
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    clair = ((g > 170) & (al > 0)).astype(np.uint8)
    n, lab = cv2.connectedComponents(clair)
    ys, xs = np.where(clair > 0); d = (xs - px) ** 2 + (ys - py) ** 2; i = np.argmin(d)
    inter = (lab == lab[ys[i], xs[i]]).astype(np.uint8)
    cs, _ = cv2.findContours(inter, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    plein = np.zeros_like(inter); cv2.drawContours(plein, cs, -1, 1, -1)
    coeur = cv2.erode(plein, np.ones((15, 15), np.uint8))
    texte = cv2.dilate(((g < 200) & (coeur > 0)).astype(np.uint8), np.ones((5, 5), np.uint8)) & cv2.erode(plein, np.ones((5, 5), np.uint8))
    rgb[texte > 0] = 255
    zone = cv2.erode(plein, np.ones((25, 25), np.uint8)).astype(bool)
    yy, xx = np.where(zone); cx, cy = int(xx.mean()), int(yy.mean())
    mots = fr.upper().split()
    for t in range(t_max, 9, -1):
        r = bulles.essai(zone, mots, t, cx, cy)
        if r: break
    lignes, lh = r
    out = Image.fromarray(np.dstack([rgb, al])); dr = ImageDraw.Draw(out); f = bulles.police(t)
    for txt, c, top in lignes:
        dr.text((c, top + lh // 2), txt.replace('\u00a0', ' '), font=f, fill=(0, 0, 0, 255), anchor='mm', stroke_width=max(1, int(t * .12)), stroke_fill=(255, 255, 255, 255))
    out.save(dst); print(dst, t, len(lignes))
if __name__ == '__main__':
    corriger(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
