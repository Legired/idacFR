"""Textures « texte seul » (le texte sur fond transparent) : on redessine le texte français
dans le style relevé sur l'original (dégradé, contour, lueur), sans rien effacer.
Usage : python seul.py <in> <sortie> [préfixes...]"""
import sys, os, json, re
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, '@RACINE@'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uitexte import calque_texte
from stamps import ZONES, JA, trad

def est_seul(a, zs):
    op = a[..., 3] > 20
    if op.sum() == 0: return False
    m = np.zeros(op.shape, bool)
    for z in zs:
        x1, y1, x2, y2 = z['xyxy']; dx, dy = int((x2 - x1) * .12) + 6, int((y2 - y1) * .25) + 6
        m[max(0, y1 - dy):y2 + dy, max(0, x1 - dx):x2 + dx] = True
    if (op & m).sum() / op.sum() <= 0.85: return False
    # dans les boîtes, il doit rester du vide entre les lettres (sinon le texte est posé sur une forme : pastille, bandeau…)
    for z in zs:
        x1, y1, x2, y2 = z['xyxy']
        if (a[y1:y2, x1:x2, 3] > 200).mean() > 0.62: return False
    return True

def style(a, box):
    """Relève remplissage (dégradé), contour (épaisseur) et halo/ombre sur les lettres d'origine."""
    x1, y1, x2, y2 = box; h = max(1, y2 - y1)
    r = a[y1:y2, x1:x2]; al = r[..., 3]; rgb = r[..., :3].astype(np.float32)
    gl = (al > 200).astype(np.uint8)
    if gl.sum() < 20: return dict(fill=(255, 255, 255))
    dt = cv2.distanceTransform(cv2.copyMakeBorder(gl, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0), cv2.DIST_L2, 3)[1:-1, 1:-1]
    px = rgb[gl > 0]; d = dt[gl > 0]
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    _, lab, cen = cv2.kmeans(px, 2, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    lab = lab.ravel()
    prof = [d[lab == k].mean() if (lab == k).any() else 0 for k in (0, 1)]
    kf = int(np.argmax(prof)); ko = 1 - kf
    st = {}
    if np.abs(cen[0] - cen[1]).max() > 90 and (lab == ko).mean() > 0.12:
        st['contour'] = tuple(int(v) for v in cen[ko]); st['ep'] = max(1, min(int(h * 0.07), int(np.median(d[lab == ko]) * 1.5)))
        coeur = np.zeros_like(gl, bool); coeur[gl > 0] = lab == kf
    else:
        coeur = gl.astype(bool)
    ys = np.where(coeur)[0]
    rows = np.arange(gl.shape[0])[:, None]
    haut = np.median(rgb[coeur & (rows <= np.percentile(ys, 30))], 0); bas = np.median(rgb[coeur & (rows >= np.percentile(ys, 70))], 0)
    st['fill'] = tuple(int(v) for v in np.median(rgb[coeur], 0))
    if np.abs(haut - bas).max() > 45: st['degrade'] = (tuple(int(v) for v in haut), tuple(int(v) for v in bas))
    halo = (al > 10) & (al < 160)
    if halo.sum() > gl.sum() * 0.3:
        st['halo'] = tuple(int(v) for v in np.median(rgb[halo], 0)); st['rayon'] = max(2, int(h * 0.08)); st['halo_a'] = float(np.median(al[halo]) / 255)
    st['h'] = h
    # inclinaison (italique) : la pente qui rend les traits verticaux les plus nets
    best, bs = 0.0, -1
    hh, ww = gl.shape
    for sh in np.arange(-0.1, 0.42, 0.04):
        M = np.float32([[1, sh, -sh * hh / 2], [0, 1, 0]])
        col = cv2.warpAffine(gl, M, (ww, hh)).sum(0).astype(np.float64)
        sc = (col ** 2).sum()
        if sc > bs: bs, best = sc, sh
    if best >= 0.14: st['italique'] = float(best)
    return st

def equilibrer(txt, n):
    """Coupe en n lignes de longueurs proches, sans couper les mots."""
    mots = txt.split(); 
    if n <= 1 or len(mots) < 2: return txt
    n = min(n, len(mots)); cible = len(txt) / n; L, cur = [], ''
    for w in mots:
        if cur and len(L) < n - 1 and len(cur) + 1 + len(w) / 2 > cible: L.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    return '\n'.join(L + [cur])

def dessiner(txt, police, t, st):
    if '\n' in txt:
        cs = [dessiner(l, police, t, st) for l in txt.split('\n')]
        W = max(c.width for c in cs); gap = int(t * 0.15); H = sum(c.height for c in cs) + gap * (len(cs) - 1)
        out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); y = 0
        for c in cs: out.alpha_composite(c, ((W - c.width) // 2, y)); y += c.height + gap
        return out
    k = t / st.get('h', t)
    ep = int(round(st.get('ep', 0) * k)) if st.get('contour') else 0
    c = calque_texte(txt, police, t, st['fill'], st.get('contour'), ep, None, 0, st.get('italique', 0.0), st.get('degrade'))
    if st.get('halo'):
        R = max(2, int(st['rayon'] * k)); W, H = c.width + 4 * R, c.height + 4 * R
        base = Image.new('RGBA', (W, H), (0, 0, 0, 0)); base.alpha_composite(c, (2 * R, 2 * R))
        m = np.array(base.getchannel('A')); m = cv2.dilate(m, np.ones((R | 1, R | 1), np.uint8)); m = cv2.GaussianBlur(m, (0, 0), R)
        g = np.zeros((H, W, 4), np.uint8); g[..., :3] = st['halo']; g[..., 3] = np.clip(m * min(1, st['halo_a'] * 1.6), 0, 255)
        out = Image.fromarray(g); out.alpha_composite(base); c = out
    return c

def ajuste(txt, police, bw, bh, st):
    """Plus grande taille ; si le texte est trop large, on le condense (jusqu'à 60 %) avant de réduire."""
    n = txt.count('\n') + 1
    for t in range(int(bh * 0.95 / n), 7, -1):
        c = dessiner(txt, police, t, st)
        if c.height > bh * (1.6 if n == 1 else 1.12): continue
        if c.width <= bw: return c
        if bw / c.width >= 0.6: return c.resize((bw, c.height), Image.LANCZOS)
    return None

EXCLUS = [l.strip() for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'exclus.txt'), encoding='utf-8') if l.strip() and not l.startswith('#')]
MODE = ['ok']
def traiter(src, dst, police='gothique'):
    nom = os.path.basename(src)
    if any(nom.startswith(e) for e in EXCLUS): return 'exclu'
    zs = [z for z in ZONES.get(nom, []) if JA.search(z['texte'] or '')]
    if not zs: return 'sans'
    a = np.array(Image.open(src).convert('RGBA'))
    H, W = a.shape[:2]
    seul = est_seul(a, zs)
    garde = a.copy()
    if seul:
        # texte sur transparent : on retire les lettres japonaises, le reste (latin, décor) est gardé
        for z in zs:
            x1, y1, x2, y2 = z['xyxy']; garde[max(0, y1 - 4):y2 + 4, max(0, x1 - 4):x2 + 4, 3] = 0
    else:
        # texte sur un décor : fond effacé par LaMa, seulement dans les boîtes (fondu), alpha d'origine
        lp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lama', nom)
        if not os.path.exists(lp): return 'fond'
        ef = np.array(Image.open(lp).convert('RGB').resize((W, H)))
        m = np.zeros((H, W), np.uint8)
        for z in zs:
            x1, y1, x2, y2 = z['xyxy']; m[max(0, y1 - 6):y2 + 6, max(0, x1 - 6):x2 + 6] = 255
        m = cv2.GaussianBlur(m, (9, 9), 0).astype(np.float32)[..., None] / 255
        garde[..., :3] = (a[..., :3] * (1 - m) + ef * m).astype(np.uint8)
    out = Image.fromarray(garde)
    MODE[0] = 'ok' if seul else 'ok-fond'
    for z in zs:
        fr = trad(z['texte'])
        if not fr: return 'manque:' + z['texte']
        x1, y1, x2, y2 = z['xyxy']
        # une icône collée au début de la boîte (t-shirt, voiture) : on démarre après le premier vide
        col = (a[y1:y2, x1:x2, 3] > 60).any(0)
        for i in range(2, int(len(col) * 0.3)):
            if col[:i].any() and not col[i:i + 4].any(): x1 = x1 + i + 4 + int(np.argmax(col[i + 4:])); break
        bw, bh = x2 - x1, y2 - y1
        # nombre de rangées réelles (segments à des hauteurs différentes)
        nl = 1
        if z.get('sens') != 'v' and z.get('lines'):
            cs = sorted((np.mean([p[1] for p in L]), max(p[1] for p in L) - min(p[1] for p in L)) for L in z['lines'])
            nl = 1 + sum(1 for (y0, h0), (y1_, _) in zip(cs, cs[1:]) if y1_ - y0 > 0.6 * max(h0, 1))
        if nl > 1:
            fr = equilibrer(fr, nl)
            st = style(a, (z['xyxy'][0], z['xyxy'][1], z['xyxy'][2], z['xyxy'][1] + (z['xyxy'][3] - z['xyxy'][1]) // nl))
            st['h'] = st.get('h', 1)
        else: st = style(a, z['xyxy'])
        # ancrage d'origine : collé à gauche, à droite, ou centré
        gauche, droite = x1 < W * 0.08, x2 > W * 0.92
        if len(zs) == 1 and not (gauche and droite):
            largeur = (W - x1 - 2) if gauche else (x2 - 2) if droite else max(bw, int(2 * min(x1 + bw / 2, W - x1 - bw / 2)) - 4)
        else: largeur = bw if len(zs) > 1 else int(W * 0.96)
        c = ajuste(fr, police, max(bw, largeur), bh, st)
        if c is None: return 'long'
        x = x1 if gauche and not droite else (x2 - c.width if droite and not gauche else (x1 + x2 - c.width) // 2)
        x = min(max(0, x), W - c.width); y = min(max(0, (y1 + y2 - c.height) // 2), max(0, H - c.height))
        out.alpha_composite(c, (x, y))
    out.save(dst); return MODE[0]

if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]; pref = tuple(sys.argv[3:]) or ('',)
    os.makedirs(dst, exist_ok=True)
    from collections import Counter
    c = Counter()
    for f in sorted(ZONES):
        if 'ChatStamp' in f or not f.startswith(pref) or not os.path.exists(os.path.join(src, f)): continue
        try: r = traiter(os.path.join(src, f), os.path.join(dst, f))
        except Exception as e: r = 'erreur ' + repr(e)[:80]
        c[r.split(':')[0]] += 1
        if r not in ('ok', 'sans', 'fond'): print(f, r)
    print(dict(c))
