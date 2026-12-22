"""Tampons texturés : effacement du texte par Qwen (seulement dans la zone du texte), puis texte français.
Usage : python stamps_ia.py <in> <sortie>  (lit <sortie>/_manquants.txt pour la liste TEXTURE)"""
import sys, os, re, json
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, '@RACINE@'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qedit, bulles
from stamps import ZONES, JA, trad
from uitexte import POLICES
bulles.FONT = POLICES['gothique_b']; bulles._fc.clear()
CONSIGNE = 'Remove all the text and letters from the image. Keep the speech bubble, its shape, texture, colors and logo exactly unchanged.'

def mots_fr(fr):
    m = []
    for w in fr.split():
        if m and re.fullmatch(r'[!?:;…»‼⁉]+|\.\.\.', w): m[-1] += '\u00a0' + w
        else: m.append(w)
    return m

def traiter(src, dst, fr):
    nom = os.path.basename(src)
    zs = [z for z in ZONES.get(nom, []) if JA.search(z['texte'] or '')]
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'efface-ia', nom)
    if os.path.exists(cache): im, res = Image.open(src).convert('RGBA'), Image.open(cache).convert('RGB')
    else:
        im, res = qedit.editer(src, CONSIGNE, 7); os.makedirs(os.path.dirname(cache), exist_ok=True); res.save(cache)
    a = np.array(im); al = a[..., 3]
    ef = np.array(res.resize(im.size, Image.LANCZOS))
    H, W = al.shape
    x1 = min(z['xyxy'][0] for z in zs); y1 = min(z['xyxy'][1] for z in zs); x2 = max(z['xyxy'][2] for z in zs); y2 = max(z['xyxy'][3] for z in zs)
    m = np.zeros((H, W), np.uint8)
    for z in zs:
        a1, b1, a2, b2 = z['xyxy']; m[max(0, b1 - 10):b2 + 10, max(0, a1 - 10):a2 + 10] = 255
    # + ce que l'IA a changé autour (lignes que le détecteur a ratées) : forte différence près des boîtes
    diff = (np.abs(a[..., :3].astype(int) - ef.astype(int)).max(-1) > 70).astype(np.uint8)
    pres = np.zeros((H, W), np.uint8)
    for z in zs:
        a1, b1, a2, b2 = z['xyxy']; hb = b2 - b1
        pres[max(0, b1 - int(hb * 1.5)):b2 + int(hb * 1.5), max(0, a1 - 20):a2 + 20] = 1
    # on ne garde que les morceaux de différence reliés à une boîte de texte (un logo voisin effacé par l'IA reste intact)
    dd = cv2.dilate(diff & pres, np.ones((5, 5), np.uint8))
    n_, lab_ = cv2.connectedComponents(dd)
    boites = np.zeros((H, W), bool)
    for z in zs:
        a1, b1, a2, b2 = z['xyxy']; boites[b1:b2, a1:a2] = True
    garde = np.isin(lab_, np.unique(lab_[boites & (dd > 0)]))
    m = np.maximum(m, cv2.dilate((garde & (dd > 0)).astype(np.uint8), np.ones((7, 7), np.uint8)) * 255)
    # logo (MF GHOST… rouge/gris foncé) que l'IA a effacé avec le texte : on le protège s'il est loin des lettres claires
    o3 = a[..., :3].astype(int)
    rouge = (o3[..., 0] - np.maximum(o3[..., 1], o3[..., 2]) > 50) & (o3.max(-1) < 170) & (al > 100)   # rouge foncé (logo)
    clair = (o3.min(-1) > 200)
    loin = cv2.dilate(clair.astype(np.uint8), np.ones((31, 31), np.uint8)) == 0
    proteg = cv2.dilate((rouge & loin).astype(np.uint8), np.ones((5, 5), np.uint8))
    m = (m.astype(np.float32) * (1 - proteg)).astype(np.uint8)
    # texte vertical : l'effacement s'arrête sous la dernière ligne claire du texte (le logo en dessous reste)
    for z in zs:
        a1, b1, a2, b2 = z['xyxy']
        if (b2 - b1) > 1.6 * (a2 - a1):
            rows = np.where((o3[b1:b2, a1:a2].min(-1) > 200).sum(1) > 2)[0]
            if len(rows): m[b1 + rows.max() + 10:, a1 - 15:a2 + 15] = 0
    m = cv2.GaussianBlur(m, (21, 21), 0).astype(np.float32)[..., None] / 255
    rgb = (a[..., :3] * (1 - m) + ef * m).astype(np.uint8)
    # l'IA n'a parfois rien effacé : on le voit à la différence quasi nulle dans les boîtes du texte -> inpainting classique
    for z in zs:
        b1x, b1y, b2x, b2y = z['xyxy']; o_ = a[b1y:b2y, b1x:b2x, :3].astype(int); e_ = rgb[b1y:b2y, b1x:b2x].astype(int)
        if o_.size and (np.abs(o_ - e_).mean() < 12 or nom.endswith('_0449.png')):
            lu = o_.mean(-1); med = np.median(lu)
            tr = (np.abs(lu - med) > 60).astype(np.uint8)
            tr = cv2.dilate(tr, np.ones((5, 5), np.uint8))
            mm = np.zeros((H, W), np.uint8); mm[b1y:b2y, b1x:b2x] = tr
            rgb = cv2.inpaint(rgb, mm, 6, cv2.INPAINT_TELEA)
    # zone de mise en page : intérieur du tampon (forme érodée) autour du texte d'origine, jamais sur le bord
    opaque = (al > 200).astype(np.uint8)
    k = max(5, int(min(H, W) * 0.025))
    interieur = cv2.erode(opaque, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1))).astype(bool)
    bw, bh = x2 - x1, y2 - y1
    vertical = bh > 1.6 * bw
    if vertical:  # texte japonais vertical -> on écrit à l'horizontale dans toute la largeur intérieure du tampon
        zx1, zx2, zy1, zy2 = 0, W, y1 - int(bh * 0.05), y2 + int(bh * 0.05)
    else:
        ey = 0.2 if bw > 3 * bh else 0.35   # bandeau plat : on reste dans la bande
        zx1, zx2, zy1, zy2 = x1 - int(bw * 0.12) - 6, x2 + int(bw * 0.12) + 6, y1 - int(bh * ey) - 6, y2 + int(bh * ey) + 6
    zone = np.zeros((H, W), bool); zone[max(0, zy1):min(H, zy2), max(0, zx1):min(W, zx2)] = True
    zone &= interieur
    # fond uni autour du texte (bandeau, bulle blanche…) : on reste sur ce fond
    bmask = np.zeros((H, W), bool)
    for z in zs:
        a1, b1, a2, b2 = z['xyxy']; bmask[b1:b2, a1:a2] = True
    fb = np.median(rgb[bmask], 0)
    simil = np.abs(rgb.astype(int) - fb).sum(-1) < 110
    simil = cv2.morphologyEx(simil.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)).astype(bool)
    n, lab = cv2.connectedComponents(zone.astype(np.uint8))
    if n > 2:
        c0 = lab[min(H - 1, (y1 + y2) // 2), min(W - 1, (x1 + x2) // 2)]
        if c0 == 0: c0 = np.bincount(lab[zone]).argmax()
        zone = lab == c0
    if zone.sum() < 200: return 'zone'
    ys, xs = np.where(zone); cx, cy = int(np.median(xs)), int(np.median(ys))
    # couleurs : contraste garanti avec le fond effacé sous la zone
    fond = rgb[zone].astype(float).mean(0); lum = lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
    fg = (0, 0, 0) if lum(fond) > 140 else (255, 255, 255)   # toujours le contraste maximal, cerné de l'opposé
    st = (255, 255, 255) if lum(fg) < 128 else (0, 0, 0)
    # taille : jamais en dessous d'un seuil lisible (≈7,5 % de la hauteur du tampon) ; si la zone locale est trop petite,
    # on s'étale dans tout l'intérieur du tampon
    t_min = max(14, min(int(H * 0.075), int(max(z['taille'] for z in zs) * 0.9)))
    t_max = min(60, max(int(max(z['taille'] for z in zs) * 1.1), int(H * 0.11)))
    plein = cv2.connectedComponents(interieur.astype(np.uint8))[1]
    cc = plein[cy, cx] if plein[cy, cx] else np.bincount(plein[interieur]).argmax()
    large = (plein == cc)
    if bw > 3 * bh:  # bandeau : l'intérieur, mais seulement à hauteur de la bande
        # hauteur réelle de la bande : rangées de même couleur que le fond sous le texte, au milieu du bandeau
        xc = (x1 + x2) // 2; col = rgb[:, xc - 20:xc + 20].astype(int).mean(1); ref = col[(y1 + y2) // 2]
        ok = np.abs(col - ref).sum(-1) < 90; yc = (y1 + y2) // 2; ha, ba = yc, yc
        while ha > 0 and ok[ha - 1]: ha -= 1
        while ba < H - 1 and ok[ba + 1]: ba += 1
        ha, ba = min(ha, y1), max(ba, y2)
        cap = 0.06 if bh > 1.6 * max(z['taille'] for z in zs) else 0.3   # 2 lignes d'origine : la bande fait la hauteur du texte
        ha, ba = max(ha, y1 - int(bh * cap)), min(ba, y2 + int(bh * cap))
        if ba - ha < (1.05 if cap < 0.1 else 1.5) * bh: ha, ba = max(0, y1 - int(bh * cap)), min(H - 1, y2 + int(bh * cap))   # fond dégradé : marge fixe
        bande = np.zeros((H, W), bool); bande[ha + 3:ba - 2] = True; large &= bande; zone = zone & bande | (large & bande)
        ys_, xs_ = np.where(zone); cx, cy = int(np.median(xs_)), (ha + ba) // 2; zones = None
    zones = [(zone, cx, cy), (large, None, None)] if bw <= 3 * bh else [(zone, cx, cy)]
    mots = mots_fr(fr); res2 = None
    for nmax in ((3 if len(mots) <= 4 else 4 if len(mots) <= 9 else 5), 6):
        for zz, zcx, zcy in zones:
            if zcx is None:
                yy, xx = np.where(zz); zcx, zcy = int(np.median(xx)), int(np.median(yy))
            for t in range(t_max, t_min - 1, -1):
                r = bulles.essai(zz, mots, t, zcx, zcy)
                if r and len(r[0]) <= nmax: res2 = (t, r); break
            if res2: break
        if res2: break
    if not res2:
        for t in range(t_min, 10, -1):
            r = bulles.essai(zones[-1][0], mots, t, *(lambda yy, xx: (int(np.median(xx)), int(np.median(yy))))(*np.where(zones[-1][0])))
            if r: res2 = (t, r); break
    if not res2: return 'long'
    t, (lignes, lh) = res2
    out = Image.fromarray(np.dstack([rgb, al])); d = ImageDraw.Draw(out); f = bulles.police(t)
    for s_, c, top in lignes:
        d.text((c, top + lh // 2), s_.replace('\u00a0', ' '), font=f, fill=fg + (255,), anchor='mm', stroke_width=max(2, int(t * 0.12)), stroke_fill=st + (255,))
    out.save(dst); return 'ok'

if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    L = [l.rstrip('\n').split('\t') for l in open(os.path.join(dst, '_manquants.txt'), encoding='utf-8')]
    for nom, kind, *fr in L:
        if kind != 'TEXTURE': continue
        try: print(nom, traiter(os.path.join(src, nom), os.path.join(dst, nom), fr[0]), flush=True)
        except Exception as e: print(nom, 'ERREUR', repr(e)[:200], flush=True)
