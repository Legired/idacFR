"""Traitement à la main, famille par famille : effacement adapté + style réglé une fois pour toute la famille.
Usage : python familles.py <famille> (écrit dans ui/familles/<famille>/)"""
import sys, os
import numpy as np, json
import cv2
from PIL import Image, ImageFilter, ImageDraw
sys.path.insert(0, '@RACINE@'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uitexte import calque_texte
ICI = os.path.dirname(os.path.abspath(__file__))

def effacer_bandeau(a, box, ref_x=None):
    """Bandeau horizontal : chaque rangée de la zone est interpolée entre ses bords gauche et droit
    (les rayures et dégradés horizontaux sont conservés)."""
    x1, y1, x2, y2 = box
    g, d = a[y1:y2, x1 - 1].astype(np.float32), a[y1:y2, x2].astype(np.float32)
    k = np.linspace(0, 1, x2 - x1, dtype=np.float32)[None, :, None]
    a[y1:y2, x1:x2] = (g[:, None] * (1 - k) + d[:, None] * k).astype(np.uint8)
    return a

def ombre(c, dx=2, dy=3, r=2, coul=(0, 0, 0), op=0.8):
    W, H = c.width + 2 * r + abs(dx) + 4, c.height + 2 * r + abs(dy) + 4
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    m = c.getchannel('A').point(lambda v: int(v * op))
    sh = Image.new('RGBA', c.size, coul + (0,)); sh.putalpha(m)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay.alpha_composite(sh, (r + 2 + max(0, dx), r + 2 + max(0, dy)))
    out.alpha_composite(lay.filter(ImageFilter.GaussianBlur(r)))
    out.alpha_composite(c, (r + 2 + max(0, -dx), r + 2 + max(0, -dy)))
    return out

def poser(img, c, box, align='gauche', dy=0):
    x1, y1, x2, y2 = box
    x = x1 if align == 'gauche' else ((x1 + x2 - c.width) // 2 if align == 'centre' else x2 - c.width)
    y = (y1 + y2 - c.height) // 2 + dy
    img.alpha_composite(c, (max(0, x), max(0, y)))

def ajuster(txt, police, hmax, wmax, **st):
    """Taille pour que la hauteur des capitales colle à hmax ; condensé si trop large (jusqu'à 70 %)."""
    for t in range(int(hmax * 1.45), 6, -1):
        c = calque_texte(txt, police, t, **st)
        if c.height > hmax * 1.25: continue
        if c.width > wmax:
            if wmax / c.width >= 0.7: return c.resize((wmax, c.height), Image.LANCZOS)
            continue
        return c
    return None

# --- familles ---------------------------------------------------------------
def objectif():
    """Bandeaux « クリア条件 » des courses (histoire, spécial, Bunta) -> « Objectif »."""
    st = dict(fill=(255, 240, 150), contour=(70, 35, 0), ep=2, italique=0.28, degrade=((255, 252, 215), (225, 160, 20)))
    for f, box, ref in [('Race__Story__Texture__T_Race_StoryClearTask.png', (58, 0, 192, 33), 205),
                        ('Race__Story__Texture__T_Race_SpecialClearTask.png', (58, 0, 192, 33), 205),
                        ('Race__Story__Texture__T_Race_SpecialClearTask02.png', (58, 0, 192, 33), 205),
                        ('Race__Story__Texture__T_Race_BuntaClearTask.png', (58, 0, 192, 33), 205),
                        ('Race__Story__Texture__T_Race_StoryClearTaskB.png', (24, 2, 224, 52), 240)]:
        a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
        ia = os.path.join(ICI, 'efface-ia', f)
        if os.path.exists(ia):
            # fond refait par l'IA (sur noir) : couleurs reprises dans la zone, alpha déduit de la luminosité
            r = np.array(Image.open(ia).convert('RGB').resize((a.shape[1], a.shape[0]), Image.LANCZOS))
            x1, y1, x2, y2 = box; z = r[y1:y2, x1:x2]
            lum = z.max(-1).astype(np.float32)
            al = np.clip((lum - 18) * 255 / 40, 0, 255).astype(np.uint8)
            a[y1:y2, x1:x2, :3] = z; a[y1:y2, x1:x2, 3] = np.maximum(al, (a[y1:y2, x1:x2, 3] * 0).astype(np.uint8))
        else:
            a = effacer_bandeau(a, box, ref)
        img = Image.fromarray(a)
        x1, y1, x2, y2 = box; h = y2 - y1
        k = h / 33
        c = ajuster('Objectif', 'gothique', int(h * 0.72), x2 - x1, ep=max(2, int(2 * k)), **{x: v for x, v in st.items() if x != 'ep'})
        c = ombre(c, int(2 * k), int(2 * k), max(1, int(2 * k)))
        poser(img, c, (x1 + 4, y1, x2, y2), 'gauche')
        yield f, img


def lueur(c, coul, r, force=1.0, ep=0):
    """Halo coloré autour du calque (dilatation + flou)."""
    import cv2
    p_ = 3 * r + ep   # marge suffisante pour que le flou ne soit pas coupé net (sinon : halo en rectangle)
    W, H = c.width + 2 * p_, c.height + 2 * p_
    base = Image.new('RGBA', (W, H), (0, 0, 0, 0)); base.alpha_composite(c, (p_, p_))
    m = np.array(base.getchannel('A'))
    if ep: m = cv2.dilate(m, np.ones((2 * ep + 1, 2 * ep + 1), np.uint8))
    m = cv2.GaussianBlur(m, (0, 0), r).astype(np.float32) * force
    g = np.zeros((H, W, 4), np.uint8); g[..., :3] = coul; g[..., 3] = np.clip(m, 0, 255)
    out = Image.fromarray(g); out.alpha_composite(base); return out

def alertes():
    """Alertes de virage (T_Race_CornerText_0x), 180×72, texte sur transparent."""
    rouge = dict(fill=(255, 255, 0), contour=(10, 0, 0), ep=2)
    blanc = dict(fill=(0, 0, 0), contour=(255, 255, 255), ep=2)
    for n, txt, st in [(1, 'Contresens', rouge), (2, 'Barricade !', blanc), (3, 'Huile !', blanc), (4, 'Caniveau !', blanc),
                       (5, 'Saut !', blanc), (6, 'Raccourci !', blanc), (7, 'Passe-caniveau !', blanc), (8, 'Roue levée !', blanc), (9, 'Attention', rouge)]:
        f = f'Race__CornerIcon__Texture__T_Race_CornerText_{n:02d}.png'
        W, H = Image.open(os.path.join(ICI, 'in', f)).size
        img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        hmax = 27 if st is rouge else 22
        c = ajuster(txt, 'gothique', hmax, W - 16, **st)
        c = lueur(c, (255, 0, 0), 4, 2.2, 2) if st is rouge else lueur(c, (255, 255, 255), 3, 1.4, 1)
        poser(img, c, (0, 0, W, H), 'centre')
        yield f, img

def bandeaux_course():
    """En-têtes de mode en course (T_Race_Head*) : texte gris italique en bas à droite d'une bande rayée.
    Même gabarit pour tous : zone de texte x 290..538, y 36..68."""
    import cv2
    X1, Y1, X2, Y2 = 290, 34, 540, 68
    for f, txt in [('Race__Texture__T_Race_HeadBunta.png', 'Défi Bunta'), ('Race__Texture__T_Race_HeadOnBtl.png', 'Course en ligne'),
                   ('Race__Texture__T_Race_HeadShop.png', 'Course en salle'), ('Race__Texture__T_Race_HeadSpecial.png', 'Spécial'),
                   ('Race__Texture__T_Race_HeadSpecial02.png', 'Spécial'), ('Race__Texture__T_Race_HeadTA.png', 'Contre-la-montre'),
                   ('Race__Texture__T_Race_HeadTheory.png', 'Théorie'), ('Race__Story__Texture__T_Race_HeadStory.png', 'Histoire')]:
        a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA')); H, W = a.shape[:2]
        rgb = a[..., :3].astype(np.float32)
        # lettres : pixels qui s'écartent de la médiane de leur rangée (fenêtre glissante de 41 px)
        from scipy.ndimage import median_filter
        med = median_filter(rgb, size=(1, 41, 1), mode='nearest')
        if 'Bunta' in f:
            # texte gris clair sur dégradé bleu : peu saturé et clair
            sat = rgb.max(-1) - rgb.min(-1)
            lettres = (sat < 60) & (rgb.max(-1) > 80) & (a[..., 3] > 0)
            lettres = cv2.dilate(lettres.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        elif 'Special' in f:
            lettres = (np.abs(rgb - med).sum(-1) > 45) & (a[..., 3] > 0)
        else:
            # bandes unies : écart à une droite ajustée sur x 200..290 de la même rangée
            fond = rgb.copy(); xr = np.arange(200, X1)
            for y in range(Y1, min(H, Y2)):
                for ch in range(3):
                    p = np.polyfit(xr, rgb[y, xr, ch], 1); fond[y, X1:X2, ch] = np.polyval(p, np.arange(X1, X2))
            lettres = (np.abs(rgb - fond).sum(-1) > 50) & (a[..., 3] > 0)
        lettres[:, :X1] = False; lettres[:Y1] = False; lettres[:, X2:] = False
        coul = tuple(int(v) for v in np.median(rgb[lettres], 0)) if lettres.sum() > 30 else (110, 110, 110)
        m = cv2.dilate(lettres.astype(np.uint8), np.ones((3, 5), np.uint8)).astype(bool)
        # reconstruction rangée par rangée : interpolation linéaire entre les pixels de fond voisins (rayures gardées)
        xs = np.arange(W)
        for y in range(Y1, min(H, Y2)):
            ok = ~m[y]
            if ok.sum() < 2 or not m[y].any(): continue
            al0 = a[y, :, 3].astype(np.float32)
            for ch in range(3):
                a[y, m[y], ch] = np.interp(xs[m[y]], xs[ok & (al0 > 0)], rgb[y, ok & (al0 > 0), ch]).astype(np.uint8)
            # l'opacité aussi (la bande s'estompe à droite ; les lettres, elles, étaient opaques)
            a[y, m[y], 3] = np.interp(xs[m[y]], xs[ok], al0[ok]).astype(np.uint8)
        img = Image.fromarray(a)
        c = ajuster(txt, 'gothique', 22, X2 - X1 - 14, fill=coul, italique=0.3)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay.alpha_composite(c, (X2 - 14 - c.width, 64 - c.height))
        if 'Bunta' not in f:  # ailleurs le texte reste dans la forme de la bande ; sur Bunta il dépasse le fondu, comme l'original
            lay.putalpha(Image.fromarray(np.minimum(np.array(lay.getchannel('A')), a[..., 3])))
        img.alpha_composite(lay)
        yield f, img


def double_contour(txt, police, t, fill, degrade, c_int, ep_int, c_ext, ep_ext, italique):
    ext = calque_texte(txt, police, t, c_ext, c_ext, ep_ext, None, 0, italique)
    inn = calque_texte(txt, police, t, fill, c_int, ep_int, None, 0, italique, degrade)
    out = Image.new('RGBA', ext.size, (0, 0, 0, 0)); out.alpha_composite(ext)
    out.alpha_composite(inn, ((ext.width - inn.width) // 2, (ext.height - inn.height) // 2)); return out

def ajuster_fn(fn, hmax, wmax, tmin=8, cond=0.62):
    # recherche dichotomique de la plus grande taille qui tient (la taille rendue croît avec t)
    cache = {}
    def ok(t):
        if t not in cache:
            c = fn(t); cache[t] = (c.height <= hmax and wmax / c.width >= cond, c)
        return cache[t][0]
    lo, hi = tmin, int(hmax * 1.5)
    if not ok(lo): return fn(lo)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if ok(mid): lo = mid
        else: hi = mid - 1
    c = cache[lo][1]
    return c.resize((wmax, c.height), Image.LANCZOS) if c.width > wmax else c

def texte_couches(txt, police, t, couches, degrade, italique=0.0):
    """Lettres avec plusieurs contours empilés (du plus large au plus fin) et un dégradé vertical à n arrêts.
    couches : [(couleur, épaisseur), ...] ; degrade : [(position 0..1, couleur), ...]."""
    from PIL import ImageFont, ImageDraw
    from uitexte import POLICES
    f = ImageFont.truetype(POLICES.get(police, police), t)
    emax = max(e for _, e in couches) if couches else 0
    l, tp, r, b = f.getbbox(txt, stroke_width=emax)
    W, H = r - l + 8 + int(abs(italique) * (b - tp)), b - tp + 8
    ox, oy = 4 - l, 4 - tp
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for coul, e in couches:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((ox, oy), txt, font=f, fill=coul + (255,), stroke_width=e, stroke_fill=coul + (255,))
        out.alpha_composite(lay)
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text((ox, oy), txt, font=f, fill=255)
    gl, gt, gr, gb = f.getbbox(txt); y0, y1 = oy + gt, oy + gb
    g = np.zeros((H, W, 4), np.uint8); g[..., 3] = 255
    pos = [p for p, _ in degrade]; cols = np.array([c for _, c in degrade], np.float32)
    for y in range(H):
        k = min(1, max(0, (y - y0) / max(1, y1 - y0)))
        g[y, :, :3] = [np.interp(k, pos, cols[:, i]) for i in range(3)]
    if couches:
        out.paste(Image.fromarray(g), (0, 0), m)
    else:  # sans contour : bords antialiasés en couleur du dégradé (pas de frange noire)
        g[..., 3] = np.array(m); out = Image.fromarray(g)
    if italique:
        out = out.transform((W, H), Image.AFFINE, (1, italique, -italique * H / 2, 0, 1, 0), Image.BICUBIC)
    return out.crop(out.getbbox())

def course_divers():
    """« ラストスパート » (dernier sprint) et pastilles d'aide (accélère / passe la vitesse)."""
    txt = 'Sprint final'
    f = 'Race__LastSpart__Texture__T_Race_LastSpart_Text.png'; W, H = Image.open(os.path.join(ICI, 'in', f)).size
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    # relevé sur l'original : bord or (217,169,49) cerné de brun, liseré crème, lettres rouge-orangé en haut -> jaune orangé en bas
    fn = lambda t: texte_couches(txt, 'gothique', t, [((60, 35, 5), max(6, t // 10)), ((217, 169, 49), max(4, t // 14)), ((236, 205, 150), max(2, t // 30))],
                                 [(0, (205, 45, 0)), (0.42, (248, 70, 15)), (0.55, (255, 150, 30)), (1, (255, 210, 110))], 0.22)
    c = ajuster_fn(fn, H - 10, W - 6)
    c = ombre(c, 3, 4, 3, (0, 0, 0), 0.6)
    poser(img, c, (0, 0, W, H), 'centre'); yield f, img
    f = 'Race__LastSpart__Texture__T_Race_LastSpart_Text_Eff02.png'; W2, H2 = Image.open(os.path.join(ICI, 'in', f)).size
    img = Image.new('RGBA', (W2, H2), (0, 0, 0, 255))
    fn2 = lambda t: texte_couches(txt, 'gothique', t, [((255, 255, 255), max(6, t // 10))], [(0, (255, 255, 255)), (1, (255, 255, 255))], 0.22)
    c = ajuster_fn(fn2, H - 10, W - 6)
    c = lueur(c, (255, 170, 30), 6, 2.0, 1)
    poser(img, c, (0, 0, W2, H2), 'centre'); yield f, img
    # pastilles 180×232 : le texte en haut, sur le fond sombre du cadre (Base) ou sur transparent (Eff, lueur rouge)
    for nom, lignes in [('Accel', [('Accélère !', None)]), ('Gear', [('Passe la', 'e'), ('vitesse !', None)])]:
        for eff in ('', 'Eff'):
            f = f'Race__Caution__Texture__T_Race_Caution{nom}{eff}.png'
            a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA')); H, W = a.shape[:2]
            zone = (10, 14, 170, 82) if nom == 'Gear' else (12, 24, 168, 62)
            x1, y1, x2, y2 = zone
            if eff:
                garde = a[:, 86:110].copy()
                a[0:y2 - 2, :, 3] = 0  # texte + lueur rouge sur transparent : on repart de rien
                bas = a[y2 - 2:y2 + 14]; rouge = bas[..., 1] < 140; bas[rouge, 3] = 0  # reste de lueur rouge, on garde le halo jaune de l'anneau
                pass
            else:
                # fond du cadre : couleur sombre médiane de la rangée (les lettres jaunes sont exclues)
                for y in range(y1, y2):
                    r = a[y, x1:x2].astype(int); sombre = r[:, :3].max(-1) < 60
                    if sombre.sum() > 5: a[y, x1:x2] = np.median(r[sombre], 0).astype(np.uint8)  # couleur ET opacité du fond
            img = Image.fromarray(a)
            st = dict(fill=(255, 255, 115), contour=(253, 0, 0), ep=3) if eff else dict(fill=(255, 255, 0))
            h = (y2 - y1) // len(lignes)
            t = 22 if nom == 'Gear' else 26
            for i, (l, suite) in enumerate(lignes):
                c = calque_texte(l, 'gothique', t, **st)
                if c.width > (72 if suite else x2 - x1): c = c.resize(((72 if suite else x2 - x1), c.height), Image.LANCZOS)
                if eff: c = lueur(c, (255, 0, 0), 6, 1.6, 2)
                yy = (y1 + i * h, y1 + (i + 1) * h)
                if suite and eff:
                    # halo du chiffre : même lueur rouge que le texte, en forme de chiffre (le chiffre lui-même est posé par le jeu)
                    # même rouge vif et même lueur que le contour des lettres, un peu plus gros que le chiffre
                    ch = calque_texte('8', 'gothique', t + 6, (253, 0, 0), (253, 0, 0), 5)
                    h8 = np.array(lueur(ch, (255, 0, 0), 7, 1.8, 3)); h8[..., :3] = (253, 0, 0)
                    poser(img, Image.fromarray(h8), (84, yy[0] - 4, 114, yy[1]), 'centre')
                if suite:
                    # la case du chiffre (posée par le jeu) reste libre au milieu : « Passe la [N]e »
                    poser(img, c, (0, yy[0], 86 + (10 if eff else 0), yy[1]), 'droite')
                    c2 = calque_texte(suite, 'gothique', t, **st)
                    if eff: c2 = lueur(c2, (255, 0, 0), 6, 1.6, 2)
                    poser(img, c2, (110 - (10 if eff else 0), yy[0], 160, yy[1]), 'gauche')
                else:
                    poser(img, c, (x1, yy[0], x2, yy[1]), 'centre')
            yield f, img

def legende(f, txt, x0=None, police='gothique', rempl=None, cond=0.72, marge=1.0, fort=False, bande=None, aligne=None):
    """Texte seul sur transparent : style relevé sur l'original (seul.style), même encombrement, même ancrage."""
    import seul as S
    a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA')); H, W = a.shape[:2]
    m = a[..., 3] > 40
    if x0: m[:, :x0] = False
    if bande: m[:bande[0]] = False; m[bande[1]:] = False   # seule une bande de rangées est traduite (ex. ligne japonaise au-dessus de l'anglais)
    ys, xs = np.where(m); x1, y1, x2, y2 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    st = S.style(a, (x1, y1, x2, y2)); st.update(rempl or {})
    out = a.copy()
    if bande: out[bande[0]:bande[1], (x0 or 0):, 3] = 0
    else: out[:, (x0 or 0):, 3] = 0
    img = Image.fromarray(out)
    gauche, droite = x1 < W * 0.08 + (x0 or 0), x2 > W * 0.92
    if aligne == 'gauche': gauche, droite = True, False
    larg = (W - x1 - 2) if gauche and not droite else (x2 - 2 if droite and not gauche else W - 4 - (x0 or 0))
    hmax = (y2 - y1) * marge
    c = None
    fl = np.array(st['fill']); neutre = fort or fl.min() > 170 and fl.max() - fl.min() < 25 and not st.get('halo')
    doré = fl[0] > 200 and fl[1] > 150 and fl[2] < 120
    if doré: st['degrade'] = ((255, 245, 150), (255, 150, 15))  # jaune clair -> orangé, comme 目標タイム / クリア！
    for t in range(int(hmax * 1.4), 6, -1):
        if neutre and '\n' in txt:
            cs = [argent(l, police, t, st.get('italique', 0.0), fort=fort) for l in txt.split('\n')]
            Wc = max(c_.width for c_ in cs); c = Image.new('RGBA', (Wc, sum(c_.height for c_ in cs)), (0, 0, 0, 0)); yy = 0
            for c_ in cs: c.alpha_composite(c_, ((Wc - c_.width) // 2, yy)); yy += c_.height
        elif neutre:
            k = t / st.get('h', t)
            c = argent(txt, police, t, st.get('italique', 0.0), None if fort else st.get('contour'), 0 if fort or not st.get('contour') else int(round(st.get('ep', 0) * k)), fort)
        else:
            c = S.dessiner(txt, police, t, dict(st, h=st.get('h', y2 - y1)))
        if c.height > hmax + 2 * st.get('rayon', 0): continue
        if c.width > larg:
            if larg / c.width >= cond: c = c.resize((larg, c.height), Image.LANCZOS); break
            continue
        break
    x = x1 if gauche else (x2 - c.width if droite else ((x0 or 0) + W - c.width) // 2)
    y = (y1 + y2 - c.height) // 2
    img.alpha_composite(c, (int(min(max(0, x), W - c.width)), int(min(max(0, y), H - c.height))))
    return img

def extrusion(c, d, coul=(20, 14, 4), op=1.0, flou=0.6):
    """Ombre portée nette (relief) : copie sombre décalée de d px en bas à droite, un peu adoucie."""
    W, H = c.width + d + 2, c.height + d + 2
    m = np.array(c.getchannel('A')).astype(np.float32) * op
    sh = np.zeros((H, W), np.float32)
    for k in range(1, d + 1): sh[k:k + c.height, k:k + c.width] = np.maximum(sh[k:k + c.height, k:k + c.width], m)
    if flou: sh = cv2.GaussianBlur(sh, (0, 0), flou)
    g = np.zeros((H, W, 4), np.uint8); g[..., :3] = coul; g[..., 3] = np.clip(sh, 0, 255)
    out = Image.fromarray(g); out.alpha_composite(c, (0, 0)); return out

ARGENT = [(0, (252, 252, 252)), (0.3, (238, 238, 238)), (0.56, (222, 222, 222)), (0.6, (200, 209, 214)), (0.85, (212, 220, 224)), (1, (246, 246, 246))]

def argent(txt, police, t, it=0.0, contour=None, ep=0, fort=False):
    """Gris métal relevé sur 熟練度 / オンラインランク : blanc en haut, cassure bleutée aux 3/5, éclat en bas, relief gris foncé.
    fort=True (titres 赤城／下り, VS …) : biseau (arête haute blanche, arête basse acier) + relief profond et ombre douce."""
    c = texte_couches(txt, police, t, [(contour, ep)] if contour and ep else [], ARGENT, it)
    if not fort:
        return extrusion(c, max(2, t // 14), (40, 40, 40), 0.85, 0.5)
    # biseau doux (poids continus tirés de l'opacité, puis légèrement flous) : pas d'escalier sur les bords en italique
    a = np.array(c).astype(np.float32); al = a[..., 3] / 255
    e = max(1, t // 22)
    pad = np.pad(al, e)
    haut = np.clip(al - pad[:-2 * e, e:-e], 0, 1) if e else 0   # bord dont le pixel au-dessus est vide
    bas = np.clip(al - pad[2 * e:, e:-e], 0, 1)
    haut = cv2.GaussianBlur(haut, (0, 0), 0.7) * al; bas = cv2.GaussianBlur(bas, (0, 0), 0.7) * al
    a[..., :3] = a[..., :3] * (1 - haut[..., None]) + 255 * haut[..., None]
    acier = np.array([60, 68, 74], np.float32)
    a[..., :3] = a[..., :3] * (1 - 0.38 * bas[..., None]) + acier * 0.38 * bas[..., None]
    c = Image.fromarray(a.astype(np.uint8))
    c = extrusion(c, max(3, t // 9), (22, 22, 22), 0.9, 0)
    return ombre(c, 2, 3, 3, (0, 0, 0), 0.45)

def or_metal(txt, police, t, it=0.0, relief=True):
    """Or relevé sur 報酬獲得 / 鍛錬修了 : chaque lettre a un reflet clair au centre, or chaud à gauche, or bruni à droite,
    cerne sombre fin et relief noir en bas à droite."""
    from PIL import ImageFont, ImageDraw
    from uitexte import POLICES
    f = ImageFont.truetype(POLICES.get(police, police), t)
    ep = max(1, t // 30)
    l, tp, r, b = f.getbbox(txt, stroke_width=ep)
    W, H = r - l + 8, b - tp + 8; ox, oy = 4 - l, 4 - tp
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text((ox, oy), txt, font=f, fill=255)
    cerne = Image.new('L', (W, H), 0); ImageDraw.Draw(cerne).text((ox, oy), txt, font=f, fill=255, stroke_width=ep, stroke_fill=255)
    g = np.zeros((H, W, 3), np.float32)
    # reflet par lettre : x relatif dans la lettre
    H_ = [(0, (255, 200, 60)), (0.28, (245, 215, 105)), (0.5, (255, 246, 180)), (0.66, (240, 215, 110)), (0.82, (215, 165, 35)), (1, (190, 135, 15))]
    pos = [p for p, _ in H_]; cols = np.array([c for _, c in H_], np.float32)
    x = ox
    for ch in txt:
        bl, _, br, _ = f.getbbox(ch); adv = f.getlength(ch)
        x0, x1 = x + bl, x + max(br, bl + 1)
        xs = np.arange(int(x0), int(np.ceil(x1)) + 1)
        k = np.clip((xs - x0) / max(1, x1 - x0), 0, 1)
        for i in range(3):
            v = np.interp(k, pos, cols[:, i]); xs_ok = (xs >= 0) & (xs < W)
            g[:, xs[xs_ok], i] = v[xs_ok]
        x += adv
    # léger assombrissement vertical (haut un peu plus clair)
    yk = np.linspace(1.04, 0.94, H)[:, None, None]; g = np.clip(g * yk, 0, 255)
    out = np.zeros((H, W, 4), np.uint8); out[..., :3] = (60, 40, 5); out[..., 3] = np.array(cerne)
    mm = np.array(m) > 0; out[mm, :3] = g[mm].astype(np.uint8)
    c = Image.fromarray(out)
    if it: c = c.transform((W, H), Image.AFFINE, (1, it, -it * H / 2, 0, 1, 0), Image.BICUBIC)
    c = c.crop(c.getbbox())
    return extrusion(c, max(2, t // 16), (10, 8, 2), 1.0, 0.6) if relief else c

def titre_style(f, txt, fn, marge=4, ancre='centre', cond=0.62):
    """Titre redessiné entièrement (calque transparent) avec une fonction de style fn(t) -> calque."""
    W, H = Image.open(os.path.join(ICI, 'in', f)).size
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c = ajuster_fn(fn, H - 2 * marge, W - 2 * marge, cond=cond)
    poser(img, c, (marge, 0, W - marge, H), ancre); return img

def or_ombre(txt, t, it=0.0):
    return or_metal(txt, 'serif_g', t, it)  # Georgia gras : empattements pleins, proche du mincho épais de l'original

def resultats():
    R = 'Result__Texture__'
    L = [('Round__T_RoundResult_Sub1.png', 'Courses dans la manche'), ('Round__T_RoundResult_Sub2.png', 'Points finaux de manche'),
         ('Round__T_RoundResult_Sub3.png', 'Rang final de manche'), ('Shop__T_Rslt_SurviveIcon_01.png', 'En lice !'),
         ('Shop__T_Rslt_SurviveIcon_02.png', 'En lice MAX !'), ('Story__T_Rslt_StoryRankCap.png', 'Rang histoire'),
         ('Story__T_Rslt_StoryTuneCap.png', 'Préparation'), ('Trial__T_ResultTrial_BreakLogo.png', 'Nouveau record perso'),
         ('Trial__T_ResultTrial_BreakLogo2.png', 'Record du modèle'), ('Trial__T_ResultTrial_RankingCap2.png', 'Classement salle'),
         ('Trial__T_ResultTrial_RankingCap3.png', 'Classement général'), ('Trial__T_ResultTrial_RecNextUnit.png', 'Prochain temps cible'),
         ('Trial__T_ResultTrial_SecTimeCap.png', 'Temps de secteur'), ('Trial__T_ResultTrial_TargetTimeUnit.png', 'Temps cible'),
         ('Trial__T_ResultTrial_TargetTime_Cleared.png', 'Réussi !'), ('online__T_Rslt_AdvCap.png', 'Écart'),
         ('online__T_Rslt_GoalTimeCap.png', 'Temps final'), ('online__T_Rslt_OnRankCap.png', 'Rang en ligne'),
         ('online__T_Rslt_OnRankSubCapAdv.png', "Bonus d'écart"), ('online__T_Rslt_OnRankSubCapLose.png', 'Défaite'),
         ('online__T_Rslt_OnRankSubCapTotal.png', 'Total gagné'), ('online__T_Rslt_OnRankSubCapWin.png', 'Victoire'),
         ('online__T_Rslt_PointCap.png', 'Points de manche'), ('online__T_Rslt_ShopRankCap.png', 'Rang salle'),
         ('online__T_Rslt_SkillCap.png', 'Maîtrise'), ('online__T_Rslt_TrialRankCap.png', 'Rang chrono'),
         ('Theory__T_Result_Theory_Training_Text_01.png', 'Entraînement fini !')]
    SPECIAL = {
        # blanc crème au cœur, bords orange, halo rouge (勝ち残り！)
        'Shop__T_Rslt_SurviveIcon_01.png': lambda t, x: lueur(texte_couches(x, 'gothique', t, [((230, 105, 0), max(3, t // 12))],
                                     [(0, (255, 245, 130)), (0.45, (255, 255, 235)), (1, (255, 240, 170))]), (200, 0, 0), 5, 1.6, 2),
        # jaune crème -> orangé, liseré orange, ombre grise (自己ベスト更新)
        'Trial__T_ResultTrial_BreakLogo.png': lambda t, x: ombre(texte_couches(x, 'gothique', t, [((205, 115, 0), max(3, t // 16))],
                                     [(0, (255, 255, 230)), (0.4, (255, 245, 120)), (0.7, (255, 205, 50)), (1, (255, 170, 10))]), 3, 4, 3, (40, 40, 40), 0.7),
        'Theory__T_Result_Theory_Training_Text_01.png': lambda t, x: or_ombre(x, t),
    }
    def survive_max(t, x):
        # « En lice » comme l'icône 01, puis « MAX! » en italique jaune -> orange (comme l'original)
        a = texte_couches('En lice ', 'gothique', t, [((230, 105, 0), max(3, t // 12))],
                          [(0, (255, 245, 130)), (0.45, (255, 255, 235)), (1, (255, 240, 170))])
        b = texte_couches('MAX!', 'gothique', int(t * 1.08), [((200, 60, 0), max(3, t // 12))],
                          [(0, (255, 250, 120)), (0.5, (255, 200, 30)), (1, (255, 120, 0))], 0.25)
        c = Image.new('RGBA', (a.width + b.width + 4, max(a.height, b.height)), (0, 0, 0, 0))
        c.alpha_composite(a, (0, c.height - a.height)); c.alpha_composite(b, (a.width + 4, c.height - b.height))
        return lueur(c, (200, 0, 0), 5, 1.6, 2)
    SPECIAL['Shop__T_Rslt_SurviveIcon_02.png'] = survive_max
    SPECIAL['Trial__T_ResultTrial_BreakLogo2.png'] = SPECIAL['Trial__T_ResultTrial_BreakLogo.png']
    for f, txt in L:
        if f in SPECIAL:
            sp = SPECIAL[f]
            fn = (lambda t, sp=sp, txt=txt: (lambda c: c.crop(c.getbbox()))(sp(t, txt))) if 'Survive' in f else (lambda t, sp=sp, txt=txt: sp(t, txt))
            yield R + f, titre_style(R + f, txt, fn, marge=0 if 'Survive' in f else 4, ancre='gauche', cond=0.88 if 'Theory' in f else 0.62)
        else:
            yield R + f, legende(R + f, txt)
    # icône à gauche conservée
    for f, txt in [('com__T_RsltCom_Cap01.png', 'Jetons déco'), ('com__T_RsltCom_Cap02.png', 'Jetons avatar'), ('com__T_RsltCom_Cap03.png', 'Crédits')]:
        a = np.array(Image.open(os.path.join(ICI, 'in', R + f)).convert('RGBA'))
        col = (a[..., 3] > 60).any(0); i = 0
        while i < len(col) and not col[i]: i += 1
        while i < len(col) and col[i]: i += 1   # fin de l'icône
        yield R + f, legende(R + f, txt, x0=i + 2)
    # « GAIN » lettre par lettre (報 酬 獲 得 : une tuile par caractère)
    for n, ch in zip((1, 2, 3, 4), 'GAIN'):
        f = R + f'ComRewardWin__T_Result_ComReward_Title{n}.png'
        yield f, titre_style(f, ch, lambda t, ch=ch: or_ombre(ch, t), marge=6)

def degrade_diag(txt, police, t, contour, ep, italique, arrets, pente=0.25):
    """Lettres en un seul dégradé diagonal sur tout le mot (haut-gauche -> bas-droite), cerne uni — comme 完走！！."""
    from PIL import ImageFont, ImageDraw
    from uitexte import POLICES
    f = ImageFont.truetype(POLICES.get(police, police), t)
    l, tp, r, b = f.getbbox(txt, stroke_width=ep)
    W, H = r - l + 8, b - tp + 8; ox, oy = 4 - l, 4 - tp
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(out).text((ox, oy), txt, font=f, fill=contour + (255,), stroke_width=ep, stroke_fill=contour + (255,))
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text((ox, oy), txt, font=f, fill=255)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    k = (xx / W + pente * yy / H) / (1 + pente)
    pos = [p for p, _ in arrets]; cols = np.array([c for _, c in arrets], np.float32)
    g = np.zeros((H, W, 4), np.uint8); g[..., 3] = 255
    for ch in range(3): g[..., ch] = np.interp(k, pos, cols[:, ch]).astype(np.uint8)
    out.paste(Image.fromarray(g), (0, 0), m)
    if italique: out = out.transform((W, H), Image.AFFINE, (1, italique, -italique * H / 2, 0, 1, 0), Image.BICUBIC)
    return out.crop(out.getbbox())

def resultats_fonds():
    R = 'Result__Texture__'
    def lire(f): return np.array(Image.open(os.path.join(ICI, 'in', R + f)).convert('RGBA'))
    # badges noirs bordés de jaune : on vide l'intérieur rangée par rangée (dégradé noir), puis texte or + ombre
    for f, lignes in [('Shop__T_Rslt_ShopSurviveIcon1.png', ['En lice !']), ('Shop__T_Rslt_ShopSurviveIcon2.png', ['En lice', 'MAX !'])]:
        a = lire(f); H, W = a.shape[:2]
        rgb = a[..., :3].astype(int); lum = rgb.max(-1)
        br = (lum > 120) & (a[..., 3] > 150)
        lignes_b = [y for y in range(H) if br[y].sum() > W * 0.5]   # bords haut et bas du cadre
        yh, yb = min(lignes_b) + 4, max(lignes_b) - 3
        texte = np.zeros((H, W), bool)
        for y in range(yh, yb):
            xs = np.where(br[y])[0]
            if len(xs) < 2: continue
            l, r = xs.min() + 6, xs.max() - 5
            texte[y, l:r] = (lum[y, l:r] > 50)
        texte = cv2.dilate(texte.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        for y in range(H):
            xs = np.where(br[y])[0]
            if len(xs) >= 2: texte[y, :xs.min() + 5] = False; texte[y, xs.max() - 4:] = False
        texte[:yh - 1] = False; texte[yb + 1:] = False
        for y in range(H):
            if not texte[y].any(): continue
            fond = rgb[y][(lum[y] < 50) & (a[y, :, 3] > 200) & ~texte[y]]
            if len(fond): a[y, texte[y], :3] = np.median(fond, 0).astype(np.uint8); a[y, texte[y], 3] = 255
        img = Image.fromarray(a)
        cs = [ombre(texte_couches(l, 'gothique', 40, [((60, 30, 0), 2)], [(0, (255, 235, 140)), (0.5, (250, 200, 60)), (1, (220, 150, 20))]), 2, 2, 1, (0, 0, 0), 0.9) for l in lignes]
        zone = (int(W * 0.12), 8, int(W * 0.86), H - 10) if len(lignes) == 2 else (int(W * 0.12), 8, int(W * 0.86), H - 10)
        hz = (zone[3] - zone[1]) // len(lignes)
        for i, c in enumerate(cs):
            s_ = min(hz / c.height, (zone[2] - zone[0]) / c.width); c = c.resize((max(1, int(c.width * s_)), max(1, int(c.height * s_))), Image.LANCZOS)
            poser(img, c, (zone[0], zone[1] + i * hz, zone[2], zone[1] + (i + 1) * hz), 'centre')
        yield R + f, img
    # « 次回昇格まで » au-dessus de la jauge : brun doré cerné de blanc
    f = 'online__T_Rslt_NextClsGaugeCap.png'; a = lire(f); H, W = a.shape[:2]
    blanc = (a[..., 3] > 150) & (a[..., :3].min(-1) > 200)
    haut = next(y for y in range(H) if blanc[y].sum() > W * 0.5)   # bord supérieur de la jauge
    bas = max(y for y in range(H) if blanc[y].sum() > W * 0.5)
    o = a.copy()
    for k in range(0, 8): a[haut + k] = o[bas - k]   # haut de la jauge refait en miroir du bas (le texte mordait dessus)
    a[:haut, :, 3] = 0; img = Image.fromarray(a)
    c = texte_couches('Avant promotion', 'gothique', 40, [((255, 255, 255), 4), ((70, 50, 10), 1)], [(0, (150, 115, 30)), (1, (95, 65, 10))])
    c = ombre(c, 1, 2, 1, (0, 0, 0), 0.6); s_ = min((haut - 1) / c.height, (W - 20) / c.width)
    c = c.resize((int(c.width * s_), int(c.height * s_)), Image.LANCZOS); poser(img, c, (0, 0, W, haut - 1), 'centre'); yield R + f, img
    # « 累計 / 店内バトルランク経験値 »
    f = 'online__T_Rslt_ShopRankSubCapTotal.png'; a = lire(f); H, W = a.shape[:2]
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c1 = argent('Cumul', 'gothique', 40); s_ = min(32 / c1.height, (W - 8) / c1.width); c1 = c1.resize((int(c1.width * s_), int(c1.height * s_)), Image.LANCZOS)
    c2 = argent('Exp. rang en salle', 'gothique', 30); s_ = min(20 / c2.height, (W - 6) / c2.width); c2 = c2.resize((int(c2.width * s_), int(c2.height * s_)), Image.LANCZOS)
    poser(img, c1, (0, 2, W, 36), 'centre'); poser(img, c2, (0, 38, W, 60), 'centre'); yield R + f, img
    # bannière « タイムトライアルミッション 完走！！ » : fond LaMa, retouche des restes gris, texte refait
    f = 'TrialEvent__T_ResultTrialEvent_AllClear.png'
    o = lire(f); H, W = o.shape[:2]
    e = np.array(Image.open(os.path.join(ICI, 'lama', R + f)).convert('RGBA').resize((W, H)))
    zone = np.zeros((H, W), bool); zone[10:240, 700:1260] = True
    gris = zone & (e[..., :3].astype(int).max(-1) - e[..., :3].astype(int).min(-1) < 30) & (e[..., :3].max(-1) < 225)
    gris = cv2.dilate(gris.astype(np.uint8), np.ones((9, 9), np.uint8))
    e[..., :3] = cv2.inpaint(e[..., :3], gris, 9, cv2.INPAINT_TELEA); e[..., 3] = o[..., 3]
    img = Image.fromarray(e)
    c1 = texte_couches('Mission contre-la-montre', 'gothique', 40, [((20, 20, 20), 3)], [(0, (255, 255, 255)), (1, (235, 235, 235))], 0.25)
    c1 = ombre(c1, 3, 3, 2, (0, 0, 0), 0.6)
    c2 = degrade_diag('Terminée !!', 'gothique', 92, (71, 37, 11), 6, 0.25,
                      [(0, (255, 210, 70)), (0.3, (253, 195, 55)), (0.6, (245, 150, 28)), (0.8, (225, 95, 25)), (1, (175, 30, 30))])
    c2 = ombre(c2, 6, 7, 5, (60, 60, 60), 0.45)
    poser(img, c1, (560, 18, 1360, 80), 'centre'); poser(img, c2, (560, 84, 1360, 236), 'centre')
    yield R + f, img

def continuer():
    P = 'Select__Continue__PlayStamp__Texture__'
    B = P + 'BonusCategoryName__T_Continue_'
    T = {'BonusAdd01': 'Bonus cumul', 'BonusAdd02': 'Bonus cumul du jour', 'BonusAdd03': 'Bonus course salle',
         'BonusAdd04': 'Bonus histoire', 'BonusAdd05': 'Bonus course en ligne', 'BonusAdd06': 'Bonus contre-la-montre',
         'BonusAdd07': 'Bonus théorie', 'BonusAdd08': 'Bonus spécial', 'BonusAdd09': 'Bonus semaine', 'BonusAdd10': 'Bonus week-end',
         'Bonus_01': 'Bonus de partie', 'Bonus_02': 'Bonus quotidien', 'Bonus_03': 'Bonus hebdo', 'Bonus_04': 'Bonus collab SP'}
    def etiquette(txt, eff):
        # relevé : lettres blanches + halo cyan (0,234,254) ; version Eff : jaune (255,255,0) + halo rouge ; hauteur 14 px, x=11
        c = calque_texte(txt, 'gothique', 17, (255, 255, 0) if eff else (255, 255, 255), None, 0)
        c = c.crop(c.getbbox())
        if c.width > 158: c = c.resize((158, c.height), Image.LANCZOS)
        img = Image.new('RGBA', (180, 36), (0, 0, 0, 0)); R_ = 4
        lay = Image.new('RGBA', (180, 36), (0, 0, 0, 0)); lay.alpha_composite(c, (12, 25 - c.height + (4 if any(x in txt for x in 'gjpqy') else 0)))
        return lueur(lay, (255, 0, 0) if eff else (0, 234, 254), R_, 1.0, 0).crop((3 * R_, 3 * R_, 3 * R_ + 180, 3 * R_ + 36))
    for k, txt in T.items():
        if k.startswith('BonusAdd'):
            yield B + k + '.png', etiquette(txt, False); yield B + k + 'Eff.png', etiquette(txt, True)
        else:
            yield B + k + '.png', etiquette(txt, False); yield B + 'Bonus_eff' + k[-2:] + '.png', etiquette(txt, True)
    # titres orange cernés blanc + noir, penchés (目玉報酬 / 進捗)
    def tampon(txt, t):
        return texte_couches(txt, 'gothique', t, [((0, 0, 0), max(5, t // 7)), ((255, 255, 255), max(3, t // 12))],
                             [(0, (255, 170, 40)), (0.45, (240, 110, 20)), (1, (110, 15, 5))], 0.2)
    for f, txt, ang in [(P + 'T_Continue_Stamp_BaseTitle_1.png', 'GROS LOT', 9), (P + 'T_Continue_Stamp_BaseTitle_2.png', 'PROGRÈS', 9)]:
        def fn(t, txt=txt, ang=ang):
            c = ombre(tampon(txt, t), 3, 4, 2, (0, 0, 0), 0.7); return c.rotate(ang, Image.BICUBIC, expand=True)
        yield f, titre_style(f, txt, fn, marge=0, cond=0.58)
    f = P + 'T_Continue_SPRewardWin_Title.png'
    yield f, titre_style(f, 'Gros lot obtenu !', lambda t: or_metal('Gros lot obtenu !', 'gothique', t), marge=4)

def vider_rangées(a, texte, fond):
    """Remplace les pixels `texte` par la médiane des pixels `fond` de la même rangée (fonds unis ou dégradés verticaux)."""
    H = a.shape[0]
    for y in range(H):
        if not texte[y].any(): continue
        ok = fond[y] & ~texte[y]
        if ok.sum() < 3:
            for d in range(1, 6):
                for yy in (y - d, y + d):
                    if 0 <= yy < H and (fond[yy] & ~texte[yy]).sum() >= 3: ok = None; src = yy; break
                if ok is None: break
            if ok is not None: continue
            px = a[src][fond[src] & ~texte[src]]
        else:
            px = a[y][ok]
        a[y, texte[y]] = np.median(px, 0).astype(np.uint8)
    return a

def interp_rangées(a, texte):
    """Interpolation linéaire par rangée à travers les pixels `texte` (dégradés horizontaux)."""
    xs = np.arange(a.shape[1])
    for y in range(a.shape[0]):
        m = texte[y]
        if not m.any() or (~m).sum() < 2: continue
        for ch in range(4):
            a[y, m, ch] = np.interp(xs[m], xs[~m], a[y, ~m, ch]).astype(np.uint8)
    return a

def histoire_sel():
    P = 'Select__Story__Bunta__Textures__'; S = 'Select__Story__Special__Textures__'
    def lire(f): return np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
    L = [(P + 'mozi__T_Bunta_Select_mozi01.png', 'Akagi / Descente'), (P + 'mozi__T_Bunta_Select_mozi02.png', 'Akina / Descente'),
         (P + 'mozi__T_Bunta_Select_mozi06.png', 'Myogi / Descente'), (P + 'T_Bunta_Select_mozi03.png', 'Défi Bunta'),
         (S + 'T_sel_VSType_mozi_02.png', 'VS Kanata Katagiri'), (S + 'T_sel_VSType_mozi_03.png', 'VS Shun Aiba'),
         (S + 'T_sel_VSType_mozi_05.png', 'VS Sena Morohoshi'), (S + 'T_sel_VSType_mozi_06.png', 'VS Arc Akina'),
         (S + 'T_sel_VSType_mozi_07.png', 'VS Arc Irohazaka'), (S + 'T_sel_VSType_mozi_08.png', 'VS Arc Tsukuba')]
    for f, txt in L: yield f, legende(f, txt, fort=True)
    # titre « 文太に挑戦!! » : lettres à empattements blanches, cerne noir épais, halo orange ; le mot fort en rouge
    f = P + 'T_Bunta_Title.png'
    def titre(t):
        a_ = texte_couches('Défi ', 'serif_gi', t, [((0, 0, 0), max(3, t // 11))], [(0, (235, 40, 20)), (1, (170, 10, 5))])
        b_ = texte_couches('Bunta !!', 'serif_gi', t, [((0, 0, 0), max(3, t // 11))], [(0, (255, 255, 255)), (1, (225, 225, 225))])
        c = Image.new('RGBA', (a_.width + b_.width, max(a_.height, b_.height)), (0, 0, 0, 0))
        c.alpha_composite(a_, (0, c.height - a_.height)); c.alpha_composite(b_, (a_.width, c.height - b_.height))
        return lueur(c, (255, 140, 20), 6, 1.5, 2)
    yield f, titre_style(f, 'x', titre, marge=0)
    # bandeau « 上級者向け！ » sur dégradé orangé : les lettres (blanc/noir, peu saturées) sont interpolées par rangée
    f = P + 'T_Bunta_Banner_forexperts_psd.png'; a = lire(f); rgb = a[..., :3].astype(int)
    sat = rgb.max(-1) - rgb.min(-1)
    texte = (a[..., 3] > 60) & ((sat < 70) | (rgb.max(-1) < 70))
    texte[:, :int(a.shape[1] * 0.2)] = False; texte[:, int(a.shape[1] * 0.8):] = False
    texte = cv2.dilate(texte.astype(np.uint8), np.ones((11, 11), np.uint8)).astype(bool)
    # chaque rangée : courbe lisse (polynôme) ajustée sur le fond autour et entre les lettres -> garde le halo central
    W_ = a.shape[1]; xs = np.arange(W_); xn = (xs - W_ / 2) / (W_ / 2)
    for y in range(a.shape[0]):
        m = texte[y]
        if not m.any(): continue
        ok = ~m & (a[y, :, 3] > 0)
        for ch in range(4):
            v = a[y, :, ch].astype(np.float32)
            p_ = np.polyfit(xn[ok], v[ok], 8) if ok.sum() > 20 else None
            if p_ is not None: a[y, m, ch] = np.clip(np.polyval(p_, xn[m]), 0, 255).astype(np.uint8)
    a[..., :3] = np.where(texte[..., None], cv2.GaussianBlur(a[..., :3], (0, 0), 1.5), a[..., :3])
    img = Image.fromarray(a)
    c = texte_couches('Pour experts !', 'serif_gi', 40, [((0, 0, 0), 4)], [(0, (255, 255, 255)), (1, (230, 230, 230))])
    c = ombre(c, 2, 3, 2, (0, 0, 0), 0.7); s_ = min(52 / c.height, 330 / c.width)
    c = c.resize((int(c.width * s_), int(c.height * s_)), Image.LANCZOS); poser(img, c, (0, 0, a.shape[1], a.shape[0]), 'centre'); yield f, img
    # pastilles jaunes : texte rouge effacé (médiane du jaune de la rangée), nouveau texte rouge cerné de rouge foncé
    for f, txt, zone in [(P + 'T_Bunta_SelectPanel_Focus_Icon_BuntaLvUP.png', 'Bunta niv. UP!', (14, 10, 128, 40)),
                         (P + 'T_Com_SelectPanel_Focus_Icon_ForExperts.png', 'Super experts !', (16, 12, 148, 40))]:
        a = lire(f); rgb = a[..., :3].astype(int)
        jaune = (rgb[..., 0] > 200) & (rgb[..., 1] > 180) & (rgb[..., 2] < 140) & (a[..., 3] > 200)
        x1, y1, x2, y2 = zone
        # intérieur de la pastille = le jaune avec ses trous bouchés ; le texte = les trous
        ferme = cv2.morphologyEx(jaune.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        ext = np.pad(1 - ferme, 1, constant_values=1).astype(np.uint8); mk = np.zeros((ext.shape[0] + 2, ext.shape[1] + 2), np.uint8)
        cv2.floodFill(ext, mk, (0, 0), 2); plein = (ext[1:-1, 1:-1] != 2)
        plein = cv2.erode(plein.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        texte = plein & ~jaune
        texte = cv2.dilate(texte.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & plein
        img = Image.fromarray(vider_rangées(a, texte, jaune))
        c = texte_couches(txt, 'gothique', 30, [((120, 0, 0), 2)], [(0, (235, 20, 10)), (1, (190, 0, 0))], 0.15 if 'LvUP' in f else 0)
        s_ = (y2 - y1 - 10) / c.height; c = c.resize((int(c.width * s_), int(c.height * s_)), Image.LANCZOS)
        if c.width > x2 - x1 - 2: c = c.resize((x2 - x1 - 2, c.height), Image.LANCZOS)
        poser(img, c, zone, 'centre'); yield f, img

def releve_degrade(f, n=7):
    """Dégradé vertical relevé sur les lettres d'origine : couleur médiane du cœur des lettres, rangée par rangée."""
    a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
    rgb = a[..., :3].astype(int)
    coeur = (a[..., 3] > 200) & (rgb.max(-1) > 90)
    coeur = cv2.erode(coeur.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    rows = [y for y in range(a.shape[0]) if coeur[y].sum() > 3]
    y0, y1 = rows[0], rows[-1]
    arrets = []
    for k in np.linspace(0, 1, n):
        y = int(y0 + k * (y1 - y0)); ys = slice(max(y0, y - 1), min(y1, y + 1) + 1)
        px = rgb[ys][coeur[ys]]
        if len(px): arrets.append((float(k), tuple(int(v) for v in np.median(px, 0))))
    return arrets

def cerne_releve(f):
    """Couleur du cerne foncé coloré (vert/bleu/rouge/brun) autour des lettres d'origine."""
    a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA')).astype(int); rgb = a[..., :3]
    m = (a[..., 3] > 200) & (rgb.max(-1) > 25) & (rgb.max(-1) < 150) & (rgb.max(-1) - rgb.min(-1) > 30)
    return tuple(int(v) for v in np.median(rgb[m], 0)) if m.sum() > 10 else (20, 20, 20)

def metal_couleur(txt, t, arrets, it=0.2, cerne=(20, 20, 20)):
    """Lettres métal colorées (réputation) : dégradé relevé, cerne foncé de la même teinte, relief noir."""
    c = texte_couches(txt, 'gothique', t, [((0, 0, 0), max(3, t // 8)), (cerne, max(2, t // 11))], arrets, it)
    return extrusion(c, max(2, t // 11), (0, 0, 0), 0.95, 0)

def theorie():
    T = 'Select__Theory__'
    R = T + 'SelectCourse__Texture__ReputationIcon__T_Theory_SelectCourse_ReputationIcon_0'
    rep = ['Inconnu', 'Passant', 'Croisé parfois', 'Visage connu', 'Presque toujours là', 'Habitué', 'Connu de tous',
           'Indélogeable', 'Chez toi ici']
    for n, txt in enumerate(rep):
        f = R + '%d.png' % n; arr = releve_degrade(f); ce = cerne_releve(f)
        yield f, titre_style(f, txt, lambda t, txt=txt, arr=arr, ce=ce: metal_couleur(txt, t, arr, 0.2, ce), marge=4, ancre='gauche', cond=0.7)
    # zones (argent biseauté, 1 ou 2 lignes)
    A = T + 'SelectPartner__Texture__Area__T_Theory_SelectPartner_Area_0'
    for n, lignes in [(1, ['Zone Gunma']), (2, ['Tochigi · Ibaraki', 'Zone']), (3, ['Saitama · Tokyo', 'Zone']), (4, ['Zone Kanagawa'])]:
        f = A + '%d.png' % n
        def fn(t, lignes=lignes):
            cs = [argent(l, 'gothique', t, 0.28, fort=True) for i, l in enumerate(lignes)]
            W_ = max(c.width for c in cs); H_ = sum(c.height for c in cs)
            out = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); y = 0
            for i, c in enumerate(cs): out.alpha_composite(c, ((W_ - c.width) // 2 + (int(W_ * 0.12) if i else 0) // 2, y)); y += c.height
            return out
        yield f, titre_style(f, ' '.join(lignes), fn, marge=8, cond=0.75)
    for f, txt in [(T + 'SelectRace__Texture__T_Theory_SelectRace_Forcus_Mozi_2Car.png', 'Course à 2'),
                   (T + 'SelectRace__Texture__T_Theory_SelectRace_Forcus_Mozi_4Car.png', 'Course à 4'),
                   (T + 'SelectRival__Texture__T_Theory_SelectRace_Forcus_Mozi_Mode_Random.png', 'Au hasard'),
                   (T + 'SelectRival__Texture__T_Theory_SelectRace_Forcus_Mozi_Mode_Strong.png', 'Rivaux forts')]:
        yield f, legende(f, txt, fort=True)
    f = T + 'SelectRival__Texture__T_Theory_SelectRival_Forcus_LvIcon_Text.png'; yield f, legende(f, 'FORT')
    # « パートナー成立！ » : or métal italique
    f = T + 'SelectPartner__Texture__T_Theory_SelectPartner_DicideText.png'
    arr = releve_degrade(f, 9)
    yield f, titre_style(f, 'x', lambda t: extrusion(texte_couches('Partenaire trouvé !', 'gothique', t, [((40, 28, 0), max(2, t // 30))], arr, 0.28),
                                                     max(3, t // 14), (15, 12, 5), 0.9, 0), marge=10)

def pastille_jaune(f, txt, zone, italique=0.0, air=5):
    """Pastille jaune à texte rouge (超上級者向け！, 現在のシーズン…) : trous du jaune vidés, texte rouge cerné de rouge foncé."""
    a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA')); rgb = a[..., :3].astype(int)
    jaune = (rgb[..., 0] > 200) & (rgb[..., 1] > 180) & (rgb[..., 2] < 140) & (a[..., 3] > 200)
    x1, y1, x2, y2 = zone
    ferme = cv2.morphologyEx(jaune.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    ext = np.pad(1 - ferme, 1, constant_values=1).astype(np.uint8); mk = np.zeros((ext.shape[0] + 2, ext.shape[1] + 2), np.uint8)
    cv2.floodFill(ext, mk, (0, 0), 2); plein = (ext[1:-1, 1:-1] != 2)
    plein = cv2.erode(plein.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    texte = cv2.dilate((plein & ~jaune).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & plein
    img = Image.fromarray(vider_rangées(a, texte, jaune))
    c = texte_couches(txt, 'gothique', 30, [((120, 0, 0), 2)], [(0, (235, 20, 10)), (1, (190, 0, 0))], italique)
    s_ = (y2 - y1 - air) / c.height; c = c.resize((int(c.width * s_), int(c.height * s_)), Image.LANCZOS)
    lw = x2 - x1 - 2 * air
    if c.width > lw:
        if lw / c.width < 0.72:   # trop condensé : on réduit plutôt la taille
            k = lw / (c.width * 0.72); c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)
        c = c.resize((min(c.width, lw), c.height), Image.LANCZOS)
    poser(img, c, zone, 'centre'); return img

def argent_lignes(f, lignes, it=0.28, marge=4):
    def fn(t):
        cs = [argent(l, 'gothique', t, it, fort=True) for l in lignes]
        W_ = max(c.width for c in cs); H_ = sum(c.height for c in cs) - 6 * (len(cs) - 1)
        out = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); y = 0
        for c in cs: out.alpha_composite(c, ((W_ - c.width) // 2, y)); y += c.height - 6
        return out
    return titre_style(f, ' '.join(lignes), fn, marge=marge, cond=0.7)

def donnees_gobelet():
    P = 'Select__ConfigPlayData__PlayData__Texture__Select__T_Playdata_'
    M = {'Mozi_01': 'Infos joueur', 'Mozi_02': 'Infos voitures', 'Mozi_Instore_02': 'Records par tracé',
         'Mozi_Online_01': 'Rang en ligne', 'Mozi_Online_02': 'Manche en cours', 'Mozi_Online_03': 'Manches passées',
         'Mozi_Online_04': 'Records par tracé', 'Mozi_Playerdata_01': 'Données licence', 'Mozi_Playerdata_02': 'Infos objets',
         'Mozi_Playerdata_03': 'Titres', 'Mozi_Playerdata_04': 'Kilométrage', 'Mozi_Story_01': 'Rang histoire',
         'Mozi_Story_02': 'Progression histoire', 'Mozi_Theory_01': 'Rang théorie', 'Mozi_Theory_02': 'Trophées',
         'Mozi_Theory_03': 'Partenaire', 'Mozi_Theory_04': 'Niveau rivaux', 'Mozi_Trial_02': 'Records par tracé',
         'Online_Mozi_01': 'Rang en ligne', 'Online_Mozi_02': 'Manche en cours', 'Online_Mozi_03': 'Manches passées',
         'Online_Mozi_04': 'Records par tracé'}
    # même taille pour toute la série (comme l'original) : 36 px, condensé si trop large
    for k, txt in M.items():
        f = P + k + '.png'; W_, H_ = Image.open(os.path.join(ICI, 'in', f)).size
        for t in range(48, 20, -1):   # 48 px comme l'original ; condensé jusqu'à 62 % avant de réduire
            c = argent(txt, 'gothique', t, 0.28, fort=True)
            if c.width <= W_ - 8: break
            if (W_ - 8) / c.width >= 0.62: c = c.resize((W_ - 8, c.height), Image.LANCZOS); break
        img = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); poser(img, c, (0, 0, W_, H_), 'centre'); yield f, img
    Q = 'Select__ConfigPlayData__PlayData__Texture__'
    f = Q + 'T_Com_SelectPanel_Focus_Icon_CurrentSeason.png'; yield f, pastille_jaune(f, 'Saison actuelle', (16, 12, 148, 40), air=10)
    # bandeau vert « シーズン2 »
    f = Q + 'T_Playdata_Trial_BaseWindow_CourseRecord_SeasonTitle02.png'
    a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA')); rgb = a[..., :3].astype(int)
    vert = (rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2]) > 40) & (a[..., 3] > 150)
    texte = (a[..., 3] > 100) & ~vert; texte[:, 240:] = False
    gauche = np.zeros_like(vert)
    for y in range(a.shape[0]):   # on ne touche pas au biseau gauche du bandeau
        xs = np.where(vert[y])[0]
        if len(xs): gauche[y, :xs.min() + 2] = True
    texte &= ~gauche
    texte = cv2.dilate(texte.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~gauche
    img = Image.fromarray(vider_rangées(a, texte, vert))
    c = texte_couches('Saison 2', 'gothique', 30, [((0, 0, 0), 3)], [(0, (255, 255, 255)), (1, (235, 235, 235))], 0.25)
    c = ombre(c, 2, 2, 1, (0, 0, 0), 0.8); s_ = 30 / c.height; c = c.resize((int(c.width * s_), int(c.height * s_)), Image.LANCZOS)
    poser(img, c, (26, 2, 200, 36), 'gauche'); yield f, img
    # gobelets
    C = 'Select__PaperCupCustomize__Select__Texture__T_Cup_Customize_Mozi_'
    N = 'Select__PaperCupCustomize__Texture__T_Cup_Name_Text_'
    G = {'00': ('Aucun', None), '01': ('Gobelet', 'normal'), '14': ('Gobelet', 'café'), '50': ('Gobelet', 'Lifeguard'),
         '51': ('Bouteille', 'Lifeguard'), '53': ('Figurine', 'Reimu Hakurei'), '54': ('Figurine', 'Marisa Kirisame'),
         '55': ('Figurine', 'Aya Shameimaru'), '56': ('Mug isotherme', 'MF Ghost'), '57': ('Mug isotherme', 'MFG Angels'),
         '58': ('Figurine', 'Sakuya Izayoi'), '59': ('Figurine', 'Remilia Scarlet'), '60': ('Figurine', 'Flandre Scarlet')}
    for k, (nom, det) in G.items():
        f = C + k + '.png'
        if det is None or k == '01':
            txt = nom if det is None else f'{nom} ({det})'; W_, H_ = Image.open(os.path.join(ICI, 'in', f)).size
            for t in range(48, 20, -1):
                c = argent(txt, 'gothique', t, 0.28, fort=True)
                if c.width <= W_ - 8: break
                if (W_ - 8) / c.width >= 0.62: c = c.resize((W_ - 8, c.height), Image.LANCZOS); break
            img = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); poser(img, c, (0, 0, W_, H_), 'centre'); yield f, img
        else: yield f, argent_lignes(f, [nom, f'({det})'])
        f = N + k + '.png'; yield f, legende(f, nom if det is None else f'{nom} ({det})')

def etiquette_fixe(f, txt, police='gothique', fill=(255, 255, 255), contour=None, ep=0, halo=None, r=0, force=1.6, it=0.0, haut=0.9, ref=None):
    """Texte posé à la place du texte d'origine (même centre, même hauteur de lettres), style donné explicitement."""
    a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA')); H, W = a.shape[:2]
    m = (a[..., 3] > 150) & (a[..., :3].min(-1) > 200)   # lettres claires seulement (pas le halo ni le cerne)
    if m.sum() < 10: m = a[..., 3] > 150
    ys, xs = np.where(m)
    bx1, by1, bx2, by2 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    cx, cy = (bx1 + bx2) // 2, (by1 + by2) // 2
    hmax = (by2 - by1) * haut
    if ref:   # même taille et même largeur que la version de référence (Base / Eff superposées en jeu)
        t, lw0 = ref
        c = calque_texte(txt, police, t, fill, contour, ep, None, 0, it); c = c.crop(c.getbbox())
        if lw0 and c.width > lw0: c = c.resize((lw0, c.height), Image.LANCZOS)
    else:
        for t in range(int(hmax * 1.6), 6, -1):
            c = calque_texte(txt, police, t, fill, contour, ep, None, 0, it); c = c.crop(c.getbbox())
            if c.height <= hmax: break
    lw = W - 2 - (2 * (3 * r + max(1, r // 3)) if halo else 0)   # place pour tout le halo (sinon il est coupé au bord)
    if c.width > lw:
        k = lw / c.width
        c = c.resize((lw, c.height), Image.LANCZOS) if k >= 0.75 else c.resize((int(c.width * k / 0.75 * 0.75), int(c.height * k / 0.75)), Image.LANCZOS)
        if c.width > lw: c = c.resize((lw, c.height), Image.LANCZOS)
    etiquette_fixe.dernier = (t, c.width)
    if halo: c = lueur(c, halo, r, force, max(1, r // 3))
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    img.alpha_composite(c, (int(min(max(0, cx - c.width // 2), W - c.width)), int(min(max(0, cy - c.height // 2), H - c.height))))
    return img

def course_compteurs():
    L = 'Race__LastSpart__Texture__T_Race_LastSpartUnit1'; T = 'Race__Time__Texture__Number__T_Com_TimeCount'
    for base, eff, txt, coul, haut in [(L + '.png', L + 'eff.png', 'Reste', (0, 210, 130), 0.9),
                                       (T + 'Unit1_Base.png', T + 'Unit1_Eff.png', 'Temps restant', (255, 90, 0), 0.9),
                                       (T + 'Unit2_Base.png', T + 'Unit2_Eff.png', 's', (255, 90, 0), 1.25)]:
        # la version lumineuse d'abord (le halo prend de la place), la version de base reprend la même taille
        e = etiquette_fixe(eff, txt, halo=coul, r=6, force=2.2, haut=haut); ref = etiquette_fixe.dernier
        b = etiquette_fixe(base, txt, contour=(0, 0, 0), ep=3, haut=haut, ref=ref)
        yield base, b; yield eff, e
    f = 'Race__Cup__Common__Texture__T_Race_CupOnomatope2.png'
    yield f, etiquette_fixe(f, 'Silence…', police='serif_gi', contour=(20, 20, 20), ep=2, haut=0.8)

def divers_textes():
    import seul as S
    A = 'Aime__Recieve__Texture__T_Aime_Recieve'
    a0 = np.array(Image.open(os.path.join(ICI, 'in', A + 'HeadDriver.png')).convert('RGBA')); ys, xs = np.where(a0[..., 3] > 40)
    st0 = S.style(a0, (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); st0.pop('h', None)
    for f, txt in [(A + 'ChanteName.png', 'Changement de pseudo'), (A + 'HeadDriver.png', 'Niveau pilote'),
                   (A + 'HeadLevel.png', 'Niveau charisme'), (A + 'HeadMilage.png', 'Kilométrage'),
                   (A + 'HeadPresent.png', 'Cadeau pour tous'), (A + 'HeadSpec.png', 'Voitures full spec')]:
        yield f, legende(f, txt, rempl=st0)
    P = 'Common__PressStart__Texture__T_Com_PressSuggest'
    for n, txt in [('1', 'Appuyez sur START'), ('2', 'Insérez des pièces'), ('2eff', 'Insérez des pièces'),
                   ('3', 'Insérez des pièces'), ('3eff', 'Insérez des pièces')]:
        f = P + n + '.png'; yield f, legende(f, txt, bande=(0, 44))
    yield 'Common__ReEntrySkip__Texture__T_Com_EntSkipCap.png', legende('Common__ReEntrySkip__Texture__T_Com_EntSkipCap.png', 'Passer la\nréinscription')
    M = 'Matching__Texture__'
    f = M + 'T_Match_CourseSelected_Text_Eff.png'; a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
    noir = (a[..., :3].max(-1) < 40) & (a[..., 3] > 200); fond = np.median(a[noir], 0).astype(np.uint8)
    a[(a[..., 3] > 200) & ~noir] = fond; img = Image.fromarray(a)
    c = legende(M + 'T_Match_CourseSelected_Text.png', 'Parcours choisi !'); img.alpha_composite(c.resize(img.size)); yield f, img
    for f, txt in [(M + 'T_Match_CourseSelected_Text.png', 'Parcours choisi !'),
                   (M + 'WaitingEntry__T_Entry_TitleLogo.png', 'Course en salle   Inscriptions ouvertes !'),
                   (M + 'WaitingEntry__T_Entry_WaitingCaption.png', 'Inscriptions ouvertes !'),
                   ]:
        yield f, legende(f, txt)
    f = M + 'WaitingEntry__T_Entry_WaitingLogo.png'; arr = releve_degrade(f); ce = cerne_releve(f)
    def logo(t):
        cs = [metal_couleur(l, t, arr, 0.2, ce) for l in ('Inscriptions', 'ouvertes !')]
        W_ = max(c.width for c in cs); out = Image.new('RGBA', (W_, sum(c.height for c in cs)), (0, 0, 0, 0)); y = 0
        for i, c in enumerate(cs): out.alpha_composite(c, (int(W_ * 0.08) * i, y)); y += c.height
        return lueur(out, (255, 140, 30), 4, 1.2, 1)
    yield f, titre_style(f, 'x', logo, marge=4, cond=0.75)
    R = 'Ranking__AdvRanking__Texture__T_AdvRanking_TitleText'
    for n, txt in [('1', 'Contre-la-montre (général)'), ('2', 'Contre-la-montre (salle)'), ('3', 'Grade pilote (salle)'), ('4', 'Rang course salle')]:
        f = R + n + '.png'; yield f, legende(f, txt)
    G = 'Select__AvaterGacha__GachaResult__Texture__T_Gacha_'
    for f, txt in [(G + 'Caption.png', "Pièces d'avatar obtenues !!"), (G + 'DialogueCap01.png', 'Mode standard'),
                   (G + 'DialogueCap02.png', 'Mode premium'), (G + 'DialogueQuantity1.png', 'x1'),
                   (G + 'DialogueTitleAsk.png', "Échanger un ticket avatar contre une pièce ?")]:
        yield f, legende(f, txt)
    f = 'GameOver__Texture__T_Over_CautionText.png'
    yield f, legende(f, 'Ce jeu est une fiction.\nSur la vraie route, respecte le code\net conduis prudemment.')
    f = 'TheoryStrongRivalRelease__Textures__T_TheoryStrongRivalRelease_Release_ExpGet.png'
    yield f, legende(f, "Gagne et rafle plein d'EXP !")

def pastille(f, txt, air=4, police='gothique', it=None, deux=False):
    """Pastille / badge à fond uni (jaune, vert, rouge…) : fond = couleur dominante, texte = trous du fond ;
    couleurs du texte (cœur + cerne) relevées sur l'original, nouveau texte centré dans la zone de l'ancien."""
    import seul as S
    a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA')); rgb = a[..., :3].astype(int); H, W = a.shape[:2]
    op = a[..., 3] > 200
    q = (rgb[op] // 24); cles, nb = np.unique(q[:, 0] * 10000 + q[:, 1] * 100 + q[:, 2], return_counts=True)
    k = cles[nb.argmax()]; ref = np.array([k // 10000, (k // 100) % 100, k % 100]) * 24 + 12
    fond = op & (np.abs(rgb - ref).sum(-1) < 110)
    ferme = cv2.morphologyEx(fond.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    ext = np.pad(1 - ferme, 1, constant_values=1).astype(np.uint8); mk = np.zeros((H + 4, W + 4), np.uint8)
    cv2.floodFill(ext, mk, (0, 0), 2); plein = (ext[1:-1, 1:-1] != 2)
    plein = cv2.erode(plein.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    texte = plein & ~fond
    d = cv2.distanceTransform(texte.astype(np.uint8), cv2.DIST_L2, 3)
    coeur = rgb[d >= max(1.5, d.max() * 0.5)]; bord = rgb[(d > 0) & (d < 1.5)]
    fill = tuple(int(v) for v in np.median(coeur, 0)) if len(coeur) else (0, 0, 0)
    cerne = tuple(int(v) for v in np.median(bord, 0)) if len(bord) else None
    if cerne and np.abs(np.array(cerne) - np.array(fill)).sum() < 60: cerne = None
    ys, xs = np.where(texte); x1, y1, x2, y2 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    if it is None:
        st = S.style(a, (x1, y1, x2, y2)); it = st.get('italique', 0.0)
    texte2 = cv2.dilate(texte.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & plein
    img = Image.fromarray(vider_rangées(a, texte2, fond))
    lignes = txt.split('\n')
    hz = (y2 - y1) / len(lignes); bw = x2 - x1
    for i, l in enumerate(lignes):
        c = texte_couches(l, police, 40, [(cerne, 3)] if cerne else [], [(0, fill), (1, fill)], it)
        sc = max(6, hz - (2 if deux else 0)) / c.height; c = c.resize((max(1, int(c.width * sc)), max(1, int(c.height * sc))), Image.LANCZOS)
        # plein intérieur disponible à cette hauteur
        yy = int(y1 + (i + 0.5) * hz); row = np.where(plein[min(H - 1, yy)])[0]
        lw = (row.max() - row.min() - 2 * air) if len(row) else bw
        if c.width > lw:
            if lw / c.width < 0.7: k2 = lw / (c.width * 0.7); c = c.resize((max(1, int(c.width * k2)), max(1, int(c.height * k2))), Image.LANCZOS)
            c = c.resize((min(c.width, lw), c.height), Image.LANCZOS)
        cx = (row.min() + row.max()) // 2 if len(row) else (x1 + x2) // 2
        img.alpha_composite(c, (int(cx - c.width // 2), int(y1 + i * hz + (hz - c.height) / 2)))
    return img

def badge(f, txt, sorte, fill, cerne=None, ep=2, it=0.18, halo=None, air=6, interligne=0.0):
    """Badge à fond clair dégradé (jaune / vert) : texte détecté par sa couleur, effacé par interpolation par rangée,
    nouveau texte aux couleurs données, centré dans la zone pleine du badge."""
    a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA')); r, g, b, al = [a[..., k].astype(int) for k in range(4)]
    H, W = al.shape
    plein = cv2.erode((al > 230).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    if sorte == 'jaune': tx = plein & (g < 215)
    elif sorte == 'vert': tx = plein & (g < 225)
    if sorte in ('jaune', 'vert'):
        tx = cv2.dilate(tx.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & plein
        out = a.copy(); interp_rangées(out, tx)
    elif sorte == 'sombre':   # boîte noire translucide
        tx = al > 110; tx = cv2.dilate(tx.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        out = a.copy(); out[tx] = (0, 0, 0, 102)
    img = Image.fromarray(out)
    ys, xs = np.where(tx if tx.any() else plein); y1, y2 = ys.min(), ys.max() + 1
    yp, xp = np.where(plein if sorte != 'sombre' else al > 90)
    lignes = txt.split('\n'); n = len(lignes)
    hz = (y2 - y1) / n
    couches = [(cerne, ep)] if cerne else []
    cs = [texte_couches(l, 'gothique', 60, couches, [(0, fill[0]), (1, fill[1])] if isinstance(fill[0], tuple) else [(0, fill), (1, fill)], it) for l in lignes]
    for k, c in enumerate(cs):
        c = c.crop(c.getbbox()); sc = (hz * (0.92 if n == 1 else 0.95)) / c.height
        c = c.resize((max(1, int(c.width * sc)), max(1, int(c.height * sc))), Image.LANCZOS)
        if halo: c = lueur(c, halo, 3, 1.4, 1)
        yy = int(y1 + (k + 0.5) * hz); row = np.where((plein if sorte != 'sombre' else al > 90)[min(H - 1, yy)])[0]
        x1, x2 = (row.min(), row.max()) if len(row) else (xp.min(), xp.max())
        lw = x2 - x1 - 2 * air
        if c.width > lw:
            if lw / c.width < 0.72:
                k2 = lw / (c.width * 0.72); c = c.resize((max(1, int(c.width * k2)), max(1, int(c.height * k2))), Image.LANCZOS)
            c = c.resize((min(c.width, lw), c.height), Image.LANCZOS)
        img.alpha_composite(c, (int((x1 + x2) / 2 - c.width / 2), int(y1 + k * hz + (hz - c.height) / 2)))
    return img

def tampon_cadre(f, lignes, coul=(255, 28, 28)):
    """Tampon à cadre rouge : intérieur vidé, cadre gardé, texte rouge sur une ou deux lignes."""
    a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA')); al = a[..., 3]
    ys, xs = np.where(al > 200); x1, y1, x2, y2 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    ym = (y1 + y2) // 2; ep = 0
    while ep < 20 and al[ym, x1 + ep] > 200: ep += 1
    ep += 2; out = a.copy(); out[y1 + ep:y2 - ep, x1 + ep:x2 - ep, 3] = 0; img = Image.fromarray(out)
    zone = (x1 + ep, y1 + ep, x2 - ep, y2 - ep); hz = (zone[3] - zone[1]) / len(lignes)
    for k, l in enumerate(lignes):
        c = texte_couches(l, 'gothique', 60, [], [(0, coul), (1, coul)], 0.0); c = c.crop(c.getbbox())
        sc = hz * 0.9 / c.height; c = c.resize((max(1, int(c.width * sc)), max(1, int(c.height * sc))), Image.LANCZOS)
        if c.width > zone[2] - zone[0]: c = c.resize((zone[2] - zone[0], c.height), Image.LANCZOS)
        c = lueur(c, (255, 235, 80), 2, 1.0, 1)
        img.alpha_composite(c, (int((zone[0] + zone[2] - c.width) / 2), int(zone[1] + k * hz + (hz - c.height) / 2)))
    return img

def badges():
    C = 'Common__ComParts__Texture__'; P = C + 'T_Com_SelectPanel_Focus_Icon_'
    rouge = ((215, 0, 0), (150, 0, 0)); vert = ((0, 95, 0), (0, 70, 0))
    yield C + 'T_Com_Customize_Icon_Equip.png', badge(C + 'T_Com_Customize_Icon_Equip.png', 'Équipé', 'sombre', ((255, 255, 120), (240, 170, 0)), (200, 0, 0), 3, 0.0, halo=(230, 0, 0))
    for n, txt in [('AvatarGachaEndingSoon', 'Bientôt fini'), ('Limited', 'Durée limitée'), ('Suggest', 'Conseillé')]:
        yield P + n + '.png', badge(P + n + '.png', txt, 'jaune', rouge, None, 0, 0.18 if n != 'Limited' else 0.0)
    for n, txt in [('PartsSetting', 'Équipé'), ('PartsSettingEntry', 'Enregistré')]:
        yield P + n + '.png', badge(P + n + '.png', txt, 'jaune', rouge, (60, 0, 0), 3, 0.2)
    f = C + 'T_Theory_SelectRival_Forcus_Mode_LvUpIcon.png'; yield f, badge(f, 'Rivaux Lv UP!', 'jaune', rouge, (60, 0, 0), 2, 0.2)
    for n, txt in [('Purchased', 'Acheté'), ('PurchasedAll', 'Tout acheté'), ('PurchasedOwn', 'Possédé')]:
        yield P + n + '.png', badge(P + n + '.png', txt, 'vert', vert, None, 0, 0.0)
    yield C + 'T_Shop_IconOwn.png', badge(C + 'T_Shop_IconOwn.png', 'Possédé', 'vert', vert, None, 0, 0.0)
    yield P + 'StoryRankExp.png', badge(P + 'StoryRankExp.png', 'EXP rang histoire\nUP', 'vert', ((40, 100, 20), (30, 80, 10)), None, 0, 0.0)
    f = C + 'T_Theory_SelectRival_Forcus_SelectIcon.png'; yield f, badge(f, 'Choisi', 'vert', ((10, 60, 10), (0, 40, 0)), None, 0, 0.18)
    f = C + 'T_Theory_SelectRival_Forcus_Player_Icon_Stronger.png'; yield f, tampon_cadre(f, ['Plus', 'fort'])
    f = C + 'T_Theory_SelectRival_Forcus_Selected.png'; yield f, legende(f, '※ Rechoisir pour annuler')

def legende_2l(f, l1, l2, zone=None, cond=1.0):
    """Légende sur deux lignes : chaque ligne est refaite dans sa propre bande de rangées (dans zone=(y0,y1) si donnée)."""
    a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA')); H = a.shape[0]; r = (a[..., 3] > 60).sum(1)
    z0, z1 = zone or (0, H); h = z1 - z0
    m = z0 + int(h * 0.35) + int(np.argmin(r[z0 + int(h * 0.35):z0 + int(h * 0.65)]))
    i1 = np.array(legende(f, l1, bande=(z0, m), cond=cond)); i2 = np.array(legende(f, l2, bande=(m, z1), cond=cond))
    i1[m:z1] = i2[m:z1]; return Image.fromarray(i1)

def _degr(h, arrets):
    """Tableau (h,3) : dégradé vertical à n arrêts [(pos, couleur)]."""
    pos = np.array([p for p, _ in arrets]); cols = np.array([c for _, c in arrets], float)
    y = np.linspace(0, 1, h); return np.stack([np.interp(y, pos, cols[:, k]) for k in range(3)], 1)

def clear_or(txt, t, anneau, arrets_or, texture=None):
    """Titres « CLEAR » de fin d'histoire : or texturé, filet coloré fin, cerne noir, anneau argent biseauté, relief et ombre."""
    from PIL import ImageFont, ImageDraw
    from uitexte import POLICES
    f = ImageFont.truetype(POLICES['gothique'], t)
    e1 = max(2, t // 26); e2 = e1 + max(2, t // 13); e3 = e2 + max(3, t // 11); P = e3 + 4
    x0, y0, x1, y1 = f.getbbox(txt); W, H = x1 - x0 + 2 * P, y1 - y0 + 2 * P
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text((P - x0, P - y0), txt, font=f, fill=255); m = np.array(m)
    dil = lambda e: cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * e + 1, 2 * e + 1)))
    out = np.zeros((H, W, 4), np.float32)
    def couche(al, rgb):
        a = al.astype(np.float32)[..., None] / 255
        out[..., :3] = out[..., :3] * (1 - a) + rgb * a; out[..., 3:] = np.maximum(out[..., 3:], a * 255)
    gy = _degr(H, [(0, (250, 250, 250)), (0.45, (150, 155, 160)), (0.55, (95, 100, 105)), (1, (225, 228, 232))])[:, None, :]
    couche(dil(e3), np.broadcast_to(gy, (H, W, 3)))
    couche(dil(e2), np.zeros((H, W, 3)))
    couche(dil(e1), np.broadcast_to(np.array(anneau, float), (H, W, 3)))
    go = _degr(H, arrets_or)[:, None, :].repeat(W, 1)
    if texture is not None:   # rayures relevées sur l'original (variation de luminance), répétées
        tx = cv2.resize(texture, (max(1, int(texture.shape[1] * H / texture.shape[0])), H))
        reps = W // tx.shape[1] + 1; tx = np.tile(tx, (1, reps))[:, :W]
        go = np.clip(go * (1 + tx[..., None]), 0, 255)
    couche(m, go)
    c = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    c = extrusion(c, max(3, t // 14), (15, 15, 15), 0.9, 0.6)
    return ombre(c, 3, 4, 4, (0, 0, 0), 0.5)

def texture_or(f):
    """Variation de luminance relative à l'intérieur des lettres dorées de l'original (rayures du métal)."""
    a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGB')).astype(np.float32)
    lum = a.mean(-1); hsv = cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2HSV)
    or_ = (hsv[..., 0] > 15) & (hsv[..., 0] < 35) & (hsv[..., 1] > 120) & (hsv[..., 2] > 150)
    ys, xs = np.where(or_); y1, y2 = ys.min(), ys.max()
    # bande de lettres : on prend la zone la plus dorée de 160 px de large
    col = or_[y1:y2].sum(0); best = int(np.argmax(np.convolve(col, np.ones(160), 'valid')))
    zone = lum[y1:y2, best:best + 160]; mz = or_[y1:y2, best:best + 160]
    lisse = cv2.blur(np.where(mz, zone, 0), (15, 15)) / np.maximum(cv2.blur(mz.astype(np.float32), (15, 15)), 1e-3)
    r = np.where(mz, zone / np.maximum(lisse, 1) - 1, 0)
    return np.clip(r, -0.25, 0.25).astype(np.float32) * 0.8

def ligne_bicolore(txt, t, coul_a, coul_b, halo=(255, 255, 255), it=0.0):
    """Une ligne où les passages [entre crochets] prennent coul_b (dégradé) et le reste coul_a ; halo blanc doux autour."""
    from PIL import ImageFont, ImageDraw
    from uitexte import POLICES
    import re
    f = ImageFont.truetype(POLICES['gothique'], t)
    morceaux = [(m.group(1) or m.group(2), bool(m.group(1))) for m in re.finditer(r'\[([^\]]*)\]|([^\[]+)', txt)]
    plein = ''.join(m for m, _ in morceaux)
    x0, _, x1, _ = f.getbbox(plein); _, y0, _, y1 = f.getbbox('ÀÉÊgjpq|'); P = t // 3   # hauteur fixe : mêmes lignes de base
    W, H = x1 - x0 + 2 * P, y1 - y0 + 2 * P
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text((P - x0, P - y0), plein, font=f, fill=255); m = np.array(m)
    rouge = np.zeros(W, bool); pos = 0
    for mo, r in morceaux:
        a = P - x0 + f.getlength(plein[:pos]); b = P - x0 + f.getlength(plein[:pos + len(mo)])
        if r: rouge[int(a):int(np.ceil(b))] = True
        pos += len(mo)
    ga = _degr(H, [(0, coul_a[0]), (1, coul_a[1])]); gb = _degr(H, [(0, coul_b[0]), (1, coul_b[1])])
    rgb = np.where(rouge[None, :, None], gb[:, None, :], ga[:, None, :])
    out = np.dstack([rgb, m]).astype(np.uint8); c = Image.fromarray(out)
    if it: c = c.transform(c.size, Image.AFFINE, (1, it, -it * H / 2, 0, 1, 0), Image.BICUBIC)
    b = c.getbbox(); c = c.crop((b[0], P // 2, b[2], H - P // 2))
    return lueur(c, halo, max(2, t // 7), 1.8, max(1, t // 12)) if halo else c

def fin_histoire():
    S_ = 'StoryClear__Texture__'
    for n, txt in [('ChapterTitle__T_StoryClear_ChapterTitle03.png', 'Choc'), ('ChapterTitle__T_StoryClear_ChapterTitle04.png', 'Assaut')]:
        yield S_ + n, titre_style(S_ + n, txt, lambda t, x=txt: argent(x, 'gothique', t, 0.0, fort=True), marge=6, cond=0.7)
    f = S_ + 'StoryType__T_StoryClear_StoryType01.png'
    yield f, titre_style(f, 'x', lambda t: argent('Arc Gunma', 'gothique', t, 0.0, fort=True), marge=8)
    OR = [(0, (160, 110, 10)), (0.3, (235, 190, 40)), (0.5, (255, 250, 170)), (0.56, (250, 215, 60)), (0.8, (225, 160, 20)), (1, (255, 225, 90))]
    for n, txt, ce in [('T_StoryClear_AllDifficulty.png', 'Toutes les difficultés réussies à 100 % !', (235, 20, 10)),
                       ('T_StoryClear_AllLap.png', 'Tous les tours réussis !', (250, 250, 250)),
                       ('T_StoryClear_AlllapComp.png', 'Tous les tours réussis à 100 % !', (20, 140, 255))]:
        f = S_ + n; tx = texture_or(f)
        yield f, titre_style(f, txt, lambda t, x=txt, c_=ce, tx_=tx: clear_or(x, t, c_, OR, tx_), marge=4, cond=0.62)
    f = S_ + 'T_StoryClear_DetailRelease00.png'
    yield f, titre_style(f, 'x', lambda t: argent('Choix de difficulté débloqué !!', 'gothique', t, 0.0, fort=True), marge=4, cond=0.66)
    f = S_ + 'T_StoryClear_ChapterUnit3.png'; yield f, titre_style(f, 'x', lambda t: argent('e tour', 'gothique', t, 0.0, fort=True), marge=6)
    f = S_ + 'T_StoryClear_DetailUnit01.png'; yield f, titre_style(f, 'x', lambda t: argent('Difficulté', 'gothique', t, 0.0, fort=True), marge=6, cond=0.7)
    # couleur relevée sur l'original : dégradé horizontal sur toute la largeur de l'image, noir -> rouge (176,0,0) au centre -> noir
    PROFIL = [(0, 4), (0.04, 15), (0.13, 44), (0.27, 107), (0.4, 153), (0.48, 175), (0.57, 165), (0.7, 117), (0.84, 58), (0.93, 19), (1, 0)]
    def sous_titre(f, l1, l2, decal):
        BL = ((255, 255, 255), (255, 255, 255))
        def fn(t):
            cs = [ligne_bicolore(l, t, BL, BL, halo=None) for l in (l1, l2)]
            d = int(cs[0].width * 0.3) if decal else 0; pas = int(cs[0].height * 0.82)
            w = max(cs[0].width, cs[1].width + d); o = Image.new('RGBA', (w, pas + cs[1].height), (0, 0, 0, 0))
            o.alpha_composite(cs[0], (0, 0)); o.alpha_composite(cs[1], (d, pas)); return o.crop(o.getbbox())
        W, H = Image.open(os.path.join(ICI, 'in', f)).size
        lettres = np.array(ajuster_fn(fn, H - 10, W - 10, cond=0.75))
        al = np.zeros((H, W), np.float32); y0 = (H - lettres.shape[0]) // 2
        al[y0:y0 + lettres.shape[0], 5:5 + lettres.shape[1]] = lettres[..., 3]
        r = np.interp(np.arange(W) / (W - 1), [p for p, _ in PROFIL], [v for _, v in PROFIL])
        rgb = np.zeros((H, W, 3), np.float32); rgb[..., 0] = r; rgb[..., 1] = r * 0.02; rgb[..., 2] = r * 0.05
        # halo blanc doux + petite ombre, sous les lettres
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        halo = np.clip(cv2.GaussianBlur(cv2.dilate(al, k), (0, 0), 3) * 1.8, 0, 255)
        sh = np.zeros_like(al); sh[2:, 2:] = al[:-2, :-2]; sh = cv2.GaussianBlur(sh, (0, 0), 2) * 0.5
        out = np.zeros((H, W, 4), np.float32)
        a_s = sh / 255; out[..., 3] = sh
        a_h = halo / 255; out[..., :3] = 255 * a_h[..., None] + out[..., :3] * (1 - a_h[..., None]); out[..., 3] = 255 * (a_h + a_s * (1 - a_h))
        a_l = al / 255; out[..., :3] = rgb * a_l[..., None] + out[..., :3] * (1 - a_l[..., None]); out[..., 3] = np.maximum(out[..., 3], al)
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    f = S_ + 'T_StoryClear_DetailSubCap1.png'; yield f, sous_titre(f, 'À chaque chapitre terminé,', 'les rivaux se renforcent !', 1)
    f = S_ + 'T_StoryClear_DetailSubCap2.png'; yield f, sous_titre(f, 'Défie des rivaux encore plus forts !', 'Refais des tours pour des objets rares !', 0)

def bandeau_or(f, txt, x0=None, x1=None, it=0.25):
    """Texte doré sur bandeau sombre (bonus Aime) : lettres dorées effacées par interpolation par rangée, texte or refait au même endroit."""
    a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA')); r, g, b = [a[..., k].astype(int) for k in range(3)]
    H, W = r.shape
    m = (r > 90) & (r - b > 40) & (a[..., 3] > 0)
    if x0 is not None: m[:, :x0] = False
    if x1 is not None: m[:, x1:] = False
    ys, xs = np.where(m); bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    tx = np.zeros_like(m); tx[by0 - 4:by1 + 5, bx0 - 14:bx1 + 15] = True
    out = a.copy(); interp_rangées(out, tx); img = Image.fromarray(out)
    c = ajuster_fn(lambda t: or_metal(txt, 'serif_g', t, it), int((by1 - by0) * (0.95 if by1 - by0 < 60 else 0.47)) + 8, (x1 or W) - (x0 or 0) - 20, cond=0.75)
    img.alpha_composite(c, (int(min(max(0, (bx0 + bx1 - c.width) // 2), W - c.width)), int((by0 + by1 - c.height) // 2)))
    return img

def lancement_aime():
    B = 'Boot__Steer__Texture__T_steer_mes_0'
    # ligne japonaise remplacée, anglais et chinois gardés
    f = B + '1.png'; a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA')); a[:55, :, 3] = 0; img = Image.fromarray(a)
    c = ajuster_fn(lambda t: ombre(ligne_bicolore('[【IMPORTANT】]Centrez le volant, puis appuyez sur START', t, ((255, 240, 60), (255, 200, 0)), ((255, 40, 20), (220, 0, 0)), halo=None), 2, 2, 2, (0, 0, 0), 0.8), 50, 1290, cond=0.8)
    img.alpha_composite(c, (258, 38 - c.height // 2)); yield f, img
    f = B + '2.png'; yield f, legende(f, 'Ne touchez ni au volant, ni au frein, ni à l\'accélérateur !', bande=(0, 48), aligne='gauche')
    f = B + '3.png'; yield f, legende(f, 'Réglage terminé. Vous pouvez le refaire dans STEERING ADJUSTMENTS du mode test.', bande=(0, 48), aligne='gauche')
    R = 'Aime__Recieve__Texture__T_Aime_Recieve'
    yield R + 'Footer.png', bandeau_or(R + 'Footer.png', 'Objets bonus obtenus !')
    yield R + 'HeaderSWDC.png', bandeau_or(R + 'HeaderSWDC.png', 'Bonus SWDC', 300, 960)
    yield R + 'HeaderZero.png', bandeau_or(R + 'HeaderZero.png', 'Bonus Initial D Zero', 300, 960)
    M = 'Matching__Texture__T_Match_DialogueText'
    f = M + '1.png'; img = legende(f, 'Course privée', bande=(20, 82), rempl={'italique': 0.0}); img.save(os.path.join(ICI, 'essai', '_tmp.png'))
    yield f, fusion_bandes(img, legende_2l(f, 'Course avec ces pilotes.', '※ Aucun autre joueur ne pourra rejoindre.', zone=(86, 156), cond=0.7), 84)
    f = M + '2.png'; img = legende(f, 'Course ouverte', bande=(20, 82), rempl={'italique': 0.0})
    yield f, fusion_bandes(img, legende_2l(f, "D'autres joueurs peuvent encore", "rejoindre jusqu'à la fin du temps.", zone=(86, 156), cond=0.7), 84)

def fusion_bandes(haut, bas, y):
    a = np.array(haut); b = np.array(bas); a[y:] = b[y:]; return Image.fromarray(a)

def base_lama(f, boites, pad=3):
    """Original, avec les zones de texte remplacées par la version effacée par LaMa (lama/)."""
    o = Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'); l = Image.open(os.path.join(ICI, 'lama', f)).convert('RGBA').resize(o.size)
    a = np.array(o); b = np.array(l)
    for x, y, w, h in boites:
        a[max(0, y - pad):y + h + pad, max(0, x - pad):x + w + pad, :3] = b[max(0, y - pad):y + h + pad, max(0, x - pad):x + w + pad, :3]
    return Image.fromarray(a)

def poser_centre(img, c, cx, cy):
    img.alpha_composite(c, (int(min(max(0, cx - c.width / 2), img.width - c.width)), int(min(max(0, cy - c.height / 2), img.height - c.height))))

def or_balaye(txt, police, t):
    """Or relevé sur les noms Wangan : balayage horizontal or -> crème clair -> or -> or bruni, ombre noire nette en bas à droite."""
    from PIL import ImageFont, ImageDraw
    from uitexte import POLICES
    f = ImageFont.truetype(POLICES.get(police, police), t)
    x0, y0, x1, y1 = f.getbbox(txt); P = max(2, t // 12); W, H = x1 - x0 + 2 * P + 4, y1 - y0 + 2 * P + 4
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text((P - x0, P - y0), txt, font=f, fill=255); m = np.array(m).astype(np.float32)
    xs = np.linspace(0, 1, W)
    arr = [(0, (235, 190, 50)), (0.3, (250, 225, 110)), (0.47, (255, 250, 215)), (0.6, (245, 205, 70)), (1, (195, 145, 25))]
    gx = np.stack([np.interp(xs, [p for p, _ in arr], [c[k] for _, c in arr]) for k in range(3)], 1)
    gy = np.linspace(1.05, 0.9, H)[:, None, None]
    rgb = np.clip(gx[None] * gy, 0, 255)
    d = max(2, t // 16); sh = np.zeros_like(m); sh[d:, d:] = m[:-d, :-d]; sh = cv2.GaussianBlur(sh, (0, 0), 0.8)
    out = np.zeros((H, W, 4), np.float32); a = m / 255
    out[..., :3] = rgb * a[..., None]; out[..., 3] = np.maximum(m, sh * 0.9)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def cartes_boite():
    def carte_at(f, box, larg):
        img = base_lama(f, [box]); x, y, w, h = box
        c = ajuster_fn(lambda t: argent('Automatique', 'gothique', t, 0.12, fort=True), int(h * 1.35), larg, cond=0.8)
        poser_centre(img, c, x + w / 2, y + h / 2); return img
    f = 'Config__Texture__T_Config_info_img_01.png'; yield f, carte_at(f, (141, 245, 187, 35), 300)
    f = 'Select__TransMission__Texture__T_Sel_TransMission_Base_00.png'; yield f, carte_at(f, (132, 224, 264, 47), 420)
    def carte_mt(f, haut, mission, bulle):
        img = base_lama(f, [haut, mission])
        # bulle jaune : on garde son cadre noir, seules les lettres (non jaunes à l'intérieur du jaune) sont bouchées
        a = np.array(img); x, y, w, h = bulle; z = a[y:y + h, x:x + w]
        jaune = (z[..., 0] > 190) & (z[..., 1] > 170) & (z[..., 2] < 140)
        dedans = cv2.morphologyEx(jaune.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8)).astype(bool)
        dedans = cv2.erode(dedans.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        tx = dedans & ~jaune; tx = cv2.dilate(tx.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & dedans
        lig = np.where(jaune.mean(1) > 0.35)[0]          # rangées franchement jaunes : l'intérieur, pas le cadre noir
        garde = np.zeros_like(tx); garde[lig.min() + 1:lig.max()] = True
        # dans chaque rangée, seulement entre le premier et le dernier pixel jaune (les bords noirs obliques restent)
        for r_ in range(tx.shape[0]):
            j_ = np.where(jaune[r_])[0]
            if len(j_): garde[r_, :j_.min() + 1] = False; garde[r_, j_.max():] = False
        tx &= garde
        zz = z.copy(); interp_rangées(zz, tx); a[y:y + h, x:x + w] = zz; img = Image.fromarray(a)
        for (x, y, w, h), txt in ((haut, 'Avancée'), (mission, 'Manuelle')):
            c = ajuster_fn(lambda t, s_=txt: argent(s_, 'gothique', t, 0.12, fort=True), int(h * 1.0), int(w * 1.15), cond=0.8)
            img.alpha_composite(c, (int(x), int(y + h / 2 - c.height / 2)))
        x, y, w, h = bulle
        c = ajuster_fn(lambda t: texte_couches('Levier au centre = AT !', 'gothique', t, [((255, 255, 255), max(2, t // 5))], [(0, (0, 0, 0)), (1, (0, 0, 0))], 0.2), int(h * 0.62), int(w * 0.84), cond=0.75)
        poser_centre(img, c, x + w * 0.5, y + h * 0.52); return img
    f = 'Config__Texture__T_Config_info_img_02.png'; yield f, carte_mt(f, (85, 169, 161, 36), (98, 256, 134, 37), (188, 293, 193, 41))
    f = 'Select__TransMission__Texture__T_Sel_TransMission_Base_01.png'; yield f, carte_mt(f, (51, 115, 225, 44), (70, 235, 178, 54), (203, 291, 251, 59))
    A = 'Reward__Texture__Icon_Avatar__T_Reward_Icon_Avatar_0'
    def bloc_texte(o):
        # lettres blanches + cerne noir de l'original, dans la bande centrale ; boîte englobante
        m = ((o[..., :3].min(-1) > 242) | (o[..., :3].max(-1) < 45)); m[:62] = False; m[186:] = False
        m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        gros = [s_ for s_ in st[1:] if s_[4] > 40]
        x1 = min(s_[0] for s_ in gros); y1 = min(s_[1] for s_ in gros); x2 = max(s_[0] + s_[2] for s_ in gros); y2 = max(s_[1] + s_[3] for s_ in gros)
        return x1, y1, x2 - x1, y2 - y1
    oeil = np.array(Image.open(os.path.join(ICI, 'in', A + '3.png')).convert('RGBA')).astype(int)[99:124, 52:84]
    # visage propre commun (même dessin pour 1, 2, 4, 5, 6, 7) : médiane des versions effacées par LaMa -> moins de traces
    propre = np.median(np.stack([np.array(Image.open(os.path.join(ICI, 'lama', A + k + '.png')).convert('RGBA').resize((240, 240))).astype(int) for k in '1267']), 0)
    for n, txt in [('1', 'Visage'), ('2', 'Tenue'), ('3', 'Yeux'), ('4', 'Bouche'), ('5', 'Accessoire'), ('6', 'Lunettes'), ('7', 'Coiffure')]:
        f = A + n + '.png'; o = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA')).astype(int)
        box = bloc_texte(o) if n != '3' else (89, 82, 68, 82)   # 3 : l'œil et l'oreille touchent le caractère, boîte fixée à la main
        x, y, w, h = box
        a = o.copy()
        if n == '3':   # visage de trois quarts : intérieur lisse, interpolation par rangée sur le caractère
            z = np.zeros(a.shape[:2], bool); z[y:y + h + 3, x:x + 65] = True
            g_ = a[..., :3].mean(-1).astype(np.uint8); dev = np.abs(g_.astype(int) - cv2.medianBlur(g_, 21).astype(int)) > 14
            m_ = z & ((a[..., :3].min(-1) > 236) | (a[..., :3].max(-1) < 90) | dev)
            m_ = cv2.dilate(m_.astype(np.uint8), np.ones((5, 5), np.uint8))
            a[..., :3] = cv2.inpaint(a[..., :3].astype(np.uint8), m_, 6, cv2.INPAINT_TELEA)
            # second œil (caché par 目 dans l'original) : œil gauche + sourcil en miroir, un peu resserré (vue de trois quarts)
            src = o[86:124, 54:85, :3].astype(np.float32)[:, ::-1]; hh, ww = src.shape[:2]
            # rectangle complet (peau comprise, même teinte que le visage) en miroir, bords fondus
            al = np.ones((hh, ww), np.float32); f_ = 4
            for k in range(f_):
                v = (k + 1) / (f_ + 1); al[k, :] *= v; al[-1 - k, :] *= v; al[:, k] *= v; al[:, -1 - k] *= v
            al = al[..., None]; cx = 124; x0_ = cx - ww // 2
            zz = a[86:124, x0_:x0_ + ww, :3]; a[86:124, x0_:x0_ + ww, :3] = src * al + zz * (1 - al)
            # trait de la mâchoire caché sous le caractère : on le prolonge
            t_ = np.ascontiguousarray(a[..., :3].astype(np.uint8)); cv2.line(t_, (155, 157), (143, 168), (55, 55, 55), 1, cv2.LINE_AA); a[..., :3] = t_
        elif n == '5':  # sourcils gardés : on ne remplace que les rangées du texte
            a[y - 2:y + h + 3, 4:236, :3] = propre[y - 2:y + h + 3, 4:236, :3]
        else:
            a[y - 6:y + h + 7, max(0, x - 6):x + w + 7, :3] = propre[y - 6:y + h + 7, max(0, x - 6):x + w + 7, :3]
        img = Image.fromarray(a.astype(np.uint8))
        if n == '5':   # les yeux de l'icône « accessoire » : on reprend l'œil dessiné de l'icône « yeux » (et son reflet en miroir)
            a = np.array(img).astype(int)
            peau = np.median(oeil[..., :3].reshape(-1, 3), 0)
            diff = ((np.abs(oeil[..., :3] - peau).sum(-1) > 90) | ((oeil[..., :3].max(-1) - oeil[..., :3].min(-1)) > 40)).astype(np.float32)
            al = cv2.GaussianBlur(cv2.dilate(diff, np.ones((3, 3), np.uint8)), (0, 0), 1)[..., None]
            for cx, mir in ((70, False), (134, True)):
                e = oeil[:, ::-1] if mir else oeil; al_ = al[:, ::-1] if mir else al
                zz = a[100:125, cx - 16:cx + 16, :3]; a[100:125, cx - 16:cx + 16, :3] = (e[..., :3] * al_ + zz * (1 - al_)).astype(int)
            img = Image.fromarray(a.astype(np.uint8))
        c = ajuster_fn(lambda t, s_=txt: ombre(texte_couches(s_, 'gothique', t, [((0, 0, 0), max(2, t // 8))], [(0, (255, 255, 255)), (1, (235, 235, 235))], 0.0), 2, 2, 2, (0, 0, 0), 0.4), int(h * 0.9) if n != '3' else 46, 226 if n != '3' else 126, cond=0.8)
        poser_centre(img, c, x + w / 2 if n in '34' else 120, y + h / 2 + (14 if n == '3' else 0)); yield f, img
    W_ = 'Reward__Texture__Wangan__T_Reward_WanganName0'
    for n, txt in [('1', 'Le Z du Diable'), ('2', 'Blackbird')]:
        f = W_ + n + '.png'
        yield f, titre_style(f, txt, lambda t, s_=txt: or_balaye(s_, 'serif_g', t), marge=1, ancre='gauche', cond=0.6)

def metal_brosse(txt, police, t, cond=1.0):
    """Lettres en métal brossé (撃破) : gris clair légèrement verdâtre, rayures diagonales, arête claire, relief et ombre sombres."""
    from PIL import ImageFont, ImageDraw
    from uitexte import POLICES
    f = ImageFont.truetype(POLICES.get(police, police), t)
    x0, y0, x1, y1 = f.getbbox(txt); P = max(4, t // 8); W, H = x1 - x0 + 2 * P, y1 - y0 + 2 * P
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text((P - x0, P - y0), txt, font=f, fill=255); m = np.array(m).astype(np.float32)
    if cond != 1.0: W = int(W * cond); m = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA)
    rng = np.random.default_rng(7)
    bruit = rng.normal(0, 1, (H + W, H + W)).astype(np.float32)
    k = np.zeros((31, 31), np.float32); np.fill_diagonal(k[:, ::-1], 1); k /= k.sum()
    raies = cv2.filter2D(bruit, -1, k)[:H, :W]; raies = raies / (raies.std() + 1e-6)
    base = _degr(H, [(0, (238, 240, 232)), (0.45, (200, 204, 190)), (0.7, (170, 174, 160)), (1, (215, 218, 206))])[:, None, :]
    rgb = np.clip(base * (1 + 0.16 * raies[..., None]), 0, 255)
    al = m / 255; e = max(1, t // 40)
    pad = np.pad(al, e); haut = np.clip(al - pad[:-2 * e, e:-e], 0, 1); gauche = np.clip(al - pad[e:-e, :-2 * e], 0, 1)
    arete = np.clip(haut + gauche, 0, 1)[..., None]
    rgb = rgb * (1 - 0.6 * arete) + 255 * 0.6 * arete
    out = np.zeros((H, W, 4), np.float32); out[..., :3] = rgb; out[..., 3] = m
    c = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    c = extrusion(c, max(3, t // 18), (35, 38, 30), 1.0, 0.6)
    return ombre(c, max(3, t // 14), max(4, t // 12), max(3, t // 14), (0, 0, 0), 0.75)

def bunta_cadeau():
    P = 'Select__Story__Bunta__Textures__mozi__'
    def lire(f): return np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
    # noms de course du menu Bunta (même style que 赤城／下り déjà validé)
    for n, txt in [('04', 'Irohazaka / Descente'), ('05', 'Akina (neige) / Descente'), ('07', 'Momiji Line / Descente'), ('08', 'Happogahara / Aller')]:
        f = P + 'T_Bunta_Select_mozi' + n + '.png'; yield f, legende(f, txt, fort=True)
    # encart « 文太に挑戦!! / ストーリー内に C9 で解放！ »
    f = 'Select__Mode__BaseWindow__Texture__T_StoryMode_BuntaCutin.png'; a = lire(f)
    # bas : « で », « ストーリー内に », « 解放！ » -> chaque rangée interpolée entre la droite du C9 et le bord du panneau
    for y in range(230, 307):
        row = a[y]; op = np.where(row[:, 3] > 250)[0]
        if len(op) == 0: continue
        xl = 199; xr = op.max() - 2
        while xr > 326 and (int(row[xr, :3].max()) > int(row[xl, :3].max()) + 25 or row[xr, 3] < 250): xr -= 1   # pas sur le liseré bleu du bord
        if xr <= xl + 2: continue
        k = np.linspace(0, 1, xr - xl + 1)[:, None]
        a[y, xl:xr + 1] = (row[xl].astype(np.float32) * (1 - k) + row[xr].astype(np.float32) * k).astype(np.uint8)
    zb = a[230:257, 200:338].astype(np.float32); a[230:257, 200:338] = cv2.GaussianBlur(zb, (1, 0), sigmaX=0.1, sigmaY=4).astype(np.uint8)   # lisse les rayures horizontales résiduelles
    # titre : texte + halo orange bouchés (inpaint), le nouveau titre et son halo recouvrent la zone
    x1, y1, x2, y2 = 112, 172, 368, 238
    z = a[y1:y2, x1:x2]; rgb = z[..., :3].astype(int)
    hsv = cv2.cvtColor(np.ascontiguousarray(z[..., :3]), cv2.COLOR_RGB2HSV)
    mz = ((hsv[..., 1] > 90) & (hsv[..., 0] < 30) & (hsv[..., 2] > 90)) | (rgb.min(-1) > 150)
    mz = cv2.morphologyEx(cv2.dilate(mz.astype(np.uint8), np.ones((7, 7), np.uint8)), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    mk = np.zeros(a.shape[:2], np.uint8); mk[y1:y2, x1:x2] = mz
    a[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3]), mk, 7, cv2.INPAINT_TELEA)
    a[..., 3] = cv2.inpaint(np.ascontiguousarray(a[..., 3]), mk, 7, cv2.INPAINT_TELEA)
    img = Image.fromarray(a)
    def titre(t):
        a_ = texte_couches('Défi ', 'serif_gi', t, [((0, 0, 0), max(3, t // 11))], [(0, (235, 40, 20)), (1, (170, 10, 5))])
        b_ = texte_couches('Bunta !!', 'serif_gi', t, [((0, 0, 0), max(3, t // 11))], [(0, (255, 255, 255)), (1, (225, 225, 225))])
        c = Image.new('RGBA', (a_.width + b_.width, max(a_.height, b_.height)), (0, 0, 0, 0))
        c.alpha_composite(a_, (0, c.height - a_.height)); c.alpha_composite(b_, (a_.width, c.height - b_.height))
        return c
    c = titre(60); s_ = min(36 / c.height, 222 / c.width); c = c.resize((int(c.width * s_), int(c.height * s_)), Image.LANCZOS)
    c = lueur(c, (255, 140, 20), 5, 1.6, 2); poser_centre(img, c, 240, 208)
    blanc = [(0, (255, 255, 255)), (1, (228, 228, 228))]
    p = texte_couches("Dans l'histoire,", 'gothique', 40, [((0, 0, 0), 5)], blanc, 0.2); s_ = 15 / p.height
    p = p.resize((int(p.width * s_), int(p.height * s_)), Image.LANCZOS); img.alpha_composite(p, (330 - p.width, 233))
    g = texte_couches('débloqué !', 'gothique', 60, [((0, 0, 0), 7)], blanc, 0.22); s_ = min(42 / g.height, 128 / g.width)
    g = ombre(g.resize((int(g.width * s_), int(g.height * s_)), Image.LANCZOS), 2, 2, 2, (0, 0, 0), 0.6)
    img.alpha_composite(g, (204, 251 + (48 - g.height) // 2)); yield f, img
    # tampon « 獲得済！ » : le cadre (plus grande pièce) est gardé, tout le reste effacé, nouveau texte tourné comme le cadre
    f = 'Reward__BattleGift__Texture__T_BattleGift_Stamp.png'; a = lire(f)
    n_, lab, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 20).astype(np.uint8), 8)
    cadre = 1 + int(np.argmax(st[1:, 2] * st[1:, 3]))
    a[..., 3] = np.where(lab == cadre, a[..., 3], 0)
    (cx, cy), (rw, rh), ang = cv2.minAreaRect(np.argwhere(lab == cadre)[:, ::-1].astype(np.float32))
    if ang > 45: ang -= 90
    img = Image.fromarray(a)
    c = texte_couches('Obtenu !', 'gothique', 80, [((255, 200, 190), 4)], [(0, (255, 48, 8)), (1, (240, 36, 0))], 0.18)
    s_ = min(46 / c.height, (min(rw, rh) if rw < rh else rw) * 0.78 / c.width) if False else min(56 / c.height, 150 / c.width)
    c = c.resize((int(c.width * s_), int(c.height * s_)), Image.LANCZOS)
    # grain de tampon : petits trous aléatoires
    ca = np.array(c); rng = np.random.default_rng(3); tr = rng.random(ca.shape[:2]) > 0.97
    tr = cv2.dilate(tr.astype(np.uint8), np.ones((2, 2), np.uint8)).astype(bool); ca[..., 3] = np.where(tr, ca[..., 3] // 4, ca[..., 3])
    c = Image.fromarray(ca).rotate(-ang, Image.BICUBIC, expand=True)
    poser_centre(img, c, int(cx), int(cy)); yield f, img
    # logo résultat « +バトルギフト拡散報酬 »
    f = 'Result__Texture__com__T_RsltCom_BattleGiftLogo.png'; a = lire(f); H, W = a.shape[:2]
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c = texte_couches('+ Bonus partage Battle Gift', 'gothique', 60, [((0, 0, 0), 7)], [(0, (255, 255, 200)), (0.5, (255, 235, 60)), (1, (240, 170, 0))], 0.22)
    s_ = min(26 / c.height, 1.0); c = c.resize((int(c.width * s_), int(c.height * s_)), Image.LANCZOS)
    if c.width > W - 14: c = c.resize((W - 14, c.height), Image.LANCZOS)
    c = lueur(c, (255, 240, 60), 3, 1.4, 1); poser_centre(img, c, W // 2, H // 2); yield f, img
    # « 撃破 » (Bunta battu)
    f = 'BuntaClear__Textures__T_BuntaClear_Gekiha.png'; a = lire(f); H, W = a.shape[:2]
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c = metal_brosse('VAINCU', 'serif_g', 200, cond=0.6)
    s_ = min((H - 6) / c.height, (W - 6) / c.width); c = c.resize((int(c.width * s_), int(c.height * s_)), Image.LANCZOS)
    poser_centre(img, c, W // 2, H // 2); yield f, img

def fonds_menu():
    """Noms des fonds du menu de départ (liste + panneau) : texte seul sur transparent."""
    I = 'Select__MenuBGCustomize__Texture__ItemParts__T_MenuCustom_'
    noms = ['Relais routier', 'Relais routier (automne/nuit)', 'Tofu Fujiwara (été/nuit)', 'Tofu Fujiwara',
            'Aire de Tatsumi (jour)', 'Aire de Tatsumi (nuit)', 'Devant la supérette', 'Parking du Taikanzan (MF Ghost)',
            'Garage (Initial D8)', 'Garage (Initial D7)', 'Garage (Initial D5)', 'Garage (Initial D3)']
    for k, txt in enumerate(noms):
        f = I + 'ItemNameText_%02d.png' % k; yield f, legende(f, txt, aligne='gauche', marge=0.8)
    for k, txt in enumerate(noms):
        f = I + 'PanelItemName_%02d.png' % k; yield f, legende(f, txt, cond=0.42)

def k_commun(txts, police, taille, wmax):
    """Facteur de condensation commun à un paragraphe (toutes les lignes serrées pareil)."""
    from uitexte import POLICES, UFONT
    p = POLICES.get(police) or UFONT + police
    w = max(texte_couches(t, p, taille, [], [(0, (0, 0, 0)), (1, (0, 0, 0))]).width for t in txts)
    return min(1.0, wmax / w)

def ecrire(img, x, y, txt, police, taille, coul, wmax=None, align='g', degrade=None, contour=None, ep=0, it=0.0, ombre_=None, k=1.0):
    """Texte simple posé à (x, y) = haut de la ligne ; condensé si plus large que wmax ; align g/c/d autour de x."""
    from uitexte import POLICES, UFONT
    p = POLICES.get(police) or UFONT + police
    arr = degrade or [(0, coul), (1, coul)]
    c = texte_couches(txt, p, taille, [(contour, ep)] if contour and ep else [], arr, it)
    if k < 1: c = c.resize((max(1, int(c.width * k)), c.height), Image.LANCZOS)
    if wmax and c.width > wmax: c = c.resize((wmax, c.height), Image.LANCZOS)
    if ombre_: c = ombre(c, *ombre_)
    xx = x if align == 'g' else (x - c.width // 2 if align == 'c' else x - c.width)
    img.alpha_composite(c, (int(xx), int(y))); return c

def interp_vert(a, box):
    """Zone remplacée colonne par colonne entre la rangée juste au-dessus et celle juste en dessous (dégradés horizontaux gardés)."""
    x1, y1, x2, y2 = box
    h, b = a[y1 - 1, x1:x2].astype(np.float32), a[y2, x1:x2].astype(np.float32)
    k = np.linspace(0, 1, y2 - y1, dtype=np.float32)[:, None, None]
    a[y1:y2, x1:x2] = (h[None] * (1 - k) + b[None] * k).astype(np.uint8)

def fenetres_aime():
    D = 'Aime__Dialog__Texture__T_Aime_'
    M, DB, B = 'SEGA_NewRodinN_v2_M.ufont', 'SEGA_NewRodinN_v2_DB.ufont', 'SEGA_NewRodinN_v2_B.ufont'
    def lire(f): return np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
    GRIS = (40, 40, 40); ROUGE = (235, 0, 0)
    # règles de jeu : panneau clair uni
    f = D + 'Dialog_Img03.png'; a = lire(f); a[36:66, 130:1165, :3] = (245, 246, 246); a[94:390, 140:1160, :3] = (245, 246, 246); img = Image.fromarray(a)
    ecrire(img, 648, 38, 'Actes contraires au règlement du jeu', DB, 24, (57, 57, 57), 1000, 'c')
    L = ["Utiliser une même Aime à plusieurs",
         "Enregistrer des combats ou des records de contre-la-montre avec l'Aime d'un autre joueur",
         "Céder sa propre Aime à une autre personne",
         "Manipuler volontairement le classement",
         "Manipuler volontairement le matchmaking",
         "Imposer une défaite à un adversaire via les réseaux sociaux, ou truquer volontairement un combat",
         "Gêner un adversaire en ligne, par exemple en coupant volontairement la connexion",
         "Saisir dans le jeu un texte contraire à l'ordre public et aux bonnes mœurs, ou visant à dénigrer autrui",
         "Perturber le fonctionnement de la salle de jeu",
         "Tout autre acte jugé nuisible au bon déroulement du jeu par le bureau d'Initial D THE ARCADE"]
    PIED = "Les enquêtes, mesures, décisions et publications liées à ces actes (ou similaires) relèvent du seul jugement du bureau."
    kk = min(k_commun(['・ ' + l for l in L], M, 17, 920), k_commun([PIED], M, 17, 1000))
    for n_, l in enumerate(L):
        ecrire(img, 219, 96 + round(n_ * 26.33), '・ ' + l, M, 17, GRIS, k=kk)
    ecrire(img, 648, 369, PIED, M, 17, ROUGE, align='c', k=kk)
    yield f, img
    # téléphone mobile : panneau clair + 2 boutons dégradés
    f = D + 'Dialog_Img02.png'; a = lire(f)
    a[124:153, 150:1150, :3] = (245, 246, 246); a[176:224, 362:1155, :3] = (245, 246, 246); a[246:294, 362:1155, :3] = (245, 246, 246)
    for y0, y1 in [(186, 212), (255, 281)]:   # boutons : texte sombre interpolé par rangée
        z = a[y0:y1, 160:350]; t = z[..., :3].max(-1) < 150
        z[:] = interp_rangées(z.copy(), cv2.dilate(t.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool))
    img = Image.fromarray(a)
    ecrire(img, 649, 126, "Précautions d'utilisation d'un téléphone mobile", DB, 24, (57, 57, 57), 990, 'c')
    ecrire(img, 255, 189, 'Pannes et pertes', B, 19, (38, 38, 38), 180, 'c')
    ecrire(img, 255, 258, 'Données perso.', B, 19, (38, 38, 38), 180, 'c')
    T2 = ["En cas de perte, de panne ou d'autre problème, la salle et SEGA déclinent toute responsabilité.",
          "Selon l'état du téléphone, le lecteur de carte peut ne pas le reconnaître.",
          "Seul le numéro de série de la puce IC du téléphone sert à gérer les données de jeu.",
          "※ Si cet écran s'affiche sans téléphone mobile, choisissez « Non »."]
    kk = k_commun(T2, M, 17, 780)
    for (y_, col), t_ in zip([(178, GRIS), (204, GRIS), (248, GRIS), (273, (220, 0, 0))], T2): ecrire(img, 367, y_, t_, M, 17, col, k=kk)
    yield f, img
    # joueurs ayant déjà une Aime : panneau gris foncé uni, icône du bouton gardée
    f = D + 'Dialog_Img04.png'; a = lire(f); ic = Image.fromarray(a[80:111, 700:721].copy())
    a[12:42, 10:920, :3] = (88, 93, 106); a[54:136, 10:920, :3] = (88, 93, 106); img = Image.fromarray(a)
    ecrire(img, 465, 15, 'Aux joueurs utilisant déjà une Aime', DB, 23, (255, 255, 255), 880, 'c')
    ecrire(img, 465, 58, "Créer un permis empêche de transférer les données d'une autre Aime. Pour un transfert vers un téléphone mobile,", M, 17, (228, 229, 230), 890, 'c')
    t1 = "il faut s'inscrire sur le site Aime. Pour afficher le code d'accès nécessaire, appuyez sur le bouton "; t2 = ''
    from uitexte import UFONT
    c1 = texte_couches(t1, UFONT + M, 17, [], [(0, (228, 229, 230)), (1, (228, 229, 230))])
    w = c1.width + ic.width + 4 + 6; k = min(1.0, 890 / w)
    if k < 1: c1 = c1.resize((int(c1.width * k), c1.height), Image.LANCZOS)
    x0 = 465 - (c1.width + ic.width + 10) // 2
    img.alpha_composite(c1, (x0, 85)); img.alpha_composite(ic, (x0 + c1.width + 3, 80))
    ecrire(img, 465, 114, 'Pour le transfert de données, consultez le site du service Aime.', B, 17, (237, 222, 23), 890, 'c')
    yield f, img
    # inscription Aime : bande noire (interpolée verticalement) + encart rose (LaMa)
    f = D + 'Dialog_Img01.png'
    img = base_lama(f, [(30, 160, 395, 120), (805, 295, 470, 110)]); a = np.array(img)
    interp_vert(a, (578, 44, 1000, 92)); interp_vert(a, (240, 97, 1060, 123))
    # permis d'exemple : « 峠の新星 » (plaque cuivre) et « 所属 東京都 セガ開発スタジオ » (fond parchemin) bouchés
    z = a[219:233, 1000:1047]; t = cv2.dilate((z[..., :3].astype(int).mean(-1) < 110).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    z[:] = interp_rangées(z.copy(), t)   # plaque cuivre : dégradé vertical, on interpole par rangée
    mk = np.zeros(a.shape[:2], np.uint8); mk[274:288, 951:1094] = 1   # parchemin : zone entière reconstruite depuis l'entourage
    a[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3]), mk, 5, cv2.INPAINT_TELEA)
    img = Image.fromarray(a)
    ecrire(img, 1001, 221, 'Étoile des cols', B, 10, (30, 22, 18), 88, 'c')
    ecrire(img, 955, 277, 'Équipe   Tokyo   SEGA Studio', B, 10, (45, 45, 45), 138)
    ARG = [(0, (250, 250, 250)), (0.45, (215, 215, 215)), (0.55, (175, 175, 178)), (1, (235, 235, 238))]
    ecrire(img, 582, 52, ': création du permis.', DB, 38, None, 470, degrade=ARG)
    ecrire(img, 648, 101, "Avec une nouvelle Aime, créer un permis empêche ensuite de transférer les données d'une autre Aime.", B, 17, (240, 215, 20), 840, 'c')
    BL = [(0, (255, 255, 255)), (0.4, (255, 250, 205)), (1, (250, 195, 35))]   # blanc en haut -> or en bas, comme l'original
    HAUT = [(0, (255, 255, 255)), (0.6, (255, 253, 235)), (1, (255, 240, 170))]   # 1re ligne : blanc -> crème
    BAS = [(0, (255, 238, 160)), (0.5, (252, 215, 80)), (1, (245, 185, 25))]       # 2e ligne : crème -> or (dégradé continu sur les 2 lignes)
    def gros(txt, t, wmax, ang, deg=BL):
        c = texte_couches(txt, 'gothique', t, [((50, 25, 10), max(3, t // 8))], deg, 0.08)
        if c.width > wmax: c = c.resize((wmax, c.height), Image.LANCZOS)
        return ombre(c, 2, 3, 2, (40, 0, 20), 0.6).rotate(ang, Image.BICUBIC, expand=True)
    c = gros('Change de voiture', 40, 340, 4, HAUT); img.alpha_composite(c, (40, 229 - c.height))
    c = gros('à volonté !', 40, 340, 4, BAS); img.alpha_composite(c, (150, 267 - c.height))
    c = gros('Données de jeu sauvegardées !', 42, 450, 7); img.alpha_composite(c, (1265 - c.width, 398 - c.height))
    yield f, img
    # données Initial D Zero : bande noire à droite du logo
    OR = [(0, (255, 245, 150)), (0.5, (240, 200, 40)), (1, (200, 140, 10))]
    for n, l1, l2, l3 in [('2_Img01', "Données d'Initial D Zero détectées.", 'Bonus de jeu', 'reçus, puis création du permis.'),
                          ('2_Img02', "Données d'Initial D Zero détectées.", None, 'Transfert des données et création du permis.')]:
        f = D + 'Dialog' + n + '.png'; a = lire(f)
        if l2:
            interp_vert(a, (562, 40, 1245, 86)); interp_vert(a, (700, 102, 995, 178)); interp_vert(a, (600, 201, 1245, 247))
            img = Image.fromarray(a)
            ecrire(img, 895, 45, l1, DB, 38, None, 600, 'c', degrade=ARG)
            ecrire(img, 990, 108, l2, DB, 62, None, 420, 'd', degrade=OR)
            ecrire(img, 895, 206, l3, DB, 38, None, 600, 'c', degrade=ARG)
        else:
            interp_vert(a, (565, 90, 1250, 136)); interp_vert(a, (565, 151, 1250, 197))
            img = Image.fromarray(a)
            kk = k_commun([l1, l3], DB, 38, 610)
            ecrire(img, 890, 95, l1, DB, 38, None, align='c', degrade=ARG, k=kk)
            ecrire(img, 890, 156, l3, DB, 38, None, align='c', degrade=ARG, k=kk)
        yield f, img

def lama_masque(f, garder=(), seuil=40, dil=9):
    """Version LaMa seulement là où elle diffère nettement de l'original (texte effacé), le reste reste l'original ;
    les boîtes `garder` (ex. logo Tips) restent toujours d'origine."""
    o = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA')); l = np.array(Image.open(os.path.join(ICI, 'lama', f)).convert('RGBA').resize((o.shape[1], o.shape[0])))
    d = (np.abs(o[..., :3].astype(int) - l[..., :3].astype(int)).max(-1) > seuil).astype(np.uint8)
    d = cv2.dilate(d, np.ones((dil, dil), np.uint8)); d = cv2.GaussianBlur(d.astype(np.float32), (0, 0), 2)
    for x1, y1, x2, y2 in garder: d[y1:y2, x1:x2] = 0
    k = np.clip(d, 0, 1)[..., None]
    o[..., :3] = (o[..., :3] * (1 - k) + l[..., :3] * k).astype(np.uint8); return o

ARG_TIPS = [(0, (255, 255, 255)), (0.45, (200, 200, 210)), (0.55, (150, 150, 165)), (1, (240, 240, 245))]

def tips_cadre(img, titre, pied, kpied=None):
    """Bandeau violet du haut (titre argent cerné noir + liseré blanc) et du bas (conseil blanc italique)."""
    c = texte_couches(titre, 'gothique', 64, [((255, 255, 255), 10), ((0, 0, 0), 6)], ARG_TIPS, 0.2)
    s_ = min(72 / c.height, 1.0); c = c.resize((int(c.width * s_), int(c.height * s_)), Image.LANCZOS)
    if c.width > 660: c = c.resize((660, c.height), Image.LANCZOS)
    img.alpha_composite(ombre(c, 3, 3, 2, (20, 0, 60), 0.6), (598, 66 - c.height // 2))
    c = texte_couches(pied, 'gothique', 34, [((20, 10, 40), 5)], [(0, (255, 255, 255)), (1, (235, 235, 240))], 0.2)
    if c.width > 1180: c = c.resize((1180, c.height), Image.LANCZOS)
    c = ombre(c, 3, 3, 2, (0, 0, 0), 0.6); poser_centre(img, c, 640, 675)

def tips_parcours():
    T = 'Load__Texture__TheoryTips__T_Load_Theory_Tips_Course_'
    RAP, TEC = 'Parcours rapide', 'Parcours technique'
    PL = "Garde l'accélérateur enfoncé le plus longtemps possible !"
    EMP = 'Attention à ne pas te laisser emporter par la vitesse !'
    LARGE = 'Prends des trajectoires larges pour garder une vitesse élevée !'
    D = {'Akagi': (['Pentes raides', 'et épingles en série :'], TEC, 'Adapte ta vitesse à la difficulté de chaque virage !'),
         'Akina': (['Épingles', 'et lignes droites :'], RAP, "L'accélération en sortie de virage est cruciale !"),
         'AkinaLake': ([], 'Parcours rapide à la route large', PL),
         'AkinaSnow': (['Épingles', 'et lignes droites :'], RAP, 'Ça glisse : freine plus tôt que par temps sec !'),
         'Hakone': (['Lignes droites et longs virages :'], RAP, PL),
         'Happogahara': (['Petits virages en S en série :'], TEC, EMP),
         'Irohazaka': (['Épingles serrées en série :'], TEC, 'Freine bien avant de prendre les virages !'),
         'MomijiLine': (['Épingles', 'et virages en S en série :'], RAP, EMP),
         'Myogi': (['Virages de toutes formes', 'en série :'], TEC, LARGE),
         'Odawara': (['Route large et gros dénivelés :'], RAP, 'Sur les virages anguleux, la trajectoire est cruciale !'),
         'Sadamine': (['Virages en S et lignes droites :'], RAP, 'Attention aux passages où la route se rétrécit !'),
         'Tsuchisaka': (['Après le tunnel,', 'les virages changent de nature :'], RAP, 'Adapte-toi aux vitesses qui changent entre la 1re et la 2e moitié !'),
         'Tukuba': (['Virages en S sans visibilité en série :'], RAP, 'Attaque en coupant sur les nombreux vibreurs !'),
         'Usui': (['Virages atypiques en série :'], TEC, LARGE)}
    for nom, (lignes, fin, pied) in D.items():
        f = T + nom + '.png'; a = lama_masque(f, garder=[(325, 5, 525, 120)], seuil=30, dil=21)
        o = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGB')).astype(int)
        # tracé néon de la carte : LaMa l'a parfois effacé loin du texte -> on le remet là où il n'y avait pas de lettres à côté
        hsv = cv2.cvtColor(o.astype(np.uint8), cv2.COLOR_RGB2HSV)
        neon = (hsv[..., 1] > 120) & (hsv[..., 2] > 120)
        yy, xx = np.mgrid[:o.shape[0], :o.shape[1]]; neon &= (xx - 268) ** 2 + (yy - 380) ** 2 < 200 ** 2   # intérieur de la carte seulement
        n_, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(neon.astype(np.uint8), np.ones((5, 5), np.uint8)), 8)
        if n_ > 1:   # le tracé = la plus grosse pièce (et celles presque aussi grosses) ; les bouts de lettres jaunes/roses sont écartés
            big = st[1:, 4].max(); garde = [k + 1 for k in range(n_ - 1) if st[k + 1, 4] > 0.3 * big]
            neon &= np.isin(lab, garde)
        blanc = (hsv[..., 1] < 50) & (hsv[..., 2] > 225); blanc[:140] = False; blanc[:, :40] = False
        pres = cv2.dilate(blanc.astype(np.uint8), np.ones((13, 13), np.uint8)).astype(bool)
        rem = cv2.dilate((neon & ~pres).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool) & ~pres
        a[..., :3][rem] = o[rem].astype(np.uint8)
        vit = o[188, 60, 0] > 150 and o[188, 60, 2] > 150   # pastille magenta = rapide, jaune = technique
        a[160:247, 42:131, :3] = o[160:247, 42:131].astype(np.uint8)   # pastille : on repart de l'original (LaMa y laisse des traînées)
        pastille_plate(a, (44, 162, 86, 84))
        img = Image.fromarray(a)
        p = texte_couches('Vitesse' if vit else 'Technique', 'gothique_b', 30, [], [(0, (47, 35, 49) if vit else (20, 20, 20)), (1, (47, 35, 49) if vit else (20, 20, 20))])
        s_ = 14 / p.height; p = p.resize((min(64, int(p.width * s_)), 14), Image.LANCZOS); poser_centre(img, p, 87, 184)
        deg = [(0, (255, 255, 255)), (0.45, (255, 205, 255)), (1, (225, 60, 235))] if vit else [(0, (255, 255, 255)), (0.45, (255, 250, 190)), (1, (250, 205, 20))]
        def ligne(t, taille):
            c = texte_couches(t, 'gothique', taille, [((255, 255, 255), max(3, taille // 14)), ((35, 0, 45), max(2, taille // 20))], deg, 0.22)
            return ombre(c, 3, 4, 3, (0, 0, 0), 0.7)
        cs = [ligne(t, 58) for t in lignes] + [ligne(fin, 74)]
        LW = 1010 if nom == 'Tukuba' else 900   # Tukuba : la 1re ligne recouvre le tracé comme l'original (sinon trou dans la carte)
        cs = [c.resize((int(c.width * min(1.0, LW / c.width)), int(c.height * max(0.85, min(1.0, LW / c.width)))), Image.LANCZOS) for c in cs]   # chaque ligne tient seule
        k = 1.0
        BW = LW + 80; bloc = Image.new('RGBA', (BW, sum(c.height for c in cs) + 10), (0, 0, 0, 0)); y = 0
        for i, c in enumerate(cs):
            x = BW - c.width - 30 * (len(cs) - 1 - i) if i < len(cs) - 1 else BW - c.width
            bloc.alpha_composite(c, (max(0, x), y)); y += c.height - int(8 * k)
        bloc = bloc.crop(bloc.getbbox()).rotate(4, Image.BICUBIC, expand=True)
        # le texte ne doit pas passer sur le tracé de la carte : on réduit le bloc (ancré en bas à droite) tant qu'il le touche
        trace = np.zeros(o.shape[:2], bool); trace[:, :520] = neon[:, :520]
        if nom == 'Tukuba': trace[460:] = False   # là, l'original couvrait déjà le tracé (bout masqué)
        trace = cv2.dilate(trace.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool)
        b0 = bloc
        for _ in range(30):
            al = np.array(bloc)[..., 3] > 60; x0_, y0_ = 1268 - bloc.width, 612 - bloc.height
            if not (al & trace[y0_:y0_ + bloc.height, x0_:x0_ + bloc.width]).any(): break
            bloc = b0.resize((int(bloc.width * 0.97), int(bloc.height * 0.97)), Image.LANCZOS)
        img.alpha_composite(bloc, (1268 - bloc.width, 612 - bloc.height))
        tips_cadre(img, 'Aperçu du parcours', pied); yield f, img

def tips_titre(img, a, titre, x0):
    """Titre du bandeau violet : texte d'origine interpolé par rangée (dégradé du bandeau), nouveau titre argent."""
    z = a[8:122, x0 - 10:1278].copy(); rgb = z[..., :3].astype(int)
    hsv = cv2.cvtColor(z[..., :3], cv2.COLOR_RGB2HSV)
    t = ~((hsv[..., 0] > 120) & (hsv[..., 0] < 150) & (hsv[..., 1] > 120))   # tout ce qui n'est pas violet
    t = cv2.dilate(t.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    a[8:122, x0 - 10:1278] = interp_rangées(z, t)
    img_ = Image.fromarray(a)
    c = texte_couches(titre, 'gothique', 64, [((255, 255, 255), 10), ((0, 0, 0), 6)], ARG_TIPS, 0.2)
    s_ = min(72 / c.height, 1.0); c = c.resize((int(c.width * s_), int(c.height * s_)), Image.LANCZOS)
    if c.width > 1270 - x0: c = c.resize((1270 - x0, c.height), Image.LANCZOS)
    img_.alpha_composite(ombre(c, 3, 3, 2, (20, 0, 60), 0.6), (x0, 66 - c.height // 2)); return img_

def mots(parts, t, it=0.22, ep_ext=None):
    """Ligne faite de morceaux [(texte, dégradé, taille relative)] alignés sur la ligne de base, cerne sombre + liseré blanc."""
    from PIL import ImageFont
    from uitexte import POLICES
    cs = []
    for txt, deg, k in parts:
        tt = int(t * k); c = texte_couches(txt, 'gothique', tt, [((255, 255, 255), max(3, tt // 12)), ((25, 10, 30), max(2, tt // 18))], deg, it)
        cs.append(c)
    esp = [int(t * k * 0.28) * (txt.startswith(' ') + 0) for txt, _, k in parts]   # les espaces en bord de morceau sont rognés : on les remet
    esp2 = [int(t * k * 0.28) * (txt.endswith(' ') + 0) for txt, _, k in parts]
    H = max(c.height for c in cs); W = sum(c.width for c in cs) + sum(esp) + sum(esp2)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); x = 0
    for c, e1, e2 in zip(cs, esp, esp2): x += e1; out.alpha_composite(c, (x, H - c.height)); x += c.width + e2
    return ombre(out, 3, 4, 3, (0, 0, 0), 0.7)

def tips_voitures():
    T = 'Load__Texture__TheoryTips__T_Load_Theory_Tips_'
    BL = [(0, (255, 255, 255)), (1, (225, 225, 230))]
    ROSE = [(0, (255, 255, 255)), (0.45, (255, 205, 255)), (1, (225, 60, 235))]
    JAUNE = [(0, (255, 255, 255)), (0.45, (255, 250, 190)), (1, (250, 205, 20))]
    ORANGE = [(0, (255, 250, 120)), (0.5, (255, 170, 20)), (1, (235, 90, 0))]
    VERT = [(0, (190, 255, 120)), (0.5, (60, 200, 40)), (1, (10, 120, 10))]
    BLEU = [(0, (170, 240, 255)), (0.5, (40, 170, 255)), (1, (0, 90, 220))]
    def place(img, c, x, y, ang=3, wmax=1220, ancre='c'):
        if c.width > wmax: c = c.resize((wmax, int(c.height * max(0.85, wmax / c.width))), Image.LANCZOS)
        c = c.rotate(ang, Image.BICUBIC, expand=True)
        xx = x - c.width // 2 if ancre == 'c' else (x if ancre == 'g' else x - c.width)
        img.alpha_composite(c, (int(xx), int(y - c.height // 2)))
    # voitures conseillées : rapide / technique
    for n, mot, deg, fort in [('CarLayout_Speed', 'rapides', ROSE, 'Vitesse de pointe en ligne droite'),
                              ('CarLayout_Technical', 'techniques', JAUNE, 'Prendre les virages vite')]:
        f = T + n + '.png'; a = lama_masque(f, garder=[(120, 0, 380, 125), (60, 300, 1220, 505), (0, 0, 1280, 125)], seuil=30, dil=21)
        img = tips_titre(None, a, 'Voitures conseillées', 400)
        place(img, mots([('Ce parcours va aux voitures ', BL, 0.6), (mot, deg, 1.0), (' !', BL, 0.6)], 66), 640, 232)
        place(img, mots([(fort, deg, 1.0)], 70), 600, 600, wmax=1000)
        place(img, mots([('voilà leur force !', BL, 1.0)], 38), 1180, 660, ancre='d')
        yield f, img
    # style de tuning : AR (circuits / allers-retours), DH/HC (descente / montée)
    for n, titre in [('CarRoot_AR', 'Voitures conseillées : circuits et allers-retours'), ('CarRoot_DHHC', 'Voitures conseillées selon le sens')]:
        f = T + n + '.png'
        g = [(0, 0, 1280, 125), (400, 330, 830, 572)] if n == 'CarRoot_AR' else [(0, 0, 1280, 125), (130, 300, 1090, 610)]
        a = lama_masque(f, garder=g, seuil=30, dil=21); img = tips_titre(None, a, titre, 290)
        place(img, mots([('Le style de tuning', ORANGE, 1.0)], 66), 40, 205, ancre='g', wmax=700)
        place(img, mots([("change l'affinité avec le parcours !", BL, 1.0)], 38), 1255, 254, ang=2, ancre='d', wmax=820)
        if n == 'CarRoot_AR':
            place(img, mots([("À l'aise sur ", BL, 0.6), ('circuits', VERT, 1.0), (' et ', BL, 0.6), ('allers/retours', VERT, 1.0), (' !', BL, 0.6)], 64), 640, 655, wmax=1180)
        else:
            place(img, mots([("À l'aise en ", BL, 0.6), ('descente', BLEU, 1.0), (' !', BL, 0.6)], 64), 330, 655, wmax=520)
            place(img, mots([("À l'aise en ", BL, 0.6), ('montée', ORANGE, 1.0), (' !', BL, 0.6)], 64), 930, 655, wmax=520)
        yield f, img
    # guide de trajectoire
    f = T + 'LineGuide.png'; a = lama_masque(f, garder=[(0, 0, 1280, 125)], seuil=30, dil=21); img = tips_titre(None, a, 'Le guide de trajectoire', 460)
    place(img, mots([('Le secret des records :', BL, 1.0)], 40), 60, 255, ang=8, ancre='g', wmax=460)
    place(img, mots([('le guide de trajectoire', ORANGE, 1.0)], 60), 120, 330, ang=8, ancre='g', wmax=620)
    for txt, cx, cy, w in [('Freine !', 1000, 192, 280), ("Lâche l'accélérateur !", 1010, 364, 290), ('Accélère !', 865, 515, 290)]:
        c = texte_couches(txt, 'gothique', 34, [((30, 20, 20), 4)], BL, 0.15)
        if c.width > w: c = c.resize((w, c.height), Image.LANCZOS)
        poser_centre(img, c, cx, cy)
    c = texte_couches('Suis la ligne pour apprendre à rouler régulièrement !', 'gothique', 34, [((20, 10, 40), 5)], BL, 0.2)
    c = ombre(c, 3, 3, 2, (0, 0, 0), 0.6); poser_centre(img, c, 640, 672)
    yield f, img

def poser_txt(img, c, x, y, ancre='c', ang=0, wmax=1240):
    if c.width > wmax: c = c.resize((wmax, int(c.height * max(0.85, wmax / c.width))), Image.LANCZOS)
    if ang: c = c.rotate(ang, Image.BICUBIC, expand=True)
    xx = x - c.width // 2 if ancre == 'c' else (x if ancre == 'g' else x - c.width)
    img.alpha_composite(c, (int(xx), int(y - c.height // 2)))

def simple(txt, t, coul=(255, 255, 255), cerne=(25, 15, 40), it=0.15, police='gothique'):
    c = texte_couches(txt, police, t, [(cerne, max(2, t // 9))] if cerne else [], [(0, coul), (1, coul)], it)
    return ombre(c, 2, 2, 2, (0, 0, 0), 0.5) if cerne else c

def astuce(a):
    """Petit « ワンポイント » de l'étiquette Tips -> « ASTUCE »."""
    z = a[42:66, 174:272]; t = (z[..., :3].astype(int).mean(-1) < 140).astype(np.uint8)
    t = cv2.dilate(t, np.ones((3, 3), np.uint8))
    z[..., :3] = cv2.inpaint(np.ascontiguousarray(z[..., :3]), t, 3, cv2.INPAINT_TELEA)

def pastille_plate(a, box):
    """Pastille de couleur unie (jaune « technique », magenta « vitesse ») : le mot du haut est rempli de la couleur
    de la pastille ; les flèches (pièces sombres dont le centre est dans le bas de la pastille) sont gardées."""
    x, y, w, h = box; z = a[y:y + h, x:x + w]; rgb = z[..., :3].astype(int)
    hsv = cv2.cvtColor(np.ascontiguousarray(z[..., :3]), cv2.COLOR_RGB2HSV)
    sat = (hsv[..., 1] > 150) & (hsv[..., 2] > 150)
    coul = np.median(rgb[sat], 0)
    proche = (np.abs(rgb - coul).max(-1) < 70).astype(np.uint8)
    dedans = cv2.morphologyEx(proche, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    ext = np.pad(1 - dedans, 1, constant_values=1).astype(np.uint8); mk = np.zeros((ext.shape[0] + 2, ext.shape[1] + 2), np.uint8)
    cv2.floodFill(ext, mk, (0, 0), 2); dedans = (ext[1:-1, 1:-1] != 2)
    dedans = cv2.erode(dedans.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    ys = np.where(dedans.any(1))[0]; y_lim = ys.min() + 0.42 * (ys.max() - ys.min())
    sombre = (dedans & (rgb.max(-1) < 180)).astype(np.uint8)
    n_, lab, st, cen = cv2.connectedComponentsWithStats(sombre, 8)
    mots_ = [k for k in range(1, n_) if cen[k][1] < y_lim]
    t = cv2.dilate(np.isin(lab, mots_).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool) & dedans
    z[..., :3][t] = coul.astype(np.uint8)

def tips_resultat():
    R = 'Common__Tips__Texture__ResultTips__T_Result_Tips_'
    BL = [(0, (255, 255, 255)), (1, (228, 228, 235))]
    OR_T = [(0, (255, 240, 120)), (0.5, (255, 150, 30)), (1, (230, 60, 10))]
    JA = [(0, (255, 255, 170)), (0.5, (255, 225, 40)), (1, (250, 170, 0))]
    BLEU = [(0, (220, 250, 255)), (0.5, (80, 190, 255)), (1, (20, 110, 230))]
    def fin(a):
        astuce(a); img = Image.fromarray(a)
        poser_txt(img, simple('ASTUCE', 13, (40, 40, 40), None, 0.1, 'gothique_b'), 222, 54); return img
    for n, vit in [('AdaptCarLayout1', False), ('AdaptCarLayout2', True)]:
        f = R + n + '.png'
        a = np.array(base_lama(f, [(90, 105, 1120, 120), (850, 264, 160, 28), (450, 455, 370, 80),
                                   (230, 598, 350, 48), (695, 605, 110, 32), (878, 563, 155, 30), (805, 585, 330, 65), (598, 662, 85, 18)]))
        pastille_plate(a, (592, 246, 96, 116) if vit else (576, 244, 134, 118)); img = fin(a)
        poser_txt(img, mots([('Accorde les types', OR_T, 1.0), (' : conduite plus facile !', BL, 0.6)], 80), 100, 165, 'g', wmax=1110)
        poser_txt(img, simple('Vitesse' if vit else 'Technique', 17, (47, 35, 49) if vit else (20, 20, 20), None, 0.0, 'gothique_b'), 640, 272, wmax=100)
        poser_txt(img, simple('Parcours rapide' if vit else 'Parcours technique', 20, it=0.2), 930, 278, wmax=170)
        poser_txt(img, simple('Idéal pour les parcours', 32), 640, 477)
        poser_txt(img, simple('aux virages larges !' if vit else 'aux virages serrés !', 32), 640, 515)
        poser_txt(img, mots([('Gagne des', OR_T, 1.0)], 46), 588, 622, 'd')
        poser_txt(img, simple('en contre-la-montre et', 24), 700, 580, 'g')
        poser_txt(img, mots([('achète une voiture !', BL, 1.0)], 54), 698, 625, 'g', wmax=470)
        poser_txt(img, simple('D-Cash', 15), 640, 670)
        yield f, img
    f = R + 'FullTune.png'; a = np.array(base_lama(f, [(680, 620, 510, 45)]))
    # titre : LaMa ne l'a pas effacé ; lettres blanches / cerne sombre (peu saturés) bouchées sur le fond en bandes colorées
    z = a[128:232, 500:1200, :3]; hsv = cv2.cvtColor(np.ascontiguousarray(z), cv2.COLOR_RGB2HSV)
    t = (hsv[..., 1] < 120) | (hsv[..., 2] < 90)
    mk = np.zeros(a.shape[:2], np.uint8); mk[128:232, 500:1200] = cv2.dilate(t.astype(np.uint8), np.ones((13, 13), np.uint8))
    a[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3]), mk, 9, cv2.INPAINT_TELEA); img = fin(a)
    poser_txt(img, mots([(' : niveau max, ', BL, 0.6), ('Full Tune !', BL, 1.0)], 70), 505, 182, 'g', wmax=690)
    poser_txt(img, simple('Tire le maximum de ta voiture !', 34), 1185, 642, 'd')
    yield f, img
    for n, bulle, bb in [('ModeStory01', 'Comment améliorer mes temps ?', (380, 130, 690, 50)),
                         ('ModeStory02', 'Comment gagner plus facilement les combats ?', (300, 124, 840, 56))]:
        f = R + n + '.png'; y0 = 258 if n == 'ModeStory01' else 250
        a = np.array(base_lama(f, [bb, (140, y0 - 28, 1030, 100), (915, 600, 270, 32)])); img = fin(a)
        poser_txt(img, simple(bulle, 34, (95, 45, 20), None, 0.0, 'gothique_b'), 720, bb[1] + bb[3] // 2, wmax=860)
        poser_txt(img, mots([('Rends ta voiture ', BL, 0.6), ('plus rapide', OR_T, 1.0), (' en mode Histoire !', BL, 0.6)], 78), 640, y0 + 36, wmax=1100)
        poser_txt(img, simple('Niveau max au Lv.16 !', 26), 1180, 616, 'd')
        yield f, img
    f = R + 'ModeTheory.png'
    a = np.array(base_lama(f, [(90, 114, 1100, 96), (120, 350, 380, 44), (110, 470, 280, 34), (190, 510, 330, 34), (270, 560, 240, 30)])); img = fin(a)
    poser_txt(img, mots([('Entraîne-toi en mode ', BL, 0.6), ('Théorie', JA, 1.0), (' !', BL, 0.6)], 84), 90, 162, 'g', wmax=1100)
    poser_txt(img, mots([('Les héros', JA, 1.0), (' te conseillent !', BL, 0.85)], 38), 118, 372, 'g', wmax=470)
    poser_txt(img, simple('Affronte un rival à ta mesure', 30, (255, 235, 60)), 110, 487, 'g', wmax=470)
    poser_txt(img, simple('sur le parcours de ton choix !', 30), 150, 527, 'g', wmax=440)
    poser_txt(img, simple('Course à 4 possible !', 27), 270, 575, 'g', wmax=300)
    yield f, img
    f = R + 'Purchase01.png'
    a = np.array(base_lama(f, [(80, 110, 1140, 110), (310, 264, 710, 40)]))
    pastille_plate(a, (196, 549, 66, 75)); pastille_plate(a, (679, 553, 74, 66)); img = fin(a)
    poser_txt(img, mots([('Achète une ', BL, 0.6), ('2e voiture', BLEU, 1.0), (' au garage !', BL, 0.6)], 88), 640, 165, wmax=1140)
    poser_txt(img, simple('Change de voiture selon le parcours !', 32), 665, 284, wmax=700)
    poser_txt(img, simple('Vitesse', 15, (47, 35, 49), None, 0.0, 'gothique_b'), 228, 565, wmax=60)
    poser_txt(img, simple('Technique', 14, (20, 20, 20), None, 0.0, 'gothique_b'), 713, 565, wmax=72)
    yield f, img
    f = R + 'Tuning.png'; a = np.array(base_lama(f, [(90, 110, 1120, 100)])); img = fin(a)
    poser_txt(img, mots([('Le tuning rend ta voiture ', BL, 0.6), ('encore plus rapide', OR_T, 1.0), (' !', BL, 0.6)], 80), 640, 160, wmax=1120)
    yield f, img

def effacer_clair(a, boites, seuil=170, dil=9, r=7):
    """Texte clair (blanc cerné) sur fond sombre : pixels clairs des boîtes (élargis au cerne) bouchés par inpaint."""
    mk = np.zeros(a.shape[:2], np.uint8)
    for x, y, w, h in boites:
        z = a[y:y + h, x:x + w, :3]; t = (z.max(-1) > seuil).astype(np.uint8)
        mk[y:y + h, x:x + w] |= cv2.dilate(t, np.ones((dil, dil), np.uint8))
    a[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3]), mk, r, cv2.INPAINT_TELEA)

def tips_bunta_saison():
    C = 'Common__Tips__Texture__T_Tips_'
    BL = [(0, (255, 255, 255)), (1, (228, 228, 235))]
    OR_T = [(0, (255, 240, 120)), (0.5, (255, 150, 30)), (1, (230, 60, 10))]
    JA = [(0, (255, 255, 190)), (0.5, (255, 230, 60)), (1, (245, 170, 0))]
    # couleurs relevées sur l'original : blanc -> bleu, blanc -> cyan, crème -> or, halos verts / orange / bleus
    BLEU = [(0, (255, 255, 255)), (0.5, (240, 248, 255)), (1, (70, 160, 215))]
    CYAN = [(0, (255, 255, 255)), (0.45, (215, 250, 255)), (1, (110, 205, 250))]
    ORC = [(0, (255, 255, 255)), (0.45, (255, 250, 222)), (1, (250, 200, 60))]
    def lignes(img, ls, x, y0, dy, t, ancre='c', ang=0, wmax=1200, deg=BL, halo=None):
        for k, l in enumerate(ls):
            c = mots([(l, deg, 1.0)], t)
            if halo: c = lueur(c, halo, 5, 1.2, 2)
            poser_txt(img, c, x, y0 + k * dy, ancre, ang, wmax)
    # défi Bunta 1
    f = C + 'BuntaChallenge_Tips_01.png'; a = np.array(base_lama(f, [(575, 190, 610, 110), (470, 398, 765, 74), (575, 508, 570, 46)])); img = Image.fromarray(a)
    def titre(t):
        a_ = texte_couches('Défi ', 'serif_gi', t, [((0, 0, 0), max(3, t // 11))], [(0, (235, 40, 20)), (1, (170, 10, 5))])
        b_ = texte_couches('Bunta !!', 'serif_gi', t, [((0, 0, 0), max(3, t // 11))], [(0, (255, 255, 255)), (1, (225, 225, 225))])
        c = Image.new('RGBA', (a_.width + b_.width, max(a_.height, b_.height)), (0, 0, 0, 0))
        c.alpha_composite(a_, (0, c.height - a_.height)); c.alpha_composite(b_, (a_.width, c.height - b_.height)); return c
    c = titre(84); c = ombre(lueur(c, (255, 140, 20), 6, 1.4, 2), 3, 4, 3, (0, 0, 0), 0.6); poser_txt(img, c, 875, 245, wmax=600)
    poser_txt(img, mots([('Le mode ', BLEU, 0.75), ('ultra', OR_T, 1.0), ('-difficile est de retour !', BLEU, 0.75)], 62), 850, 435, wmax=760)
    poser_txt(img, simple('Battras-tu le pilote légendaire… ?', 34), 860, 532, wmax=600)
    yield f, img
    # défi Bunta 2
    f = C + 'BuntaChallenge_Tips_02.png'; a = np.array(base_lama(f, [(140, 62, 1010, 74)]))
    for x, y, w, h in [(232, 584, 238, 22), (542, 584, 218, 22), (832, 584, 198, 22)]:   # étiquettes des 3 paliers (texte sombre sur pastille)
        z = a[y:y + h, x:x + w].copy(); t = z[..., :3].max(-1) < 120
        a[y:y + h, x:x + w] = interp_rangées(z, cv2.dilate(t.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool))
    effacer_clair(a, [(255, 625, 775, 46)]); img = Image.fromarray(a)
    poser_txt(img, mots([('Monte le niveau Bunta et dépasse tes limites !', BLEU, 1.0)], 56), 640, 100, wmax=1000)
    for (x, w), l in zip([(232, 238), (542, 218), (832, 198)], ['Akina desc. Bunta★10 vaincu', 'Akina desc. Bunta★20 vaincu', 'Akina desc. Bunta conquis']):
        poser_txt(img, simple(l, 17, (30, 30, 30), None, 0.0, 'gothique_b'), x + w // 2, 596, wmax=w - 8)
    poser_txt(img, mots([('Plus son niveau monte, plus Bunta devient sérieux… ?', BL, 1.0)], 36), 640, 650, wmax=770)
    yield f, img
    # défi Bunta 3
    f = C + 'BuntaChallenge_Tips_03.png'; a = np.array(base_lama(f, [(770, 112, 480, 76), (570, 178, 670, 72)]))
    effacer_clair(a, [(895, 462, 262, 34), (955, 490, 200, 32), (712, 522, 456, 56)]); img = Image.fromarray(a)
    poser_txt(img, mots([('Entre au classement !', BLEU, 1.0)], 56), 1235, 150, 'd', wmax=620)
    poser_txt(img, mots([('Nouveau classement Défi Bunta !', BLEU, 1.0)], 56), 1235, 214, 'd', wmax=660)
    poser_txt(img, simple('Initial D THE ARCADE', 20), 1150, 478, 'd')
    poser_txt(img, simple('sur le classement Web', 20), 1150, 504, 'd')
    poser_txt(img, mots([('Classements en ligne !', BL, 1.0)], 40), 1160, 550, 'd', wmax=450)
    yield f, img
    # nouvelle saison 2
    f = C + 'NewSeason_02.png'
    a = np.array(base_lama(f, [(80, 440, 470, 150), (920, 350, 340, 80), (680, 580, 540, 90)]))
    effacer_clair(a, [(900, 345, 375, 110)], seuil=150, dil=9)   # reste du halo vert sous « 新たなステージで »
    # titres sur plaques turquoise : rangée par rangée, tout ce qui n'est pas turquoise entre les bords de la plaque est interpolé
    for x1, x2, y1, y2 in [(20, 625, 70, 182), (715, 1280, 66, 190)]:
        z = a[y1:y2, x1:x2].copy(); hsv = cv2.cvtColor(np.ascontiguousarray(z[..., :3]), cv2.COLOR_RGB2HSV)
        teal = (hsv[..., 0] > 70) & (hsv[..., 0] < 100) & (hsv[..., 1] > 70) & (hsv[..., 2] > 90)
        m = np.zeros_like(teal)
        for r in range(z.shape[0]):
            xs = np.where(teal[r])[0]
            if len(xs) > 20:
                xd = z.shape[1] if x1 > 700 else xs.max() + 1   # plaque de droite : le « ！» déborde du bord turquoise
                m[r, xs.min():xd] = ~teal[r, xs.min():xd]
        m = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & (np.cumsum(teal, 1) > 0)
        if x1 < 700: m &= (np.cumsum(teal[:, ::-1], 1)[:, ::-1] > 0)
        a[y1:y2, x1:x2] = interp_rangées(z, m)
    effacer_clair(a, [(25, 22, 430, 52), (728, 36, 330, 60)], seuil=110, dil=11)   # parties au-dessus des plaques (sur fond sombre)
    img = Image.fromarray(a)
    ARG = [(0, (255, 255, 255)), (0.5, (205, 230, 245)), (0.56, (150, 190, 215)), (1, (235, 245, 250))]
    poser_txt(img, mots([('Des voitures plus typées :', ARG, 1.0)], 62), 30, 78, 'g', wmax=560)
    poser_txt(img, mots([('rééquilibrage effectué !', ARG, 1.0)], 54), 50, 140, 'g', wmax=540)
    poser_txt(img, mots([('Le contre-la-montre', ARG, 1.0)], 40), 740, 66, 'g', wmax=420)
    poser_txt(img, mots([('entre dans une nouvelle saison !', ARG, 1.0)], 58), 750, 128, 'g', wmax=510)
    lignes(img, ['Tire le maximum', 'de ta voiture !'], 300, 490, 50, 40, ang=12, deg=[(0, (255, 255, 255)), (0.6, (245, 255, 250)), (1, (200, 245, 225))], halo=(30, 160, 100))
    lignes(img, ['Signe ton meilleur temps', 'sur une nouvelle scène !'], 1090, 372, 40, 30, ang=12, wmax=330, halo=(20, 150, 90))
    lignes(img, ['Les records de la saison 1', 'restent dans tes données !'], 950, 605, 42, 34, ang=6, wmax=520, deg=ORC, halo=(240, 120, 20))
    yield f, img
    # nouvelle saison 3
    f = C + 'NewSeason_03.png'
    a = np.array(base_lama(f, [(455, 75, 510, 100), (525, 202, 320, 30), (230, 232, 820, 82), (70, 620, 740, 76)]))
    effacer_clair(a, [(80, 495, 300, 84), (370, 478, 475, 102), (870, 498, 270, 84)], seuil=150, dil=11)
    img = Image.fromarray(a)
    poser_txt(img, simple('Que deviennent mes données', 34, (95, 45, 20), None, 0.0, 'gothique_b'), 700, 108, wmax=480)
    poser_txt(img, simple('au changement de saison… ?', 34, (95, 45, 20), None, 0.0, 'gothique_b'), 700, 150, wmax=480)
    poser_txt(img, simple('Même quand la saison change,', 24), 640, 216)
    poser_txt(img, lueur(mots([('tes données sont conservées !', ORC, 1.0)], 70), (240, 130, 20), 6, 1.2, 2), 640, 272, wmax=900)
    for (x, y, dy), ls in [((240, 516, 34), ['Tuning et déco', 'conservés !']), ((605, 494, 30), ['Continue à progresser depuis', 'ton grade et tes rangs', 'de la saison passée !']), ((1010, 516, 34), ['Nom de pilote', 'modifiable à nouveau !'])]:
        for k, l in enumerate(ls): poser_txt(img, lueur(simple(l, 25, it=0.0), (20, 130, 70), 4, 1.3, 2), x, y + k * dy, wmax=400 if len(ls) == 3 else 250)
    poser_txt(img, mots([('Détails sur le site officiel !', JA, 1.0)], 62), 80, 658, 'g', wmax=740)
    yield f, img

def tips_mfghost():
    C = 'Common__Tips__Texture__T_Tips_SpecialMode_FirstPlayTips_'
    BL = [(0, (255, 255, 255)), (1, (232, 232, 238))]
    CY = [(0, (255, 255, 255)), (0.5, (225, 245, 255)), (1, (70, 190, 250))]
    JA = [(0, (255, 255, 170)), (0.5, (255, 240, 60)), (1, (255, 200, 0))]
    def titre(txt, t):
        c = texte_couches(txt, 'gothique', t, [((255, 255, 255), max(3, t // 14)), ((10, 25, 70), max(3, t // 10))], CY, 0.22)
        return ombre(lueur(c, (40, 150, 255), 6, 1.3, 2), 3, 4, 3, (0, 0, 0), 0.6)
    def rouge(txt, t):   # blanc cerné de rouge (MFG / Over / 極限まで…)
        c = texte_couches(txt, 'gothique', t, [((255, 255, 255), max(3, t // 9)), ((200, 10, 10), max(3, t // 12))], BL, 0.22)
        return ombre(c, 4, 5, 3, (0, 0, 0), 0.7)
    def vs(img, nom, x, y, t=30, ang=0, wmax=400):
        c = mots([('VS ', BL, 0.7), (nom, BL, 1.0)], t); poser_txt(img, c, x, y, 'g', ang, wmax)
    # 1 : affiche de la collab
    f = C + '01.png'
    a = np.array(base_lama(f, [(815, 70, 435, 80), (278, 175, 50, 165), (465, 160, 45, 185), (640, 160, 45, 175), (815, 155, 45, 150), (590, 500, 660, 170)]))
    effacer_clair(a, [(292, 338, 182, 98), (470, 328, 188, 92), (650, 318, 186, 104), (830, 308, 178, 96)], seuil=150, dil=7)   # noms en kanji sur plaques noires
    img = Image.fromarray(a)
    poser_txt(img, titre('Collab en cours !', 64), 1030, 110, wmax=430)
    for (x, y, ang), nom in [((384, 392, 8), 'Kanata Katagiri'), ((563, 380, 8), 'M. Beckenbauer'), ((742, 370, 8), 'Sena Morohoshi'), ((918, 356, 8), 'Shun Aiba')]:
        c = texte_couches(nom, 'gothique', 34, [], [(0, (255, 255, 255)), (1, (225, 225, 225))], 0.2)
        poser_txt(img, c, x, y, 'c', ang, 168)
    for (x, y), txt, coul in [((300, 258), "L'élève de Takumi Fujiwara", (60, 210, 255)), ((487, 252), "L'assassin venu de Stuttgart", (255, 255, 255)),
                              ((662, 246), "L'héritier du Gunma Pride", (255, 232, 40)), ((837, 230), 'Le Yankee kamikaze', (255, 70, 200))]:
        c = texte_couches(txt, 'gothique', 26, [((20, 20, 20), 4)], [(0, coul), (1, coul)], 0.0).rotate(-90, Image.BICUBIC, expand=True)
        if c.height > 175: c = c.resize((c.width, 175), Image.LANCZOS)
        poser_txt(img, c, x, y)
    poser_txt(img, rouge('Vis le monde de MFG !', 62), 1228, 572, 'd', 5, 640)
    poser_txt(img, rouge('Over !!', 66), 1228, 632, 'd', 5)
    yield f, img
    # 2 : les 5 VS
    f = C + '02.png'
    a = np.array(base_lama(f, [(50, 25, 1170, 85), (570, 520, 395, 40)]))
    effacer_clair(a, [(214, 305, 132, 38), (274, 545, 132, 38), (913, 168, 100, 36), (657, 452, 205, 40)], seuil=150, dil=5)
    mk = np.zeros(a.shape[:2], np.uint8)   # lignes jaunes cernées : seulement dans les boîtes des lignes (la jauge à côté reste intacte)
    for x1, y1, x2, y2 in [(590, 556, 908, 606), (590, 604, 1168, 668)]:
        z = a[y1:y2, x1:x2, :3]; hsv = cv2.cvtColor(np.ascontiguousarray(z), cv2.COLOR_RGB2HSV)
        t = ((hsv[..., 0] > 15) & (hsv[..., 0] < 40) & (hsv[..., 1] > 100)) | (hsv[..., 2] < 90)
        mk[y1:y2, x1:x2] |= cv2.dilate(t.astype(np.uint8), np.ones((7, 7), np.uint8))
    a[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3]), mk, 7, cv2.INPAINT_TELEA); img = Image.fromarray(a)
    poser_txt(img, titre('Affronte les pilotes MFG en 5 VS !', 68), 640, 66, wmax=1160)
    for x, y, nom in [(216, 323, 'Kanata Katagiri'), (276, 563, 'Sena Morohoshi'), (913, 186, 'Shun Aiba'), (657, 470, 'M. Beckenbauer')]:
        poser_txt(img, simple(nom, 28, it=0.18), x, y, 'g', 0, 230)
    # ligne bleue : lettres blanches, cerne bleu épais, halo bleu
    c = texte_couches('Récompenses différentes selon le VS !', 'gothique', 32, [((255, 255, 255), 7), ((25, 95, 225), 5)], [(0, (255, 255, 255)), (1, (235, 245, 255))], 0.24)
    c = lueur(c, (70, 160, 255), 4, 1.1, 2); poser_txt(img, c, 578, 538, 'g', 0, 385)
    # lignes dorées : blanc -> jaune -> or orangé, cerne noir, ombre
    OR2 = [(0, (255, 255, 235)), (0.35, (255, 245, 120)), (0.65, (255, 210, 30)), (1, (235, 145, 0))]
    for txt, y in [('Monte ton VS Lv.', 582), ('et obtiens les objets collab !', 630)]:
        c = texte_couches(txt, 'gothique', 52, [((255, 255, 255), 8), ((15, 10, 0), 6)], OR2, 0.25)
        s_ = 46 / c.height; c = c.resize((int(c.width * s_), 46), Image.LANCZOS)
        poser_txt(img, ombre(c, 3, 3, 2, (0, 0, 0), 0.6), 598, y, 'g', 0, 565)
    yield f, img
    # 3 : classement VS Lv.
    f = C + '03.png'
    a = np.array(base_lama(f, [(20, 445, 1235, 110), (845, 565, 265, 110)]))
    effacer_clair(a, [(130, 22, 1025, 90)], seuil=120, dil=11, r=9)   # titre (LaMa ne l'a pas effacé)
    effacer_clair(a, [(140, 195, 110, 30), (370, 155, 75, 32), (938, 163, 95, 30), (1088, 203, 175, 32)], seuil=150, dil=7)
    effacer_clair(a, [(675, 565, 435, 110)], seuil=150, dil=7)
    img = Image.fromarray(a)
    poser_txt(img, titre('Événement classement VS Lv. !', 70), 640, 64, wmax=1010)
    for x, y, nom in [(140, 210, 'Kanata Katagiri'), (370, 170, 'Shun Aiba'), (938, 178, 'Sena Morohoshi'), (1088, 218, 'M. Beckenbauer')]:
        poser_txt(img, simple(nom, 24, it=0.18), x, y, 'g', 0, 185 if x > 1000 else 230)
    poser_txt(img, rouge('Attaque à fond et entre au classement !', 84), 640, 500, wmax=1220)
    poser_txt(img, simple('Initial D THE ARCADE', 24), 1105, 584, 'd')
    poser_txt(img, simple('sur le classement Web', 24), 1105, 610, 'd')
    poser_txt(img, mots([('Classements en ligne !', BL, 1.0)], 42), 1105, 650, 'd', wmax=430)
    yield f, img

def plaque_rangs(a, x1, x2, y1, y2, hmin, hmax, smin=70, vmin=70):
    """Plaque colorée à dégradé horizontal : dans chaque rangée, ce qui n'est pas de la couleur de la plaque
    (entre son premier et son dernier pixel coloré) est interpolé."""
    z = a[y1:y2, x1:x2].copy(); hsv = cv2.cvtColor(np.ascontiguousarray(z[..., :3]), cv2.COLOR_RGB2HSV)
    pl = (hsv[..., 0] >= hmin) & (hsv[..., 0] <= hmax) & (hsv[..., 1] > smin) & (hsv[..., 2] > vmin)
    m = np.zeros_like(pl)
    for r in range(z.shape[0]):
        xs = np.where(pl[r])[0]
        if len(xs) > 20: m[r, xs.min():xs.max() + 1] = ~pl[r, xs.min():xs.max() + 1]
    m = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    a[y1:y2, x1:x2] = interp_rangées(z, m)

def effacer_texte(a, boites, dil=9, r=7, sombre=70, clair=150):
    """Lettres claires cernées de sombre sur fond coloré : clairs + sombres des boîtes bouchés par inpaint."""
    mk = np.zeros(a.shape[:2], np.uint8)
    for x, y, w, h in boites:
        z = a[y:y + h, x:x + w, :3].astype(int); lum = z.mean(-1); sat = z.max(-1) - z.min(-1)
        t = ((lum > clair) & (sat < 110)) | (z.max(-1) < sombre)
        mk[y:y + h, x:x + w] |= cv2.dilate(t.astype(np.uint8), np.ones((dil, dil), np.uint8))
    a[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3]), mk, r, cv2.INPAINT_TELEA)

_LAMA = []
def lama_ia(a, mk):
    """LaMa (manga-image-translator, lama_large, GPU) avec un masque donné ; a : RGBA ou RGB, modifié en place."""
    import sys, asyncio
    MIT = '@RACINE@/manga-image-translator'
    if not _LAMA:
        sys.path.insert(0, MIT); cwd = os.getcwd(); os.chdir(MIT)
        from manga_translator.inpainting import dispatch, prepare
        from manga_translator.config import Inpainter, InpainterConfig
        asyncio.run(prepare(Inpainter.lama_large, 'cuda')); os.chdir(cwd)
        _LAMA.append((dispatch, Inpainter.lama_large, InpainterConfig))
    dispatch, k, Cfg = _LAMA[0]
    rgb = np.ascontiguousarray(a[..., :3]); m = (mk > 0).astype(np.uint8) * 255
    r = asyncio.run(dispatch(k, rgb, m, Cfg(), max(a.shape[:2]), 'cuda'))
    sel = m > 0; a[..., :3][sel] = r[sel]

def masque_texte(a, boites, mode='cerne', dil=7):
    """Masque des lettres d'origine dans les boîtes.
    cerne : lettres claires cernées de noir + ombre portée (noir fermé) ; jaune : lettres jaunes cernées ; blanc : lettres blanches cernées."""
    mk = np.zeros(a.shape[:2], np.uint8)
    for x, y, w, h in boites:
        z = a[y:y + h, x:x + w, :3].astype(int); mx = z.max(-1); sat = mx - z.min(-1)
        if mode == 'cerne':
            t = cv2.morphologyEx((mx < 70).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((27, 27), np.uint8))
        elif mode == 'jaune':
            t = ((z[..., 0] > 190) & (z[..., 1] > 190) & (z[..., 2] < 120)) | (mx < 45)
            t = cv2.morphologyEx(t.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        else:
            t = ((mx > 200) & (sat < 70)) | (mx < 45)
            t = cv2.morphologyEx(t.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        mk[y:y + h, x:x + w] |= cv2.dilate(t.astype(np.uint8), np.ones((dil, dil), np.uint8))
    return mk

def texte_2d(txt, t, haut_g, haut_d, bas=(255, 250, 235), blanc_k=0.62, cerne=(10, 8, 15), it=0.22, ombre_=True):
    """Lettres comme les gros textes de Théorie : haut de lettre teinté (couleur qui glisse de gauche à droite),
    blanc à partir de blanc_k de la hauteur ; épais cerne noir + ombre portée noire décalée."""
    c = texte_couches(txt, 'gothique', t, [(cerne, max(4, t // 9))], [(0, (255, 255, 255)), (1, (255, 255, 255))], 0.0)
    f = texte_couches(txt, 'gothique', t, [(cerne, max(4, t // 9))], [(0, (0, 0, 0)), (1, (0, 0, 0))], 0.0)
    A = np.array(c).astype(np.float32); B = np.array(f).astype(np.float32)
    fill = np.clip((A[..., 0] - B[..., 0]) / 255, 0, 1)   # 1 dans les lettres, 0 dans le cerne
    H, W = fill.shape; ys = np.where(fill.max(1) > 0.5)[0]; y0, y1 = ys.min(), ys.max()
    kx = np.linspace(0, 1, W)[None, :, None]; ky = np.clip((np.arange(H)[:, None, None] - y0) / max(1, y1 - y0), 0, 1)
    top = np.array(haut_g, np.float32) * (1 - kx) + np.array(haut_d, np.float32) * kx
    w = np.clip((ky - 0.18) / (blanc_k - 0.18), 0, 1); w2 = np.clip((ky - blanc_k) / (1 - blanc_k), 0, 1)
    col = top * (1 - w) + np.array([255, 255, 255], np.float32) * w
    col = col * (1 - w2) + np.array(bas, np.float32) * w2
    out = A.copy(); out[..., :3] = A[..., :3] * (1 - fill[..., None]) + col * fill[..., None]
    img = Image.fromarray(out.astype(np.uint8))
    if it: img = img.transform(img.size, Image.AFFINE, (1, it, -it * H / 2, 0, 1, 0), Image.BICUBIC); img = img.crop(img.getbbox())
    return ombre(img, max(3, t // 11), max(4, t // 9), 1, (0, 0, 0), 0.9) if ombre_ else img

def tips_theorie():
    C = 'Common__Tips__Texture__T_Tips_Theory_Introduction_Win_'
    ARG = [(0, (255, 255, 255)), (0.5, (245, 245, 250)), (1, (195, 200, 215))]
    ROSE, JAUNE = (255, 115, 120), (255, 232, 80)
    JA = [(0, (255, 248, 40)), (1, (240, 240, 0))]
    def titre(txt, t):
        c = texte_couches(txt, 'gothique', t, [((15, 15, 25), max(4, t // 9))], ARG, 0.2)
        return ombre(c, 5, 6, 2, (0, 0, 0), 0.85)
    def gros(txt, t, g=ROSE, d=JAUNE): return texte_2d(txt, t, g, d)
    def jaune(txt, t):
        c = texte_couches(txt, 'gothique', t, [((5, 5, 10), max(3, t // 8))], JA, 0.2); return ombre(c, 2, 2, 1, (0, 0, 0), 0.6)
    def blanc(txt, t):
        c = texte_couches(txt, 'gothique', t, [((5, 5, 10), max(3, t // 8))], [(0, (255, 255, 255)), (1, (255, 255, 255))], 0.2); return ombre(c, 3, 3, 1, (0, 0, 0), 0.8)
    # 1 : le mode Théorie
    f = C + '01.png'; a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
    plaque_rangs(a, 255, 1050, 62, 135, 105, 155)
    effacer_texte(a, [(265, 38, 775, 30)])
    lama_ia(a, masque_texte(a, [(0, 178, 440, 80), (0, 200, 700, 128), (495, 495, 310, 75), (480, 515, 760, 118)], dil=11))
    img = Image.fromarray(a)
    poser_txt(img, titre("Le mode Théorie, c'est quoi ?", 66), 640, 82, wmax=740)
    poser_txt(img, gros('Sur le parcours de ton choix,', 48), 28, 222, 'g', 6, 560)
    poser_txt(img, gros('affronte des rivaux quand tu veux !', 50), 10, 278, 'g', 6, 660)
    poser_txt(img, gros('Entraîne-toi', 52), 515, 535, 'g', 6, 300)
    poser_txt(img, gros('et bâtis ta propre théorie de la vitesse !', 54), 495, 582, 'g', 6, 730)
    yield f, img
    # 2 : système de partenaire
    f = C + '02.png'; a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
    plaque_rangs(a, 300, 990, 68, 128, 105, 155)
    effacer_texte(a, [(330, 40, 620, 30)])
    mk = masque_texte(a, [(345, 338, 612, 107), (330, 410, 600, 105)]) | masque_texte(a, [(935, 352, 265, 100)], 'blanc', 9) \
        | masque_texte(a, [(120, 652, 470, 46), (725, 652, 400, 46)], 'jaune', 7)
    lama_ia(a, mk)
    img = Image.fromarray(a)
    poser_txt(img, titre('Système de partenaire', 66), 640, 90, wmax=620)
    poser_txt(img, gros('Fais équipe avec', 60), 375, 400, 'g', 6, 560)
    poser_txt(img, gros('ton personnage préféré !', 64), 345, 462, 'g', 6, 590)
    poser_txt(img, blanc('Conseils différents', 30), 1068, 380, 'c', 6, 250)
    poser_txt(img, blanc('selon le personnage !', 30), 1064, 415, 'c', 6, 250)
    poser_txt(img, jaune("Monte l'amitié en t'entraînant !", 32), 355, 674, 'c', 0, 460)
    poser_txt(img, jaune('Gagne des récompenses exclusives !', 32), 925, 674, 'c', 0, 400)
    yield f, img
    # 3 : de vrais rivaux
    f = C + '03.png'; a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
    plaque_rangs(a, 100, 1180, 60, 130, 85, 155)
    effacer_texte(a, [(125, 35, 1040, 30)])
    mk = masque_texte(a, [(40, 150, 520, 100), (20, 175, 790, 145), (640, 322, 625, 118)], dil=11) | masque_texte(a, [(745, 628, 395, 70)], 'jaune', 7)
    lama_ia(a, mk)
    for x, y, w, h in [(1035, 176, 165, 30), (1060, 555, 120, 30)]:   # étiquettes Aggressive / Smart sur barres colorées
        z = a[y:y + h, x:x + w].copy(); t = (z[..., :3].mean(-1) > 200) | (z[..., :3].max(-1) < 60)
        a[y:y + h, x:x + w] = interp_rangées(z, cv2.dilate(t.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool))
    img = Image.fromarray(a)
    poser_txt(img, titre('Des combats intenses contre de vrais rivaux !', 66), 640, 84, wmax=1030)
    poser_txt(img, gros('Parmi les pilotes de tout le pays,', 48), 50, 212, 'g', 6, 600)
    poser_txt(img, gros('affronte le rival de ton choix !', 58), 25, 270, 'g', 6, 760)
    poser_txt(img, gros('Chacun son style de pilotage !', 60), 1255, 380, 'd', 6, 610)
    poser_txt(img, simple('Agressif', 22, cerne=(30, 10, 10), it=0.2), 1115, 191, wmax=150)
    poser_txt(img, simple('Malin', 22, cerne=(10, 20, 40), it=0.2), 1120, 570, wmax=110)
    poser_txt(img, jaune('Adapte ta tactique', 34), 940, 648, 'c', 0, 390)
    poser_txt(img, jaune('aux conditions !', 34), 940, 682, 'c', 0, 390)
    yield f, img

def masque_gris(a, boites, smax=60, clair=150, sombre=70, ferme=9, dil=7):
    """Lettres peu saturées (blanc, gris chromé, noir) dans les boîtes, fermées puis dilatées."""
    mk = np.zeros(a.shape[:2], np.uint8)
    for x, y, w, h in boites:
        z = a[y:y + h, x:x + w, :3].astype(int); mx = z.max(-1); sat = mx - z.min(-1)
        t = ((sat < smax) & (mx > clair)) | (mx < sombre)
        t = cv2.morphologyEx(t.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((ferme, ferme), np.uint8))
        mk[y:y + h, x:x + w] |= cv2.dilate(t, np.ones((dil, dil), np.uint8))
    return mk

def bulle_blanche(a, box, seuil=200):
    """Texte noir dans une bulle blanche : pixels sombres repeints en blanc (bords compris)."""
    x, y, w, h = box; z = a[y:y + h, x:x + w, :3].astype(int)
    t = cv2.dilate((z.max(-1) < seuil).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    a[y:y + h, x:x + w, :3][t] = 255

def a_valider(fam):
    """Copie le résultat d'une famille dans a-valider/<fam>/ + planche original | traduction."""
    import shutil, glob
    src = os.path.join(ICI, 'familles', fam); dst = os.path.join(ICI, 'a-valider', fam)
    if os.path.isdir(dst): shutil.rmtree(dst)
    shutil.copytree(src, dst)
    fs = sorted(glob.glob(os.path.join(src, '*.png')))
    lignes = []
    for f in fs:
        o = Image.open(os.path.join(ICI, 'in', os.path.basename(f))).convert('RGBA'); n = Image.open(f).convert('RGBA')
        k = min(640 / o.width, 400 / o.height); s = (max(1, int(o.width * k)), max(1, int(o.height * k)))
        def fond(im):
            b = Image.new('RGBA', im.size, (70, 70, 70, 255)); b.alpha_composite(im); return b.convert('RGB').resize(s, Image.LANCZOS)
        lignes.append((fond(o), fond(n)))
    H = sum(o.height + 6 for o, _ in lignes); W = max(o.width for o, _ in lignes) * 2 + 10
    c = Image.new('RGB', (W, H), (25, 25, 25)); y = 0
    for o, n in lignes: c.paste(o, (0, y)); c.paste(n, (W // 2 + 5, y)); y += o.height + 6
    c.save(os.path.join(ICI, 'a-valider', fam + '_comparaison.png'))

def boucher(a, boites, flou=5):
    """Petites zones (glyphe isolé) : interpolation par rangée depuis le fond à gauche et à droite, puis léger flou vertical."""
    for x, y, w, h in boites:
        z = a[y:y + h, x - 6:x + w + 6].copy(); m = np.zeros(z.shape[:2], bool); m[:, 6:-6] = True
        z = interp_rangées(z, m)
        if flou: z[:, 6:-6] = cv2.blur(z[:, 6:-6], (1, flou))
        a[y:y + h, x - 6:x + w + 6] = z

def tips_tohou():
    C = 'Common__Tips__Texture__T_Tips_Tohou2nd_Tips_'
    BLC = [(0, (255, 255, 255)), (1, (244, 240, 248))]
    CHR = [(0, (255, 255, 255)), (0.45, (235, 238, 245)), (0.55, (175, 180, 195)), (1, (240, 242, 248))]
    def titre(txt, t, deg=BLC):   # blanc, fin liseré bordeaux, ombre portée rouge sombre (relevé sur l'original)
        c = texte_couches(txt, 'gothique', t, [((90, 0, 25), max(2, t // 22))], deg, 0.12)
        c = ombre(c, max(2, t // 18), max(3, t // 14), max(2, t // 16), (150, 0, 30), 0.95)
        return lueur(c, (120, 0, 30), max(2, t // 14), 0.6)
    def plein(mk, boites):
        for x, y, w, h in boites: mk[y:y + h, x:x + w] = 1
    def vs(txt, t):
        c = texte_couches(txt, 'serif_gi', t, [((5, 5, 10), max(3, t // 12))], CHR, 0.0)
        return lueur(c, (235, 240, 255), 4, 0.9, 1)
    def lire(f): return np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
    # 02
    f = C + '02.png'; a = lire(f)
    mk = masque_gris(a, [(85, 36, 600, 108), (665, 62, 550, 82), (670, 135, 480, 60)], smax=70, dil=17) | masque_gris(a, [(440, 385, 350, 90)], smax=55, clair=120, ferme=11)
    lama_ia(a, mk)
    m2 = np.zeros(a.shape[:2], np.uint8); m2[562:620, 532:589] = 1; m2[530:588, 928:985] = 1   # « 編 » : fond lisse, LaMa y recrée un fantôme
    a[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3]), m2, 15, cv2.INPAINT_TELEA); img = Image.fromarray(a)
    poser_txt(img, titre('Les deux de Tokyo', 68), 95, 98, 'g', 0, 560)
    poser_txt(img, titre('débarquent au nord du Kanto !?', 42), 1200, 104, 'd', 0, 540)
    poser_txt(img, titre('Bats-les en course et monte ton VS Lv. !', 30), 1135, 165, 'd', 0, 520)
    poser_txt(img, vs('VS Arc Akina', 64), 615, 430, 'c', 0, 420)
    yield f, img
    # 03
    f = C + '03.png'; a = lire(f)
    mk = masque_gris(a, [(175, 60, 960, 85), (325, 465, 640, 72)], smax=70, dil=17) | masque_gris(a, [(445, 300, 240, 95), (830, 300, 295, 95)], smax=70, dil=11)
    mk |= masque_gris(a, [(548, 408, 196, 50)], smax=55, clair=120, dil=11); plein(mk, [(549, 571, 38, 38), (814, 571, 38, 38)])
    mk |= masque_gris(a, [(970, 628, 210, 70)], smax=80, clair=140, sombre=0, ferme=5, dil=5)
    lama_ia(a, mk); img = Image.fromarray(a)
    poser_txt(img, titre('Monte ton VS Lv. et gagne des objets !', 60), 655, 102, 'c', 0, 950)
    ACIER = [(0, (175, 200, 215)), (0.3, (105, 132, 150)), (0.6, (66, 86, 108)), (1, (95, 128, 138))]   # relevé sur アクリルスタンド
    def acier(txt, t):   # bleu acier, épais liseré blanc, fin bord bleu nuit, très penché
        c = texte_couches(txt, 'gothique', t, [((20, 35, 60), max(4, t // 6)), ((255, 255, 255), max(3, t // 8))], ACIER, 0.25)
        return ombre(c, 2, 3, 2, (0, 10, 30), 0.5)
    for x, l1 in [(565, 'Support acrylique'), (975, 'Sticker vinyle')]:
        poser_txt(img, acier(l1, 36), x, 333, 'c', 0, 290)
        poser_txt(img, acier('(Sakuya Izayoi)', 26), x, 371, 'c', 0, 210)
    poser_txt(img, vs('vs Arc Akina', 36), 645, 433, 'c', 0, 240)
    poser_txt(img, titre('Les récompenses changent selon le VS !', 46), 640, 500, 'c', 0, 640)
    poser_txt(img, titre("Plus d'infos sur le web !", 14), 978, 641, 'g', 0, 150)
    poser_txt(img, titre('Initial D THE ARCADE', 20), 978, 666, 'g', 0, 198)
    poser_txt(img, titre('Site officiel', 13), 978, 688, 'g', 0, 120)
    yield f, img
    # 04B
    f = C + '04B.png'; a = lire(f)
    mk = masque_gris(a, [(255, 58, 760, 92), (255, 558, 770, 70)], smax=70, dil=17)
    mk |= masque_gris(a, [(495, 378, 330, 150)], smax=45, clair=110, sombre=40, ferme=7)
    lama_ia(a, mk); boucher(a, [(985, 66, 45, 64)], 9)
    bulle_blanche(a, (220, 215, 50, 110)); bulle_blanche(a, (978, 195, 75, 180))
    img = Image.fromarray(a)
    poser_txt(img, titre('Ces deux-là… éveillés !?', 64), 635, 102, 'c', 0, 730)
    poser_txt(img, titre('Pourras-tu battre ces deux éveillés… ?', 50), 640, 593, 'c', 0, 740)
    for k, l in enumerate(['On', 'y', 'va.']):
        poser_txt(img, simple(l, 22, (20, 20, 20), None, 0.0), 248, 245 + k * 30, 'c', 0, 72)
    for k, l in enumerate(['Tu vas', 'sortir…', 'ÇA ?']):
        poser_txt(img, simple(l, 22, (20, 20, 20), None, 0.0), 1015, 245 + k * 34, 'c', 0, 105)
    c = texte_couches('~Éveil~', 'serif_gi', 128, [((0, 0, 0), 12)], CHR, 0.0)
    c = lueur(ombre(c, 5, 6, 3, (0, 0, 0), 0.9), (200, 120, 255), 8, 0.9, 2)
    poser_txt(img, c, 660, 452, 'c', 0, 380)
    yield f, img

def vs_fonds(D2=None):
    """Fonds 1920x1080 des VS spéciaux : sous-titre + nom en grand (noms en lettres latines comme dans les menus validés)."""
    S = 'Select__Story__Special__Textures__T_Special_mode_VSType_BG_'
    BLG = [(0, (255, 255, 255)), (0.6, (250, 250, 250)), (1, (215, 218, 225))]
    CHR = [(0, (255, 255, 255)), (0.45, (235, 238, 245)), (0.55, (165, 170, 185)), (1, (240, 242, 248))]
    def sous(txt, t):
        c = texte_couches(txt, 'gothique', t, [((10, 10, 15), max(2, t // 12))], BLG, 0.22); c = c.resize((int(c.width * 0.8), c.height), Image.LANCZOS); return ombre(c, 3, 4, 2, (0, 0, 0), 0.8)
    def nom(txt, t, deg=None):
        c = texte_couches(txt, 'gothique', t, [((10, 10, 15), max(3, t // 16))], deg or BLG, 0.22); c = c.resize((int(c.width * 0.82), c.height), Image.LANCZOS); return ombre(c, 6, 8, 3, (0, 0, 0), 0.85)
    def eveil(t):
        c = texte_couches('~Éveil~', 'serif_gi', t, [((0, 0, 0), max(6, t // 14))], CHR, 0.0)
        return lueur(ombre(c, 6, 8, 3, (0, 0, 0), 0.9), (255, 200, 90), 10, 0.7, 2)
    #   n : (boîte sous-titre, texte, boîte nom, texte)
    D = {'03': ((1360, 528, 370, 56), 'Le Yankee kamikaze', (1255, 598, 390, 125), 'Shun Aiba'),
         '04': ((1360, 532, 505, 56), "L'assassin venu de Stuttgart", (1225, 600, 690, 112), 'M. Beckenbauer'),
         '05': ((1355, 535, 470, 58), "L'héritier du Gunma Pride", (1220, 598, 470, 128), 'Sena Morohoshi'),
         '06': ((1525, 533, 330, 58), 'Les assassins de Tokyo', (1222, 602, 625, 92), 'Les deux de Tokyo'),
         '07': ((1525, 533, 330, 58), 'Les assassins de Tokyo', (1222, 602, 625, 92), 'Les deux de Tokyo'),
         '09': ((1575, 383, 235, 42), 'Les assassins de Tokyo', (1355, 418, 455, 82), 'Les deux de Tokyo'),
         '10': ((1575, 383, 235, 42), 'Les assassins de Tokyo', (1355, 418, 455, 82), 'Les deux de Tokyo')}
    if D2: D = D2
    for n, (bs, ts, bn, tn) in D.items():
        f = S + n + '.png'; a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
        mk = masque_gris(a, [bs], smax=50, clair=170, sombre=35, ferme=7, dil=9)
        eveil_ = n in ('09', '10', '11')
        if bn: mk |= masque_gris(a, [bn], smax=50, clair=150 if eveil_ else 200, sombre=35, ferme=9, dil=11)
        if eveil_: mk |= masque_gris(a, [(1270, 500, 545, 275)], smax=55, clair=95, sombre=45, ferme=15, dil=11)
        lama_ia(a, mk); img = Image.fromarray(a)
        x, y, w, h = bs; poser_txt(img, sous(ts, 30 if eveil_ else 40), x + w + 5, y + h // 2, 'd', 0, w + 60)
        if bn:
            x, y, w, h = bn; c = nom(tn, 66, CHR) if eveil_ else nom(tn, 100)
            L = min(w + 120, 1895 - x)
            if c.width > L: c = c.resize((L, int(c.height * max(0.85, L / c.width))), Image.LANCZOS)
            poser_txt(img, c, x, y + h // 2, 'g', 0, 4000)
        if eveil_:
            poser_txt(img, eveil(190), 1545, 640, 'c', 0, 620)
        yield f, img

def mission_debut():
    """Écrans « 走り屋デビューミッション » (mission débuts de pilote)."""
    D = 'Select__Continue__Texture__T_DriverDebutMission_'
    NAV = (12, 28, 45)
    JO = [(0, (255, 240, 80)), (0.5, (255, 205, 40)), (1, (248, 145, 20))]
    ROU = [(0, (255, 185, 60)), (0.45, (250, 110, 50)), (1, (225, 30, 55))]
    BL = [(0, (255, 255, 255)), (1, (240, 245, 250))]
    MET = [(0, (225, 215, 205)), (0.45, (140, 120, 105)), (0.55, (95, 80, 70)), (1, (150, 135, 120))]
    def t(txt, taille, deg, ep=None, it=0.2):
        c = texte_couches(txt, 'gothique', taille, [(NAV, ep or max(3, taille // 9))], deg, it); return ombre(c, 2, 3, 2, (0, 0, 0), 0.5)
    def titre(img, y):
        c = texte_couches('Mission', 'gothique', 112, [(NAV, 14), ((255, 255, 255), 8)], MET, 0.12)
        poser_txt(img, ombre(c, 3, 4, 3, (0, 0, 0), 0.6), 195, y, 'g', 0, 400)
        poser_txt(img, t('Débuts de pilote !', 62, JO), 590, y + 10, 'g', 0, 520)
    def plaque(img, haut, bas, gh, gb, dh, db, e=7):
        # barre blanche cernée de sombre, géométrie relevée sur l'original : haut/bas (y), gauche haut/bas, droite haut/bas (x)
        from PIL import ImageDraw
        d_ = ImageDraw.Draw(img)
        d_.polygon([(gh, haut), (dh, haut), (db, bas), (gb, bas)], fill=NAV + (255,))
        k = e * (gh - gb) / max(1, bas - haut)
        d_.polygon([(gh + e + k * 0.2, haut + e), (dh - e - 2, haut + e), (db - e - 2, bas - e), (gb + e + k * 0.2, bas - e)], fill=(255, 255, 255, 255))
    def gros(img, x, bas_txt, taille, w, ancre='g'):   # le bas des lettres mord sur la barre, comme l'original
        c = t('1re partie gratuite !', taille, ROU, max(5, taille // 8))
        c = c.crop(c.getchannel('A').point(lambda v: 255 if v > 60 else 0).getbbox())   # sans la frange de l'ombre douce
        if c.width > w: c = c.resize((w, c.height), Image.LANCZOS)
        xx = x if ancre == 'g' else x - c.width // 2
        img.alpha_composite(c, (int(xx), int(bas_txt - c.height)))
    def masque_couleurs(a, boites, dil=7):
        mk = np.zeros(a.shape[:2], np.uint8)
        for x, y, w, h in boites:
            z = a[y:y + h, x:x + w, :3].astype(int); hsv = cv2.cvtColor(np.ascontiguousarray(z.astype(np.uint8)), cv2.COLOR_RGB2HSV)
            chaud = ((hsv[..., 0] < 35) | (hsv[..., 0] > 165)) & (hsv[..., 1] > 110) & (hsv[..., 2] > 120)
            blanc = (z.min(-1) > 215); sombre = z.max(-1) < 70
            m = cv2.morphologyEx((chaud | blanc | sombre).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
            mk[y:y + h, x:x + w] |= cv2.dilate(m, np.ones((dil, dil), np.uint8))
        return mk
    def lire(f): return np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
    # informationbase
    f = D + 'informationbase.png'; a = lire(f)
    mk = masque_couleurs(a, [(470, 40, 630, 120), (140, 222, 615, 95), (85, 300, 660, 125)], 9); mk[38:170, 195:480] = 1; lama_ia(a, mk)
    for x in [175, 400, 628, 855, 1078]:   # « 来店目 » sur les plaques bleu nuit (le chiffre est ajouté par le jeu à gauche)
        z = a[512:552, x - 5:x + 90]; m = z[..., :3].min(-1) > 120
        z[cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)] = np.median(z[~m], 0).astype(np.uint8)
    img = Image.fromarray(a); titre(img, 105)
    poser_txt(img, t('Si tu réussis la mission,', 30, BL), 110, 248, 'g', 0, 420)
    poser_txt(img, t('à ta prochaine visite :', 50, BL), 110, 295, 'g', 0, 640)
    plaque(img, 375, 418, 108, 82, 738, 718); gros(img, 104, 404, 74, 600)
    for x in [175, 400, 628, 855, 1078]:
        poser_txt(img, simple('e visite', 26, (255, 255, 255), None, 0.0, 'gothique_b'), x - 2, 533, 'g', 0, 95)
    yield f, img
    # missionbase
    f = D + 'missionbase.png'; a = lire(f)
    mk = masque_couleurs(a, [(470, 100, 630, 125), (95, 335, 565, 60), (75, 395, 385, 90), (60, 480, 790, 135)], 9); mk[98:230, 195:480] = 1; lama_ia(a, mk)
    img = Image.fromarray(a); titre(img, 165)
    poser_txt(img, t('Encore', 36, BL, 5, 0.0), 250, 362, 'd', 0, 160)
    poser_txt(img, t("partie(s) aujourd'hui,", 36, BL, 5, 0.0), 345, 362, 'g', 0, 400)
    poser_txt(img, t('et à ta prochaine visite :', 56, BL), 85, 442, 'g', 0, 720)
    plaque(img, 549, 616, 70, 32, 890, 872); gros(img, 76, 606, 96, 740)
    yield f, img
    # missionbase_clear
    f = D + 'missionbase_clear.png'; a = lire(f)
    m = masque_couleurs(a, [(470, 100, 630, 125), (290, 360, 640, 85), (285, 430, 700, 130)], 9); m[98:230, 195:480] = 1
    z = a[290:350, 450:860, :3].astype(int)   # « ミッションクリア！ » jaune sur bande orange : jaune + cerne sombre
    t_ = ((z[..., 1] > 170) & (z[..., 0] > 200)) | (z.max(-1) < 70)
    m[290:350, 450:860] |= cv2.dilate(cv2.morphologyEx(t_.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), np.ones((7, 7), np.uint8))
    lama_ia(a, m); img = Image.fromarray(a); titre(img, 165)
    poser_txt(img, t('Mission réussie !', 46, JO), 650, 318, 'c', 0, 400)
    poser_txt(img, t('À ta prochaine visite :', 54, BL), 640, 400, 'c', 0, 640)
    plaque(img, 503, 546, 322, 294, 973, 957); gros(img, 628, 530, 90, 620, 'c')
    yield f, img

def texte_trame(txt, t, it=0.2, haut=(252, 252, 252), bas=(150, 152, 158), pas=6):
    """Titre « chrome tramé » : remplissage blanc -> gris avec trame de points, cerne noir, liseré blanc extérieur."""
    c = texte_couches(txt, 'gothique', t, [((255, 255, 255), max(5, t // 9)), ((12, 12, 14), max(3, t // 15))], [(0, (255, 255, 255)), (1, (255, 255, 255))], 0.0)
    f = texte_couches(txt, 'gothique', t, [((255, 255, 255), max(5, t // 9)), ((12, 12, 14), max(3, t // 15))], [(0, (0, 0, 0)), (1, (0, 0, 0))], 0.0)
    A = np.array(c).astype(np.float32); B = np.array(f).astype(np.float32)
    fill = np.clip((A[..., 0] - B[..., 0]) / 255, 0, 1); H, W = fill.shape
    ys = np.where(fill.max(1) > 0.5)[0]; y0, y1 = ys.min(), ys.max()
    k = np.clip((np.arange(H) - y0) / max(1, y1 - y0), 0, 1)[:, None]
    col = np.array(haut, np.float32) * (1 - k[..., None]) + np.array(bas, np.float32) * k[..., None]
    yy, xx = np.mgrid[0:H, 0:W]; gx = (xx + (yy // pas) * (pas // 2)) % pas - pas / 2; gy = yy % pas - pas / 2
    r = 0.6 + 1.9 * k   # points plus gros vers le bas
    dots = (np.sqrt(gx ** 2 + gy ** 2) < r).astype(np.float32)
    col = col * (1 - 0.35 * dots[..., None])
    out = A.copy(); out[..., :3] = A[..., :3] * (1 - fill[..., None]) + col * fill[..., None]
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    if it: img = img.transform(img.size, Image.AFFINE, (1, it, -it * H / 2, 0, 1, 0), Image.BICUBIC); img = img.crop(img.getbbox())
    return ombre(img, 3, 4, 2, (0, 0, 0), 0.5)

def habillage():
    """Fenêtres « habillage gratuit » (dress-up)."""
    NO = (8, 8, 10)
    JA = [(0, (255, 248, 60)), (1, (255, 225, 0))]; OR = [(0, (255, 185, 40)), (1, (240, 130, 10))]
    BL = [(0, (255, 255, 255)), (1, (245, 245, 245))]; BLEU = [(0, (110, 215, 255)), (1, (40, 130, 235))]
    JB = [(0, (255, 225, 50)), (0.55, (255, 245, 150)), (1, (255, 255, 235))]
    def parts(ps, t, it=0.2):
        cs = [texte_couches(s_, 'gothique', t, [(NO, max(3, t // 9))], d, it) for s_, d in ps]
        H = max(c.height for c in cs); W = sum(c.width for c in cs) + t * len(cs)
        out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); x = 0
        for (s_, d), c in zip(ps, cs):
            if s_.startswith(' '): x += t // 4
            if s_[:1] in ',.': x -= t // 5
            out.alpha_composite(c, (x, H - c.height)); x += c.width - 4
            if s_.endswith(' '): x += t // 4
        return ombre(out.crop(out.getbbox()), 2, 3, 2, (0, 0, 0), 0.5)
    def mg(a, boites, dil=9):
        mk = np.zeros(a.shape[:2], np.uint8)
        for x, y, w, h in boites:
            z = a[y:y + h, x:x + w, :3].astype(np.uint8); hsv = cv2.cvtColor(np.ascontiguousarray(z), cv2.COLOR_RGB2HSV); zi = z.astype(int)
            vif = (hsv[..., 1] > 120) & (hsv[..., 2] > 150) & ((hsv[..., 0] < 40) | (hsv[..., 0] > 165) | ((hsv[..., 0] > 95) & (hsv[..., 0] < 115)))
            m = vif | (zi.min(-1) > 205) | (zi.max(-1) < 60)
            m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
            mk[y:y + h, x:x + w] |= cv2.dilate(m, np.ones((dil, dil), np.uint8))
        return mk
    def lire(f): return np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
    # 1 : invitation
    f = 'Select__Continue__Texture__T_FreeDressUpItem_information_Win.png'; a = lire(f)
    mk = mg(a, [(225, 28, 835, 92), (40, 168, 525, 90), (40, 553, 510, 105)])
    lama_ia(a, mk); img = Image.fromarray(a)
    poser_txt(img, texte_trame('Habille ta voiture !', 84), 640, 75, 'c', 0, 820)
    poser_txt(img, parts([('Couleur', JA), (', ', BL), ('jantes', OR), (' et bien plus :', BL)], 38), 48, 194, 'g', 0, 510)
    poser_txt(img, parts([('personnalise ta voiture à fond !', BL)], 38), 48, 234, 'g', 0, 500)
    poser_txt(img, parts([('Écran Continue', BLEU), (' ou', BL)], 46), 48, 580, 'g', 0, 500)
    poser_txt(img, parts([('écran Boutique', BLEU), (' : GO !!', BL)], 46), 48, 628, 'g', 0, 500)
    yield f, img
    # 2 : Tips
    f = 'Select__DressUpShop__Texture__T_FreeDressUpItem_information_Tips_Win.png'; a = lire(f)
    mk = mg(a, [(440, 38, 670, 92), (55, 182, 370, 50), (455, 170, 380, 72), (870, 160, 345, 115), (860, 572, 365, 70)])
    z = a[528:578, 852:975, :3].astype(int)   # « 今回のみ » : lettres blanches + cerne sombre sur l'étoile jaune
    mk[528:578, 852:975] |= cv2.dilate(((z.min(-1) > 200) | (z.max(-1) < 90)).astype(np.uint8), np.ones((5, 5), np.uint8))
    lama_ia(a, mk)
    z = a[272:305, 480:690].copy(); m = z[..., :3].min(-1) > 150   # pilule bleu nuit « ゲームプレイで獲得！ »
    a[272:305, 480:690] = interp_rangées(z, cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool))
    img = Image.fromarray(a)
    poser_txt(img, texte_trame('Habillage de voiture', 76), 775, 82, 'c', 0, 660)
    poser_txt(img, parts([('Combinaisons infinies !', JA)], 34), 240, 207, 'c', 0, 370)
    poser_txt(img, parts([("Collecte des jetons d'habillage", JA)], 26), 460, 190, 'g', 0, 370)
    poser_txt(img, parts([('et achète des pièces !', JA)], 26), 460, 222, 'g', 0, 300)
    poser_txt(img, simple('Gagnés en jouant !', 20, (255, 255, 255), None, 0.0, 'gothique_b'), 585, 288, 'c', 0, 195)
    poser_txt(img, parts([('Une jante', JB)], 58), 1045, 192, 'c', 0, 330)
    poser_txt(img, parts([('offerte !', JB)], 62), 1050, 248, 'c', 0, 330)
    c = texte_couches('Cette fois !', 'gothique', 22, [((60, 20, 0), 4)], BL, 0.15); poser_txt(img, c, 912, 552, 'c', -8, 120)
    for txt, y in [('Achète une jante sans dépenser', 592), ("de jetons d'habillage !", 621)]:
        c = texte_couches(txt, 'gothique', 30, [((0, 0, 0), 6), ((215, 25, 25), 3)], [(0, (255, 255, 255)), (1, (250, 250, 250))], 0.15)   # blanc, cerne rouge puis noir (relevé)
        poser_txt(img, ombre(c, 2, 3, 1, (0, 0, 0), 0.6), 1045, y, 'c', 0, 360)
    yield f, img

def tips_theorie2():
    """Tips du mode Théorie : entraînement (鍛錬) et rivaux redoutables (強豪)."""
    NO = (8, 8, 12)
    JA = [(0, (255, 248, 40)), (1, (250, 228, 0))]; BL = [(0, (255, 255, 255)), (1, (245, 245, 245))]
    OR = [(0, (255, 250, 200)), (0.5, (255, 220, 80)), (1, (230, 160, 20))]
    def parts(ps, t, it=0.2):
        cs = [texte_couches(s_, 'gothique', t, [(NO, max(3, t // 9))], d, it) for s_, d in ps]
        H = max(c.height for c in cs); W = sum(c.width for c in cs) + t * len(cs)
        out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); x = 0
        for (s_, d), c in zip(ps, cs):
            if s_.startswith(' '): x += t // 4
            if s_[:1] in ',.': x -= t // 5
            out.alpha_composite(c, (x, H - c.height)); x += c.width - 4
            if s_.endswith(' '): x += t // 4
        return ombre(out.crop(out.getbbox()), 2, 3, 2, (0, 0, 0), 0.5)
    def mg(a, boites, dil=9):
        mk = np.zeros(a.shape[:2], np.uint8)
        for x, y, w, h in boites:
            z = a[y:y + h, x:x + w, :3].astype(np.uint8); hsv = cv2.cvtColor(np.ascontiguousarray(z), cv2.COLOR_RGB2HSV); zi = z.astype(int)
            jaune = (hsv[..., 0] > 15) & (hsv[..., 0] < 40) & (hsv[..., 1] > 120) & (hsv[..., 2] > 150)
            m = jaune | (zi.min(-1) > 205) | (zi.max(-1) < 45)
            m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
            mk[y:y + h, x:x + w] |= cv2.dilate(m, np.ones((dil, dil), np.uint8))
        return mk
    def lire(f): return np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
    def bande(img, pts):   # trait jaune de soulignement (refait : il est effacé avec le texte jaune)
        from PIL import ImageDraw
        ImageDraw.Draw(img).polygon(pts, fill=(255, 245, 0, 255))
    # entraînement
    f = 'Select__Theory__SelectPartner__Texture__T_Theory_SelectPartner_Tips_Practice.png'; a = lire(f)
    mk = mg(a, [(435, 45, 435, 85), (290, 188, 695, 102), (290, 572, 700, 108)])
    for x in [118, 275, 432, 588, 743]: mk[422:470, x:x + 102] |= cv2.dilate((a[422:470, x:x + 102, :3].min(-1) > 190).astype(np.uint8), np.ones((5, 5), np.uint8))
    z = a[398:470, 918:1180, :3].astype(np.uint8); hsv = cv2.cvtColor(np.ascontiguousarray(z), cv2.COLOR_RGB2HSV)
    mk[398:470, 918:1180] |= cv2.dilate((((hsv[..., 1] > 90) & (hsv[..., 0] < 40)) | (z.max(-1) < 70)).astype(np.uint8), np.ones((7, 7), np.uint8))
    lama_ia(a, mk); img = Image.fromarray(a)
    poser_txt(img, texte_trame('« Entraînement » ?', 74), 442, 85, 'g', 0, 600)
    bande(img, [(292, 608), (994, 608), (989, 623), (287, 623)])
    poser_txt(img, parts([('Quand ton partenaire ', BL), ('note chaque course', JA), (',', BL)], 34), 640, 214, 'c', 0, 700)
    poser_txt(img, parts([("ton niveau d'amitié monte !", JA)], 36), 640, 262, 'c', 0, 560)
    for k, x in enumerate([168, 326, 482, 640, 795]):
        poser_txt(img, simple('Course %d' % (k + 1), 26, (255, 255, 255), NO, 0.2), x, 448, 'c', 0, 100)
    c = texte_couches('Entraînement fini !', 'gothique', 44, [(NO, 6)], OR, 0.15); poser_txt(img, ombre(c, 2, 3, 2), 1048, 437, 'c', 0, 285)
    poser_txt(img, parts([('Bats un rival « supérieur » : ', BL), ('grosse note !', JA)], 36), 640, 603, 'c', 0, 700)
    poser_txt(img, parts([('Entraîne-toi pour te rapprocher de ton partenaire !', BL)], 28), 640, 652, 'c', 0, 640)
    yield f, img
    # rivaux redoutables
    f = 'Select__Theory__SelectRival__Texture__T_Theory_SelectRival_Tips_Win.png'; a = lire(f)
    mk = mg(a, [(455, 42, 420, 90), (95, 205, 490, 62), (80, 270, 560, 70), (820, 200, 230, 68), (820, 566, 390, 76)])
    lama_ia(a, mk); img = Image.fromarray(a)
    poser_txt(img, texte_trame('Rivaux redoutables', 76), 458, 85, 'g', 0, 600)
    bande(img, [(818, 240), (1112, 240), (1106, 263), (812, 263)]); bande(img, [(836, 616), (1212, 616), (1206, 640), (830, 640)])
    poser_txt(img, parts([('Les meilleurs du pays arrivent !', JA)], 40), 335, 236, 'c', 0, 470)
    poser_txt(img, parts([('Des ', BL), ('duels serrés', JA), (' inédits t\'attendent !', BL)], 28), 92, 305, 'g', 0, 540)
    poser_txt(img, parts([('Bats des rivaux et', BL)], 22), 828, 217, 'g', 0, 240)
    poser_txt(img, parts([('monte ton niveau Rival !', JA)], 28), 824, 248, 'g', 0, 290)
    poser_txt(img, parts([('Bats des rivaux de plus haut niveau', BL)], 22), 826, 583, 'g', 0, 350)
    poser_txt(img, parts([("pour de meilleures notes !", JA)], 30), 826, 616, 'g', 0, 375)
    yield f, img

def theorie_divers():
    """« パートナー成立! » (version avec halo) et écran de rival débloqué."""
    # halo : on reprend le texte validé de T_Theory_SelectPartner_DicideText, posé sur le fond effacé
    f = 'Select__Theory__SelectPartner__Texture__T_Theory_SelectPartner_DicideText_Eff.png'
    a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
    z = a[80:190, 170:790]; zi = z[..., :3].astype(int)
    t = ((zi[..., 0] > 200) & (zi[..., 1] > 150) & (z[..., 3] > 200)) | ((zi.max(-1) < 60) & (z[..., 3] > 200))
    mk = np.zeros(a.shape[:2], np.uint8); mk[80:190, 170:790] = cv2.dilate(cv2.morphologyEx(t.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)), np.ones((9, 9), np.uint8))
    al = a[..., 3].copy(); lama_ia(a, mk); a[..., 3] = al
    img = Image.fromarray(a)
    v = Image.open(os.path.join(ICI, 'valide', 'Select__Theory__SelectPartner__Texture__T_Theory_SelectPartner_DicideText.png')).convert('RGBA')
    v = v.crop(v.getbbox()); k = 600 / v.width; v = v.resize((600, int(v.height * k)), Image.LANCZOS)
    img.alpha_composite(v, (480 - v.width // 2, 135 - v.height // 2))
    yield f, img
    # rival débloqué
    f = 'TheoryStrongRivalRelease__Textures__T_TheoryStrongRivalRelease_00.png'
    a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
    mk = np.zeros(a.shape[:2], np.uint8)
    for x, y, w, h, noir in [(130, 515, 360, 58, False), (128, 573, 460, 34, True)]:
        z = a[y:y + h, x:x + w, :3].astype(np.uint8); hsv = cv2.cvtColor(np.ascontiguousarray(z), cv2.COLOR_RGB2HSV); zi = z.astype(int)
        m = ((hsv[..., 0] < 25) & (hsv[..., 1] > 130) & (hsv[..., 2] > 150)) | (zi.min(-1) > 200) | ((zi.max(-1) < 40) & noir)
        mk[y:y + h, x:x + w] |= cv2.dilate(cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), np.ones((7, 7), np.uint8))
    mk[598:607, 128:600] |= (a[598:607, 128:600, :3].max(-1) < 70).astype(np.uint8)   # ombre portée des lettres juste au-dessus du trait
    mk[576:609, 126:600] = 1   # ligne 2 : sous le texte, fond sombre uni -> on efface toute la bande (restes de bas de lettres)
    mk[609:620] = 0   # le trait orange reste
    a0 = a.copy(); lama_ia(a, mk)
    a[600:617, 150:605] = a0[600:617, 615:616]   # haut de la barre orange : les ombres des anciennes lettres débordaient dessus -> colonne propre recopiée
    img = Image.fromarray(a)
    NO = (10, 10, 12); ORA = [(0, (255, 150, 40)), (1, (245, 100, 10))]; BLC = [(0, (255, 255, 255)), (1, (240, 240, 240))]
    c1 = texte_couches('Dès ta ', 'gothique', 22, [(NO, 3)], BLC, 0.2); c2 = texte_couches('prochaine partie,', 'gothique', 44, [(NO, 5)], ORA, 0.2)
    c = Image.new('RGBA', (c1.width + c2.width + 6, c2.height), (0, 0, 0, 0)); c.alpha_composite(c1, (0, c2.height - c1.height - 2)); c.alpha_composite(c2, (c1.width + 6, 0))
    poser_txt(img, ombre(c, 2, 3, 2, (0, 0, 0), 0.6), 135, 545, 'g', 0, 440)
    poser_txt(img, ombre(texte_couches("défie-le depuis l'écran Choix du rival !", 'gothique', 30, [(NO, 4)], BLC, 0.2), 2, 3, 2, (0, 0, 0), 0.6), 135, 592, 'g', 0, 470)
    yield f, img

def porte_cles_manga():
    """Porte-clés « case de manga » : colonnes verticales -> lignes françaises tournées à la place des colonnes."""
    P = 'Common__KeyChainIcon__Texture__T_KeyCheinIcon_'
    BL = [(0, (255, 255, 255)), (1, (245, 245, 245))]; NOIR = [(0, (15, 15, 15)), (1, (15, 15, 15))]
    ROSE = [(0, (235, 60, 170)), (1, (200, 40, 150))]
    #   n : [(boîte colonne x, y, w, h), texte], remplissage, contour
    D = {'1001': ([((133, 80, 30, 108), 'Ma FD me dit…'), ((55, 80, 29, 108), 'que ça passe… !')], BL, (10, 10, 10)),
         '1003': ([((122, 80, 40, 112), 'On commence !')], BL, (10, 10, 10)),
         '1009': ([((128, 80, 34, 80), 'Reviens jouer'), ((54, 110, 34, 80), 'avec moi !')], ROSE, (255, 255, 255)),
         '1010': ([((78, 82, 32, 80), 'Il suffit'), ((54, 110, 30, 85), 'de gagner !!')], BL, (10, 10, 10)),
         '724': ([((54, 80, 30, 112), 'Je suis affamé !')], NOIR, (255, 255, 255))}
    for n, (cols, deg, cont) in D.items():
        f = P + n + '.png'; a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
        mk = np.zeros(a.shape[:2], np.uint8)
        for (x, y, w, h), _ in cols:
            z = a[y:y + h, x:x + w, :3].astype(int); mx = z.max(-1); sat = mx - z.min(-1)
            t = ((mx > 215) & (sat < 60)) | (mx < 55) | ((sat > 100) & (z[..., 0] > 180) & (z[..., 2] > 120) if n == '1009' else False)
            mk[y:y + h, x:x + w] |= cv2.dilate(cv2.morphologyEx(t.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)), np.ones((3, 3), np.uint8))
        al = a[..., 3].copy(); lama_ia(a, mk); a[..., 3] = al
        img = Image.fromarray(a)
        for (x, y, w, h), txt in cols:
            c = texte_couches(txt, 'gothique', 40, [(cont, 6)], deg, 0.15)
            k = min((h - 4) / c.width, (w - 2) / c.height); c = c.resize((max(1, int(c.width * k)), max(1, int(c.height * k))), Image.LANCZOS)
            c = c.rotate(-90, Image.BICUBIC, expand=True)
            img.alpha_composite(c, (x + (w - c.width) // 2, y + (h - c.height) // 2))
        yield f, img
    # bouton « キーホルダーを外す »
    f = P + '000.png'; a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
    z = a[..., :3].astype(int); trait = (z.min(-1) > 150) & ((z.max(-1) - z.min(-1)) < 40) & (a[..., 3] > 150)   # traits gris clair de l'éclat
    box = np.zeros(a.shape[:2], bool); box[88:200, 15:250] = True
    a[92:198, 38:228] = 0; a[box & ~trait] = 0   # fond transparent : tout le reste de la zone du texte (lettres, cerne, ombre douce) est retiré
    img = Image.fromarray(a)
    JA_ = [(0, (255, 245, 70)), (1, (245, 215, 0))]
    for k, l in enumerate(['Retirer le', 'porte-clés']):
        c = texte_couches(l, 'gothique', 40, [((10, 10, 10), 6)], JA_, 0.1); poser_txt(img, ombre(c, 2, 3, 2, (0, 0, 0), 0.5), 130, 124 + k * 46, 'c', 0, 200)
    yield f, img


def mozi():
    """Textes argentés italiques des menus (noms de modes, tracés, sens, jour/nuit, météo, Continue, menu de départ)."""
    M = 'Select__Mode__Select__Texture__select_mode_mozi_'; R = 'Select__Course__Texture__moji__'
    C = 'Select__Continue__Select__Texture__continue_mozi_'; S = 'StartMenu__Select__texture__start_menu_mozi_'
    T = {M + '01.png': 'Histoire', M + '02.png': 'Contre-la-montre', M + '03.png': 'Duel en salle', M + '04.png': 'Duel en ligne',
         M + '05.png': 'Théorie', M + '06.png': 'Spécial',
         R + 'route_mozi_01.png': 'Descente', R + 'route_mozi_02.png': 'Montée', R + 'route_mozi_03.png': 'Sens gauche', R + 'route_mozi_04.png': 'Sens droit',
         R + 'route_mozi_05.png': 'Inverse', R + 'route_mozi_06.png': 'Aller', R + 'route_mozi_07.png': 'Retour', R + 'route_mozi_08.png': 'Normal',
         R + 'time_mozi_01.png': 'Jour', R + 'time_mozi_02.png': 'Nuit', R + 'weather_mozi_01.png': 'Beau', R + 'weather_mozi_02.png': 'Pluie',
         R + 'touge_course_focus_01.png': 'Lac Akina', R + 'touge_course_focus_02.png': 'Usui', R + 'touge_course_focus_03.png': 'Myogi',
         R + 'touge_course_focus_04.png': 'Akagi', R + 'touge_course_focus_05.png': 'Akina', R + 'touge_course_focus_06.png': 'Irohazaka',
         R + 'touge_course_focus_07.png': 'Hakone', R + 'touge_course_focus_08.png': 'Tsukuba', R + 'touge_course_focus_09.png': 'Momiji Line',
         R + 'touge_course_focus_10.png': 'Happogahara', R + 'touge_course_focus_11.png': 'Nagao', R + 'touge_course_focus_12.png': 'Akina (neige)',
         R + 'touge_course_focus_13.png': 'Sadamine', R + 'touge_course_focus_14.png': 'Tsuchisaka', R + 'touge_course_focus_15.png': 'Nanamagari',
         R + 'touge_course_focus_16.png': 'Tsubaki Line', R + 'touge_course_focus_17.png': 'Gunsai', R + 'touge_course_focus_18.png': 'Odawara',
         R + 'touge_course_focus_19.png': 'Aléatoire',
         C + '01.png': 'Réessayer', C + '02.png': 'Choix du tracé', C + '03.png': 'Choix du mode', C + '04.png': 'Terminer',
         C + '05.png': 'Rejouer', C + '06.png': 'Épisode suivant', C + '07.png': 'Course suivante', C + '08.png': 'Choix du VS',
         S + '01.png': 'Choix du mode', S + '02.png': 'Boutique & Personnalisation', S + '03.png': 'Réglages & Données'}
    for f, txt in T.items():
        o = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
        H, W = o.shape[:2]; ys, xs = np.where(o[..., 3] > 200)
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); bh = y1 - y0
        c = texte_couches(txt, 'gothique', 64, [((37, 37, 37), 6)], CHROME, 0.26)
        c = ombre(c, 2, 3, 3, (0, 0, 0), 0.55); c = c.crop(c.getbbox())
        k = bh / c.height; w = c.width * k
        larg = W - 2 * min(x0, 10) if f.startswith(M) or f.startswith(C) or f.startswith(S) else W - 6
        sx = min(1.0, larg / w)
        if sx < 0.6:   # trop long : on réduit aussi la hauteur plutôt que d'écraser les lettres
            k *= max(sx / 0.6, 0.5); w = c.width * k; sx = min(1.0, larg / w)
        c = c.resize((max(1, int(c.width * k * sx)), max(1, int(c.height * k))), Image.LANCZOS)
        img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        cx = (x0 + x1) // 2 if (f.startswith(M) or f.startswith(C) or f.startswith(S)) else None
        x = (cx - c.width // 2) if cx is not None else min(x0, W - c.width)
        x = max(0, min(W - c.width, x)); y = (y0 + y1) // 2 - c.height // 2
        img.alpha_composite(c, (int(x), int(max(0, y))))
        yield f, img


# chrome des menus, relevé sur les lettres d'origine (continue_mozi, select_mode_mozi, time_mozi) : presque blanc, léger creux gris
# au tiers, bas légèrement bleuté ; cerne gris très sombre (37). L'ancienne version (jusqu'au 14/12) était bien trop foncée.
CHROME = [(0, (248, 248, 248)), (0.15, (232, 232, 232)), (0.28, (208, 208, 208)), (0.4, (230, 230, 230)), (0.52, (200, 200, 200)), (0.62, (196, 200, 202)), (0.78, (217, 221, 223)), (0.92, (214, 219, 221)), (1, (185, 186, 188))]
OR_CHROME = [(0, (255, 252, 200)), (0.30, (250, 225, 110)), (0.47, (200, 150, 30)), (0.58, (245, 215, 90)), (0.78, (220, 180, 50)), (1, (170, 120, 20))]

def chrome_parts(parts, deg=CHROME, t=64):
    """Morceaux de texte argentés de tailles différentes, alignés en bas : [(texte, échelle)]."""
    cs = [texte_couches(x, 'gothique', int(t * k), [((37, 37, 37), max(3, int(6 * k)))], deg, 0.26) for x, k in parts]
    cs = [c.crop(c.getbbox()) for c in cs]
    H = max(c.height for c in cs); W = sum(c.width for c in cs) + 6 * (len(cs) - 1)
    out = Image.new('RGBA', (W + 4, H + 4), (0, 0, 0, 0)); x = 0
    for c in cs: out.alpha_composite(c, (x, H - c.height)); x += c.width + 6
    out = ombre(out, 2, 3, 3, (0, 0, 0), 0.55); return out.crop(out.getbbox())

def caser(img, c, x0, x1, y0, y1, centre=True, cmin=0.6):
    """Pose c dans la boîte (hauteur = celle de la boîte), en le resserrant au besoin."""
    bh = y1 - y0; k = bh / c.height; w = c.width * k; sx = min(1.0, (x1 - x0) / w)
    if sx < cmin: k *= max(sx / cmin, 0.5); w = c.width * k; sx = min(1.0, (x1 - x0) / w)
    c = c.resize((max(1, int(c.width * k * sx)), max(1, int(c.height * k))), Image.LANCZOS)
    x = (x0 + x1) // 2 - c.width // 2 if centre else x0
    img.alpha_composite(c, (int(max(0, x)), int(max(0, (y0 + y1) // 2 - c.height // 2))))

def mozi2():
    """Sélection histoire : chapitres, épisodes, arcs, étiquette « difficulté »."""
    P = 'Select__Story__select__Texture__'
    def lire(f): return np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
    CH = ['La veille', 'Défi', 'Choc', 'Assaut', 'Les forts', 'Duel décisif', 'Allumage', 'Les cracks', 'Alliance', 'Amour fou']
    for i, nom in enumerate(CH, 1):
        f = P + 'sel_chapter_mozi_%02d.png' % i; a = lire(f); H, W = a.shape[:2]
        ys, xs = np.where(a[..., 3] > 150); img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        caser(img, chrome_parts([('Chapitre %d' % i, 0.55), (nom, 1.0)]), xs.min(), W - 6, ys.min(), ys.max(), centre=False, cmin=0.75)
        yield f, img
    EP = [('1', 'La rencontre'), ('2', 'Livraison'), ('3', "Drift d'inertie"), ('4', "L'esprit rotatif"), ('5', 'La revanche')]
    for i, (n, nom) in enumerate(EP, 1):
        f = P + 'select_story_mozi_%02d.png' % i; a = lire(f); H, W = a.shape[:2]
        ys, xs = np.where(a[..., 3] > 150); img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        caser(img, chrome_parts([('Ép.' + n, 0.55), (nom, 1.0)]), 10, W - 10, ys.min(), ys.max())
        yield f, img
    ARC = ['Gunma', 'Project D', 'MF Ghost', 'Tohou Project']
    for i, nom in enumerate(ARC, 1):
        f = P + 'select_storytype_mozi_%02d.png' % i; a = lire(f); H, W = a.shape[:2]
        ys, xs = np.where(a[..., 3] > 150); img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        caser(img, chrome_parts([('Arc', 0.55), (nom, 1.0)]), 10, W - 10, ys.min(), ys.max())
        yield f, img
    for i in range(1, 11):
        f = P + 'sel_difficulty_mozi_%02d.png' % i; a = lire(f); H, W = a.shape[:2]
        m = a[..., 3] > 30; cols = np.where(m[:70].any(0))[0]   # le chiffre : colonnes occupées dans le haut de l'image
        xn = cols.min()
        a[:, :max(0, xn - 4)] = 0; a[78:, :xn + 6] = np.where(m[78:, :xn + 6, None] & (np.arange(xn + 6)[None, :, None] < xn - 2), 0, a[78:, :xn + 6])
        img = Image.fromarray(a)
        caser(img, chrome_parts([('Difficulté', 1.0)], OR_CHROME if i == 10 else CHROME), 8, xn - 2, 84, 113, centre=False)
        yield f, img


def ligne_plate(parts, h, police='gothique_b', contour=None, halo=None):
    """Ligne de texte plate : [(texte, couleur)], hauteur de lettres h ; contour (couleur, ép.) ou halo (couleur, rayon, force)."""
    from PIL import ImageFont, ImageDraw
    from uitexte import POLICES
    t = int(h * 1.25)
    f = ImageFont.truetype(POLICES.get(police, police), t)
    txt = ''.join(x for x, _ in parts); l, tp, r, b = f.getbbox(txt)
    k = h / max(1, (f.getbbox('H')[3] - f.getbbox('H')[1]))   # h = hauteur des capitales
    f = ImageFont.truetype(POLICES.get(police, police), max(6, int(t * k)))
    e = contour[1] if contour else 0; pad = 4 + e + (halo[1] * 2 if halo else 0)
    l, tp, r, b = f.getbbox(txt, stroke_width=e)
    W, H = r - l + 2 * pad, b - tp + 2 * pad
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = pad - l
    for x_, c in parts:
        if contour: d.text((x, pad - tp), x_, font=f, fill=c + (255,), stroke_width=e, stroke_fill=contour[0] + (255,))
        else: d.text((x, pad - tp), x_, font=f, fill=c + (255,))
        x += f.getlength(x_)
    if halo:
        a = np.array(im)[..., 3]; g = cv2.GaussianBlur(cv2.dilate(a, np.ones((3, 3), np.uint8)), (0, 0), halo[1]).astype(float) * halo[2]
        sh = np.zeros((H, W, 4), np.uint8); sh[..., :3] = halo[0]; sh[..., 3] = np.clip(g, 0, 255)
        out = Image.fromarray(sh); out.alpha_composite(im); im = out
    return im.crop(im.getbbox())

def demarrage():
    """Écran de démarrage : réglage du volant, « appuie sur START », « insère des pièces ». Seule la ligne japonaise change."""
    def lire(f): return np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
    JA = (254, 212, 0); GR = (40, 40, 38); ROUGE = (248, 0, 0); BL = (226, 226, 226); ORA = (224, 140, 0)
    def remplacer(f, y0, y1, parts, centre, contour=None, halo=None, x_g=None, eff=None, cap=20):
        a = lire(f); H, W = a.shape[:2]
        z = a[y0:y1]; ys, xs = np.where(z[..., 3] > 40); xa, xb = xs.min(), xs.max()
        a[max(0, y0 - 2):y1 + 1] = 0; img = Image.fromarray(a)
        c = ligne_plate(parts, cap, contour=contour, halo=halo)
        if eff:   # version « lueur » : le même texte, orange et légèrement flouté
            al = np.array(c)[..., 3]; g = cv2.GaussianBlur(al, (0, 0), eff).astype(float) * 1.25
            o = np.zeros(al.shape + (4,), np.uint8); o[..., :3] = ORA; o[..., 3] = np.clip(g, 0, 255); c = Image.fromarray(o)
        if c.width > W - 10: c = c.resize((W - 10, c.height), Image.LANCZOS)
        x = ((xa + xb) // 2 - c.width // 2) if centre else xa
        img.alpha_composite(c, (int(max(0, min(W - c.width, x))), int((y0 + y1) // 2 - c.height // 2)))
        return img
    P = 'Common__PressStart__Texture__T_Com_PressSuggest'
    yield P + '1.png', remplacer(P + '1.png', 11, 39, [('Appuie sur START', JA)], True, contour=(GR, 2), cap=19)
    yield P + '1eff.png', remplacer(P + '1eff.png', 11, 39, [('Appuie sur START', JA)], True, contour=(GR, 2), eff=1.3, cap=19)
    yield P + '2.png', remplacer(P + '2.png', 12, 39, [('Insère des pièces', JA)], True, contour=(GR, 2), cap=19)
    yield P + '2eff.png', remplacer(P + '2eff.png', 12, 39, [('Insère des pièces', JA)], True, contour=(GR, 2), eff=1.3, cap=19)
    yield P + '3.png', remplacer(P + '3.png', 11, 39, [('Insère des pièces', JA)], True, contour=(GR, 2), cap=19)
    yield P + '3eff.png', remplacer(P + '3eff.png', 11, 39, [('Insère des pièces', JA)], True, contour=(GR, 2), eff=1.3, cap=19)
    S = 'Boot__Steer__Texture__T_steer_mes_0'
    yield S + '1.png', remplacer(S + '1.png', 21, 58, [('【IMPORTANT】', ROUGE), ('Centre le volant, puis appuie sur START.', (254, 210, 0))], False, halo=((0, 0, 0), 2, 1.3), cap=27)
    yield S + '2.png', remplacer(S + '2.png', 13, 37, [('Ne touche pas au volant, au frein ni à l\'accélérateur !', (254, 210, 0))], False, halo=((0, 0, 0), 2, 1.3), cap=19)
    yield S + '3.png', remplacer(S + '3.png', 12, 37, [('Réglage terminé. Tu peux le refaire dans STEERING ADJUSTMENTS du mode test.', BL)], False, halo=((0, 0, 0), 2, 1.3), cap=19)


def boite_vitesse():
    """Choix de la boîte : AT (オートマチック) et MT avancée (アドバンスド / ミッション + bulle), d'après la version anglaise pour la bulle."""
    BL = [(0, (255, 255, 255)), (0.55, (238, 238, 240)), (1, (200, 202, 206))]
    def mot(txt, t):
        c = texte_couches(txt, 'gothique', t, [((20, 24, 40), 6)], BL, 0.12)
        return ombre(c, 2, 3, 2, (0, 0, 0), 0.5)
    def effacer(a, boites):
        mk = np.zeros(a.shape[:2], np.uint8)
        for x0, y0, x1, y1 in boites:
            z = a[y0:y1, x0:x1, :3].astype(int); clair = (z.mean(2) > 150) & (z.std(2) < 20)
            mk[y0:y1, x0:x1] = cv2.dilate(clair.astype(np.uint8), np.ones((9, 9), np.uint8))
        lama_ia(a, mk)
    f = 'Select__TransMission__Texture__T_Sel_TransMission_Base_00.png'
    a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA')); al = a[..., 3].copy()
    effacer(a, [(132, 226, 396, 270)]); a[..., 3] = al; img = Image.fromarray(a)
    caser(img, mot('Automatique', 60), 120, 412, 229, 267)
    yield f, img
    f = 'Select__TransMission__Texture__T_Sel_TransMission_Base_01.png'
    a = np.array(Image.open(os.path.join(ICI, 'en', f)).convert('RGBA')); al = a[..., 3].copy()
    effacer(a, [(52, 118, 272, 154), (70, 232, 294, 288)]); a[..., 3] = al
    # bulle : texte anglais noir -> jaune uni
    for y in range(300, 372):
        r = a[y, :, :3].astype(int); j = np.where((r[:, 0] > 200) & (r[:, 1] > 170) & (r[:, 2] < 90))[0]
        j = j[(j > 20) & (j < 470)]
        if len(j) > 40: a[y, j.min():j.max() + 1, :3] = (255, 228, 0)
    img = Image.fromarray(a)
    caser(img, mot('Boîte', 46), 54, 272, 118, 153, centre=False)
    caser(img, mot('avancée', 52), 66, 300, 238, 282, centre=False)
    from PIL import ImageDraw
    for i, l in enumerate(['Passe en AT avec', 'le levier au centre !']):
        c = ligne_plate([(l, (10, 10, 10))], 18, police='gothique_b')
        e = int(0.2 * c.height) + 2; g = Image.new('RGBA', (c.width + e, c.height), (0, 0, 0, 0)); g.alpha_composite(c, (e, 0))
        c = g.transform(g.size, Image.AFFINE, (1, 0.2, 0, 0, 1, 0), Image.BICUBIC); c = c.crop(c.getbbox())
        caser(img, c, 70 - i * 8, 428 - i * 8, 311 + i * 25, 333 + i * 25)
    yield f, img


def types_trace():
    """Icônes de type de tracé (DH/HC/AR/TECH/VIT) et leurs légendes, badges « Conseillé » / « Durée limitée »."""
    from PIL import ImageDraw
    def lire(f): return np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
    def etiquette_icone(a, x0, y0, x1, y1, txt):
        w, h = x1 - x0, y1 - y0
        bx0, bx1, by0, by1 = x0 + int(0.1 * w), x1 - int(0.1 * w), y0 + int(0.04 * h), y0 + int(0.38 * h)
        z = a[y0 + int(0.5 * h):y1 - int(0.1 * h), x0 + int(0.1 * w):x1 - int(0.1 * w), :3].reshape(-1, 3).astype(int)
        lum = z.mean(1); fond = np.median(z[lum > np.percentile(lum, 40)], 0).astype(np.uint8)
        bande = a[by0:by1, bx0:bx1, :3].reshape(-1, 3).astype(int)
        d = np.abs(bande - fond.astype(int)).sum(1); enc = bande[d > 120]
        clair = enc.mean(1) > 150 if len(enc) else np.array([False])
        coul = (250, 250, 250) if clair.mean() > 0.5 else (35, 35, 30)
        a[by0:by1, bx0:bx1, :3] = fond
        img = Image.fromarray(a)
        c = texte_couches(txt, 'gothique_b', 60, [], [(0, coul), (1, coul)], 0.0); c = c.crop(c.getbbox())
        caser(img, c, bx0 + int(0.04 * w), bx1 - int(0.04 * w), y0 + int(0.1 * h), y0 + int(0.31 * h), cmin=0.5)
        return np.array(img)
    def legende(a, y0, y1, txt):
        a[y0:y1 + 1] = 0; img = Image.fromarray(a); W = a.shape[1]
        c = texte_couches(txt, 'gothique', 60, [((0, 0, 0), 9)], [(0, (255, 255, 255)), (1, (236, 236, 236))], 0.15)
        c = c.crop(c.getbbox()); caser(img, c, 6, W - 6, y0 - 1, y1 + 1, cmin=0.6)
        return np.array(img)
    P = 'Select__CarShop__MakerInfo__Texture__maker_logo_'
    LEG = {'11': (None, 'Pour les descentes'), '12': (None, 'Pour sens gauche/droit et aller/retour'), '13': (None, 'Pour les montées'),
           '14': ('TECH', 'Pour les tracés techniques'), '15': ('VIT', 'Pour les tracés rapides')}
    for n, (lab, leg) in LEG.items():
        f = P + n + '.png'; a = lire(f)
        if lab: a = etiquette_icone(a, 225, 42, 327, 146, lab)
        yield f, Image.fromarray(legende(a, 150, 182, leg))
    f = 'Select__Course__Texture__icon__car_logo_01_15.png'; a = lire(f)
    a = etiquette_icone(a, 128, 2, 200, 75, 'TECH'); yield f, Image.fromarray(legende(a, 76, 99, 'Pour les tracés techniques'))
    for f, lab in [('Select__Course__Texture__icon__course_sel_icon_07.png', 'TECH'), ('Select__Course__Texture__icon__course_sel_icon_06.png', 'VIT')]:
        yield f, Image.fromarray(etiquette_icone(lire(f), 0, 0, 80, 80, lab))
    # « おすすめ » argenté avec étincelle
    f = P + '16.png'; a = lire(f); H, W = a.shape[:2]; img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c = texte_trame('Conseillé', 110, it=0.0, haut=(255, 255, 255), bas=(70, 70, 74), pas=7)
    caser(img, c.crop(c.getbbox()), 96, 452, 58, 160)
    st = np.zeros((H, W), np.float32); cx, cy = 446, 58
    for dx, dy, L in [(1, 0, 26), (0, 1, 26), (0.7, 0.7, 10), (0.7, -0.7, 10)]:
        for t in np.linspace(-L, L, 4 * L):
            x, y = int(cx + dx * t), int(cy + dy * t)
            if 0 <= x < W and 0 <= y < H: st[y, x] = max(st[y, x], 1 - abs(t) / L)
    st = cv2.GaussianBlur(st, (0, 0), 1.2) * 1.8 + cv2.GaussianBlur(st, (0, 0), 5) * 2.5
    e = np.zeros((H, W, 4), np.uint8); e[..., :3] = 255; e[..., 3] = np.clip(st * 255, 0, 255)
    img.alpha_composite(Image.fromarray(e)); yield f, img
    # pastilles jaunes
    for f, txt in [('Common__ComParts__Texture__icon_type_01.png', 'Conseillé'), ('Common__ComParts__Texture__icon_type_02.png', 'Durée limitée')]:
        a = lire(f); H, W = a.shape[:2]
        xa, xb = 25, W - 26
        for y in range(H):
            ca, cb = a[y, xa, :3].astype(float), a[y, xb, :3].astype(float)
            if ca[0] > 200 and ca[1] > 150 and cb[0] > 200 and cb[1] > 150:
                t = np.linspace(0, 1, xb - xa + 1)[:, None]; a[y, xa:xb + 1, :3] = (ca * (1 - t) + cb * t).astype(np.uint8); a[y, xa:xb + 1, 3] = 255
        # le texte d'origine est « découpé » : rouge semi-transparent (alpha ~120)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        c = texte_couches(txt, 'gothique', 60, [], [(0, (255, 255, 255)), (1, (255, 255, 255))], 0.0)
        caser(lay, c.crop(c.getbbox()), 26, W - 26, 13, 33, cmin=0.55)
        k = np.array(lay)[..., 3:4].astype(float) / 255
        cible = np.zeros_like(a, dtype=float); cible[..., 0] = 255; cible[..., 1] = 22; cible[..., 3] = 175
        a = (a * (1 - k) + cible * k).astype(np.uint8); img = Image.fromarray(a)
        yield f, img


def etiquettes_course():
    """Petites étiquettes en course : Fantôme, Trajectoire (guide), Record perso, Global."""
    BL = [(0, (255, 255, 255)), (1, (225, 225, 225))]
    def boite(f):
        a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA')); ys, xs = np.where(a[..., 3] > 150)
        return a.shape[1], a.shape[0], xs.min(), xs.max(), ys.min(), ys.max()
    for f, txt in [('Race__Guide__Texture__T_Race_Guide_Text_Ghost.png', 'Fantôme'), ('Race__Guide__Texture__T_Race_Guide_Text_LIneGuide.png', 'Trajectoire')]:
        W, H, x0, x1, y0, y1 = boite(f); img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        c = texte_couches(txt, 'gothique', 60, [], BL, 0.2); c = ombre(c, 2, 2, 3, (0, 0, 0), 0.85)
        caser(img, c.crop(c.getbbox()), 3, W - 3, y0 - 1, y1 + 2, cmin=0.55); yield f, img
    for f, txt in [('Race__Texture__T_Race_SelfBestCap.png', 'Record perso'), ('Race__Texture__T_Race_OnBestCap.png', 'Global')]:
        W, H, x0, x1, y0, y1 = boite(f); img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        c = texte_couches(txt, 'gothique', 60, [((0, 0, 0), 13)], BL, 0.2); c = ombre(c, 5, 5, 1, (0, 0, 0), 0.95)
        caser(img, c.crop(c.getbbox()), 0, W, 0, H, centre=False, cmin=0.5); yield f, img


def pub_aime():
    """Pub Aime de l'écran Continue (joueur invité)."""
    f = 'Select__Continue__PlayStamp__Texture__playstamp_window_guest.png'
    a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA')); al = a[..., 3].copy()
    rgb = a[..., :3].astype(int); lum = rgb.mean(2); sat = rgb.max(2) - rgb.min(2)
    mk = np.zeros(a.shape[:2], np.uint8)
    def zone(x0, y0, x1, y1, m, d):
        mk[y0:y1, x0:x1] |= cv2.dilate(m[y0:y1, x0:x1].astype(np.uint8), np.ones((d, d), np.uint8))
    chaud = (rgb[..., 0] > 180) & (rgb[..., 1] > 60) & (rgb[..., 2] < 140)
    zone(470, 128, 1235, 224, chaud | ((lum > 215) & (rgb[..., 2] < rgb[..., 0] + 10)), 13)    # もっと楽しくなる！

    txt = (lum > 225) & (sat < 40) | (lum < 95)
    zone(30, 300, 490, 435, txt, 7); zone(790, 290, 1250, 390, txt, 7)                          # légendes
    zone(260, 625, 1020, 692, lum > 150, 7)                                                     # lignes du bas
    a0 = a.copy(); lama_ia(a, mk); a[..., 3] = al
    a[98:130, 500:636] = a0[98:130, 500:636]   # logo THE ARCADE intact
    a[46:118, 344:418] = a0[120:192, 344:418]; a[44:112, 629:698] = a0[44:112, 704:773]   # で / が : trame sombre unie recopiée
    img = Image.fromarray(a)
    BL = [(0, (255, 255, 255)), (1, (248, 248, 248))]
    poser_txt(img, simple('+', 52, cerne=(20, 20, 30)), 378, 86)
    t = texte_couches('Encore plus de fun !', 'gothique', 92, [((8, 10, 40), 16), ((255, 255, 255), 10)],
                      [(0, (255, 252, 215)), (0.2, (255, 238, 120)), (0.45, (255, 210, 25)), (0.7, (255, 150, 45)), (0.88, (255, 105, 70)), (1, (255, 80, 125))], 0.18)
    t = ombre(t, 3, 4, 3, (0, 0, 0), 0.6); caser(img, t.crop(t.getbbox()), 470, 1235, 122, 222, cmin=0.7)
    def legende(l1, l2, x, y, ang):
        CO = [((255, 255, 255), 10), ((5, 5, 10), 6)]
        c1 = texte_couches(l1, 'gothique', 40, CO, BL, 0.0); c2 = texte_couches(l2, 'gothique', 40, CO, BL, 0.0)
        c1, c2 = c1.crop(c1.getbbox()), c2.crop(c2.getbbox())
        W = max(c1.width, c2.width); b = Image.new('RGBA', (W, c1.height + c2.height - 4), (0, 0, 0, 0))
        b.alpha_composite(c1, ((W - c1.width) // 2, 0)); b.alpha_composite(c2, ((W - c2.width) // 2, c1.height - 4))
        b = ombre(b, 3, 3, 2, (0, 0, 0), 0.5)
        if b.width > 440: b = b.resize((440, int(b.height * 440 / b.width)), Image.LANCZOS)
        poser_txt(img, b, x, y, 'c', ang)
    legende('Personnalise', 'ta propre voiture !', 258, 368, 8)
    legende('Utilise un avatar', 'unique en son genre !', 1020, 340, 8)
    for i, l in enumerate(["La carte Aime s'achète au distributeur de cartes du magasin.",
                           "※ Pour toute question, adresse-toi au personnel du magasin."]):
        c = texte_couches(l, 'gothique', 24, [((20, 20, 10), 3)], [(0, (255, 238, 110)), (1, (250, 222, 60))], 0.0); c = ombre(c, 1, 2, 2, (0, 0, 0), 0.5)
        poser_txt(img, c.crop(c.getbbox()), 640, 643 + i * 30, 'c', 0, 770)
    yield f, img


def evaluation():
    """Bulles de Bunta en course (トリハダ立つ! / イケてるぜ / ジョーダンだろ‥) et « 相手との距離 » au-dessus de l'écart."""
    def lire(f): return np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
    def halo(c, coul, r, force):
        al = np.array(c)[..., 3]; p = 2 * r + 2
        al = np.pad(al, p); g = cv2.GaussianBlur(cv2.dilate(al, np.ones((3, 3), np.uint8)), (0, 0), r).astype(float) * force
        sh = np.zeros(al.shape + (4,), np.uint8); sh[..., :3] = coul; sh[..., 3] = np.clip(g, 0, 255)
        out = Image.fromarray(sh); out.alpha_composite(c, (p, p)); return out.crop(out.getbbox())
    B = 'Race__BuntaChallenge__Texture__race_bunta_accomp_'
    # 0 : bulle argentée hérissée, lettres noires mincho penchées avec halo blanc
    f = B + '0.png'; a = lire(f); al = a[..., 3].copy()
    z = a[..., :3].astype(int); mk = np.zeros(a.shape[:2], np.uint8)
    mk[22:66, 30:220] = (z[22:66, 30:220].max(-1) < 120)
    mk = cv2.dilate(mk, np.ones((9, 9), np.uint8)); lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a)
    c = texte_couches("J'ai des frissons !", 'serif_gi', 60, [], [(0, (30, 34, 36)), (1, (8, 10, 12))], 0.05)
    c = halo(c, (255, 255, 255), 2, 2.2)
    caser(img, c, 36, 212, 24, 62, cmin=0.62); yield f, img
    # 1 et 2 : bulles noires cernées de couleur, lettres de la couleur du cerne
    for n, txt, deg, box in [('1', "T'assures !", [(0, (255, 255, 120)), (0.5, (255, 240, 0)), (1, (225, 205, 0))], (40, 172, 20, 50)),
                             ('2', 'Tu rigoles..', [(0, (255, 40, 30)), (1, (225, 0, 0))], (22, 156, 16, 42))]:
        f = B + n + '.png'; a = lire(f)
        x0, x1, y0, y1 = box; z = a[y0:y1, x0:x1]
        z[..., :3][z[..., :3].max(-1) > 0] = 0; img = Image.fromarray(a)
        c = texte_couches(txt, 'serif_gi', 60, [], deg, 0.05)
        caser(img, c, x0 + 2, x1 - 2, y0 + 3, y1 - 3, cmin=0.7); yield f, img
    # « Écart avec l'adversaire » sur le bandeau dégradé (lettres blanches à reflet gris, mincho penché)
    D = 'Race__AdvDistance__Texture__race_adv_'
    for n, dy in [('behind', 0), ('lead', 0), ('unknown', -4)]:
        f = D + n + '.png'; a = lire(f)
        effacer_bandeau(a, (198, 6 + dy, 342, 31 + dy))
        img = Image.fromarray(a)
        DEG = [(0, (255, 255, 255)), (0.5, (236, 238, 238)), (1, (168, 176, 176))]
        g = texte_couches('Écart', 'serif_gi', 60, [], DEG, 0.05); p = texte_couches("avec l'adversaire", 'serif_gi', 42, [], DEG, 0.05)
        k = (p.height - 2) / g.height
        W_ = g.width + p.width + 12; H_ = g.height
        t = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); t.alpha_composite(g, (0, 0)); t.alpha_composite(p, (g.width + 12, H_ - p.height - 2))
        t = ombre(t, 1, 2, 2, (0, 0, 0), 0.7)
        caser(img, t, 202, 374, 6 + dy, 31 + dy, centre=False, cmin=0.7); yield f, img


def texte_base(txt, police, cap, couches, degrade, italique=0.0):
    """Comme texte_couches, mais à taille fixe (hauteur des capitales = cap) et sans recadrage vertical :
    renvoie (image, y de la ligne de base) pour aligner plusieurs textes sur la même ligne de base."""
    from PIL import ImageFont, ImageDraw
    from uitexte import POLICES
    p = POLICES.get(police, police); f = ImageFont.truetype(p, 100)
    hc = f.getbbox('H', anchor='ls'); t = max(6, int(round(100 * cap / (hc[3] - hc[1]))))
    f = ImageFont.truetype(p, t)
    emax = max(e for _, e in couches) if couches else 0
    asc, desc = f.getmetrics(); pad = emax + 4
    l, _, r, _ = f.getbbox(txt, anchor='ls', stroke_width=emax)
    W = r - l + 2 * pad + int(abs(italique) * (asc + desc)); H = asc + desc + 2 * pad; ox, oy = pad - l, pad + asc
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for coul, e in couches:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((ox, oy), txt, font=f, anchor='ls', fill=coul + (255,), stroke_width=e, stroke_fill=coul + (255,))
        out.alpha_composite(lay)
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text((ox, oy), txt, font=f, anchor='ls', fill=255)
    y0, y1 = oy - cap, oy
    g = np.zeros((H, W, 4), np.uint8); g[..., 3] = 255
    pos = [q for q, _ in degrade]; cols = np.array([c for _, c in degrade], np.float32)
    for y in range(H):
        k = min(1, max(0, (y - y0) / max(1, y1 - y0)))
        g[y, :, :3] = [np.interp(k, pos, cols[:, i]) for i in range(3)]
    if couches: out.paste(Image.fromarray(g), (0, 0), m)
    else: g[..., 3] = np.array(m); out = Image.fromarray(g)
    if italique:
        out = out.transform((W, H), Image.AFFINE, (1, italique, -italique * oy, 0, 1, 0), Image.BICUBIC)
    bb = out.getbbox(); out = out.crop((bb[0], 0, bb[2], H))
    return out, oy

def poser_base(img, c, by, x, wmax, ancre='g', cmin=0.6):
    """Pose une ligne rendue par texte_base : ligne de base en by ; resserrée (puis réduite) si plus large que wmax."""
    im, oy = c
    if im.width > wmax:
        sx = wmax / im.width
        if sx >= cmin: im = im.resize((wmax, im.height), Image.LANCZOS)
        else:
            k = sx / cmin; im = im.resize((wmax, max(1, int(im.height * k))), Image.LANCZOS); oy = int(oy * k)
    xx = x if ancre == 'g' else (x - im.width // 2 if ancre == 'c' else x - im.width)
    img.alpha_composite(im, (int(max(0, xx)), int(by - oy)))

# --- noms en liste (compteurs, fonds de menu, préparations) ---------------------------------
BLANC_NOM = [(0, (255, 255, 255)), (0.6, (246, 246, 246)), (1, (205, 207, 210))]

def lire_in(f): return np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))

def boite_alpha(a, seuil=100):
    ys, xs = np.where(a[..., 3] > seuil); return xs.min(), xs.max(), ys.min(), ys.max()

def nom_liste(f, txt, deg=BLANC_NOM, cerne=(34, 34, 38), ep=4, cap=22, base=None, centre=False, cmin=0.6, it=0.0, police='gothique', parts=None, serre=1.0):
    """Nom blanc cerné de gris foncé + ombre douce, taille fixe pour toute la liste, ligne de base commune."""
    a = lire_in(f); H, W = a.shape[:2]; x0, x1, y0, y1 = boite_alpha(a)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    parts = parts or [(txt, 1.0)]
    cs = [texte_base(x, police, cap * k, [(cerne, ep)], deg, it) for x, k in parts]
    oy = max(o for _, o in cs); Hh = max(oy + (c.height - o) for c, o in cs)
    Ww = sum(c.width for c, _ in cs) + 2 * (len(cs) - 1)
    lig = Image.new('RGBA', (Ww, Hh), (0, 0, 0, 0)); x = 0
    for c, o in cs: lig.alpha_composite(c, (x, oy - o)); x += c.width + 2
    if serre != 1.0: lig = lig.resize((int(lig.width * serre), lig.height), Image.LANCZOS)
    sh = ombre(lig, 2, 3, 3, (0, 0, 0), 0.6); d = 3 + 2   # ombre() décale le texte de r+2
    by = base if base is not None else y1 - 6
    if centre: poser_base(img, (sh, oy + d), by, W // 2, W - 8, 'c', cmin)
    else: poser_base(img, (sh, oy + d), by, max(0, x0 - 5), W - x0 - 6, 'g', cmin)
    return img

def noms_compteurs():
    """Noms des compteurs (personnalisation du compteur) + « Déjà sélectionné »."""
    P = 'Select__MeterCustomize__Texture__meter_name_text_%02d.png'
    N = {0: 'Par défaut', 1: 'Infinity', 2: 'Formula', 3: 'Future', 4: 'Double Ace Cross', 5: 'Extreme', 7: 'Classique', 9: 'Single',
         11: 'Prius', 12: 'Infinity (rouge)', 13: 'Infinity (or)', 14: 'Future (aqua)', 16: 'Compteur collab MFG', 17: 'Basique (orange)',
         18: 'Basique (rose)', 19: 'Double Ace Cross (blanc royal)', 20: 'Double Ace Cross (bleu océan)', 21: 'Double Ace Cross (violet)',
         22: 'Formula (rose)', 23: 'Formula (vert)', 24: 'Formula (bleu)', 25: 'Single (violet)', 26: 'Single (or)', 27: 'Single (eau)',
         29: 'Cyber (rouge)', 30: 'DAC (vert)', 31: 'Stuttgart', 33: 'ID32 (design 3)', 34: 'Future (Zero)', 35: 'Infinity (THE ARCADE)',
         36: 'Cyber (Zero2)', 37: 'Infinity (DZero)', 38: 'Métallique', 39: 'Sirius', 41: 'DAC (bleu)', 42: 'DAC (blanc)',
         44: 'Stuttgart (rouge)', 45: 'Stuttgart (blanc)', 46: 'Racing (rose)', 47: 'Racing (orange)', 48: 'Racing (vert)',
         49: 'Spécial (Reimu Hakurei)', 50: 'Spécial (Marisa Kirisame)', 51: 'Spécial (Aya Shameimaru)', 52: 'DAC (argent)',
         54: 'Spécial (Lifeguard)', 55: 'Spécial (MF Ghost)', 58: 'Double Ace', 60: 'Spécial (Sakuya Izayoi)',
         61: 'Spécial (Remilia Scarlet)', 62: 'Spécial (Flandre Scarlet)'}
    for n, txt in N.items():
        f = P % n; yield f, nom_liste(f, txt)
    # « すでに設定されています » : lettres rouges à dégradé, liseré blanc, cerne sombre
    f = 'Select__MeterCustomize__Texture__meter_set_text.png'; a = lire_in(f); H, W = a.shape[:2]
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); x0, x1, y0, y1 = boite_alpha(a)
    c = texte_couches('Déjà équipé', 'gothique', 60, [((150, 20, 0), 6)],
                      [(0, (255, 255, 90)), (0.5, (255, 215, 20)), (1, (255, 150, 0))], 0.0)   # jaune -> orangé, cerne rouge (relevé)
    c = ombre(c, 2, 3, 2, (0, 0, 0), 0.5); caser(img, c.crop(c.getbbox()), x0, x1, y0, y1 + 2); yield f, img

def noms_fonds_menu():
    """Personnalisation du fond de menu : noms des lieux (liste) et grands titres de panneau (chrome penché)."""
    P = 'Select__MenuBGCustomize__Texture__ItemParts__T_MenuCustom_ItemNameText_%02d.png'
    N = {0: [("Aire d'autoroute", 1.0)], 1: [("Aire d'autoroute", 1.0), ('(automne / nuit)', 0.8)],
         2: [('Devant le Tofu Fujiwara', 1.0), ('(été / nuit)', 0.8)], 3: [('Devant le magasin de tofu Fujiwara', 1.0)],
         5: [('Aire de Tatsumi', 1.0), ('(nuit)', 0.8)], 6: [('Devant la supérette', 1.0)],
         7: [('Parking du Daikanzan', 1.0), ('(version MF Ghost)', 0.8)],
         8: [('Garage', 1.0), ('(Initial D8)', 0.8)], 9: [('Garage', 1.0), ('(Initial D7)', 0.8)],
         10: [('Garage', 1.0), ('(Initial D5)', 0.8)], 11: [('Garage', 1.0), ('(Initial D3)', 0.8)]}
    for n, parts in N.items():
        f = P % n; yield f, nom_liste(f, None, parts=parts)
    Q = 'Select__MenuBGCustomize__Texture__ItemParts__T_MenuCustom_PanelItemName_%02d.png'
    for n, parts in {4: [('Aire de Tatsumi', 1.0), ('(jour)', 0.7)], 5: [('Aire de Tatsumi', 1.0), ('(nuit)', 0.7)],
                     6: [('Devant la supérette', 0.9)], 11: [('Garage', 1.0), ('(Initial D3)', 0.7)]}.items():
        f = Q % n; a = lire_in(f); H, W = a.shape[:2]; x0, x1, y0, y1 = boite_alpha(a)
        img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        caser(img, chrome_parts(parts, CHROME, 64), 4, W - 4, y0, y1 + 2, cmin=0.5); yield f, img

def carte_blanche(f, lignes, cap=21, police='gothique'):
    """Carte blanche à lignes de texte noir centrées (infos de préparation) : on repeint en blanc, puis on réécrit."""
    a = lire_in(f); H, W = a.shape[:2]
    noir = (a[..., :3].max(-1) < 200); rows = np.where(noir.any(1))[0]
    # bandes de lignes d'origine
    bandes = []; y = rows[0]; d = rows[0]
    for r in rows[1:]:
        if r > y + 6: bandes.append((d, y)); d = r
        y = r
    bandes.append((d, y))
    a[..., :3][cv2.dilate(noir.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = 255
    img = Image.fromarray(a)
    if len(lignes) != len(bandes): bandes = [bandes[0], bandes[-1]] if len(lignes) == 2 else bandes
    for (y0, y1), l in zip(bandes, lignes):
        poser_base(img, texte_base(l, police, cap, [], [(0, (10, 10, 10)), (1, (10, 10, 10))]), (y0 + y1) // 2 + cap // 2, W // 2, W - 16, 'c', 0.7)
    return img

GRIS_BLEU = [(0, (250, 252, 255)), (0.45, (228, 232, 238)), (0.55, (196, 204, 214)), (1, (150, 160, 175))]

def preparation():
    """Préparations : noms des styles de préparation, cartes Lv15, icône Todo Shokai, « EXP préparation »."""
    P = 'Select__Tuning__TuningStyle__Texture__TuningStyleName__tuning_style_text%02d.png'
    N = {1: 'Swap moteur de course', 2: 'Kit turbo', 3: 'Kit compresseur', 5: 'Atmo gros cubage', 6: 'Prépa course Todo Shokai',
         7: 'Gros turbo', 9: 'Petit turbo', 10: 'Turbo abradable', 11: 'Anti-lag de rallye', 18: 'Swap moteur V12', 22: 'Kit biturbo',
         24: 'Gros turbo + moteur refait', 26: 'Voitures complètes (polyvalentes)', 28: 'Monoturbo refroidi par air', 30: 'Kit turbo rotatif'}
    for n, txt in N.items():
        f = P % n; yield f, nom_liste(f, txt, deg=GRIS_BLEU, cerne=(30, 32, 36), ep=4, cap=25, centre=True, cmin=0.7, serre=0.8)
    C = 'Select__Tuning__Tuning_info__Texture__tuning_parts_%03d.png'
    for i, n in enumerate(range(55, 66), 1):
        f = C % n; yield f, carte_blanche(f, ['Lv15', 'Prépa spéciale %d' % i])
    for n, l in [(75, ['Swap moteur', 'V12']), (76, ['Turbo rotatif', 'Prépa FEED Maoh']), (77, ['Maoh', 'Prépa turbo']),
                 (78, ['Maoh', 'Prépa méca atmo']), (83, ['Descente', 'SPECIAL']), (84, ['Polyvalent', 'SPECIAL']), (85, ['Montée', 'SPECIAL'])]:
        f = C % n; yield f, carte_blanche(f, l)
    f = 'Select__Mode__Reward__Texture__tuning_exp_icon.png'; yield f, carte_blanche(f, ['EXP de', 'préparation'], cap=19)
    # pictogramme de pièces + « 東堂商会 » en noir
    f = 'Select__Tuning__TuningStyle__Texture__tuning_style_icon06.png'; a = lire_in(f); H, W = a.shape[:2]
    a[176:, :] = 0; img = Image.fromarray(a)
    for i, l in enumerate(['Todo', 'Shokai']):
        poser_base(img, texte_base(l, 'gothique', 29, [], [(0, (0, 0, 0)), (1, (0, 0, 0))]), 210 + i * 36, W // 2, W - 20, 'c', 0.7)
    yield f, img

def masque_sombre(a, box=None, ecart=45, k=31, dil=5):
    """Lettres plus sombres que leur fond local (fond lissé par un filtre médian large)."""
    rgb = np.ascontiguousarray(a[..., :3]); lum = rgb.astype(int).mean(-1)
    med = cv2.medianBlur(rgb, k).astype(int).mean(-1)
    d = med - lum; m = (d > ecart) & (a[..., 3] > 150)
    if box: z = np.zeros_like(m); x0, y0, x1, y1 = box; z[y0:y1, x0:x1] = m[y0:y1, x0:x1]; m = z
    return m, d

def pastille_lama(f, lignes, it=0.0, box=None, ecart=45, police='gothique', cmin=0.55, interligne=0.0, coul=None, cerne=None, marge=8):
    """Pastille : lettres sombres effacées au LaMa (le fond lumineux/dégradé est reconstruit), puis nouveau texte
    de la même couleur, posé dans la boîte des lettres d'origine."""
    a = lire_in(f); al = a[..., 3].copy(); G = a[..., 1].astype(int)
    clair = (G > 205) & (al > 200)
    ys, xs = np.where(clair); cx0, cx1, cy0, cy1 = xs.min(), xs.max(), ys.min(), ys.max()
    if box: cx0, cy0, cx1, cy1 = box
    m = np.zeros(G.shape, bool); zone = (slice(cy0 + 2, cy1 - 1), slice(cx0 + 3, cx1 - 2))
    m[zone] = (G[zone] < 175)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)
    # boîte des lettres : composantes qui ne touchent pas le bord de la zone (pas le cerne de la pastille)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8))
    ok = [i for i in range(1, n) if st[i, 0] > cx0 + 4 and st[i, 0] + st[i, 2] < cx1 - 3 and st[i, 4] >= 20]
    L = np.isin(lab, ok); ys, xs = np.where(L); by0, by1 = ys.min(), ys.max()
    bx0, bx1 = cx0 + marge, cx1 - marge
    if coul is None:
        px = a[..., :3][L].astype(int); px = px[px.sum(1) <= np.percentile(px.sum(1), 35)]
        coul = tuple(int(v) for v in np.median(px, 0))
    mk = cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)); lama_ia(a, mk); a[..., 3] = al
    img = Image.fromarray(a)
    couches = [(cerne[0], cerne[1])] if cerne else []
    cs = [texte_couches(l, police, 60, couches, [(0, coul), (1, coul)], it) for l in lignes]
    cs = [c.crop(c.getbbox()) for c in cs]
    if len(cs) == 1: c = cs[0]
    else:
        g = int(cs[0].height * interligne); W_ = max(c.width for c in cs); H_ = sum(c.height for c in cs) + g * (len(cs) - 1)
        c = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); y = 0
        for p in cs: c.alpha_composite(p, ((W_ - p.width) // 2, y)); y += p.height + g
    caser(img, c, bx0, bx1, by0, by1 + 1, cmin=cmin)
    return img

def lueur_texte(txt, cap, fill, halo, r, force, it=0.0, police='gothique', couches=()):
    c, oy = texte_base(txt, police, cap, list(couches), [(0, fill[0]), (1, fill[1])], it)
    al = np.array(c)[..., 3]; p = 3 * r
    al = np.pad(al, p); g = cv2.GaussianBlur(cv2.dilate(al, np.ones((3, 3), np.uint8)), (0, 0), r).astype(float) * force
    sh = np.zeros(al.shape + (4,), np.uint8); sh[..., :3] = halo; sh[..., 3] = np.clip(g, 0, 255)
    out = Image.fromarray(sh); out.alpha_composite(c, (p, p)); return out, oy + p

def pastilles_focus():
    """Pastilles des listes : Monté, Bientôt fini, Durée limitée, Enregistré, Acheté, Possédé, Conseillé, Sélectionné…"""
    C = 'Common__ComParts__Texture__'
    # 装着中 : lettres jaunes à lueur rouge sur plaque grise
    f = C + 'T_Com_Customize_Icon_Equip.png'; a = lire_in(f); H, W = a.shape[:2]
    fond = int(np.median(a[2:6, 20:140, 3])); gris = np.median(a[2:6, 20:140, :3].reshape(-1, 3), 0).astype(np.uint8)
    pl = a[..., 3] > fond + 2; a[..., :3][pl] = gris; a[..., 3][pl] = fond   # plaque semi-transparente : les lettres et leur cerne disparaissent
    img = Image.fromarray(a)
    t = lueur_texte('Équipé', 24, ((255, 250, 120), (255, 215, 40)), (240, 20, 0), 3, 2.2)
    poser_base(img, t, 41, W // 2, W - 10, 'c'); yield f, img
    for n, l, it, box in [('AvatarGachaEndingSoon', ['Bientôt fini'], 0.2, None), ('Limited', ['Durée limitée'], 0.0, None),
                          ('PartsSettingEntry', ['Enregistré'], 0.2, None), ('Purchased', ['Acheté'], 0.0, None),
                          ('PurchasedAll', ['Tout acheté'], 0.0, None), ('PurchasedOwn', ['Possédé'], 0.0, None),
                          ('StoryRankExp', ['EXP rang', 'histoire UP'], 0.2, None), ('Suggest', ['Conseillé'], 0.0, None)]:
        f = C + 'T_Com_SelectPanel_Focus_Icon_%s.png' % n
        yield f, pastille_lama(f, l, it, box, interligne=0.05, marge=14 if it else 8)
    f = C + 'T_Shop_IconOwn.png'; yield f, pastille_lama(f, ['Possédé'])
    f = C + 'T_Theory_SelectRival_Forcus_Mode_LvUpIcon.png'; yield f, pastille_lama(f, ['Rivaux Lv UP!'], 0.2, marge=16)
    f = C + 'T_Theory_SelectRival_Forcus_SelectIcon.png'; yield f, pastille_lama(f, ['Choisi'], 0.2, marge=16)
    # ※再選択で解除 : blanc à lueur verte, sans fond
    f = C + 'T_Theory_SelectRival_Forcus_Selected.png'; a = lire_in(f); H, W = a.shape[:2]; x0, x1, y0, y1 = boite_alpha(a)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    t = lueur_texte('※ Rechoisir pour annuler', 17, ((255, 255, 255), (235, 255, 225)), (40, 200, 20), 3, 2.0, 0.15)
    poser_base(img, t, (y0 + y1) // 2 + 9, W // 2, W - 6, 'c', 0.6); yield f, img
    # 格上 : tampon rouge (cadre conservé, intérieur réécrit)
    f = C + 'T_Theory_SelectRival_Forcus_Player_Icon_Stronger.png'; yield f, tampon_格上(f)

def tampon_格上(f):
    a = lire_in(f); H, W = a.shape[:2]
    rouge = (a[..., 0].astype(int) > 150) & (a[..., 1] < 110) & (a[..., 3] > 120)
    ys, xs = np.where(rouge); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    e = 9  # épaisseur du cadre
    inner = (slice(y0 + e, y1 - e + 1), slice(x0 + e, x1 - e + 1))
    a0 = a.copy(); z = a[inner]
    # intérieur : on garde la lueur douce (non rouge), on retire le rouge des lettres
    z[..., 3] = 0; a[inner] = z
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c = texte_couches('Plus fort', 'gothique', 60, [((215, 25, 20), 5)], [(0, (255, 225, 200)), (1, (255, 170, 140))], 0.0)   # cœur clair, épais cerne rouge (relevé)
    caser(lay, c.crop(c.getbbox()), x0 + e + 2, x1 - e - 2, y0 + e + 3, y1 - e - 3, cmin=0.5)
    # grain du tampon : on reprend le motif de trous du cadre d'origine (bruit), en répétant une tuile
    rng = np.random.default_rng(7); trou = cv2.GaussianBlur((rng.random((H, W)) > 0.82).astype(np.float32), (0, 0), 0.7) > 0.45
    l = np.array(lay); l[..., 3][trou] = (l[..., 3][trou] * 0.25).astype(np.uint8)
    img = Image.fromarray(a); img.alpha_composite(Image.fromarray(l)); return img

def axe_texte(m):
    """Centre, angle (degrés, sens de lecture du haut vers le bas) et longueur/épaisseur d'une colonne de texte (masque)."""
    ys, xs = np.where(m); pts = np.stack([xs, ys], 1).astype(float); c = pts.mean(0)
    u, s_, vt = np.linalg.svd(pts - c, full_matrices=False); v = vt[0]
    if v[1] < 0: v = -v
    proj = (pts - c) @ v; perp = (pts - c) @ np.array([-v[1], v[0]])
    return c, v, proj.min(), proj.max(), perp.min(), perp.max()

def porte_cles_traces(N2=None):
    """Porte-clés souvenirs des tracés (bois gravé, plaque rouge, plaque noire) : nom en lettres latines le long de la plaque."""
    P = 'Common__KeyChainIcon__Texture__T_KeyCheinIcon_%03d.png'
    N = {200: 'Lac Akina', 204: 'Irohazaka', 206: 'Happogahara', 207: 'Nagao', 208: 'Tsubaki Line', 209: 'Usui', 210: 'Sadamine',
         211: 'Tsuchisaka', 212: 'Akina (neige)', 213: 'Hakone', 214: 'Momiji Line', 215: 'Nanamagari', 216: 'Gunsai',
         227: 'Akagi', 232: 'Nagao', 234: 'Usui', 237: 'Akina (neige)', 238: 'Hakone', 239: 'Momiji Line', 241: 'Gunsai', 242: 'Odawara',
         258: 'Tsubaki Line', 264: 'Momiji Line', 266: 'Gunsai', 267: 'Odawara'}
    if N2: N = N2
    for n, nom in N.items():
        f = P % n; a = lire_in(f); al = a[..., 3].copy(); H, W = a.shape[:2]
        rgb = a[..., :3].astype(int); lum = rgb.mean(-1); sat = rgb.max(-1) - rgb.min(-1)
        corps = cv2.erode((al > 200).astype(np.uint8), np.ones((13, 13), np.uint8)).astype(bool)
        er = (15 if n == 212 else 23) if n < 220 else (17 if n < 250 else 13)
        dedans = cv2.erode((al > 200).astype(np.uint8), np.ones((er, er), np.uint8)).astype(bool); dedans[:40] = False
        corps[:40] = False   # anneau / cordon
        med = cv2.medianBlur(np.ascontiguousarray(a[..., :3]), 21).astype(int).mean(-1)
        if n < 220:   # bois gravé : lettres plus sombres que le bois autour, avec un liseré clair
            t = (np.abs(lum - med) > 18) & dedans; fond = 'bois'
        elif n < 250:  # plaque rouge, lettres blanches ombrées
            t = (((lum > 150) & (sat < 90)) | (np.abs(lum - med) > 22)) & dedans; fond = 'rouge'
        else:          # plaque noire, lettres blanches/grises
            t = ((lum > 95) | (np.abs(lum - med) > 22)) & dedans; fond = 'noir'
        t = cv2.morphologyEx(t.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        nb, lab, st, _ = cv2.connectedComponentsWithStats(t)
        t = np.isin(lab, [i for i in range(1, nb) if st[i, 4] >= 8])
        mk = cv2.dilate(t.astype(np.uint8), np.ones((7, 7), np.uint8))
        lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a)
        # axe de la plaque (corps), centre du texte d'origine
        c, v, p0, p1, q0, q1 = axe_texte(corps)
        ys, xs = np.where(t); ct = np.array([xs.mean(), ys.mean()])
        mid = c + v * ((p0 + p1) / 2 + 3)
        if fond == 'bois':
            deg = [(0, (240, 185, 125)), (1, (200, 135, 70))]; couches = [((62, 30, 10), 3)]
        elif fond == 'rouge':
            deg = [(0, (255, 255, 255)), (1, (232, 232, 232))]; couches = [((110, 0, 0), 2)]
        else:
            deg = [(0, (250, 250, 250)), (1, (190, 190, 192))]; couches = [((0, 0, 0), 2)]
        ep = (q1 - q0) * (0.47 if n < 220 else 0.5); L = (p1 - p0) * (0.74 if n < 220 else 0.86)
        lab_ = texte_couches(nom, 'gothique', 60, couches, deg, 0.0); lab_ = lab_.crop(lab_.getbbox())
        k = ep / lab_.height; w = lab_.width * k
        if w > L:
            sx = L / w; kk = 1.0 if sx >= 0.62 else sx / 0.62
            lab_ = lab_.resize((int(L), max(1, int(lab_.height * k * kk))), Image.LANCZOS)
        else: lab_ = lab_.resize((max(1, int(w)), max(1, int(lab_.height * k))), Image.LANCZOS)
        ang = np.degrees(np.arctan2(v[1], v[0]))
        r = lab_.rotate(-ang, Image.BICUBIC, expand=True)
        img.alpha_composite(r, (int(mid[0] - r.width / 2), int(mid[1] - r.height / 2)))
        yield f, img

def vider_plat(a, box, fond, tol=28):
    """Zone à fond uni : tout pixel qui s'écarte du fond (lettres, ombres, anticrénelage) reprend la couleur du fond."""
    x0, y0, x1, y1 = box; z = a[y0:y1, x0:x1, :3].astype(int)
    d = np.abs(z - np.array(fond)).max(-1) > tol
    d = cv2.dilate(d.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    a[y0:y1, x0:x1, :3][d] = fond

def ligne_plate2(img, txt, x, by, cap, coul, wmax, ancre='g', police='gothique_b', cmin=0.62, couches=(), it=0.0, deg=None):
    poser_base(img, texte_base(txt, police, cap, list(couches), deg or [(0, coul), (1, coul)], it), by, x, wmax, ancre, cmin)

OR_AIME = [(0, (255, 250, 200)), (0.4, (255, 228, 120)), (0.55, (236, 186, 40)), (1, (255, 214, 90))]

def aime():
    """Aime : en-têtes de la réception de données, bandeaux de bonus, dialogues d'enregistrement du permis et règles."""
    P = 'Aime__Recieve__Texture__T_Aime_Recieve'
    def or_ital(txt, cap, police='gothique', it=0.2, ep=5):
        c = texte_base(txt, police, cap, [((10, 8, 0), ep)], OR_AIME, it)
        return (ombre(c[0], 2, 3, 2, (0, 0, 0), 0.6), c[1] + 4)
    # en-têtes Head* (relevé) : en capitales (les points des i disparaissent sous le liseré), lettres NOIRES, épais liseré doré en dégradé (jaune clair en haut, or brun en bas), très penchées
    ORB = [(0, (255, 250, 175)), (0.35, (255, 226, 115)), (0.6, (255, 200, 70)), (1, (190, 135, 20))]
    def noir_dore(txt, cap):
        e = max(3, cap // 4)
        c, oy = texte_base(txt.upper(), 'gothique_b', cap, [((255, 255, 255), e), ((0, 0, 0), 1)], [(0, (0, 0, 0)), (1, (0, 0, 0))], 0.22)
        a_ = np.array(c).astype(float); Hc = a_.shape[0]; l = a_[..., :3].mean(-1, keepdims=True) / 255
        pos = [p_ for p_, _ in ORB]; cols = np.array([c_ for _, c_ in ORB], float)
        y0_, y1_ = oy - cap - e, oy + e
        k = np.clip((np.arange(Hc) - y0_) / max(1, y1_ - y0_), 0, 1)
        g = np.stack([np.interp(k, pos, cols[:, i]) for i in range(3)], -1)[:, None, :]
        a_[..., :3] = g * l; return Image.fromarray(a_.astype(np.uint8)), oy
    for n, txt in [('HeadDriver', 'Niveau pilote'), ('HeadLevel', 'Niveau charisme'),
                   ('HeadMilage', 'Kilométrage'), ('HeadPresent', 'Cadeau pour tous'), ('HeadSpec', 'Voitures full spec')]:
        f = P + n + '.png'; a = lire_in(f); H, W = a.shape[:2]; x0, x1, y0, y1 = boite_alpha(a)
        img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cap = int((y1 - y0) * 0.54)
        poser_base(img, noir_dore(txt, cap), y1 - int((y1 - y0) * 0.17), x0, W - x0 - 2, 'g', 0.6); yield f, img
    # ドライバーネーム変更権 (relevé) : or en dégradé à reflet, graisse moyenne, sans cerne, halo sombre doux
    f = P + 'ChanteName.png'; a = lire_in(f); H, W = a.shape[:2]; x0, x1, y0, y1 = boite_alpha(a)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cap = int((y1 - y0) * 0.6)
    c, oy = texte_base('Droit de changer de nom', 'gothique', cap, [], [(0, (255, 236, 150)), (0.45, (255, 205, 70)), (0.55, (225, 165, 30)), (1, (255, 225, 120))], 0.2)
    c = lueur(c, (0, 0, 0), 3, 0.9)
    poser_base(img, (c, oy + 9), y1 - int((y1 - y0) * 0.26), x0, W - x0 - 2, 'g', 0.6); yield f, img
    f = P + 'Footer.png'; a = lire_in(f); H, W = a.shape[:2]
    effacer_bandeau(a, (240, 6, 1040, 74)); img = Image.fromarray(a)
    poser_base(img, or_ital('Objet bonus obtenu !', 36, it=0.22, ep=3), 60, W // 2, 760, 'c'); yield f, img
    for n, txt in [('HeaderSWDC', 'Bonus SWDC'), ('HeaderZero', 'Bonus Initial D Zero')]:
        f = P + n + '.png'; a = lire_in(f); H, W = a.shape[:2]
        effacer_bandeau(a, (330, 86, 960, 172)); img = Image.fromarray(a)
        c = texte_base(txt, 'serif_gi', 36, [((20, 14, 0), 3)], OR_AIME, 0.0)
        poser_base(img, (ombre(c[0], 3, 4, 2, (0, 0, 0), 0.7), c[1] + 4), 145, 640, 600, 'c'); yield f, img
    D = 'Aime__Dialog__Texture__T_Aime_Dialog'
    # 2_Img01 / 2_Img02 : texte à droite du logo Zero
    for n, lignes in [('2_Img01', None), ('2_Img02', None)]:
        f = D + n + '.png'; a = lire_in(f); al = a[..., 3].copy(); H, W = a.shape[:2]
        rgb = a[..., :3].astype(int); lum = rgb.mean(-1); sat = rgb.max(-1) - rgb.min(-1)
        mk = np.zeros((H, W), np.uint8); z = (slice(30, 262), slice(560, 1270))
        coffre = np.zeros((H, W), bool)
        if n == '2_Img01': coffre[95:200, 990:1150] = True
        med = cv2.medianBlur(np.ascontiguousarray(a[..., :3]), 41).astype(int).mean(-1)
        t = ((lum > 150) | (lum < med - 30) | ((sat > 80) & (rgb[..., 0] > 150))) & ~coffre
        mk[z] = cv2.dilate(t[z].astype(np.uint8), np.ones((9, 9), np.uint8))
        lama_ia(a, mk); a[..., 3] = cv2.inpaint(al, (mk > 0).astype(np.uint8), 7, cv2.INPAINT_TELEA); img = Image.fromarray(a)   # le fond « gris » est du noir semi-transparent
        BL = [(0, (255, 255, 255)), (1, (225, 225, 225))]
        if n == '2_Img01':
            ligne_plate2(img, "Données d'Initial D Zero trouvées.", 900, 80, 26, None, 660, 'c', 'gothique', deg=BL)
            c = texte_base('Bonus de jeu', 'gothique', 40, [((40, 20, 0), 3)], OR_AIME, 0.0)
            poser_base(img, (ombre(c[0], 2, 3, 2, (0, 0, 0), 0.6), c[1] + 4), 168, 990, 420, 'd')
            ligne_plate2(img, 'Récupère-le et enregistre ton permis.', 900, 236, 26, None, 660, 'c', 'gothique', deg=BL)
        else:
            ligne_plate2(img, "Données d'Initial D Zero trouvées.", 900, 118, 26, None, 680, 'c', 'gothique', deg=BL)
            ligne_plate2(img, 'Tes données sont reprises pour ton permis.', 900, 172, 26, None, 680, 'c', 'gothique', deg=BL)
        yield f, img
    # Dialog_Img01 : bandeau du haut + slogans du panneau rose
    f = D + '_Img01.png'; a = lire_in(f); al = a[..., 3].copy(); H, W = a.shape[:2]
    rgb = a[..., :3].astype(int); lum = rgb.mean(-1)
    mk = np.zeros((H, W), np.uint8)
    t = (lum > 110); t[:, :560] = False; mk[40:92] = t[40:92]               # « に免許登録を行います。 » (le logo Aime reste)
    t2 = (lum > 90); mk[96:122, 250:1060] |= t2[96:122, 250:1060]          # ligne jaune
    mk = cv2.dilate(mk, np.ones((7, 7), np.uint8))
    sat_ = rgb.max(-1) - rgb.min(-1); jaune = (rgb[..., 0] > 200) & (rgb[..., 1] > 170) & (rgb[..., 2] < 170)
    sl = ((lum > 170) & (sat_ < 110)) | (lum < 80) | jaune
    sl = cv2.dilate(sl.astype(np.uint8), np.ones((11, 11), np.uint8))
    mk[160:280, 20:440] |= sl[160:280, 20:440]; mk[300:410, 800:1270] |= sl[300:410, 800:1270]
    lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a)
    BL = [(0, (255, 255, 255)), (1, (232, 232, 232))]
    ligne_plate2(img, ': enregistrement du permis', 588, 82, 28, None, 600, 'g', 'gothique', deg=BL)
    ligne_plate2(img, "Avec une nouvelle Aime, enregistrer ton permis empêche ensuite tout transfert depuis une autre Aime.", 648, 116, 13, (255, 230, 0), 860, 'c', 'gothique')
    def slogan(lignes, cx, cy, ang, cap):
        cs = [texte_base(l, 'gothique', cap, [((0, 0, 0), 8), ((255, 255, 255), 4)], [(0, (255, 255, 255)), (1, (255, 255, 255))], 0.12) for l in lignes]
        cs = [c.crop(c.getbbox()) for c, _ in cs]
        Wm = max(c.width for c in cs); Hm = sum(c.height for c in cs) - 6 * (len(cs) - 1)
        b = Image.new('RGBA', (Wm, Hm), (0, 0, 0, 0)); y = 0
        for c in cs: b.alpha_composite(c, ((Wm - c.width) // 2 if len(cs) > 1 else 0, y)); y += c.height - 6
        b = ombre(b, 3, 4, 3, (0, 0, 0), 0.5); poser_txt(img, b, cx, cy, 'c', ang, 420)
    # slogans (relevé sur l'original) : crème ou jaune selon les mots, cerne noir fin puis liseré blanc, ombre douce
    CREME = [(0, (255, 255, 255)), (1, (255, 244, 212))]; JAUNE = [(0, (255, 244, 150)), (0.6, (255, 214, 60)), (1, (246, 178, 20))]
    def morceaux(parts, cap):   # une ligne faite de morceaux de couleurs différentes, alignés sur la ligne de base
        cs = [texte_base(t_, 'gothique', cap, [((255, 255, 255), max(4, cap // 5)), ((15, 10, 10), max(2, cap // 9))], d_, 0.12) for t_, d_ in parts]
        asc = max(oy for _, oy in cs); desc = max(c.height - oy for c, oy in cs)
        Wl = sum(c.width for c, _ in cs) - (2 * max(4, cap // 5) - cap // 3) * (len(cs) - 1)
        L = Image.new('RGBA', (Wl, asc + desc), (0, 0, 0, 0)); x = 0
        for c, oy in cs: L.alpha_composite(c, (x, asc - oy)); x += c.width - 2 * max(4, cap // 5) + cap // 3
        return L.crop(L.getbbox())
    def slogan(lignes, cx, cy, ang, cap, wmax):
        ls = [morceaux(l, cap) for l in lignes]
        Wm = max(l.width for l in ls); b = Image.new('RGBA', (Wm, sum(l.height for l in ls) - 4 * (len(ls) - 1)), (0, 0, 0, 0)); y = 0
        for l in ls: b.alpha_composite(l, ((Wm - l.width) // 2, y)); y += l.height - 4
        if b.width > wmax: b = b.resize((wmax, b.height), Image.LANCZOS)
        b = ombre(b, 2, 3, 3, (60, 0, 20), 0.45); poser_txt(img, b, cx, cy, 'c', ang, 1200)
    slogan([[('Change de voiture', CREME)], [('à volonté !', JAUNE)]], 228, 222, 6, 30, 400)
    slogan([[('Sauvegarde ', CREME), ('ta progression !', JAUNE)]], 1040, 352, 8, 30, 450)
    # carte de licence : « 峠の新星 » sur la barre cuivrée et « 所属 東京都 セガ開発スタジオ » sous SEGA
    a = np.array(img); mk2 = np.zeros(a.shape[:2], np.uint8)
    for x0_, y0_, x1_, y1_ in [(998, 219, 1048, 236), (948, 276, 1098, 292)]:
        z = a[y0_:y1_, x0_:x1_, :3].astype(int).mean(-1); mk2[y0_:y1_, x0_:x1_] = z < 130
    mk2 = cv2.dilate(mk2, np.ones((3, 3), np.uint8)); al2 = a[..., 3].copy(); lama_ia(a, mk2); a[..., 3] = al2; img = Image.fromarray(a)
    ligne_plate2(img, 'Étoile des cols', 1023, 233, 8, (55, 40, 30), 70, 'c', 'gothique')
    ligne_plate2(img, 'Équipe : Tokyo, SEGA Dev Studio', 1022, 289, 8, (50, 50, 50), 150, 'c', 'gothique')
    yield f, img
    # Dialog_Img02 : précautions téléphone (panneau clair, boutons gris)
    f = D + '_Img02.png'; a = lire_in(f); FOND = (245, 246, 246)
    vider_plat(a, (140, 120, 1158, 152), FOND); vider_plat(a, (362, 168, 1158, 302), FOND)
    effacer_bandeau(a, (160, 177, 351, 222)); effacer_bandeau(a, (160, 247, 351, 292))
    img = Image.fromarray(a); G = (40, 40, 42)
    ligne_plate2(img, 'Précautions avec un téléphone portable', 648, 146, 16, (60, 60, 62), 900, 'c')
    ligne_plate2(img, 'Problèmes de téléphone', 255, 206, 14, G, 186, 'c', 'gothique')
    ligne_plate2(img, 'Données personnelles', 255, 276, 14, G, 186, 'c', 'gothique')
    for by, txt, c_ in [(193, 'SEGA et la salle déclinent toute responsabilité en cas de perte, panne ou autre problème.', G),
                        (219, "Selon l'état du téléphone, le lecteur de carte peut ne pas le reconnaître.", G),
                        (263, 'Seul le numéro de série de la puce IC du téléphone sert à gérer tes données de jeu.', G),
                        (289, '※ Si cet écran apparaît sans téléphone portable, choisis « Non ».', (215, 0, 0))]:
        ligne_plate2(img, txt, 367, by, 12, c_, 785)
    yield f, img
    # Dialog_Img03 : actes interdits
    f = D + '_Img03.png'; a = lire_in(f); vider_plat(a, (118, 30, 1176, 64), FOND); vider_plat(a, (118, 90, 1176, 400), FOND)
    img = Image.fromarray(a)
    ligne_plate2(img, 'Actes contraires aux règles du jeu', 648, 60, 16, (60, 60, 62), 900, 'c')
    L = ["Utiliser une même Aime à plusieurs", "Enregistrer des duels ou des chronos avec l'Aime d'un autre joueur",
         "Céder sa propre Aime à quelqu'un d'autre", "Manipuler volontairement le classement", "Manipuler volontairement l'appariement",
         "Forcer un adversaire à perdre (réseaux sociaux, etc.) ou truquer volontairement un résultat",
         "Gêner l'adversaire en duel, par exemple en coupant volontairement le réseau",
         "Choisir dans le jeu des textes contraires aux bonnes mœurs ou diffamatoires",
         "Gêner le fonctionnement de la salle",
         "Tout autre acte jugé nuisible au bon fonctionnement du jeu par l'équipe d'Initial D THE ARCADE"]
    for i, l in enumerate(L):
        ligne_plate2(img, '・' + l, 215, 109 + i * 26.3, 12, G, 940)
    ligne_plate2(img, "Les enquêtes, mesures et décisions sur ces actes (ou similaires), et leur publication, relèvent de l'équipe d'exploitation.",
                 648, 381, 12, (230, 0, 0), 1040, 'c')
    yield f, img
    # Dialog_Img04 : déjà utilisateur Aime (panneau gris-bleu, icône VIEW conservée)
    f = D + '_Img04.png'; a = lire_in(f); H, W = a.shape[:2]
    ic = a.copy(); b = (a[..., 2].astype(int) > 150) & (a[..., 0] < 120); ys, xs = np.where(b[78:108]); ix0, ix1 = xs.min(), xs.max(); iy0, iy1 = ys.min() + 78, ys.max() + 78
    icone = Image.fromarray(ic[iy0 - 1:iy1 + 2, ix0 - 1:ix1 + 2])
    F4 = tuple(int(v) for v in a[60, 20, :3])
    vider_plat(a, (6, 10, W - 6, 41), F4, 20); vider_plat(a, (6, 50, W - 6, 138), F4, 20)
    img = Image.fromarray(a); BLC = (255, 255, 255)
    ligne_plate2(img, 'Tu utilises déjà une Aime ?', W // 2, 34, 17, BLC, 880, 'c')
    ligne_plate2(img, "Après l'enregistrement du permis, le transfert depuis une autre Aime ne sera plus possible. Pour transférer vers un téléphone,", W // 2, 73, 12, BLC, 900, 'c')
    t = texte_base("il faut s'inscrire sur le site du service Aime. Pour afficher le code d'accès nécessaire, appuie sur le bouton", 'gothique_b', 12, [], [(0, BLC), (1, BLC)])
    wt = min(t[0].width, 880 - icone.width - 6); x0_ = W // 2 - (wt + icone.width + 12) // 2
    poser_base(img, t, 100, x0_, wt, 'g'); img.alpha_composite(icone, (x0_ + wt + 4, 100 - icone.height + 4))
    poser_base(img, texte_base('.', 'gothique_b', 12, [], [(0, BLC), (1, BLC)]), 100, x0_ + wt + icone.width + 6, 10, 'g')
    ligne_plate2(img, 'Pour le transfert, consulte le site du service Aime.', W // 2, 128, 12, (255, 236, 40), 880, 'c')
    yield f, img

def bloc_lignes(cs, gap=0, align='c'):
    """Empile des calques de texte (déjà recadrés) en un bloc."""
    W_ = max(c.width for c in cs); H_ = sum(c.height for c in cs) + gap * (len(cs) - 1)
    b = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); y = 0
    for c in cs:
        x = (W_ - c.width) // 2 if align == 'c' else 0
        b.alpha_composite(c, (x, y)); y += c.height + gap
    return b

def halo_calque(c, coul, r, force, p=None):
    al = np.array(c)[..., 3]; p = p if p is not None else 3 * r
    al = np.pad(al, p); g = cv2.GaussianBlur(cv2.dilate(al, np.ones((3, 3), np.uint8)), (0, 0), r).astype(float) * force
    sh = np.zeros(al.shape + (4,), np.uint8); sh[..., :3] = coul; sh[..., 3] = np.clip(g, 0, 255)
    out = Image.fromarray(sh); out.alpha_composite(c, (p, p)); return out

def matching():
    """Appariement : tracé choisi, partie privée / ouverte, inscriptions au duel en salle."""
    M = 'Matching__Texture__'
    BL = [(0, (255, 255, 255)), (0.6, (240, 240, 242)), (1, (205, 208, 214))]
    CHR = [(0, (255, 255, 255)), (0.45, (238, 242, 248)), (0.55, (176, 190, 204)), (1, (236, 240, 246))]
    def vide(f): a = lire_in(f); return a, Image.new('RGBA', (a.shape[1], a.shape[0]), (0, 0, 0, 0))
    f = M + 'T_Match_CourseSelected_Text.png'; a, img = vide(f); x0, x1, y0, y1 = boite_alpha(a)
    c = texte_couches('Tracé choisi !', 'gothique', 60, [((20, 20, 24), 7)], BL, 0.2); c = ombre(c, 2, 3, 2, (0, 0, 0), 0.6)
    caser(img, c.crop(c.getbbox()), x0, x1, y0, y1 + 2, cmin=0.7); yield f, img
    f = M + 'T_Match_CourseSelected_Text_Eff.png'; a = lire_in(f); H, W = a.shape[:2]
    a[..., :3] = 0; img = Image.fromarray(a)   # fond noir conservé (alpha d'origine)
    c = texte_couches('Tracé choisi !', 'gothique', 60, [], [(0, (235, 235, 238)), (1, (205, 205, 210))], 0.2)
    c = halo_calque(c.crop(c.getbbox()), (255, 255, 255), 4, 1.3)
    caser(img, c, 8, W - 8, 8, H - 8, cmin=0.7); yield f, img
    for n, titre, l1, l2, degt, coul in [('1', 'Partie privée', 'La course se fera avec ces membres', "※ Aucun autre joueur ne peut rejoindre", BL, (255, 255, 255)),
                                        ('2', 'Partie ouverte', "Jusqu'à la fin du temps imparti,", "d'autres joueurs peuvent encore rejoindre",
                                         [(0, (255, 252, 190)), (0.5, (255, 226, 60)), (1, (235, 175, 0))], (255, 245, 190))]:
        f = M + 'T_Match_DialogueText%s.png' % n; a, img = vide(f); H, W = a.shape[:2]
        c = texte_couches(titre, 'gothique', 60, [((20, 20, 24), 8)], degt, 0.0); c = ombre(c, 2, 3, 2, (0, 0, 0), 0.6)
        caser(img, c.crop(c.getbbox()), 20, W - 20, 17, 57, cmin=0.7)
        for by, l in [(92, l1), (117, l2)]:
            c = texte_base(l, 'gothique', 13, [((20, 20, 24), 3)], [(0, coul), (1, coul)])
            poser_base(img, c, by, W // 2, W - 20, 'c', 0.7)
        yield f, img
    f = M + 'WaitingEntry__T_Entry_TitleLogo.png'; a, img = vide(f); H, W = a.shape[:2]; x0, x1, y0, y1 = boite_alpha(a)
    c = texte_couches('Duel en salle      Inscriptions ouvertes !', 'gothique', 60, [((20, 22, 30), 7)], CHR, 0.0); c = ombre(c, 2, 3, 2, (0, 0, 0), 0.6)
    caser(img, c.crop(c.getbbox()), x0, x1, y0, y1 + 2, cmin=0.7); yield f, img
    f = M + 'WaitingEntry__T_Entry_WaitingCaption.png'; a, img = vide(f); H, W = a.shape[:2]; x0, x1, y0, y1 = boite_alpha(a)
    c = texte_couches('Inscriptions ouvertes !', 'gothique', 80, [((20, 22, 30), 9)], CHR, 0.2); c = ombre(c, 3, 5, 4, (0, 0, 0), 0.7)
    caser(img, c.crop(c.getbbox()), x0, x1, y0, y1 + 2, cmin=0.7); yield f, img
    ORA = [(0, (255, 250, 170)), (0.45, (255, 205, 60)), (1, (255, 120, 20))]
    f = M + 'WaitingEntry__T_Entry_WaitingLogo.png'; a, img = vide(f); H, W = a.shape[:2]; x0, x1, y0, y1 = boite_alpha(a)
    cs = [texte_couches(l, 'gothique', 60, [((255, 140, 30), 8), ((255, 228, 170), 4)], [(0, (18, 14, 12)), (1, (6, 5, 4))], 0.2) for l in ['Inscriptions', 'ouvertes !']]
    b = bloc_lignes([c.crop(c.getbbox()) for c in cs], 2)
    caser(img, b, x0 - 20, x1 + 20, y0 + 4, y1 - 4, cmin=0.85); yield f, img
    f = M + 'WaitingEntry__T_Entry_WaitingLogoeff.png'; a, img = vide(f); H, W = a.shape[:2]
    cs = [texte_couches(l, 'gothique', 60, [], [(0, (255, 255, 230)), (0.5, (255, 220, 120)), (1, (255, 160, 60))], 0.2) for l in ['Inscriptions', 'ouvertes !']]
    b = bloc_lignes([c.crop(c.getbbox()) for c in cs], 8)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); caser(lay, b, x0 - 6, x1 + 6, y0 + 14, y1 - 12, cmin=0.85)
    g = halo_calque(lay, (255, 210, 0), 10, 2.4, 0).crop((0, 0, W, H)); img.alpha_composite(g); yield f, img

def masque_boite(a, box, cond, dil=5):
    mk = np.zeros(a.shape[:2], np.uint8); x0, y0, x1, y1 = box; z = a[y0:y1, x0:x1].astype(int)
    mk[y0:y1, x0:x1] = cond(z); return cv2.dilate(mk, np.ones((dil, dil), np.uint8))

def effacer_lama(a, boites):
    """boites : [(box, cond)] ; LaMa sur l'union des masques, alpha réparé."""
    al = a[..., 3].copy(); mk = np.zeros(a.shape[:2], np.uint8)
    for b, c in boites: mk |= masque_boite(a, b, c)
    lama_ia(a, mk); a[..., 3] = cv2.inpaint(al, (mk > 0).astype(np.uint8), 5, cv2.INPAINT_TELEA) if al.min() < 250 else al
    return mk

CLAIR = lambda z: (z[..., :3].min(-1) > 150) & (z[..., 3] > 100)
GRISC = lambda z: (z[..., :3].mean(-1) > 110) & ((z[..., :3].max(-1) - z[..., :3].min(-1)) < 50)

def divers_course():
    """Divers : Défi Bunta (barre), temps restant, tampons, boutique déco, record perso, captures des réglages, bulles…"""
    # 文太チャレンジ (barre violette) : petit texte serif blanc cerné
    f = 'Race__BuntaChallenge__Texture__race_bunta_base_01.png'; a = lire_in(f)
    effacer_lama(a, [((350, 30, 478, 66), lambda z: (np.abs(z[..., :3].mean(-1) - 70) > 45) & (z[..., 3] > 100))])
    img = Image.fromarray(a)
    c = texte_base('Défi Bunta', 'serif_gi', 14, [((10, 10, 10), 3)], [(0, (255, 255, 255)), (1, (225, 225, 225))])
    poser_base(img, c, 59, 466, 110, 'd'); yield f, img
    # 残り時間 : bleu clair italique à lueur sur bande sombre
    f = 'Race__Time__Texture__race_time_unit_01.png'; a = lire_in(f)
    effacer_lama(a, [((10, 2, 146, 42), lambda z: ((z[..., 2] > 110) & (z[..., 3] > 60)) | ((np.arange(z.shape[0])[:, None] < 10) & (z[..., 3] > 90)))])   # + points d'ombre des kanji au-dessus
    img = Image.fromarray(a)
    t = lueur_texte('Temps restant', 14, ((255, 255, 255), (215, 238, 255)), (40, 140, 255), 2, 1.6, 0.2)   # blanc à lueur bleue, sans cerne (relevé)
    poser_base(img, t, 29, 76, 132, 'c', 0.7); yield f, img
    # 獲得状況 / スタンプ獲得条件 : jaune à lueur rouge (sans fond)
    for f, txt in [('Select__Continue__PlayStamp__Texture__continue_stamp_get_eff.png', 'Progression'),
                   ('Select__Continue__PlayStamp__Texture__continue_stamp_title_eff.png', 'Conditions des tampons')]:
        a = lire_in(f); H, W = a.shape[:2]; img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        t = lueur_texte(txt, 11, ((255, 255, 90), (255, 200, 0)), (240, 70, 0), 2, 1.0)   # jaune vif, lueur orangée légère
        poser_base(img, t, 24, W // 2, W - 6, 'c', 0.6); yield f, img
    # ドレスアップショップ OPEN! : jaune cerné rouge
    f = 'Select__Continue__Texture__open_words_01.png'; a = lire_in(f); H, W = a.shape[:2]; img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for txt, by in [('Boutique déco', 32), ('OPEN !', 70)]:
        t = lueur_texte(txt, 20, ((255, 255, 60), (255, 215, 0)), (250, 80, 0), 2, 1.2)   # jaune, lueur orange (relevé)
        poser_base(img, t, by, W // 2, W - 6, 'c', 0.65)
    yield f, img
    # 自己ベスト : pastille grise
    f = 'Select__Course__Texture__course_sel_bg__course_sel_win_info_title02.png'; a = lire_in(f); H, W = a.shape[:2]
    effacer_bandeau(a, (8, 3, W - 9, H - 4)); img = Image.fromarray(a)
    poser_base(img, texte_base('Record perso', 'gothique', 8, [], [(0, (40, 40, 40)), (1, (40, 40, 40))]), 14, W // 2, W - 16, 'c', 0.6); yield f, img
    # ルーフアクセサリ : carte blanche
    f = 'Select__DressUpShop__Select__Texture__dressup_shop_base_08.png'; yield f, carte_blanche(f, ['Accessoires de toit'], cap=19)
    # オォォオォ : onomatopée -> « Ooooh », chaque lettre à la place d'un caractère
    f = 'Select__Continue__PlayStamp__Texture__T_Continue_Stamp_SPreward_Text_2.png'; a = lire_in(f); H, W = a.shape[:2]
    n, lab, st, cen = cv2.connectedComponentsWithStats((a[..., 3] > 60).astype(np.uint8))
    comps = sorted([i for i in range(1, n) if st[i, 4] > 150], key=lambda i: st[i, 0])
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for k, i in enumerate(comps[:5]):
        x, y, w, h = st[i, :4]; m = lab == i
        col = tuple(int(v) for v in np.median(a[..., :3][m & (a[..., :3].astype(int).sum(-1) > 300)], 0))
        ch = 'Ooooh'[k] if len(comps) >= 5 else 'Ooooh'[k]
        c = texte_couches(ch, 'gothique', 80, [((60, 25, 0), 9)], [(0, (255, 255, 235)), (1, col)], 0.1)
        c = c.crop(c.getbbox()); s = min(w / c.width, h / c.height) * 0.95
        c = c.resize((max(1, int(c.width * s)), max(1, int(c.height * s))), Image.LANCZOS).rotate(8 if k % 2 else -6, Image.BICUBIC, expand=True)
        img.alpha_composite(c, (int(x + w / 2 - c.width / 2), int(y + h / 2 - c.height / 2)))
    # (14/12) onomatopée laissée d'origine à ta demande : on ne la livre plus
    # fenêtre « problème de communication »
    f = 'Select__Continue__PlayStamp__Texture__playstamp_window_NetTrouble.png'; a = lire_in(f)
    effacer_lama(a, [((190, 310, 1095, 412), lambda z: (z[..., 0] > 120) & (z[..., 1] > 90) & (z[..., 2] < 140) | (z[..., :3].max(-1) < 12))])
    img = Image.fromarray(a); JA = [(0, (255, 225, 20)), (1, (250, 200, 0))]
    for txt, by in [('Un problème de communication est survenu :', 348), ('les tampons de jeu n\'ont peut-être pas été enregistrés.', 393)]:
        poser_base(img, texte_base(txt, 'gothique', 22, [((0, 0, 0), 2)], JA), by, 642, 1000, 'c', 0.7)
    yield f, img
    # chargement spécial 13 : légende sous les deux personnages
    f = 'Load__Texture__Special__T_Load_Special_13.png'; a = lire_in(f)
    effacer_lama(a, [((1320, 630, 1570, 685), lambda z: (z[..., :3].mean(-1) < 200))])
    img = Image.fromarray(a)
    poser_base(img, texte_base('Les deux venus de Tokyo', 'gothique', 17, [((0, 0, 0), 4), ((255, 255, 255), 2)], [(0, (20, 20, 20)), (1, (20, 20, 20))], 0.15), 668, 1445, 330, 'c')
    yield f, img
    # captures des réglages
    f = 'Config__Texture__T_Config_info_img_05.png'; a = lire_in(f)
    effacer_lama(a, [((326, 36, 392, 56), GRISC), ((326, 132, 380, 162), CLAIR)]); img = Image.fromarray(a)
    poser_base(img, texte_base('Record perso', 'gothique_b', 8, [((0, 0, 0), 1)], [(0, (190, 190, 190)), (1, (190, 190, 190))]), 52, 358, 80, 'c')
    poser_base(img, texte_base('Fantôme', 'gothique_b', 10, [((0, 0, 0), 2)], [(0, (255, 255, 255)), (1, (255, 255, 255))]), 155, 353, 80, 'c')
    yield f, img
    f = 'Config__Texture__T_Config_info_img_07.png'; a = lire_in(f)
    effacer_lama(a, [((188, 108, 224, 142), CLAIR), ((166, 338, 302, 386), CLAIR)]); img = Image.fromarray(a)
    poser_base(img, texte_base('Reste', 'gothique_b', 9, [], [(0, (255, 255, 255)), (1, (255, 255, 255))]), 133, 222, 40, 'd')
    poser_base(img, texte_base('Akina · descente', 'gothique_b', 12, [], [(0, (255, 255, 255)), (1, (255, 255, 255))]), 370, 236, 128, 'c')
    yield f, img
    f = 'Config__Texture__T_Config_info_img_13.png'; a = lire_in(f)
    effacer_lama(a, [((214, 270, 303, 289), CLAIR)]); img = Image.fromarray(a)
    poser_base(img, texte_base('Prochain palier', 'gothique_b', 9, [], [(0, (255, 255, 255)), (1, (255, 255, 255))]), 284, 300, 86, 'd')
    yield f, img
    # capture du changement de nom (le clavier japonais reste : c'est la vraie saisie du jeu)
    f = 'Select__CarCustomize__Window__Texture__T_Custom_ChangeName_DialogPic.png'; a = lire_in(f)
    effacer_lama(a, [((70, 232, 185, 296), GRISC), ((296, 240, 538, 302), CLAIR), ((612, 238, 715, 304), GRISC), ((1078, 49, 1274, 68), CLAIR),
                     ((1426, 160, 1522, 189), CLAIR), ((1444, 307, 1497, 334), CLAIR), ((1445, 355, 1498, 383), CLAIR)])
    img = Image.fromarray(a); BL_ = [(0, (255, 255, 255)), (1, (235, 235, 235))]; GR_ = [(0, (175, 175, 175)), (1, (150, 150, 150))]
    poser_base(img, texte_base('Titre', 'gothique', 24, [((0, 0, 0), 3)], GR_, 0.2), 285, 128, 110, 'c')
    poser_base(img, texte_base('Changer de nom', 'gothique', 26, [((0, 40, 90), 3)], BL_, 0.2), 290, 418, 235, 'c', 0.6)
    poser_base(img, texte_base('Retour', 'gothique', 24, [((0, 0, 0), 3)], GR_, 0.2), 290, 664, 100, 'c')
    poser_base(img, texte_base('Saisis ton nom de pilote', 'gothique_b', 10, [], BL_), 65, 1176, 200, 'c')
    for txt, by in [('Effacer', 183), ('Retour', 329), ('Valider', 378)]:
        poser_base(img, texte_base(txt, 'gothique_b', 15, [], BL_), by, 1472, 100, 'c')
    yield f, img

def fonds_course():
    """Fonds de sélection de parcours : étiquette « 上り雨 » (montée, pluie) / « 雨 » (pluie),
    lettres noires cernées de blanc puis de noir, en haut à gauche. Les panneaux routiers restent (décor)."""
    import glob, cv2
    S = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ICI, 'in', '*course_sel_bg_mask_0[1-6]_*r*.png')))
    for f in S:
        a = lire_in(f); x0, y0, x1, y1 = 400, 95, 700, 240
        z = a[y0:y1, x0:x1, :3].astype(int)
        bl = (z.min(-1) > 235).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(bl)
        mk0 = np.zeros(bl.shape, np.uint8)
        for i in range(1, n):
            x, y, w, h, ar = st[i]
            if ar < 15: continue
            zz = z[max(0, y - 5):y + h + 5, max(0, x - 5):x + w + 5]
            if (zz.max(-1) < 40).mean() > 0.2: mk0[lab == i] = 255
        if mk0.sum() == 0: continue
        ys, xs = np.nonzero(mk0)
        # tout le bloc (lettres noires + cernes) : enveloppe fermée des traits blancs
        mk0 = cv2.morphologyEx(mk0, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
        mk0 = cv2.dilate(mk0, np.ones((11, 11), np.uint8))
        mk = np.zeros(a.shape[:2], np.uint8); mk[y0:y1, x0:x1] = mk0
        lim = np.zeros_like(mk); lim[108:228, 412:(660 if '_u_' in f else 528)] = 1; mk *= lim
        lama_ia(a, mk)
        img = Image.fromarray(a)
        deux = '_u_' in f
        lx, ly = 428, 120
        cou = [((0, 0, 0), 9), ((255, 255, 255), 5)]
        if deux:
            for j, (t, dy) in enumerate((('Montée', -4), ('Pluie', 54))):
                c = texte_couches(t, 'gothique', 47, cou, [(0, (0, 0, 0)), (1, (0, 0, 0))])
                img.alpha_composite(c, (lx - 4, ly - 6 + dy))
        else:
            c = texte_couches('Pluie', 'gothique', 64, cou, [(0, (0, 0, 0)), (1, (0, 0, 0))])
            img.alpha_composite(c, (lx - 4, ly + 4))
        yield f, img

def fonds_avatar():
    """Fonds d'avatar MF Ghost : « vs 片桐夏向 » -> « vs Kanata Katagiri », « 神フィフティーン » -> « Quinze divins »
    (même lettrage : argent cerné de noir, italique ; Champion reste en anglais)."""
    import cv2
    N = {'U0332': ('Kanata Katagiri', False), 'U0337': ('Kanata Katagiri', True), 'U0338': ('Shun Aiba', True),
         'U0339': ('M. Beckenbauer', True), 'U0340': ('Sena Morohoshi', True), 'U0341': (None, True),
         'U0342': ('Kanata Katagiri', False), 'U0343': ('Shun Aiba', False), 'U0344': ('M. Beckenbauer', False),
         'U0345': ('Sena Morohoshi', False)}
    for n, (nom, quinze) in N.items():
        f = 'Common__AvatarIcon__BG__T_AvatarIcon_BG_%s.png' % n
        a = lire_in(f)
        if nom:
            mk = np.zeros(a.shape[:2], np.uint8)
            z = a[123:139, 30:174, :3].astype(int)
            mk[123:139, 30:174] = (z.min(-1) > 150).astype(np.uint8) * 255
            mk = cv2.dilate(mk, np.ones((3, 3), np.uint8))
            a[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3]), mk, 3, cv2.INPAINT_TELEA)
        if quinze:
            mk2 = np.zeros(a.shape[:2], np.uint8); mk2[139:174, 4:176] = 255
            lama_ia(a, mk2)
        img = Image.fromarray(a)
        if nom:
            c = texte_couches('vs ' + nom, 'gothique', 11, [((0, 0, 0), 1)], [(0, (255, 255, 255)), (1, (225, 225, 225))], 0.18)
            if c.width > 110: c = c.resize((110, c.height), Image.LANCZOS)
            img.alpha_composite(c, (168 - c.width, 131 - c.height // 2))
        if quinze:
            fn = lambda t: texte_couches('Quinze divins', 'gothique', t, [((235, 235, 235), 5), ((0, 0, 0), 3)],
                                         [(0, (255, 255, 255)), (0.45, (205, 205, 205)), (0.55, (120, 120, 120)), (1, (230, 230, 230))], 0.2)
            c = ajuster_fn(fn, 34, 156)
            img.alpha_composite(c, ((180 - c.width) // 2, 156 - c.height // 2))
        yield f, img

def fin_histoire_suite():
    """Fin d'histoire : titres de chapitre restants (mêmes mots que mozi2), arc Project D, « 解放!! », « クリア報酬 »,
    « 全難易度を完全CLEARした! », pastille 装着中. Même lettrage que fin_histoire."""
    S_ = 'StoryClear__Texture__'
    for k, txt in [('01', 'La veille'), ('02', 'Défi'), ('05', 'Les forts'), ('06', 'Duel décisif'), ('07', 'Allumage'),
                   ('08', 'Les cracks'), ('09', 'Alliance'), ('10', 'Amour fou')]:
        f = S_ + 'ChapterTitle__T_StoryClear_ChapterTitle%s.png' % k   # hauteur plafonnée : mots courts pas géants
        yield f, titre_style(f, txt, lambda t, x=txt: argent(x, 'gothique', t, 0.0, fort=True), marge=30, cond=0.7)
    f = S_ + 'StoryType__T_StoryClear_StoryType02.png'
    yield f, titre_style(f, 'x', lambda t: argent('Arc Project D', 'gothique', t, 0.0, fort=True), marge=8)
    f = S_ + 'T_StoryClear_DetailUnit02.png'
    yield f, titre_style(f, 'x', lambda t: argent('Débloqué !!', 'gothique', t, 0.0, fort=True), marge=6, cond=0.7)
    OR = [(0, (160, 110, 10)), (0.3, (235, 190, 40)), (0.5, (255, 250, 170)), (0.56, (250, 215, 60)), (0.8, (225, 160, 20)), (1, (255, 225, 90))]
    f = S_ + 'T_StoryClear_DetailLogoAll.png'; tx = texture_or(f); txt = 'Toutes les difficultés réussies à 100 % !'
    yield f, titre_style(f, txt, lambda t: clear_or(txt, t, (235, 20, 10), OR, tx), marge=4, cond=0.62)
    f = S_ + 'T_StoryClear_LogoReleaseAll.png'
    FEU = [(0, (255, 235, 120)), (0.35, (255, 150, 10)), (0.7, (230, 40, 0)), (1, (150, 0, 0))]
    fn = lambda t: ombre(texte_couches('Débloqué !!', 'gothique', t, [((0, 0, 0), max(7, t // 6)), ((255, 255, 255), max(5, t // 9))], FEU, 0.0), 3, 4, 3, (0, 0, 0), 0.6)
    yield f, titre_style(f, 'x', fn, marge=6, cond=0.62)
    f = S_ + 'T_StoryClear_RewardHead.png'
    fn = lambda t: texte_couches('Récompense', 'gothique', t, [], [(0, (255, 255, 255)), (1, (255, 255, 255))])
    yield f, titre_style(f, 'x', fn, marge=3, ancre='gauche' , cond=0.75)
    f = 'Common__ComParts__Texture__T_Com_SelectPanel_Focus_Icon_PartsSetting.png'
    yield f, pastille_lama(f, ['Équipé'], 0.2, None, marge=14)

def porte_cles_traces2():
    """Suite : les 29 porte-clés de tracés que le scan n'avait pas repérés (même traitement)."""
    return porte_cles_traces({201: 'Myogi', 202: 'Akagi', 203: 'Akina', 205: 'Tsukuba', 217: 'Odawara',
        225: 'Lac Akina', 226: 'Myogi', 228: 'Akina', 229: 'Irohazaka', 230: 'Tsukuba', 231: 'Happogahara', 233: 'Tsubaki Line',
        235: 'Sadamine', 236: 'Tsuchisaka', 240: 'Nanamagari', 250: 'Lac Akina', 251: 'Myogi', 252: 'Akagi', 253: 'Akina',
        254: 'Irohazaka', 255: 'Tsukuba', 256: 'Happogahara', 257: 'Nagao', 259: 'Usui', 260: 'Sadamine', 261: 'Tsuchisaka',
        262: 'Akina (neige)', 263: 'Hakone', 265: 'Nanamagari'})

def porte_cles_manga2():
    """Suite des porte-clés « case de manga » (colonnes verticales) : même rendu que porte_cles_manga,
    lignes françaises tournées à la place des colonnes, la première ligne à droite."""
    P = 'Common__KeyChainIcon__Texture__T_KeyCheinIcon_'
    BL = [(0, (255, 255, 255)), (1, (245, 245, 245))]; NOIR = [(0, (15, 15, 15)), (1, (15, 15, 15))]
    D = {'1000': ((113, 78, 49, 110), ['Tourne,', 'ma 86 !!'], BL, (10, 10, 10)),
         '1004': ((125, 76, 40, 114), ['Le plus rapide du col,', "c'est le plus classe"], BL, (10, 10, 10)),
         '1005': ((55, 78, 42, 112), ["Les pilotes d'Evo", 'sont les rois du col'], BL, (10, 10, 10)),
         '1006': ((55, 78, 44, 112), ['Pas dans ma', 'ligne de mire'], NOIR, (255, 255, 255)),
         '1007': ((122, 76, 44, 104), ["J'ai sous-viré", 'au pire moment !!'], BL, (10, 10, 10)),
         '1008': ((113, 78, 49, 112), ["J'en ai des frissons,", 'quel jeu génial !!'], BL, (70, 40, 160)),
         '723': ((47, 78, 51, 110), ['Compte chaque seconde', 'à voix haute au micro'], BL, (10, 10, 10)),
         '725': ((51, 79, 36, 98), ["Je m'ennuie..."], BL, (10, 10, 10)),
         '726': ((50, 78, 44, 106), ["L'héritier de la", 'fierté de Gunma !!'], BL, (10, 10, 10))}
    for n, ((x, y, w, h), lignes, deg, cont) in D.items():
        f = P + n + '.png'; a = lire_in(f)
        z = a[y:y + h, x:x + w, :3].astype(int); mx = z.max(-1); sat = mx - z.min(-1)
        t = ((z.min(-1) > 170) & (sat < 70)) | (mx < 80)
        if n == '1008': t[:] = True   # lettres cernées de violet sur bande violette : toute la bande
        mk = np.zeros(a.shape[:2], np.uint8)
        mk[y:y + h, x:x + w] = cv2.dilate(cv2.morphologyEx(t.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)), np.ones((3, 3), np.uint8))
        a0 = a.copy(); al = a[..., 3].copy(); lama_ia(a, mk); a[..., 3] = al
        if n == '1008':   # bande violette en dégradé vertical : refaite rangée par rangée avec les pixels violets d'origine
            cols = {}
            for yy in range(y, y + h):
                r_ = a0[yy, x:x + w, :3].astype(int); v = (r_[:, 2] > r_[:, 1] + 50) & (r_.min(-1) < 200)
                if v.sum() > 2: cols[yy] = np.median(r_[v], 0)
            ks = sorted(cols); arr = np.array([cols[k_] for k_ in ks])
            for yy in range(y, y + h):   # couleur lissée sur 15 rangées
                sel = [i for i, k_ in enumerate(ks) if abs(k_ - yy) <= 7]
                if sel: a[yy, x:x + w, :3] = arr[sel].mean(0).astype(np.uint8)
        img = Image.fromarray(a); k = len(lignes); cw = w / k
        cs = [texte_couches(l, 'gothique', 40, [(cont, 6)], deg, 0.15) for l in lignes]
        kk = min(min((h - 4) / c.width for c in cs), (cw - 1) / max(c.height for c in cs))
        for i, c in enumerate(cs):
            c = c.resize((max(1, int(c.width * kk)), max(1, int(c.height * kk))), Image.LANCZOS).rotate(-90, Image.BICUBIC, expand=True)
            cx = x + w - cw * (i + 0.5)
            img.alpha_composite(c, (int(cx - c.width / 2), y + 2))
        yield f, img

def porte_cles_bulles():
    """Porte-clés « bulle de manga » restants : lettres noires effacées, réplique française en noir le long de la bulle
    (même rendu que les bulles déjà validées 300/301/304)."""
    P = 'Common__KeyChainIcon__Texture__T_KeyCheinIcon_%s.png'
    D = {'302': ['Allez, allez !!', 'Attaque', 'à fond !!'], '303': ["C'est la R", 'invaincue !!'],
         '305': ['Yaaah !', 'Virage', 'à la limite !!'], '306': ['Youhou !!', "Le col, c'est", 'trop bien !!'],
         '307': ['Ma technique', 'est sans', 'faille !!'], '308': ['Personne', 'en face !!', 'On se lâche !!'],
         '309': ['Pas dans ma', 'ligne de mire'], '310': ['Ceci est un', 'cours magistral'],
         '311': ['Le plus rapide', "du col, c'est", 'le plus classe'], '312': ['Monte bien', "jusqu'à 11 000", 'tr/min !!']}
    for n, lignes in D.items():
        f = P % n; a = lire_in(f); al = a[..., 3].copy(); H, W = a.shape[:2]
        z = a[..., :3].astype(int)
        # intérieur de la bulle : ce qu'on n'atteint pas depuis le bord sans traverser le cerne noir
        barr = ((z.max(-1) < 110) & (al > 150)).astype(np.uint8)
        libre = (1 - barr).astype(np.uint8); ff = libre.copy(); msk = np.zeros((H + 2, W + 2), np.uint8)
        cv2.floodFill(ff, msk, (0, H - 1), 2)
        dans = ((ff == 1) & (al > 200)).astype(np.uint8); dans[:int(H * 0.22)] = 0
        nb, lab, st, _ = cv2.connectedComponentsWithStats(dans)
        i = 1 + int(np.argmax(st[1:, 4])); bulle = (lab == i).astype(np.uint8)
        cnt, _ = cv2.findContours(bulle, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        R = np.zeros_like(bulle); cv2.drawContours(R, cnt, -1, 1, -1)
        dedans = cv2.erode(R, np.ones((5, 5), np.uint8)).astype(bool)
        t = (z.max(-1) < 170) & dedans
        mk = cv2.dilate(t.astype(np.uint8), np.ones((5, 5), np.uint8))
        lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a)
        _, v, _, _, _, _ = axe_texte(t)   # sens des colonnes d'origine = axe de la bulle
        if abs(v[1]) < abs(v[0]): v = np.array([v[1], -v[0]]) if v[0] > 0 else np.array([-v[1], v[0]])   # axe le plus vertical
        if v[1] < 0: v = -v
        ys, xs = np.where(R > 0); pts = np.stack([xs, ys], 1).astype(float); c = pts.mean(0)
        pr = (pts - c) @ v; pp = (pts - c) @ np.array([-v[1], v[0]])
        p0, p1, q0, q1 = np.percentile(pr, 8), np.percentile(pr, 92), np.percentile(pp, 10), np.percentile(pp, 90)
        ang = np.degrees(np.arctan2(v[1], -v[0]))
        if ang > 90: ang -= 180
        if ang < -90: ang += 180
        cs = [texte_couches(l, 'gothique', 40, [], [(0, (20, 20, 20)), (1, (20, 20, 20))]) for l in lignes]
        pas = int(max(x.height for x in cs) * 1.05); bw = max(x.width for x in cs)
        bloc = Image.new('RGBA', (bw, pas * len(cs)), (0, 0, 0, 0))
        for j, x in enumerate(cs): bloc.alpha_composite(x, ((bw - x.width) // 2, j * pas))
        if n in ('302', '306', '307', '308'): ang = 60.0   # bulles hérissées presque rondes : même pente que les bulles validées
        zone = cv2.erode(R, np.ones((9, 9), np.uint8)).astype(bool)
        ys, xs = np.where(zone); c = np.array([xs.mean(), ys.mean()])
        k = 3.0
        while k > 0.05:
            b = bloc.resize((max(1, int(bloc.width * k)), max(1, int(bloc.height * k))), Image.LANCZOS).rotate(ang, Image.BICUBIC, expand=True)
            x0, y0 = int(c[0] - b.width / 2), int(c[1] - b.height / 2)
            m = np.array(b)[..., 3] > 30; yy, xx = np.where(m); yy = yy + y0; xx = xx + x0
            if yy.min() >= 0 and xx.min() >= 0 and yy.max() < H and xx.max() < W and zone[yy, xx].all(): break
            k *= 0.95
        img.alpha_composite(b, (x0, y0))
        yield f, img

def tampon_penche(f, txt, e=11):
    """Tampon rouge légèrement penché (cadre conservé) : intérieur vidé, texte rouge au grain de tampon, même pente."""
    a = lire_in(f); H, W = a.shape[:2]
    rouge = (a[..., 0].astype(int) > 150) & (a[..., 1] < 110) & (a[..., 3] > 120)
    ys, xs = np.where(rouge); (cx, cy), (w, h), ang = cv2.minAreaRect(np.stack([xs, ys], 1).astype(np.float32))
    if w < h: w, h, ang = h, w, ang + 90
    pts = cv2.boxPoints(((cx, cy), (w - 2 * e, h - 2 * e), ang)).astype(np.int32)
    inner = np.zeros((H, W), np.uint8); cv2.fillPoly(inner, [pts], 1); inner = inner.astype(bool)
    a[..., 3][inner] = 0
    c = texte_couches(txt, 'gothique', 80, [((212, 24, 22), 3)], [(0, (225, 30, 28)), (1, (200, 18, 18))], 0.12); c = c.crop(c.getbbox())
    k = min((w - 2 * e - 12) / c.width, (h - 2 * e - 8) / c.height)
    c = c.resize((max(1, int(c.width * k)), max(1, int(c.height * k))), Image.LANCZOS).rotate(-ang, Image.BICUBIC, expand=True)
    l = np.zeros((H, W, 4), np.uint8); lay = Image.fromarray(l); lay.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2)))
    l = np.array(lay); rng = np.random.default_rng(7)
    trou = cv2.GaussianBlur((rng.random((H, W)) > 0.8).astype(np.float32), (0, 0), 0.8) > 0.4
    l[..., 3][trou] = (l[..., 3][trou] * 0.3).astype(np.uint8)
    img = Image.fromarray(a); img.alpha_composite(Image.fromarray(l)); return img

def unite_metal(f, txt, frac=1.0):
    """Unité de rang/score (位, 勝, 戦) : même matière que l'original (dégradé relevé colonne par colonne), lettres latines."""
    a = lire_in(f); H, W = a.shape[:2]; al = a[..., 3]
    ys, xs = np.where(al > 128); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    # couleurs relevées sur l'original : remplissage (pixels les plus clairs par rangée) et cerne (les plus sombres)
    rgb = a[..., :3].astype(float); lum = rgb.mean(-1)
    rows = []
    for y in range(H):
        m = al[y] > 200
        rows.append(rgb[y][m][np.argsort(lum[y][m])[-max(1, m.sum() // 3):]].mean(0) if m.sum() > 3 else None)
    ok = [y for y in range(H) if rows[y] is not None]
    deg = [((y - y0) / max(1, y1 - y0), tuple(int(v) for v in rows[y])) for y in ok[::max(1, len(ok) // 8)]]
    deg = [(min(1, max(0, p)), c) for p, c in deg]
    sombre = rgb[(al > 200)][np.argsort(lum[al > 200])[:max(1, (al > 200).sum() // 6)]].mean(0)
    cont = tuple(int(v) for v in sombre)
    fn = lambda t: texte_couches(txt, 'gothique', t, [((255, 255, 255), max(2, t // 12)), (cont, max(2, t // 18))], deg, 0.0)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c = ajuster_fn(fn, int((y1 - y0) * frac), x1 - x0 + 1)
    img.alpha_composite(c, ((x0 + x1 - c.width) // 2, y1 - c.height if frac < 1 else (y0 + y1 - c.height) // 2)); return img

def resultats_suite():
    """Résultats : tampons « Tout obtenu ! » / « Obtenu ! », bilan de manche, unités 位/勝/戦, titres des bonus."""
    yield 'Matching__Texture__T_Match_Search_RoundReward_GetAll.png', tampon_penche('Matching__Texture__T_Match_Search_RoundReward_GetAll.png', 'Tout obtenu !')
    yield 'Result__Texture__Special__T_Result_SpecialRewardStamp.png', tampon_penche('Result__Texture__Special__T_Result_SpecialRewardStamp.png', 'Obtenu !')
    R = 'Result__Texture__Round__T_RoundResult_'
    # ラウンド戦績 : lettres noires italiques, cerne blanc, ombre
    f = R + 'Logo.png'; W, H = Image.open(os.path.join(ICI, 'in', f)).size
    fn = lambda t: ombre(texte_couches('Résultats de la manche', 'gothique', t, [((255, 255, 255), max(3, t // 10))], [(0, (45, 45, 45)), (1, (10, 10, 10))], 0.22), 3, 4, 3, (0, 0, 0), 0.5)
    yield f, titre_style(f, 'x', fn, marge=4, ancre='gauche', cond=0.62)
    for n in ('Unit_Brz', 'Unit_Gld', 'Unit_Nrm', 'Unit_Slv'):
        yield R + n + '.png', unite_metal(R + n + '.png', 'e', 0.62)
    yield R + 'Unit_Wins.png', unite_metal(R + 'Unit_Wins.png', 'V')
    yield R + 'Unit1.png', unite_metal(R + 'Unit1.png', 'C')
    T = 'Result__Texture__Trial__T_ResultTrial_RankingUnit_'
    for n, s_ in [('st', 'er'), ('nd', 'e'), ('rd', 'e'), ('th', 'e')]:
        yield T + n + '.png', unite_metal(T + n + '.png', s_, 0.75)
    # titres blancs à ombre portée (même rendu que « Classement salle »…)
    BLC = [(0, (255, 255, 255)), (1, (225, 225, 225))]
    for f, txt in [('Result__Texture__Trial__T_ResultTrial_RankingCap1.png', 'Classement par modèle'),
                   ('Result__Texture__online__T_Rslt_GradeCap.png', 'Grade de pilote'),
                   ('Result__Texture__online__T_Rslt_OnRankSubCapBonus.png', 'Bonus temps final'),
                   ('Result__Texture__online__T_Rslt_OnRankSubCapDefeat.png', 'Bonus adversaire battu'),
                   ('Result__Texture__online__T_Rslt_OnRankSubCapPoint.png', 'Points de base'),
                   ('Result__Texture__online__T_Rslt_SkillUnit.png', 'et plus : EXP gagnée !')]:
        yield f, legende(f, txt)   # même relevé de style que la famille resultats validée

def donnees_menus():
    """Données de jeu, fonds de menu, sélection histoire : titres chrome penchés (comme noms_fonds_menu), légendes,
    petites unités de tampons, aide « maintenir gauche + droite »."""
    Q = 'Select__MenuBGCustomize__Texture__ItemParts__T_MenuCustom_PanelItemName_%02d.png'
    D = 'Select__ConfigPlayData__PlayData__Texture__'
    chrome = {Q % 0: [("Aire d'autoroute", 1.0)], Q % 1: [("Aire d'autoroute", 1.0), ('(automne / nuit)', 0.7)],
              Q % 2: [('Devant le Tofu Fujiwara', 1.0), ('(été / nuit)', 0.7)], Q % 3: [('Devant le magasin de tofu Fujiwara', 0.9)],
              Q % 7: [('Parking du Daikanzan', 1.0), ('(version MF Ghost)', 0.7)],
              Q % 8: [('Garage', 1.0), ('(Initial D8)', 0.7)], Q % 9: [('Garage', 1.0), ('(Initial D7)', 0.7)], Q % 10: [('Garage', 1.0), ('(Initial D5)', 0.7)],
              D + 'Select__T_Playdata_Mozi_Instore_01.png': [('Rang duel en salle', 1.0)], D + 'Select__T_Playdata_Mozi_Season1.png': [('Saison 1', 1.0)],
              D + 'Select__T_Playdata_Mozi_Season2.png': [('Saison 2', 1.0)], D + 'Select__T_Playdata_Mozi_Trial_01.png': [('Rang chrono', 1.0)],
              'Select__Story__Special__Textures__T_sel_VSType_mozi_04.png': [('VS M. Beckenbauer', 1.0)]}
    for f, parts in chrome.items():
        a = lire_in(f); H, W = a.shape[:2]; x0, x1, y0, y1 = boite_alpha(a)
        img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        caser(img, chrome_parts(parts, CHROME, 64), 4, W - 4, y0, y1 + 2, cmin=0.5); yield f, img
    f = 'Select__MenuBGCustomize__Texture__ItemParts__T_MenuCustom_ItemNameText_04.png'
    yield f, nom_liste(f, None, parts=[('Aire de Tatsumi', 1.0), ('(jour)', 0.8)])
    # sous-titres de chapitre et arcs (blanc uni) : mêmes mots que mozi2 / fin d'histoire
    S_ = 'Select__Story__StorySelInfo__Texture__T_SelStory_'
    # (14/12, test en jeu) l'original est un masque BLANC PUR sans cerne ni dégradé (le jeu ajoute l'ombre) : même rendu ici
    def blanc_pur(f, txt, police='gothique_b', it=0.0, cmin=0.55):
        a = lire_in(f); H, W = a.shape[:2]; ys, xs = np.where(a[..., 3] > 120); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        c = texte_couches(txt, police, 80, [], [(0, (255, 255, 255)), (1, (255, 255, 255))], it); c = c.crop(c.getbbox())
        k = (y1 - y0 + 1) / c.height; c = c.resize((max(1, int(c.width * k)), y1 - y0 + 1), Image.LANCZOS)
        larg = W - x0 - 2
        if c.width > larg:
            sx = larg / c.width
            if sx < cmin: k2 = sx / cmin; c = c.resize((max(1, int(c.width * k2)), max(1, int(c.height * k2))), Image.LANCZOS); sx = min(1, larg / c.width)
            c = c.resize((max(1, int(c.width * sx)), c.height), Image.LANCZOS)
        img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); img.alpha_composite(c, (int(x0), int(y1 + 1 - c.height))); return img
    for k in range(1, 11):
        f = S_ + 'InfoChapter%02d.png' % k; yield f, blanc_pur(f, 'Chapitre %d' % k, 'gothique_b')
    for k, txt in enumerate(['La veille', 'Défi', 'Choc', 'Assaut', 'Les forts', 'Duel décisif', 'Allumage', 'Les cracks', 'Alliance', 'Amour fou'], 1):
        f = S_ + 'InfoChapterSub%02d.png' % k; yield f, blanc_pur(f, txt, 'gothique', cmin=0.5)
    for k, txt in [(1, 'Arc Gunma'), (2, 'Arc Project D'), (3, 'Arc Project D'), (4, 'Arc Project D')]:
        f = S_ + 'InfoStoryType%02d.png' % k; yield f, blanc_pur(f, txt, 'gothique')
    # シーズン1 sur bande orange : lettres blanches effacées, « Saison 1 » blanc italique cerné de sombre
    f = D + 'T_Playdata_Trial_BaseWindow_CourseRecord_SeasonTitle01.png'; a = lire_in(f); H, W = a.shape[:2]
    # bande en dégradé horizontal : couleur de chaque colonne = médiane de ses pixels orangés (hors lettres et ombre), lissée
    z = a[1:37, 18:262, :3].astype(float); base = np.median(a[5:33, 270:330, :3].reshape(-1, 3), 0); bon = np.abs(z - base).max(-1) < 30
    cols = np.array([np.median(z[:, i][bon[:, i]], 0) if bon[:, i].sum() > 3 else [np.nan] * 3 for i in range(z.shape[1])])
    for k in range(3):
        v = cols[:, k]; ok = ~np.isnan(v); cols[:, k] = np.interp(np.arange(len(v)), np.where(ok)[0], v[ok])
    cols = cv2.blur(cols[None].astype(np.float32), (15, 1))[0]
    a[1:37, 18:262, :3] = np.broadcast_to(cols[None], (36, 244, 3)).astype(np.uint8)
    zal = a[1:37, 18:262, 3].astype(float)   # bande semi-transparente : l'opacité des lettres est ramenée à celle de la bande
    alc = np.array([np.median(zal[:, i][bon[:, i]]) if bon[:, i].sum() > 3 else np.nan for i in range(zal.shape[1])])
    ok = ~np.isnan(alc); alc = np.interp(np.arange(len(alc)), np.where(ok)[0], alc[ok])
    a[1:37, 18:262, 3] = np.minimum(zal, alc[None]).astype(np.uint8) if False else np.broadcast_to(alc[None], (36, 244)).astype(np.uint8)
    img = Image.fromarray(a)
    c = texte_couches('Saison 1', 'gothique', 40, [((40, 20, 5), 3)], [(0, (255, 255, 255)), (1, (235, 235, 235))], 0.2)
    caser(img, c.crop(c.getbbox()), 30, 240, 6, 33, centre=False); yield f, img
    # 東京都 sous « 1st » : lettres orangées cernées de brun
    f = D + 'T_Playdata_OnlineRank_HomareIcon_Kari.png'; a = lire_in(f)
    mk = np.zeros(a.shape[:2], np.uint8); mk[47:69, 35:98] = 1; al = a[..., 3].copy(); lama_ia(a, mk); a[..., 3] = al
    img = Image.fromarray(a)
    c = texte_couches('Tokyo', 'gothique', 40, [((70, 30, 0), 4)], [(0, (255, 235, 120)), (0.5, (255, 160, 20)), (1, (230, 100, 0))], 0.0)
    caser(img, c.crop(c.getbbox()), 38, 95, 49, 68); yield f, img
    # unités de bonus : 個 -> « pc », 回 -> « x » (cyan clair ; version _eff jaune pour la lueur)
    for n, txt in [('01', 'pc'), ('02', 'x')]:
        for suf, deg, halo in [('', [(0, (240, 255, 255)), (1, (225, 250, 255))], (0, 200, 230)),
                               ('_eff', [(0, (255, 230, 20)), (1, (255, 200, 0))], (255, 120, 0))]:
            f = 'Select__Continue__PlayStamp__Texture__T_Continue_BonusUnit%s%s.png' % (n, suf); W, H = Image.open(os.path.join(ICI, 'in', f)).size
            img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            c = lueur(texte_couches(txt, 'gothique', 40, [], deg, 0.0), halo, 3, 1.4, 1)
            caser(img, c.crop(c.getbbox()), 2, W - 2, 6, H - 6); yield f, img
    # aide sous le cercle : « キー左+右を長押し »
    f = 'Common__ReEntrySkip__Texture__T_Com_EntSkipBase.png'; a = lire_in(f)
    m = np.zeros(a.shape[:2], np.uint8); m[238:272, 92:264] = 1
    al = a[..., 3].copy(); lama_ia(a, m); a[..., 3] = al
    img = Image.fromarray(a)
    c = texte_couches('Maintiens gauche + droite', 'gothique', 40, [], [(0, (255, 255, 255)), (1, (240, 240, 240))], 0.0)
    caser(img, c.crop(c.getbbox()), 94, 262, 247, 266, centre=False, cmin=0.6); yield f, img

def vs_fonds_suite():
    """Les trois fonds VS restants (02, 08, 11) : mêmes réglages que vs_fonds (08 = 06/07, 11 = 09/10)."""
    return vs_fonds({'02': ((1340, 524, 420, 66), "L'élève de Takumi Fujiwara", (1235, 598, 450, 125), 'Kanata Katagiri'),
                     '08': ((1525, 533, 330, 58), 'Les assassins de Tokyo', (1222, 602, 625, 92), 'Les deux de Tokyo'),
                     '11': ((1575, 383, 235, 42), 'Les assassins de Tokyo', (1355, 418, 455, 82), 'Les deux de Tokyo')})

def eveil_rivaux():
    """« ~覚醒~ » (éveil) des vignettes VS, « 撃破!! », écran de déblocage des rivaux Ténor."""
    CHR = [(0, (255, 255, 255)), (0.45, (235, 238, 245)), (0.55, (165, 170, 185)), (1, (240, 242, 248))]
    def eveil(t):   # même rendu que vs_fonds
        c = texte_couches('~Éveil~', 'serif_gi', t, [((0, 0, 0), max(3, t // 14))], CHR, 0.0)
        return lueur(ombre(c, max(2, t // 30), max(2, t // 24), 3, (0, 0, 0), 0.9), (255, 200, 90), max(3, t // 19), 0.7, 2)
    f = 'Select__Story__Special__Textures__T_Special_mode_AwakenText.png'; W, H = Image.open(os.path.join(ICI, 'in', f)).size
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); c = eveil(120); c = c.resize((W - 6, int(c.height * (W - 6) / c.width)), Image.LANCZOS)
    img.alpha_composite(c, (3, (H - c.height) // 2)); yield f, img
    P = 'Select__Story__Special__Textures__T_Special_mode_VSType_Select_BG%s.png'
    for n, box in [('09', (192, 66, 184, 76)), ('10', (190, 58, 182, 88)), ('11', (190, 58, 182, 88))]:
        f = P % n; a = lire_in(f)
        mk = masque_gris(a, [box], smax=55, clair=95, sombre=45, ferme=15, dil=7)
        al = a[..., 3].copy(); lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a)
        x, y, w, h = box; c = eveil(60); k = min(w / c.width, h * 1.1 / c.height)
        c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)
        img.alpha_composite(c, (x + (w - c.width) // 2, y + (h - c.height) // 2)); yield f, img
    # 撃破!! : feu (blanc -> jaune -> orange -> rouge), cerne noir et liseré blanc, comme « Débloqué !! » de fin d'histoire
    FEU = [(0, (255, 235, 120)), (0.35, (255, 150, 10)), (0.7, (230, 40, 0)), (1, (150, 0, 0))]
    f = 'SpecialClear__Texture__T_SpecialClear_Destroy.png'
    fn = lambda t: ombre(texte_couches('Vaincu !!', 'gothique', t, [((0, 0, 0), max(7, t // 6)), ((255, 255, 255), max(5, t // 9))], FEU, 0.0), 3, 4, 3, (0, 0, 0), 0.6)
    yield f, titre_style(f, 'x', fn, marge=6, cond=0.62)
    # rivaux Ténor : violet -> bleu (relevé sur 強豪Lv. / 解放!!), cerne blanc puis sombre
    VIO = [(0, (250, 120, 230)), (0.45, (190, 60, 220)), (0.7, (90, 70, 230)), (1, (40, 60, 200))]
    T = 'TheoryStrongRivalRelease__Textures__T_TheoryStrongRivalRelease_'
    for n, txt in [('Level', 'Rivaux Lv.'), ('Level_Release', 'Débloqué !!')]:
        f = T + n + '.png'
        fn = lambda t, x=txt: ombre(texte_couches(x, 'gothique', t, [((30, 10, 50), max(7, t // 6)), ((255, 255, 255), max(5, t // 9))], VIO, 0.0), 3, 4, 3, (0, 0, 0), 0.6)
        yield f, titre_style(f, 'x', fn, marge=6, cond=0.62)
    f = T + 'Release_Mode.png'; FEU2 = [(0, (255, 240, 120)), (0.5, (255, 170, 30)), (1, (230, 60, 0))]
    fn = lambda t: ombre(texte_couches('Rivaux Ténor débloqués !!', 'gothique', t, [((255, 255, 255), max(4, t // 10)), ((60, 10, 0), max(2, t // 16))], FEU2, 0.0), 2, 3, 2, (0, 0, 0), 0.6)
    yield f, titre_style(f, 'x', fn, marge=6, cond=0.62)

def tampons_chat_suite():
    """Quatre tampons de chat restants : colonne japonaise effacée, lignes françaises centrées (comme les tampons validés)."""
    P = 'Common__ChatStamp__Texture__T_ChatStamp_%s.png'
    BL = [(0, (255, 255, 255)), (1, (255, 255, 255))]; NO = [(0, (10, 10, 10)), (1, (10, 10, 10))]
    #   n : (colonne d'origine x0, y0, x1, y1), lignes, zone d'écriture (x0, y0, x1, y1), remplissage, cerne
    D = {'0418': ((222, 88, 300, 400), ['Un youkai', 'suspect !'], (170, 150, 335, 350), BL, (10, 10, 10)),
         '0429': ((212, 85, 302, 452), ['No', 'problem'], (150, 150, 350, 370), BL, (10, 10, 10)),
         '0446': ((212, 85, 302, 452), ['La', 'ferme'], (150, 150, 350, 370), BL, (10, 10, 10)),
         '0458': ((190, 100, 320, 395), ['Salut'], (160, 190, 350, 310), NO, None)}
    for n, ((x0, y0, x1, y1), lignes, (zx0, zy0, zx1, zy1), deg, cont) in D.items():
        f = P % n; a = lire_in(f); al = a[..., 3].copy()
        z = a[y0:y1, x0:x1, :3].astype(int)
        t = (z.min(-1) > 200) | (z.max(-1) < 60) if n != '0458' else (z.max(-1) < 120)
        mk = np.zeros(a.shape[:2], np.uint8); mk[y0:y1, x0:x1] = t
        mk = cv2.dilate(cv2.morphologyEx(mk, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), np.ones((5, 5), np.uint8))
        lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a)
        cs = [texte_couches(l, 'gothique', 80, [(cont, 9)] if cont else [], deg, 0.0) for l in lignes]
        cs = [c.crop(c.getbbox()) for c in cs]
        pas = int(max(c.height for c in cs) * 1.15); bw = max(c.width for c in cs)
        bloc = Image.new('RGBA', (bw, pas * (len(cs) - 1) + cs[-1].height), (0, 0, 0, 0))
        for j, c in enumerate(cs): bloc.alpha_composite(c, ((bw - c.width) // 2, j * pas))
        k = min((zx1 - zx0) / bloc.width, (zy1 - zy0) / bloc.height, 1.2)
        bloc = bloc.resize((int(bloc.width * k), int(bloc.height * k)), Image.LANCZOS)
        img.alpha_composite(bloc, ((zx0 + zx1 - bloc.width) // 2, (zy0 + zy1 - bloc.height) // 2)); yield f, img

def tips_annonces():
    """Deux bannières d'astuces : « シーズン2開幕! » et « 東方Project コラボ 第2弾 開催中! »."""
    C = 'Common__Tips__Texture__T_Tips_'
    # Saison 2 : grandes lettres vertes en biais, cerne blanc puis vert sombre
    f = C + 'NewSeason_01.png'; a = lire_in(f); H, W = a.shape[:2]
    z = a[..., :3].astype(int); vert = (z[..., 1] > z[..., 0] + 25) & (z[..., 1] > z[..., 2] + 10)
    poly = np.zeros((H, W), np.uint8); cv2.fillPoly(poly, [np.array([(135, 505), (990, 375), (1200, 325), (1200, 525), (135, 705)], np.int32)], 1)
    mk = poly   # tout le bandeau de lettres : le nouveau titre le recouvre presque entièrement
    lama_ia(a, mk); img = Image.fromarray(a)
    VERT = [(0, (230, 255, 160)), (0.4, (120, 230, 60)), (0.75, (30, 160, 40)), (1, (10, 110, 40))]
    c = texte_couches('La saison 2 commence !', 'gothique', 150, [((15, 70, 30), 18), ((255, 255, 255), 11)], VERT, 0.2)
    c = ombre(c, 6, 8, 4, (0, 0, 0), 0.5)
    poser_txt(img, c, 668, 532, 'c', 9, 1080); yield f, img
    # Touhou : bandeau du bas réécrit (serif bordeaux, blanc italique, cyan, blanc)
    f = C + 'Tohou2nd_Tips_01.png'; a = lire_in(f)
    mk = np.zeros(a.shape[:2], np.uint8)
    for x, y, w, h in [(42, 512, 465, 84), (515, 522, 180, 66), (708, 492, 312, 116), (1026, 522, 222, 70)]: mk[y:y + h, x:x + w] = 1
    lama_ia(a, mk); img = Image.fromarray(a)
    t1 = texte_couches('Touhou Project', 'serif_g', 70, [((255, 245, 235), 5)], [(0, (120, 20, 20)), (1, (70, 0, 0))], 0.0)
    poser_txt(img, ombre(t1, 2, 3, 2, (0, 0, 0), 0.5), 52, 556, 'g', 0, 440)
    BLI = [(0, (255, 255, 255)), (1, (235, 235, 240))]
    poser_txt(img, ombre(texte_couches('collab', 'gothique', 54, [((40, 10, 20), 5)], BLI, 0.18), 2, 3, 2, (0, 0, 0), 0.5), 605, 556, 'c', 0, 170)
    CY = [(0, (230, 255, 255)), (0.45, (90, 235, 240)), (0.6, (20, 190, 210)), (1, (120, 250, 240))]
    poser_txt(img, ombre(texte_couches('2e édition', 'gothique', 92, [((10, 40, 60), 7), ((255, 255, 255), 4)], CY, 0.12), 3, 4, 3, (0, 0, 0), 0.5), 864, 552, 'c', 0, 300)
    poser_txt(img, ombre(texte_couches('en cours !', 'gothique', 54, [((40, 10, 20), 5)], BLI, 0.0), 2, 3, 2, (0, 0, 0), 0.5), 1136, 556, 'c', 0, 215)
    yield f, img

def titres_anglais():
    """(14/12, test en jeu) Titres d'écran en anglais (SHOP, STORY SELECT, CONTINUE…) traduits : capitales chromées très penchées,
    cerne gris très sombre, même relevé que les originaux (cf. CHROME), calés sur la hauteur et le bord gauche des lettres d'origine."""
    T = {'Common__MenuTitle__T_MenuTitle_AvatarShop.png': 'BOUTIQUE AVATAR',
         'Common__MenuTitle__T_MenuTitle_CarRelatedCustomize.png': 'PERSO. DE LA VOITURE',
         'Common__MenuTitle__T_MenuTitle_ChangeName.png': 'CHANGER DE NOM',
         'Common__MenuTitle__T_MenuTitle_Customize.png': 'PERSONNALISATION',
         'Common__MenuTitle__T_MenuTitle_LevelSelect.png': 'CHOIX DU NIVEAU',
         'Common__MenuTitle__T_MenuTitle_NameEntry.png': 'SAISIE DU NOM',
         'Common__MenuTitle__T_MenuTitle_PlayerCustomize.png': 'PERSO. DU PILOTE',
         'Common__MenuTitle__T_MenuTitle_SelectPartner.png': 'CHOIX DU PARTENAIRE',
         'Common__MenuTitle__T_MenuTitle_SelectRace.png': 'CHOIX DU DUEL',
         'Common__MenuTitle__T_MenuTitle_SelectRival.png': 'CHOIX DU RIVAL',
         'Common__MenuTitle__T_MenuTitle_Shop.png': 'BOUTIQUE',
         'Common__MenuTitle__T_MenuTitle_ShopCustomize.png': 'BOUTIQUE & PERSO.',
         'Common__MenuTitle__T_MenuTitle_StampCustomize.png': 'PERSO. DES TAMPONS',
         'Common__MenuTitle__T_MenuTitle_StartMenu.png': 'MENU PRINCIPAL',
         'Common__MenuTitle__T_MenuTitle_TitleCustomize.png': 'PERSO. DU TITRE',
         'Common__MenuTitle__T_MenuTitle_VSLvSelect.png': 'CHOIX DU VS Lv.',
         'Common__MenuTitle__T_MenuTitle_VSSelect.png': 'CHOIX DU VS',
         'AvtCustom__Texture__Chat__T_ChatCustom_Title.png': 'TAMPONS DE CHAT',
         'AvtCustom__Texture__T_AvtCustom_Title.png': "PERSO. DE L'AVATAR",
         'Config__Texture__T_MenuTitle_Config.png': 'RÉGLAGES',
         'Customize__KeychainCustom__Texture__T_KeyChainCustom_Title.png': 'ACCESSOIRES DE VOITURE',
         'Select__AuraCustomize__Texture__aura_custmize_title_01.png': "PERSO. DE L'AURA",
         'Select__ConfigPlayData__PlayData__Texture__T_Playdata_Select_Title.png': 'DONNÉES DE JEU',
         'Select__ConfigPlayData__Texture__T_MenuTitle_ConfigPlaydata.png': 'RÉGLAGES & DONNÉES',
         'Select__Continue__Texture__continue_title.png': 'CONTINUER',
         'Select__Course__Texture__course_select_title_01.png': 'CHOIX DU TRACÉ',
         'Select__DressUpShop__Texture__dress_shop_title_01.png': "BOUTIQUE D'HABILLAGE",
         'Select__DressUpShop__Texture__dress_shop_title_02.png': 'HABILLAGE',
         'Select__MenuBGCustomize__Texture__T_MenuTitle_MenuCustmize.png': 'PERSO. DU FOND DE MENU',
         'Select__MeterCustomize__Texture__meter_custmize_title_01.png': 'PERSO. DU COMPTEUR',
         'Select__Mode__Select__Texture__mode_select_title_01.png': 'CHOIX DU MODE',
         'Select__PaperCupCustomize__Texture__T_Cup_Customize_Title.png': 'PERSO. DU GOBELET',
         'Select__Story__select__Texture__story_select_title_01.png': "TYPE D'HISTOIRE",
         'Select__Story__select__Texture__story_select_title_02.png': 'CHOIX DU CHAPITRE',
         'Select__Story__select__Texture__story_select_title_03.png': "CHOIX DE L'HISTOIRE",
         'Select__Story__select__Texture__story_select_title_04.png': 'CHOIX DE LA DIFFICULTÉ',
         'Select__Tuning__Texture__tuning_select_title_01.png': 'PRÉPARATION'}
    for f, txt in T.items():
        o = lire_in(f); H, W = o.shape[:2]; ys, xs = np.where(o[..., 3] > 200)
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); bh = y1 - y0 + 1
        def rend(t_):
            c_ = ombre(texte_couches(t_, 'gothique', 64, [((38, 38, 38), 7)], CHROME, 0.28), 2, 3, 3, (0, 0, 0), 0.55); return c_.crop(c_.getbbox())
        def dur(c_):   # boîte des pixels presque opaques (sans la frange d'ombre)
            return c_.getchannel('A').point(lambda v: 255 if v > 200 else 0).getbbox()
        c = rend(txt); ref = dur(rend('HIX'))
        bb = dur(c); k = bh / (ref[3] - ref[1])   # échelle prise sur la hauteur des capitales (les accents dépassent au-dessus, comme d'habitude)
        w = c.width * k; larg = W - x0 - 2; sx = min(1.0, larg / w)
        if sx < 0.5: k *= max(sx / 0.5, 0.75); w = c.width * k; sx = min(1.0, larg / w)
        c = c.resize((max(1, int(c.width * k * sx)), max(1, int(c.height * k))), Image.LANCZOS)
        img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); img.alpha_composite(c, (int(x0), int(y1 + 1 - bb[3] * k)))
        yield f, img

def types_trace_suite():
    """(14/12, test en jeu) Icônes de type de tracé du choix de course restées en japonais (car_logo_01_12…17),
    même rendu que types_trace (validé), et le bouton « スタンプ獲得条件 »."""
    def lire(f): return np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))
    def legende(a, y0, y1, txt):
        a[y0:y1 + 1] = 0; img = Image.fromarray(a); W = a.shape[1]
        c = texte_couches(txt, 'gothique', 60, [((0, 0, 0), 9)], [(0, (255, 255, 255)), (1, (236, 236, 236))], 0.15)
        c = c.crop(c.getbbox()); caser(img, c, 6, W - 6, y0 - 1, y1 + 1, cmin=0.6)
        return np.array(img)
    def etiquette(a, x0, y0, x1, y1, txt):   # « 高速 » blanc sur le carré violet -> « VIT » (comme course_sel_icon_06 validé)
        w, h = x1 - x0, y1 - y0; bx0, bx1, by0, by1 = x0 + int(0.1 * w), x1 - int(0.1 * w), y0 + int(0.04 * h), y0 + int(0.38 * h)
        z = a[y0 + int(0.5 * h):y1 - int(0.1 * h), x0 + int(0.1 * w):x1 - int(0.1 * w), :3].reshape(-1, 3).astype(int)
        lum = z.mean(1); fond = np.median(z[lum > np.percentile(lum, 40)], 0).astype(np.uint8)
        bande = a[by0:by1, bx0:bx1, :3].reshape(-1, 3).astype(int)   # couleur des lettres d'origine (« 高速 » : brun-noir)
        enc = bande[np.abs(bande - fond.astype(int)).sum(1) > 200]; coul = tuple(int(v) for v in np.median(enc, 0)) if len(enc) else (40, 30, 40)
        a[by0:by1, bx0:bx1, :3] = fond; img = Image.fromarray(a)
        c = texte_couches(txt, 'gothique_b', 60, [], [(0, coul), (1, coul)], 0.0); c = c.crop(c.getbbox())
        caser(img, c, bx0 + int(0.04 * w), bx1 - int(0.04 * w), y0 + int(0.1 * h), y0 + int(0.31 * h), cmin=0.5)
        return np.array(img)
    C = 'Select__Course__Texture__icon__car_logo_01_'
    for n, leg in [('12', 'Pour les descentes'), ('13', 'Pour sens gauche/droit et aller/retour'), ('14', 'Pour les montées')]:
        f = C + n + '.png'; yield f, Image.fromarray(legende(lire(f), 76, 99, leg))
    f = C + '16.png'; a = etiquette(lire(f), 128, 2, 200, 75, 'VIT'); yield f, Image.fromarray(legende(a, 76, 99, 'Pour les tracés rapides'))
    f = C + '17.png'; a = lire(f); H, W = a.shape[:2]; img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c = texte_trame('Conseillé', 110, it=0.0, haut=(255, 255, 255), bas=(70, 70, 74), pas=7)
    ys, xs = np.where(a[..., 3] > 120); caser(img, c.crop(c.getbbox()), xs.min(), xs.max(), ys.min(), ys.max()); yield f, img
    # スタンプ獲得条件 : lettres blanches à halo cyan (0,235,251) sur fond transparent
    f = 'Select__Continue__PlayStamp__Texture__continue_stamp_title.png'; a = lire(f); H, W = a.shape[:2]
    ys, xs = np.where(a[..., 3] > 200); img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c = texte_couches('Conditions des tampons', 'gothique_b', 60, [], [(0, (255, 255, 255)), (1, (255, 255, 255))], 0.0)
    caser(img, c.crop(c.getbbox()), max(3, xs.min()), min(W - 3, xs.max()), ys.min(), ys.max(), cmin=0.5)
    al = np.array(img)[..., 3].astype(np.float32) / 255
    g = np.clip(cv2.GaussianBlur(cv2.dilate(al, np.ones((3, 3), np.uint8)), (0, 0), 2.2) * 1.5, 0, 1) * 0.75
    o = np.zeros((H, W, 4), np.float32); o[..., :3] = np.array((0, 235, 251), np.float32) * (1 - al[..., None]) + 255 * al[..., None]
    o[..., 3] = np.maximum(al, g) * 255; yield f, Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))

def releve_style(a, boite=None):
    """Relève le style d'un logo : dégradé vertical du remplissage (intérieur des lettres), couleur du cerne, épaisseur du cerne."""
    al = a[..., 3] > 200
    if boite: x0, y0, x1, y1 = boite; m = np.zeros_like(al); m[y0:y1, x0:x1] = al[y0:y1, x0:x1]; al = m
    d = cv2.distanceTransform(al.astype(np.uint8), cv2.DIST_L2, 3)
    z = a[..., :3].astype(int); lum = z.mean(-1)
    bord = al & (d <= 2); sel = bord & (lum < np.percentile(lum[bord], 40)) if bord.sum() else bord
    cerne = np.median(z[sel], 0) if sel.sum() else np.array([20, 20, 20])
    # intérieur = pixels nettement plus clairs que le cerne
    inte = al & (np.abs(z - cerne).sum(-1) > 120)
    if inte.sum() < 50: inte = al & (lum > np.percentile(lum[al], 55))
    ys = np.where(inte.any(1))[0]; y0, y1 = ys.min(), ys.max(); deg = []
    for t in np.linspace(0, 1, 9):
        y = int(y0 + t * (y1 - y0)); r = z[max(y0, y - 1):y + 2][inte[max(y0, y - 1):y + 2]]
        if len(r): deg.append((float(t), tuple(int(v) for v in np.median(r, 0))))
    # épaisseur du cerne : profondeur moyenne de la couche sombre
    ep = max(2, int(round(np.median(d[al & ~inte & (d > 0)]) * 2))) if (al & ~inte).sum() else 3
    return deg, tuple(int(v) for v in cerne), ep

def logos_anglais():
    """(14/12, test en jeu) Logos de résultat et d'état en anglais : style relevé sur chaque original (dégradé, cerne),
    halos « Eff » refaits à partir de la forme des nouvelles lettres."""
    def poser(f, txt, police='gothique', it=0.2, boite=None, deg=None, cerne=None, ep=None, ombre_=True, blanc=False):
        a = lire_in(f); H, W = a.shape[:2]; d_, c_, e_ = releve_style(a)
        deg = deg or d_; cerne = cerne or c_; ep = ep or e_
        ys, xs = np.where(a[..., 3] > 120); x0, x1, y0, y1 = boite or (xs.min(), xs.max(), ys.min(), ys.max())
        e = max(4, int(ep * 120 / max(1, y1 - y0)))
        st = ([((255, 255, 255), e + 6)] if blanc else []) + [(cerne, e)]   # CLEAR!! / COMPLETE!! : liseré blanc autour du cerne sombre
        c = texte_couches(txt, police, 120, st, deg, it)
        if ombre_: c = ombre(c, 3, 4, 3, (0, 0, 0), 0.45)
        c = c.crop(c.getbbox()); img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        caser(img, c, x0, x1, y0, y1, cmin=0.55); return img
    def eff(f_base_img, f_eff, coul=None):
        e = lire_in(f_eff); H, W = e.shape[:2]
        z = e[..., :3].astype(float); lum = z.mean(-1)
        coul = coul or tuple(int(v) for v in np.median(z[(lum > 60) & (lum < 200)], 0))
        b = np.array(f_base_img.resize((W, H), Image.LANCZOS) if f_base_img.size != (W, H) else f_base_img)[..., 3].astype(np.float32) / 255
        b = np.clip((b - 0.6) / 0.4, 0, 1)   # sans la frange d'ombre portée
        coeur = cv2.GaussianBlur(b, (0, 0), 0.7); halo = cv2.GaussianBlur(cv2.dilate(b, np.ones((3, 3), np.uint8)), (0, 0), max(2.5, H / 30))
        out = np.zeros((H, W, 3), np.float32)
        out += np.array(coul, np.float32) * np.clip(halo * 1.6, 0, 1)[..., None]
        out = out * (1 - coeur[..., None]) + 255 * coeur[..., None]
        o = np.zeros((H, W, 4), np.uint8); o[..., :3] = np.clip(out, 0, 255); o[..., 3] = 255
        return Image.fromarray(o)
    R = 'Race__Story__Texture__T_Race_StoryLogo_'; O = 'Result__Texture__online__T_Rslt_'
    for base, effn, txt in [(R + 'Cleared.png', R + 'Cleared_BaseEffect.png', 'RÉUSSI !'),
                            (R + 'Failed.png', R + 'Failed_BaseEffect.png', 'ÉCHEC'),
                            (O + 'Logo1_WinBase.png', O + 'Logo1_WinBaseEff.png', 'VICTOIRE !'),
                            (O + 'Logo2_WinBase.png', O + 'Logo2_WinBase_Eff.png', 'DÉFAITE'),
                            (O + 'Logo3_Cleared.png', O + 'Logo3_Cleared_Eff.png', 'RÉUSSI !'),
                            (O + 'Logo4_Failed.png', O + 'Logo4_Failed_Eff.png', 'ÉCHEC')]:
        img = poser(base, txt, it=0.3); yield base, img; yield effn, eff(img, effn)
    f = 'Reward__BattleGift__Texture__T_BattleGift_CompLogo.png'; yield f, poser(f, 'COMPLET!!', it=0.05, blanc=True)
    f = 'StoryClear__Texture__T_StoryClear_ClearLogo.png'; yield f, poser(f, 'RÉUSSI!!', it=0.0, blanc=True)
    f = 'Race__Time__Texture__Number__T_Race_OverTimeLogo.png'
    img = poser(f, 'Temps dépassé', it=0.0, ombre_=False, deg=[(0, (255, 255, 250)), (1, (250, 250, 236))], cerne=(78, 84, 87), ep=5); yield f, img
    f2 = 'Race__Time__Texture__Number__T_Race_OverTimeLogoEff.png'; e = lire_in(f2); H, W = e.shape[:2]
    big = Image.new('RGBA', (W, H), (0, 0, 0, 0)); big.alpha_composite(img, ((W - img.width) // 2, (H - img.height) // 2))
    al = np.array(big)[..., 3].astype(np.float32) / 255; g = np.clip(cv2.GaussianBlur(cv2.dilate(al, np.ones((3, 3), np.uint8)), (0, 0), 3.5) * 1.6, 0, 1)
    o = np.zeros((H, W, 4), np.float32); o[..., :3] = np.array((250, 235, 90), np.float32) * (1 - al[..., None]) + 255 * al[..., None]
    o[..., 3] = np.maximum(al, g) * 255; yield f2, Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))
    # Infos du choix de tracé : « YOU » / « RIVAL »
    for f, txt in [('Select__Course__Texture__course_sel_bg__course_sel_win_info_title.png', 'TOI'),
                   ('Select__Course__Texture__course_sel_bg__course_sel_win_info_title03.png', 'RIVAL')]:
        a = lire_in(f); H, W = a.shape[:2]; z = a[..., :3].astype(int)
        # pastille unie (bleu ou rouge vif) cernée de gris ; lettres sombres : on repeint l'intérieur ligne par ligne
        cols, n = np.unique(z[a[..., 3] > 250].reshape(-1, 3), axis=0, return_counts=True); pil = cols[n.argmax()]
        dedans = np.zeros((H, W), bool)
        for y in range(H):
            xx = np.where((np.abs(z[y] - pil).sum(-1) < 30) & (a[y, :, 3] > 250))[0]
            if len(xx) > 4: dedans[y, xx.min():xx.max() + 1] = True
        lettres = dedans & (np.abs(z - pil).sum(-1) > 60); ys, xs = np.where(lettres)
        coul = tuple(int(v) for v in np.median(z[lettres & (z.sum(-1) < 200)], 0))
        a[..., :3][dedans] = pil
        img = Image.fromarray(a); c = texte_couches(txt, 'gothique_b', 40, [], [(0, coul), (1, coul)], 0.0)
        caser(img, c.crop(c.getbbox()), xs.min(), xs.max(), ys.min(), ys.max(), cmin=0.6); yield f, img

# ---------------------------------------------------------------------------------------------
# Typographie des textes générés par le jeu (relevée dans les assets le 14/12, après le test en jeu)
#  - police : composite /Game/IND/UI/Font/Lisenced/NewRodinProN = SEGA_NewRodinN_v2 en 4 graisses (M, DB, B, EB),
#    utilisée par WBP_Story_Sel_Focus, WBP_Result_StoryIndex, WBP_SelectStory_Master, WBP_Story_NextEpisodePreview
#    (ce dernier mélange aussi FOT-MATISSEPRON-DB et SEGA_ModeMinA_v2-B, deux polices à empattements) ;
#  - couleur : matériau M_Font (instances MI_Font_02, M_Font_02_Inst) qui plaque une texture 32 px en dégradé vertical
#    sur la hauteur de la ligne : T_FontTex_02 (argent), T_FontTex_01 (or), T_Race_FontTex (course) ; MI_TextColor1 = blanc uni ;
#  - contour et ombre : réglés dans chaque widget (FontOutlineSettings), en propriétés non versionnées que je ne sais pas
#    décoder sans les schémas : valeurs relevées à l'œil sur les captures et les textures voisines (cerne gris très sombre).
JEU_UFONT = '@RACINE@/idac150/outils-pak/ufont/'
JEU_POLICES = {g: JEU_UFONT + 'SEGA_NewRodinN_v2_%s.ufont' % g for g in ('M', 'DB', 'B', 'EB')}
JEU_POLICES.update({'matisse': JEU_UFONT + 'FOT-MATISSEPRON-DB.ufont', 'modemin': JEU_UFONT + 'SEGA_ModeMinA_v2-B.ufont'})

def _degrade_tex(f):
    a = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGB')); x = a.shape[1] // 2; n = a.shape[0]
    return [(y / (n - 1), tuple(int(v) for v in a[y, x])) for y in range(n)]

JEU_STYLES = {   # dégradé (texture du jeu), graisse, contour (couleur, épaisseur en fraction de la taille), italique
    'argent': ('Matching__Texture__T_FontTex_02.png', 'B', ((37, 37, 37), 0.09), 0.0),
    'or': ('Matching__Texture__T_FontTex_01.png', 'B', ((60, 35, 0), 0.09), 0.0),
    'course': ('Race__Texture__T_Race_FontTex.png', 'B', ((37, 37, 37), 0.09), 0.0),
    'blanc': (None, 'B', ((37, 37, 37), 0.09), 0.0),
}

def texte_jeu(txt, style='argent', t=64, graisse=None, contour=None, italique=None, ombre_=True):
    """Écrit txt comme le jeu écrit ses textes dynamiques (police NewRodin, dégradé du matériau M_Font)."""
    tex, g, ct, it = JEU_STYLES[style]
    deg = _degrade_tex(tex) if tex else [(0, (255, 255, 255)), (1, (255, 255, 255))]
    ct = contour if contour is not None else ct; it = it if italique is None else italique
    couches = [(ct[0], max(2, int(round(ct[1] * t))))] if ct else []
    c = texte_couches(txt, JEU_POLICES.get(graisse or g, graisse or g), t, couches, deg, it)
    if ombre_: c = ombre(c, 2, 3, 3, (0, 0, 0), 0.5)
    return c.crop(c.getbbox())

def planche_typo_jeu():
    """Planche : les 3 textures de dégradé du jeu et un exemple de texte dans chaque style."""
    L = []
    for st in ('argent', 'or', 'course', 'blanc'):
        for txt, g in (('Épisode 1 La rencontre', 'B'), ('Format : Duel / Départ lancé', 'DB')):
            L.append((st, txt, texte_jeu(txt, st, 56, graisse=g)))
    W = max(c.width for _, _, c in L) + 40; H = sum(c.height + 16 for _, _, c in L) + 20
    img = Image.new('RGBA', (W, H), (52, 70, 98, 255)); y = 10
    for st, txt, c in L: img.alpha_composite(c, (20, y)); y += c.height + 16
    yield 'typo_jeu_exemples.png', img

def credits_invite():
    """(14/12 soir) FREE PLAY → JEU LIBRE, CREDIT(S) → CRÉDIT(S), GUEST → INVITÉ (style relevé sur l'original)."""
    # Monnayeur : lettres jaunes (254,212,0) à cerne gris très sombre (38,38,38) ~2 px, petite ombre
    for f, txt in [('Common__Credit__Texture__T_ComCredit_Unit2.png', 'CRÉDIT(S)'), ('Common__Credit__Texture__T_ComCredit_Unit3.png', 'JEU LIBRE')]:
        a = lire_in(f); H, W = a.shape[:2]; ys, xs = np.where(a[..., 3] > 200)
        c = texte_couches(txt, 'gothique', 80, [((38, 38, 38), 12)], [(0, (254, 212, 0)), (1, (254, 212, 0))], 0.0)
        c = ombre(c, 2, 3, 2, (38, 38, 38), 0.6); c = c.crop(c.getbbox())
        img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); caser(img, c, xs.min(), W - 1, ys.min(), ys.max() + 1, centre=False, cmin=0.7)
        yield f, img

def logo_invite():
    """(14/12 soir) Logos des grades invité : « G » → « I », étiquette « GUEST » → « INVITÉ » (même style)."""
    # Grade invité : étiquette « GUEST » (crème 230,230,207 / cerne brun 153,119,98 / bord noir / relief brun 102,87,76), très penchée
    for f in ['Common__Grade__Texture__T_Com_GradeRank_00_Guest.png', 'Common__Grade__Texture_s__T_Com_GradeRank_s00_Guest.png']:
        a = lire_in(f); H, W = a.shape[:2]; k = W / 600
        x0, y0, x1, y1 = int(212 * k), int(343 * k), int(590 * k), int(462 * k)
        # (retour du 14/12) le gros « G » de Guest devient un « I » d'Invité, refait dans le même style :
        # face crème (230,230,207), liseré beige-gris (180,180,162), bord brun (102,87,76), relief brun vers la droite et le bas
        ys_, xs_ = np.where(a[..., 3] > 128); gx0, gy0 = xs_.min(), ys_.min(); gh = int(360 * k)
        # « I » dessiné : fût penché aux coins arrondis, mêmes épaisseurs que le G (mesurées à 600 px : liseré ~14, bord ~8, relief ~26)
        S4 = 4; hh = int(330 * k) * S4; ww = int(112 * k) * S4; pen = int(0.24 * hh)
        def couche(e):
            cv = np.zeros((hh + 2 * 60 * S4, ww + pen + 2 * 60 * S4), np.uint8); ox = oy = 60 * S4
            pts = np.array([[ox + pen, oy], [ox + pen + ww, oy], [ox + ww, oy + hh], [ox, oy + hh]], np.int32)
            cv2.fillConvexPoly(cv, pts, 255); r = int(16 * k * S4)
            cv = cv2.erode(cv, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
            cv = cv2.dilate(cv, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * (r + e) + 1, 2 * (r + e) + 1)))
            return cv
        b_ = couche(int(22 * k * S4)); g_ = couche(int(14 * k * S4)); f_ = couche(0)
        Hh, Ww = f_.shape; o = np.zeros((Hh, Ww, 4), np.float32)
        ext = np.zeros_like(b_)
        for d in range(0, int(26 * k * S4), S4): ext = np.maximum(ext, np.roll(np.roll(b_, d, 1), int(d * 0.35), 0))
        for m_, col in ((ext, (102, 87, 76)), (b_, (102, 87, 76)), (g_, (180, 180, 162)), (f_, (230, 230, 207))):
            al = m_.astype(np.float32)[..., None] / 255; o[..., :3] = o[..., :3] * (1 - al) + np.array(col, np.float32) * al; o[..., 3:] = np.maximum(o[..., 3:], al * 255)
        rel = Image.fromarray(o.astype(np.uint8)); rel = rel.crop(rel.getbbox()); rel = rel.resize((rel.width // S4, rel.height // S4), Image.LANCZOS)
        img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); img.alpha_composite(rel, (int(gx0 + 110 * k), int(gy0)))
        hb = (y1 - y0)
        c = texte_couches('INVITÉ', 'gothique', 200, [((0, 0, 0), 32), ((153, 119, 98), 24)], [(0, (232, 232, 210)), (1, (226, 226, 203))], 0.3)
        c = c.crop(c.getbbox())
        rel = Image.new('RGBA', (c.width + 14, c.height + 14), (0, 0, 0, 0))
        m = c.getchannel('A'); sh = Image.new('RGBA', c.size, (102, 87, 76, 0)); sh.putalpha(m)
        for d in range(1, 13): rel.alpha_composite(sh, (d, d))
        sh2 = Image.new('RGBA', c.size, (0, 0, 0, 0)); sh2.putalpha(m); rel.alpha_composite(sh2, (13, 13)); rel.alpha_composite(c, (0, 0))
        rel = rel.crop(rel.getbbox())
        kk = min((x1 - x0) / rel.width, hb * 1.12 / rel.height)   # couvre toute l'ancienne étiquette
        rel = rel.resize((max(1, int(rel.width * kk)), max(1, int(rel.height * kk))), Image.LANCZOS)
        img.alpha_composite(rel, (x1 - rel.width, y1 - rel.height))
        yield f, img

def _chrome_lignes(txt, W, H, x0, x1, y0, y1):
    """Nom chromé (style des menus) sur 1 ou 2 lignes : on garde la mise en page qui donne les plus grosses lettres."""
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bh = y1 - y0; bw = W - 8
    def haut(c, hb):  # hauteur obtenue dans une case hb x bw, compression horizontale jusqu'à 0.75
        return min(hb, hb * min(1.0, bw / (c.width * hb / c.height) / 0.75))
    c1 = chrome_parts([(txt, 1.0)]); opts = [(haut(c1, bh), None)]
    mots = txt.split(' '); hh = min(H - 4, max(bh, int(H * 0.86))); g = int(hh * 0.04); hl = (hh - g) // 2
    for i in range(1, len(mots)):
        a, b = chrome_parts([(' '.join(mots[:i]), 1.0)]), chrome_parts([(' '.join(mots[i:]), 1.0)])
        bonus = 1.08 if mots[i].startswith('(') or mots[i - 1].endswith('/') else 1.0
        opts.append((min(haut(a, hl), haut(b, hl)) * 0.92 * bonus, (a, b)))
    h, l2 = max(opts, key=lambda o: o[0])
    if l2 is None:
        caser(img, c1, 4, W - 4, y0, y1, cmin=0.75); return img
    a, b = l2; yc = (y0 + y1) // 2; ya = max(2, yc - hh // 2)
    k = hl / max(a.height, b.height); k = min(k, bw / (max(a.width, b.width) * 0.75))   # même échelle pour les deux lignes
    for c, yy in ((a, ya), (b, ya + hl + g)):
        w = c.width * k; sx = min(1.0, bw / w)
        c = c.resize((max(1, int(w * sx)), max(1, int(c.height * k))), Image.LANCZOS)
        img.alpha_composite(c, (W // 2 - c.width // 2, yy + (hl - c.height)))
    return img

def _plat_barre(f, txt):
    """Nom blanc cerné de sombre sur fond transparent (listes de préparations / compteurs) : on réécrit sur toile vierge."""
    a = lire_in(f); H, W = a.shape[:2]; ys, xs = np.where(a[..., 3] > 200)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c = texte_couches(txt, 'gothique_b', 64, [((38, 38, 38), 6)], [(0, (252, 252, 252)), (1, (252, 252, 252))], 0.0)
    c = c.crop(c.getbbox())
    if a[..., 3][a[..., 3] > 0].min() < 40: c = ombre(c, 2, 2, 3, (0, 0, 0), 0.5)
    caser(img, c, 6, W - 6, ys.min(), ys.max() + 1, cmin=0.6)
    return img

def noms_oublis():
    """(14/12 soir, balayage) Noms restés en japonais : préparations (101 + 15 styles), compteurs (62 + 11), habillage (18),
    aura (couleurs, niveaux), boutons Équiper/Annuler. Traductions reprises des tables du jeu (WD_TuningParts_Name, MeterName,
    AuraColorName…) pour que l'image et le texte affiché disent la même chose."""
    T = json.load(open(os.path.join(ICI, 'oublis-noms.json'), encoding='utf-8'))
    for f, txt in sorted(T.items()):
        if 'tuning_style_text' in f or 'meter_name_text' in f:
            yield f, _plat_barre(f, txt); continue
        a = lire_in(f); H, W = a.shape[:2]; ys, xs = np.where(a[..., 3] > 150)
        yield f, _chrome_lignes(txt, W, H, xs.min(), xs.max(), ys.min(), ys.max())

def _poser_logo(f, txt, police='gothique', it=0.2, deg=None, cerne=None, ep=None, ombre_=True, cmin=0.55, boite=None):
    """Texte détouré (fond transparent) : style relevé sur l'original, réécrit à la même place."""
    a = lire_in(f); H, W = a.shape[:2]; d_, c_, e_ = releve_style(a)
    deg = deg or d_; cerne = cerne or c_; ep = ep or e_
    ys, xs = np.where(a[..., 3] > min(120, a[..., 3].max() // 2)); x0, x1, y0, y1 = boite or (xs.min(), xs.max(), ys.min(), ys.max())
    e = max(3, int(ep * 120 / max(1, y1 - y0)))
    lignes = txt.split('\n'); img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); hl = (y1 - y0) / len(lignes)
    for i, l in enumerate(lignes):
        c = texte_couches(l, police, 120, [(cerne, e)], deg, it)
        if ombre_: c = ombre(c, 3, 4, 3, (0, 0, 0), 0.45)
        caser(img, c.crop(c.getbbox()), x0, x1, int(y0 + i * hl), int(y0 + (i + 1) * hl), cmin=cmin)
    return img

def _plaque(f, txt, clair=None, police='gothique', it=0.0, boite=None, k=None, seuil=60, coul=None, cerne=None, ep=0, cmin=0.6, marge=2, er=3, taille=1.0, tx=None, inpaint=False, ty=None):
    """Texte posé sur une plaque : dans l'intérieur de la plaque, les lettres sont les pixels loin de la couleur
    médiane de leur ligne. On les efface (inpaint) et on réécrit dans leur couleur relevée, à la même hauteur."""
    a = lire_in(f); H, W = a.shape[:2]; z = a[..., :3].astype(np.float32)
    op = (a[..., 3] > min(200, int(np.percentile(a[..., 3], 90)) - 10)).astype(np.uint8)
    op = cv2.morphologyEx(op, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    inte = cv2.erode(op, np.ones((3, 3), np.uint8), iterations=er).astype(bool)
    if boite: zz = np.zeros_like(inte); x0, y0, x1, y1 = boite; zz[y0:y1, x0:x1] = True; inte &= zz
    m = np.zeros((H, W), bool); dist = np.zeros((H, W), np.float32)
    for y in range(H):
        r = inte[y]
        if r.sum() < 4: continue
        med = np.median(z[y][r], 0); d = np.abs(z[y] - med).sum(-1); dist[y] = d; m[y] = r & (d > seuil)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)
    if m.sum() < 15:
        if er > 0: return _plaque(f, txt, clair, police, it, boite, k, seuil, coul, cerne, ep, cmin, marge, er - 1, taille, tx, inpaint, ty)
        raise ValueError('plaque sans texte : ' + f)
    ys, xs = np.where(m)
    if coul is None:
        sel = m & (dist >= np.percentile(dist[m], 50)); coul = tuple(int(v) for v in np.median(z[sel], 0))
    if tx: tx0, tx1 = tx
    else: tx0, tx1 = xs.min() - 3 - marge, xs.max() + 4 + marge
    if inpaint:
        mm = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=marge)
        b = np.dstack([cv2.inpaint(a[..., :3].copy(), mm, 5, cv2.INPAINT_TELEA), a[..., 3]])
    else:   # plaque unie dans le sens horizontal : on prolonge les colonnes propres de part et d'autre du texte
        b = a.copy().astype(np.float32); L, R = max(0, tx0 - 1), min(W - 1, tx1 + 1)
        cl, cr = b[:, L].copy(), b[:, R].copy()
        if L == 0: cl = cr
        if R == W - 1: cr = cl
        for x in range(max(0, tx0), min(W, tx1 + 1)):
            t = (x - L) / max(1, R - L); b[:, x] = cl * (1 - t) + cr * t
        b = np.clip(b, 0, 255).astype(np.uint8)
    img = Image.fromarray(b)
    c = texte_couches(txt, police, 100, [(cerne, ep)] if cerne else [], [(0, coul), (1, coul)], it)
    if ty: ys = np.array(ty)
    yc = (ys.min() + ys.max()) / 2; hh = (ys.max() - ys.min() + 1) * taille
    xi = np.where(inte.any(0))[0]
    caser(img, c.crop(c.getbbox()), min(xs.min(), xi.min() + 2), max(xs.max() + 1, xi.max() - 2), int(yc - hh / 2), int(yc + hh / 2), cmin=cmin)
    return img

def _flou_h(img, f_eff):
    """Variante « _eff » : copie floutée horizontalement à la taille du fichier d'effet."""
    e = lire_in(f_eff); H, W = e.shape[:2]
    b = Image.new('RGBA', (W, H), (0, 0, 0, 0)); b.alpha_composite(img, ((W - img.width) // 2, (H - img.height) // 2))
    a = np.array(b).astype(np.float32); a = cv2.blur(a, (25, 1)); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def _halo(c, coul, r):
    """Ajoute une lueur colorée sous des lettres."""
    pad = int(r * 3); W, H = c.size; b = Image.new('RGBA', (W + 2 * pad, H + 2 * pad), (0, 0, 0, 0)); b.alpha_composite(c, (pad, pad))
    al = np.array(b)[..., 3].astype(np.float32) / 255
    g = np.clip(cv2.GaussianBlur(cv2.dilate(al, np.ones((3, 3), np.uint8)), (0, 0), r) * 1.8, 0, 1)
    o = np.zeros((b.height, b.width, 4), np.uint8); o[..., :3] = coul; o[..., 3] = (g * 255).astype(np.uint8)
    h = Image.fromarray(o); h.alpha_composite(b); return h

def _logo(f, txt, police='gothique_b', it=0.2, deg=None, cerne=None, ep=None, halo=None, ombre_=True, cmin=0.55, boite=None, vide=None):
    """Texte détouré réécrit : style relevé (ou imposé), lueur facultative. vide = zone de l'original à garder vide (le reste est conservé)."""
    a = lire_in(f); H, W = a.shape[:2]
    if vide:
        x0, y0, x1, y1 = vide; b = a.copy(); b[y0:y1, x0:x1, 3] = 0; img = Image.fromarray(b); bx = boite or (x0, x1, y0, y1)
    else:
        img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ys, xs = np.where(a[..., 3] > 200); bx = boite or (xs.min(), xs.max(), ys.min(), ys.max())
    if deg is None or cerne is None or ep is None:
        d_, c_, e_ = releve_style(a); deg = deg or d_; cerne = cerne or c_; ep = ep if ep is not None else e_
    x0, x1, y0, y1 = bx; lignes = txt.split('\n'); hl = (y1 - y0) / len(lignes)
    e = max(0, int(ep * 120 / max(1, hl)))
    for i, l in enumerate(lignes):
        c = texte_couches(l, police, 120, [(cerne, e)] if e else [], deg, it)
        if halo: c = _halo(c, halo[0], halo[1] * 120 / max(1, hl))
        elif ombre_: c = ombre(c, 3, 4, 3, (0, 0, 0), 0.45)
        caser(img, c.crop(c.getbbox()), x0, x1, int(y0 + i * hl), int(y0 + (i + 1) * hl), cmin=cmin)
    return img

def _plaque_b(f, txt, tb, fit, ty, coul, police='gothique_b', it=0.0, cerne=None, ep=0, halo=None, wx=None, cmin=0.6, inpaint=False):
    """Texte sur plaque, zones mesurées à la main : tb = rectangle des lettres à effacer, fit = colonnes de plaque propre
    (de part et d'autre) servant à reconstituer le fond ligne par ligne, ty = hauteur des lettres, wx = largeur d'écriture."""
    a = lire_in(f).copy(); H, W = a.shape[:2]; x0, y0, x1, y1 = tb
    if inpaint:
        mm = np.zeros((H, W), np.uint8); mm[y0:y1, x0:x1] = 1
        a[..., :3] = cv2.inpaint(a[..., :3].copy(), mm, 7, cv2.INPAINT_TELEA)
    else:
        z = a.astype(np.float32); fl, fr = fit
        for y in range(y0, y1):
            L = z[y, max(fl, x0 - 4):x0].mean(0) if x0 > fl else z[y, x1:x1 + 4].mean(0)
            R = z[y, x1:min(fr, x1 + 4)].mean(0) if fr > x1 else L
            for x in range(x0, x1):
                t = (x - x0) / max(1, x1 - x0); z[y, x] = L * (1 - t) + R * t
        a = np.clip(z, 0, 255).astype(np.uint8)
    img = Image.fromarray(a)
    hl = ty[1] - ty[0]; e = int(ep * 100 / max(1, hl))
    c = texte_couches(txt, police, 100, [(cerne, e)] if cerne else [], [(0, coul), (1, coul)], it)
    if halo: c = _halo(c, halo[0], halo[1] * 100 / max(1, hl))
    wx = wx or (x0, x1); caser(img, c.crop(c.getbbox()), wx[0], wx[1], ty[0], ty[1], cmin=cmin)
    return img

def _banniere_or(f, txt, angle=6.5):
    """Bannière du mode Théorie : lettres or cerclées de noir et d'argent, inclinées, posées sur un coup de pinceau noir."""
    a = lire_in(f); H, W = a.shape[:2]
    d_ = [(0, (255, 252, 215)), (0.45, (240, 200, 80)), (0.55, (200, 150, 40)), (1, (250, 225, 120))]
    ls = [texte_couches(l, 'gothique_b', 150, [((225, 225, 230), 16), ((25, 25, 25), 11)], d_, 0.12) for l in txt.split('\n')]
    ls = [l.crop(l.getbbox()) for l in ls]; c = Image.new('RGBA', (max(l.width for l in ls) + 60 * (len(ls) - 1), sum(l.height for l in ls) - 10 * (len(ls) - 1)), (0, 0, 0, 0)); yy = 0
    for i, l in enumerate(ls): c.alpha_composite(l, (int(i * 60), yy)); yy += l.height - 10
    c = ombre(c, 6, 8, 4, (0, 0, 0), 0.6); c = c.crop(c.getbbox())
    k = min((W - 70) / c.width, (H * 0.8) / c.height); c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)
    pin = Image.new('RGBA', (c.width + 80, int(c.height * 0.32)), (0, 0, 0, 0)); dp = ImageDraw.Draw(pin)
    dp.polygon([(0, pin.height), (40, pin.height * 0.15), (pin.width, 0), (pin.width - 50, pin.height * 0.8)], fill=(28, 22, 20, 235))
    pin = pin.filter(ImageFilter.GaussianBlur(2))
    bloc = Image.new('RGBA', (pin.width, c.height + pin.height // 3), (0, 0, 0, 0))
    bloc.alpha_composite(pin, (0, bloc.height - pin.height)); bloc.alpha_composite(c, (40, 0))
    bloc = bloc.rotate(angle, resample=Image.BICUBIC, expand=True); bloc = bloc.crop(bloc.getbbox())
    k = min(W / bloc.width, H / bloc.height, 1.0); bloc = bloc.resize((int(bloc.width * k), int(bloc.height * k)), Image.LANCZOS)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); img.alpha_composite(bloc, ((W - bloc.width) // 2, (H - bloc.height) // 2)); return img

def menus_oublis():
    """(14/12 soir, balayage) Petits mots de menu restés en anglais ou en japonais. Plaques : fond reconstitué ligne par ligne
    à partir des colonnes propres ; textes détourés : style relevé sur l'original."""
    C = 'Common__ComParts__Texture__'; ROUGE = (205, 20, 25)
    yield C + 'Locked.png', _plaque_b(C + 'Locked.png', 'Verrouillé', (116, 50, 260, 82), (104, 270), (55, 78), ROUGE, wx=(108, 266))
    for n in ('T_Com_LockMark.png', 'T_Com_SelectPanel_Focus_Icon_Locked.png'):
        yield C + n, _plaque_b(C + n, 'Verrouillé', (24, 13, 168, 45), (12, 178), (17, 42), ROUGE, wx=(16, 176))
    f = C + 'T_Com_SelectPanel_Focus_Icon_EVENT.png'; yield f, _plaque_b(f, 'ÉVÉNEMENT', (40, 13, 152, 45), (36, 156), (17, 42), (185, 10, 10), it=0.2, wx=(18, 174), cmin=0.5)
    f = C + 'T_Com_SelectPanel_Focus_Icon_StoryClear.png'; yield f, _plaque_b(f, 'RÉUSSI', (22, 16, 118, 37), (16, 124), (19, 35), (85, 25, 225), wx=(18, 122))
    R = 'Race__AdvGauge__Texture__race_condition_bar_unit_'
    BL = dict(it=0.25, deg=[(0, (240, 245, 255)), (1, (195, 212, 245))], cerne=(15, 25, 85), ep=3)
    yield R + '01.png', _logo(R + '01.png', 'DEVANT !', **BL)
    yield R + '02.png', _logo(R + '02.png', 'DERRIÈRE', **BL)
    yield R + '03.png', _logo(R + '03.png', 'Toi', it=0.25)
    for n, t in (('10', 'Record perso en vue !!'), ('11', 'Record national en vue !!')):
        img = _logo(R + n + '.png', t, it=0.25, deg=[(0, (250, 252, 255)), (1, (225, 235, 255))], cerne=(90, 120, 230), ep=1, halo=((120, 150, 255), 2.5), cmin=0.35)
        yield R + n + '.png', img; yield R + n + '_eff.png', _flou_h(img, R + n + '_eff.png')
    f = 'Matching__Texture__player_you_icon.png'; yield f, _plaque_b(f, 'Toi', (52, 5, 122, 39), (40, 140), (9, 36), (255, 255, 255), it=0.25, cerne=(15, 15, 40), ep=1.5, wx=(30, 140))
    f = 'Result__Texture__Shop__T_Rslt_ShopYouIcon.png'; yield f, _logo(f, 'Toi', it=0.2)
    f = 'Matching__Texture__T_Match_CourseSelected_Icon_Random.png'
    yield f, _plaque_b(f, 'ALÉATOIRE', (80, 40, 130, 54), (0, 0), (42, 52), (245, 250, 255), inpaint=True, wx=(64, 130), cmin=0.5)
    f = 'Race__Texture__T_Race_CautionSecPass1.png'; yield f, _plaque_b(f, 'SECTION FINALE', (42, 40, 292, 78), (30, 312), (48, 71), (250, 252, 252), cerne=(20, 35, 40), ep=2.5, wx=(40, 280))
    f = 'Race__Texture__T_Race_RivalOnAdvBase.png'; yield f, _plaque_b(f, 'Avantage', (126, 2, 246, 25), (110, 262), (6, 22), (125, 125, 125), it=0.2)
    f = 'Race__Texture__T_Race_SecTime.png'; yield f, _logo(f, 'Temps secteur', it=0.2)
    f = 'Race__Time__Texture__race_time_unit_02.png'; yield f, _plaque_b(f, 'TEMPS TOTAL', (40, 2, 208, 26), (10, 240), (5, 22), (225, 238, 255), it=0.25, halo=((70, 130, 255), 1.5), wx=(30, 220))
    T = 'Result__Texture__Theory__T_Result_TheoryRank_Player_Effect_Defeat_0'
    for i in (1, 2): yield T + '%d.png' % i, _poser_logo(T + '%d.png' % i, 'DÉFAITE !', it=0.25)
    for f in ('Result__Texture__Theory__T_Result_Theory_Training_Text_02.png', 'Select__CarShop__CarShopAnim__Texture__congraturations_text.png'):
        yield f, _poser_logo(f, ' '.join('FÉLICITATIONS!'), it=0.0, ombre_=False, cmin=0.3)
    f = 'Result__Texture__Trial__T_ResultTrial_GoalTimeNewRec.png'
    yield f, _logo(f, 'NOUVEAU RECORD !', it=0.2, deg=[(0, (255, 250, 120)), (1, (255, 200, 0))], cerne=(150, 60, 0), ep=1, halo=((255, 140, 0), 2), cmin=0.5, boite=(8, 250, 8, 52))
    f = 'Result__Texture__online__T_Rslt_NextClsComp1.png'; yield f, _logo(f, 'TERMINÉ !', it=0.0, boite=(40, 240, 14, 50))
    f = 'Result__Texture__online__T_Rslt_NextClsComp2.png'; yield f, _logo(f, 'RANG\nTERMINÉ !', it=0.0)
    A = 'Select__AvaterGacha__Select__Texture__avater_gacha_mozi_0'
    yield A + '1.png', _poser_logo(A + '1.png', 'Standard', it=0.2); yield A + '2.png', _poser_logo(A + '2.png', 'Premium', it=0.2)
    f = 'Select__CarModel__Car_Model_Map__Texture__car_sel_info_mozi.png'; yield f, _poser_logo(f, 'Infos tracé', it=0.2)
    f = 'Select__CarModel__Information__Texture__T_Car_Select_Info_CustomBalloon.png'; yield f, _plaque_b(f, 'PERSO', (7, 6, 81, 24), (5, 85), (8, 22), (165, 10, 10), wx=(9, 79))
    G = 'Select__ConfigPlayData__Select__Texture__config_playdata_mozi_0'
    yield G + '1.png', _poser_logo(G + '1.png', 'Réglages', it=0.2); yield G + '2.png', _poser_logo(G + '2.png', 'Données de jeu', it=0.2)
    f = 'Select__Continue__PlayStamp__Texture__continue_stamp_efficon.png'; yield f, _plaque_b(f, 'OBTENU', (17, 11, 65, 25), (13, 69), (13, 24), (205, 30, 30), wx=(14, 68))
    f = 'Select__Continue__Texture__T_DriverDebutMission_clearstamp.png'
    yield f, _logo(f, 'RÉUSSI', it=0.0, deg=[(0, (255, 70, 40)), (1, (240, 40, 20))], cerne=(25, 15, 15), ep=4, vide=(17, 24, 138, 64), boite=(20, 136, 27, 61), ombre_=False)
    M = 'Select__Course__MusicInfo__Texture__music_name_'
    for n, t in (('99', 'Musique auto'), ('omakase', 'Auto')):
        yield M + n + '.png', _logo(M + n + '.png', t, it=0.0, deg=[(0, (255, 255, 255)), (1, (235, 250, 255))], cerne=(60, 200, 230), ep=0.6, halo=((40, 190, 230), 1.6))
    f = 'Select__Course__Texture__moji__course_select_moji.png'; yield f, _logo(f, 'Choix du tracé', it=0.2, deg=[(0, (255, 255, 255)), (1, (205, 215, 235))], cerne=(20, 30, 70), ep=3, halo=((60, 110, 255), 2.5))
    f = 'Select__Tuning__TuningWin__Texture__fulltune_message.png'; yield f, _poser_logo(f, 'Full Tune atteint\nFélicitations !!', it=0.2)
    S = 'Select__Theory__SelectRival__Texture__Theory_SelectRival_ModeImage_Text'
    yield S + '1.png', _banniere_or(S + '1.png', 'Défie les meilleurs\ndu pays !')
    yield S + '2.png', _banniere_or(S + '2.png', 'Un rival\nà ta mesure !')

def _titre_menu(f, txt):
    """Même rendu que titres_anglais (validé) : capitales chromées penchées, cerne sombre, calées à gauche sur la hauteur d'origine."""
    o = lire_in(f); H, W = o.shape[:2]; ys, xs = np.where(o[..., 3] > 200)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); bh = y1 - y0 + 1
    def rend(t_):
        c_ = ombre(texte_couches(t_, 'gothique', 64, [((38, 38, 38), 7)], CHROME, 0.28), 2, 3, 3, (0, 0, 0), 0.55); return c_.crop(c_.getbbox())
    def dur(c_): return c_.getchannel('A').point(lambda v: 255 if v > 200 else 0).getbbox()
    c = rend(txt); ref = dur(rend('HIX')); bb = dur(c); k = bh / (ref[3] - ref[1])
    w = c.width * k; larg = W - x0 - 2; sx = min(1.0, larg / w)
    if sx < 0.5: k *= max(sx / 0.5, 0.75); w = c.width * k; sx = min(1.0, larg / w)
    c = c.resize((max(1, int(c.width * k * sx)), max(1, int(c.height * k))), Image.LANCZOS)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); img.alpha_composite(c, (int(x0), int(y1 + 1 - bb[3] * k))); return img

def _mozi_barre(f, txt, x0, x1, ybar):
    """Bouton « alt » : mot chromé droit posé sur une barre (blanche ou dorée). On prolonge la barre sous le mot, on vide le dessus."""
    a = lire_in(f).astype(np.float32); H, W = a.shape[:2]
    L, R = a[:, x0 - 1].copy(), a[:, x1 + 1].copy()
    for x in range(x0, x1 + 1):
        t = (x - x0) / max(1, x1 - x0); a[ybar:, x] = (L * (1 - t) + R * t)[ybar:]
    a[:ybar, x0:x1 + 1] = 0
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    c = ombre(texte_couches(txt, 'gothique', 64, [((38, 38, 38), 7)], CHROME, 0.0), 2, 3, 3, (0, 0, 0), 0.55)
    caser(img, c.crop(c.getbbox()), 8, W - 8, 4, H - 10, cmin=0.6); return img

def rattrapage_menus():
    """(15/12, test en jeu) Textures de menu jamais extraites (dossiers sans « Texture ») : boutons chromés de la boutique et de la
    personnalisation, titres CAR SELECT / MAKER SELECT / COLOR SELECT, « please wait », bandeau « 初回クリア報酬 »."""
    C = 'Select__CarCustomize__Select__'
    M = {'Select__AuraCustomize__Select__AuraPlay__aura_play_mozi_01.png': 'Équiper', 'Select__AuraCustomize__Select__AuraPlay__aura_play_mozi_02.png': 'Annuler',
         C + 'CarCustomize__car_custmize_mozi_01.png': 'Porte-clés', C + 'CarCustomize__car_custmize_mozi_02.png': 'Gobelet',
         C + 'CarCustomize__car_custmize_mozi_03.png': 'Perso. voiture', C + 'CarCustomize__car_custmize_mozi_04.png': 'Aura',
         C + 'CarCustomize__car_custmize_mozi_05.png': 'Compteur', C + 'CarCustomize__car_custmize_mozi_06.png': 'Loterie de plaque',
         C + 'Customize__custmize_mozi_01.png': 'Perso. voiture', C + 'Customize__custmize_mozi_02.png': 'Perso. pilote',
         C + 'PlayerCustomize__player_custmize_mozi_01.png': 'Menu principal', C + 'PlayerCustomize__player_custmize_mozi_02.png': 'Changer de nom',
         C + 'PlayerCustomize__player_custmize_mozi_03.png': 'Avatar', C + 'PlayerCustomize__player_custmize_mozi_04.png': 'Tampons de chat',
         C + 'PlayerCustomize__player_custmize_mozi_05.png': 'Titre', C + 'ShopCustomize__shop_custmize_mozi_01.png': 'Boutique',
         C + 'ShopCustomize__shop_custmize_mozi_02.png': 'Personnalisation', C + 'ShopCustomize__shop_custmize_mozi_03.png': 'Terminer',
         C + 'Shop__shop_mozi_02.png': 'Concession', C + 'Shop__shop_mozi_03.png': 'Habillage', C + 'Shop__shop_mozi_04.png': 'Avatar',
         C + 'Shop__shop_mozi_05.png': 'Retour', C + 'Shop__shop_mozi_06.png': 'Préparation'}
    for f, txt in M.items():
        a = lire_in(f); H, W = a.shape[:2]; ys, xs = np.where(a[..., 3] > 150)
        yield f, _chrome_lignes(txt, W, H, xs.min(), xs.max(), ys.min(), ys.max())
    f = C + 'CarCustomize__car_custmize_mozi_Register.png'; a = lire_in(f); H, W = a.shape[:2]; ys, xs = np.where(a[..., 3] > 150)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); caser(img, chrome_parts([('Équiper', 1.0)], OR_CHROME), 4, W - 4, ys.min(), ys.max(), cmin=0.7); yield f, img
    yield C + 'Shop__shop_mozi_05_alt.png', _mozi_barre(C + 'Shop__shop_mozi_05_alt.png', 'Retour', 46, 262, 33)
    yield C + 'Shop__shop_mozi_06_alt.png', _mozi_barre(C + 'Shop__shop_mozi_06_alt.png', 'Choix du mode', 40, 270, 35)
    T = 'Select__CarModel__Select__Carmodel__'
    for n, txt in (('car_select_title_01', 'CHOIX DE LA MARQUE'), ('car_select_title_02', 'CHOIX DE LA VOITURE'), ('car_select_title_03', 'CHOIX DE LA COULEUR')):
        yield T + n + '.png', _titre_menu(T + n + '.png', txt)
    f = T + 'car_selelct_title_04.png'; a = lire_in(f); H, W = a.shape[:2]; ys, xs = np.where(a[..., 3] > 150)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); caser(img, chrome_parts([('Avec quelle voiture vas-tu jouer ?', 1.0)]), xs.min(), W - 2, ys.min(), ys.max(), centre=False, cmin=0.6); yield f, img
    f = 'Select__Course__TimeNumber__pleasewait_mozi.png'; yield f, _titre_menu(f, 'patiente…')
    f = 'Select__Story__reward__reward_banner_first.png'
    yield f, _plaque_b(f, '1re réussite', (172, 48, 332, 74), (0, 0), (52, 70), (255, 255, 255), it=0.2, cerne=(30, 20, 10), ep=1.5, inpaint=True, wx=(150, 300))

FAMILLES = {'rattrapage_menus': rattrapage_menus, 'menus_oublis': menus_oublis, 'noms_oublis': noms_oublis, 'logo_invite': logo_invite, 'credits_invite': credits_invite, 'logos_anglais': logos_anglais, 'types_trace_suite': types_trace_suite, 'titres_anglais': titres_anglais, 'tips_annonces': tips_annonces, 'tampons_chat_suite': tampons_chat_suite, 'eveil_rivaux': eveil_rivaux, 'vs_fonds_suite': vs_fonds_suite, 'donnees_menus': donnees_menus, 'resultats_suite': resultats_suite, 'porte_cles_bulles': porte_cles_bulles, 'porte_cles_manga2': porte_cles_manga2, 'porte_cles_traces2': porte_cles_traces2, 'fin_histoire_suite': fin_histoire_suite, 'fonds_avatar': fonds_avatar, 'fonds_course': fonds_course, 'divers_course': divers_course, 'matching': matching, 'aime': aime, 'porte_cles_traces': porte_cles_traces, 'pastilles_focus': pastilles_focus, 'preparation': preparation, 'noms_compteurs': noms_compteurs, 'noms_fonds_menu': noms_fonds_menu, 'evaluation': evaluation, 'pub_aime': pub_aime, 'etiquettes_course': etiquettes_course, 'types_trace': types_trace, 'boite_vitesse': boite_vitesse, 'demarrage': demarrage, 'mozi2': mozi2, 'mozi': mozi, 'porte_cles_manga': porte_cles_manga, 'theorie_divers': theorie_divers, 'tips_theorie2': tips_theorie2, 'habillage': habillage, 'mission_debut': mission_debut, 'vs_fonds': vs_fonds, 'tips_tohou': tips_tohou, 'tips_theorie': tips_theorie, 'tips_mfghost': tips_mfghost, 'tips_bunta_saison': tips_bunta_saison, 'tips_resultat': tips_resultat, 'tips_voitures': tips_voitures, 'tips_parcours': tips_parcours, 'fenetres_aime': fenetres_aime, 'fonds_menu': fonds_menu, 'bunta_cadeau': bunta_cadeau, 'cartes_boite': cartes_boite, 'lancement_aime': lancement_aime, 'fin_histoire': fin_histoire, 'badges': badges, 'divers_textes': divers_textes, 'course_compteurs': course_compteurs, 'donnees_gobelet': donnees_gobelet, 'theorie': theorie, 'histoire_sel': histoire_sel, 'continuer': continuer, 'resultats_fonds': resultats_fonds, 'resultats': resultats, 'course_divers': course_divers, 'objectif': objectif, 'alertes': alertes, 'bandeaux_course': bandeaux_course}

def _reprise(nom):
    """Reprise d'une ancienne famille (style déjà validé) : seulement ses images absentes de valide/ et pas encore proposées ailleurs."""
    def fam():
        import json, glob
        cv = json.load(open(os.path.join(ICI, 'carte-valide.json'), encoding='utf-8'))
        deja = set(os.path.basename(p) for p in glob.glob(os.path.join(ICI, 'a-valider', '*', '*.png')) if os.sep + nom + '_reprise' + os.sep not in p)
        for f, img in FAMILLES[nom]():
            if f not in cv and f not in deja: yield f, img
    return fam

for _n in ['fin_histoire', 'divers_textes', 'cartes_boite', 'tips_parcours', 'tips_resultat', 'course_compteurs', 'bunta_cadeau', 'tips_voitures', 'tips_bunta_saison', 'tips_mfghost', 'tips_theorie']:
    FAMILLES[_n + '_reprise'] = _reprise(_n)

def rentrer(img, f, marge=2):
    """Si le nouveau contenu (halo, ombre…) touche un bord que l'original laissait vide, on le réduit autour de son centre
    pour qu'il tienne entièrement dans l'image (sinon le halo est coupé net)."""
    o = np.array(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'))[..., 3].astype(int)
    a = np.array(img)[..., 3].astype(int); H, W = a.shape
    bords = {'G': (a[:, 0], o[:, 0]), 'D': (a[:, -1], o[:, -1]), 'H': (a[0], o[0]), 'B': (a[-1], o[-1])}
    fautifs = [so for sa, so in bords.values() if sa.max() > so.max() + 30]
    if not fautifs or any(so.max() > 150 for so in fautifs): return img   # bord plein dans l'original : on ne touche pas
    x1, y1, x2, y2 = img.getbbox()
    k = min((W - 2 * marge) / (x2 - x1), (H - 2 * marge) / (y2 - y1), 1.0)
    c = img.crop((x1, y1, x2, y2)); c = c.resize((max(1, int(c.width * k)), max(1, int(c.height * k))), Image.LANCZOS)
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    nx = int(min(max(marge, cx - c.width / 2), W - marge - c.width)); ny = int(min(max(marge, cy - c.height / 2), H - marge - c.height))
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); out.alpha_composite(c, (nx, ny)); return out

if __name__ == '__main__':
    fam = sys.argv[1]; dst = os.path.join(ICI, 'familles', fam); os.makedirs(dst, exist_ok=True)
    noms = []
    for f, img in FAMILLES[fam]():
        img = rentrer(img, f)
        img.save(os.path.join(dst, f)); noms.append(f)
    # planche avant / après
    ims = [(Image.open(os.path.join(ICI, 'in', f)).convert('RGBA'), Image.open(os.path.join(dst, f)).convert('RGBA')) for f in noms]
    W = max(a.width for a, _ in ims); H = sum(a.height + 10 for a, _ in ims)
    pl = Image.new('RGB', (2 * W + 20, H), (60, 60, 60)); y = 0
    for a, b in ims:
        pl.paste(a, (0, y), a); pl.paste(b, (W + 20, y), b); y += a.height + 10
    pl.save(os.path.join(ICI, 'familles', fam + '.png')); print(fam, len(noms))
