# Mise en page du texte dans les bulles : mesure la forme réelle de la bulle sur l'image effacée
# et prend la plus grande taille de police dont toutes les lignes tiennent dedans.
import numpy as np, cv2, re
from PIL import Image, ImageDraw, ImageFont
FONT = 'C:/Windows/Fonts/comicbd.ttf'
_fc = {}
CHEMIN = None  # image d'origine en cours (pour sa transparence)

def police(t):
    if t not in _fc: _fc[t] = ImageFont.truetype(FONT, t)
    return _fc[t]

def zone_bulle(clean, box):
    """Masque de la zone où écrire, et son centre (cx, cy)."""
    g = cv2.cvtColor(clean, cv2.COLOR_RGB2GRAY)
    x1, y1, x2, y2 = box
    H, W = g.shape
    blanc = (g >= 185)
    try:
        al = np.array(Image.open(CHEMIN).convert('RGBA'))[..., 3]
        if al.shape == g.shape: blanc &= al > 0  # le fond transparent n'est pas une bulle
    except Exception: pass
    blanc = blanc.astype(np.uint8)
    cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
    bw, bh = max(1, x2 - x1), max(1, y2 - y1)
    blanc[max(0, cy - bh // 4): cy + bh // 4 + 1, max(0, cx - bw // 4): cx + bw // 4 + 1] = 1
    n, lab = cv2.connectedComponents(blanc)
    l = lab[min(cy, H - 1), min(cx, W - 1)]
    m = (lab == l) if l else np.zeros((H, W), bool)
    louche = not l or m.sum() > 12 * bw * bh
    if not louche:
        ys, xs = np.where(m)
        # la zone blanche doit rester autour du texte d'origine : sinon c'est le dessin qui s'y mêle
        larg = xs.max() - xs.min(); haut = ys.max() - ys.min()
        louche = larg > max(4 * bw, 1.6 * bh, 160) or haut > max(3.5 * bh, 4 * bw, 160) or abs(xs.mean() - cx) > max(1.2 * bw, 0.5 * bh, 50) or abs(ys.mean() - cy) > max(bh, bw, 50)
    if louche:
        # bulle non fermée (contour interrompu, dessin très blanc) : ellipse autour du texte d'origine
        yy, xx = np.ogrid[:H, :W]
        ax, ay = max(bw * 1.2, bh * 0.5, 50), max(bh * 0.7, bw * 0.6, 35)
        ell = ((xx - cx) / ax) ** 2 + ((yy - cy) / ay) ** 2 <= 1
        m = (m & ell) if l else ell
        k = 3
        return cv2.erode(m.astype(np.uint8), np.ones((k, k), np.uint8)).astype(bool), (cx, cy)
    k = max(3, int(min(bw, bh, 400) * 0.045)) | 1
    m = cv2.erode(m.astype(np.uint8), np.ones((k, k), np.uint8)).astype(bool)
    ys, xs = np.where(m)
    return m, ((int(xs.mean()), int(ys.mean())) if len(xs) else (cx, cy))

def largeur_bande(m, y0, y1, cx):
    if y0 < 0 or y1 > m.shape[0]: return 0, cx
    col = m[y0:y1].all(0)
    if not col[cx]:
        idx = np.where(col)[0]
        if not len(idx): return 0, cx
        cx = idx[np.argmin(abs(idx - cx))]
    a = cx
    while a > 0 and col[a - 1]: a -= 1
    b = cx
    while b < len(col) - 1 and col[b + 1]: b += 1
    return b - a + 1, (a + b) // 2

def essai(m, mots, t, cx, cy):
    f = police(t); lh = int(t * 1.22); esp = f.getlength(' ')
    L = [f.getlength(w) for w in mots]
    for n in range(1, len(mots) + 1):
        top = cy - n * lh // 2
        bandes = [largeur_bande(m, top + i * lh, top + (i + 1) * lh, cx) for i in range(n)]
        lignes, i = [], 0
        for wmax, c in bandes:
            if i >= len(mots): break
            if L[i] > wmax: break
            cur, w = [mots[i]], L[i]; i += 1
            while i < len(mots) and w + esp + L[i] <= wmax:
                cur.append(mots[i]); w += esp + L[i]; i += 1
            lignes.append((' '.join(cur), c, top + len(lignes) * lh))
        if i >= len(mots): return lignes, lh
    return None

VOY = set('AEIOUYÀÂÄÉÈÊËÎÏÔÖÙÛÜ')
def couper(mot):
    """Coupe un mot long en deux (syllabe approximative : voyelle | consonne+voyelle), avec trait d'union."""
    lettres = [i for i, c in enumerate(mot) if c.isalpha()]
    if len(lettres) < 8: return [mot]
    n = len(mot); best = None
    for i in range(3, n - 3):
        if mot[i - 1] in VOY and mot[i] not in VOY and mot[i].isalpha() and i + 1 < n and mot[i + 1] in VOY:
            if best is None or abs(i - n / 2) < abs(best - n / 2): best = i
        elif mot[i - 1].isalpha() and mot[i].isalpha() and mot[i - 1] not in VOY and mot[i] not in VOY and mot[i - 1] != mot[i] and best is None:
            pass
    if best is None:
        for i in range(3, n - 3):
            if mot[i - 1] == mot[i] and mot[i] not in VOY: best = i; break  # double consonne : INTÉRES|SANT
    if best is None: return [mot]
    return [mot[:best] + '-', mot[best:]]

def mise_en_page(clean, box, texte, t_max, zone=None):
    m, (cx, cy) = zone or zone_bulle(clean, box)
    if not m.any(): return None
    mots = texte.upper().replace('\n', ' ').split()
    def chercher(ms, bas):
        for t in range(int(t_max), bas, -1):
            r = essai(m, ms, t, cx, cy)
            if r: return t, r
        return None
    res = chercher(mots, 7)
    if res is None or res[0] < 0.75 * t_max:
        coupe = [x for w in mots for x in (couper(w) if len(w) >= 8 else [w])]
        if coupe != mots:
            r2 = chercher(coupe, res[0] + 2 if res else 7)
            if r2 and (res is None or r2[0] >= res[0] + 3): res = r2
    if res: return res
    m2 = np.ones_like(m)
    for t in range(14, 7, -1):
        r = essai(m2, mots, t, cx, cy)
        if r: return t, r
    return None

def rendu(img, regions, original_img=None, **kw):
    out = Image.fromarray(img); d = ImageDraw.Draw(out)
    # 1. zones de chaque phrase ; les phrases d'une même bulle sont fusionnées (ordre de lecture japonais)
    items = []
    for r in regions:
        tr = (r.translation or '').strip()
        if not tr or re.search('[\u3040-\u30ff\u3400-\u9fff]', tr): continue
        x, y, w, h = [int(v) for v in r.xywh]
        box = (x, y, x + w, y + h); z = zone_bulle(img, box)
        items.append({'box': box, 'tr': tr, 'z': z, 't': int(r.font_size), 'v': r.direction != 'h'})
    groupes = []
    for it in items:
        for gp in groupes:
            m1, m2 = it['z'][0], gp[0]['z'][0]
            inter = (m1 & m2).sum()
            b1, b2 = it['box'], gp[0]['box']
            proches = b1[0] - 25 < b2[2] and b2[0] - 25 < b1[2] and b1[1] - 25 < b2[3] and b2[1] - 25 < b1[3]
            if inter > 0.5 * min(m1.sum(), m2.sum()) or (proches and inter > 0): gp.append(it); break
        else: groupes.append([it])
    for gp in groupes:
        if len(gp) > 1:
            vert = gp[0]['v']
            gp.sort(key=lambda i: (-i['box'][0], i['box'][1]) if vert else (i['box'][1], i['box'][0]))
            x1 = min(i['box'][0] for i in gp); y1 = min(i['box'][1] for i in gp); x2 = max(i['box'][2] for i in gp); y2 = max(i['box'][3] for i in gp)
            box = (x1, y1, x2, y2); tr = ' '.join(i['tr'] for i in gp); z = zone_bulle(img, box); t0 = max(i['t'] for i in gp)
        else:
            box, tr, z, t0 = gp[0]['box'], gp[0]['tr'], gp[0]['z'], gp[0]['t']
        t_max = min(max(26, int(t0 * 1.25)), 64)
        res = mise_en_page(img, box, tr, t_max, z)
        import os as _os
        if _os.environ.get('BULLES_DEBUG'):
            with open(_os.environ['BULLES_DEBUG'], 'a', encoding='utf-8') as _f:
                _f.write(f"{_os.path.basename(str(CHEMIN))}\tbox={box}\tzone={int(z[0].sum())}\tc={z[1]}\tnb={len(gp)}\tt={res[0] if res else None}\t{tr[:40]}\n")
        if not res: continue
        t, (lignes, _lh) = res; f = police(t); sw = max(1, int(t * 0.12))
        for txt, c, top in lignes:
            d.text((c, top + int(t * 1.22) // 2), txt, font=f, fill=(0, 0, 0), anchor='mm', stroke_width=sw, stroke_fill=(255, 255, 255))
    return np.array(out)
