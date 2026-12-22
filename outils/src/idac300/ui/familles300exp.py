"""Familles des extensions de la 3.00 oubliées par la 1re extraction (IND/Expansion, voir extraire300-exp.py) :
03_SOZO = collab Kaiji (« "圧倒的" チンチロドリフトフェス »), 04_TAIKEN = collab Touhou 2e partie / les deux venus de Tokyo.
Originaux copiés dans idac300/ui/in/IND__Expansion__*.png. Outils repris de la 2.71 / 2.80 (MF Ghost, KANDO validés le 16/12).
Termes repris de traductions-300.json : Perica, Pinzoro, Shigoro, Hifumi, Triple (ゾロ目), Aucun point (目なし),
Multiplicateur Chinchiro, Perica gagnés en drift, Drift Fest, Éveil (覚醒), Collab Touhou 2e partie, retour EX."""
import os, sys
sys.path.insert(0, r'@RACINE@\idac280\ui')
from familles280exp import *
import familles280exp as K8
from PIL import ImageFont, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__))
for _m in (F, G, H2, T7, X, K8): _m.ICI = ICI
S = 'IND__Expansion__03_SOZO__UI__'; TK = 'IND__Expansion__04_TAIKEN__UI__'
GEO, GEOI = 'C:/Windows/Fonts/georgiab.ttf', 'C:/Windows/Fonts/georgiaz.ttf'

# ---------- lettrage « manga Kaiji » : relevé automatique du style de l'original ----------
def glyphes(txt, police, t, esp=0.0):
    """Alpha (float 0..1) du texte, recadré ; esp : espacement ajouté entre les lettres (fraction de la taille)."""
    f = ImageFont.truetype(police, t); x0, y0, x1, y1 = f.getbbox(txt)
    im = Image.new('L', (x1 - x0 + 8 + int(len(txt) * esp * t), y1 - y0 + 8), 0); d = ImageDraw.Draw(im); x = 4 - x0
    for ch in txt: d.text((x, 4 - y0), ch, font=f, fill=255); x += f.getlength(ch) + esp * t
    im = im.crop(im.getbbox()); return np.array(im).astype(np.float32) / 255

def poser(A, g, box, ancre='c', cmin=0.7, vert='c'):
    """Pose l'alpha g dans A (H, W) à la hauteur de la boîte (condensé jusqu'à cmin, puis réduit)."""
    x0, y0, x1, y1 = box; W, H = x1 - x0, y1 - y0; k = H / g.shape[0]; w = g.shape[1] * k; sx = min(1.0, W / w)
    if sx < cmin: k *= sx / cmin; w = g.shape[1] * k; sx = min(1.0, W / w)
    nw, nh = max(1, int(g.shape[1] * k * sx)), max(1, int(g.shape[0] * k))
    r = cv2.resize(g, (nw, nh), interpolation=cv2.INTER_AREA)
    xx = x0 + (W - nw) // 2 if ancre == 'c' else (x0 if ancre == 'g' else x1 - nw)
    yy = y0 + (H - nh) // 2 if vert == 'c' else (y0 if vert == 'h' else y1 - nh)
    sub = A[yy:yy + nh, xx:xx + nw]; sub[...] = np.maximum(sub, r[:sub.shape[0], :sub.shape[1]])
    return (xx, yy, xx + nw, yy + nh)

def releve(a, box=None, sombre=70):
    """Style d'un lettrage original : profil vertical du remplissage (couleurs claires, 24 tranches sur la hauteur du texte),
    couleur du cerne (pixels sombres opaques)."""
    if box: x0, y0, x1, y1 = box; a = a[y0:y1, x0:x1]
    al = a[..., 3]; rgb = a[..., :3].astype(np.float32); lum = rgb.mean(-1)
    ys = np.where((al > 200).any(1))[0]; t0, t1 = ys.min(), ys.max() + 1
    fill = (al > 230) & (lum > sombre + 40); prof = []
    for i in range(24):
        r0 = t0 + (t1 - t0) * i // 24; r1 = max(r0 + 1, t0 + (t1 - t0) * (i + 1) // 24); m = fill[r0:r1]
        prof.append(np.median(rgb[r0:r1][m], 0) if m.sum() > 3 else None)
    ok = [p for p in prof if p is not None]; prof = [p if p is not None else ok[0] for p in prof]
    dk = (al > 230) & (lum < sombre); cerne = tuple(np.median(rgb[dk], 0).astype(int)) if dk.sum() > 10 else (20, 15, 15)
    return np.array(prof), cerne

def remplir_prof(prof):
    def f(H, W):
        y = np.linspace(0, 23, H); out = np.zeros((H, W, 3), np.float32)
        for c in range(3): out[..., c] = np.interp(y, np.arange(24), prof[:, c])[:, None]
        return out
    return f

def styler(A, remplir, traits, ombre=None, lueur=None, fond=None, lignes=None):
    """A (H, W) alpha des lettres -> RGBA. remplir(H, W) -> RGB, ou liste de (boîte, remplir) par ligne (lignes) ;
    traits [(couleur, épaisseur)] du plus près au plus loin ; ombre (dx, dy, flou, couleur, opacité) ; lueur (couleur, rayon, force)."""
    H, W = A.shape; out = np.zeros((H, W, 4), np.float32); couches = []; r = 0
    for col, w in traits:
        r += w; k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)); couches.append((col, cv2.dilate(A, k)))
    tout = couches[-1][1] if couches else A
    if lueur:
        col, rr, fo = lueur; g = np.clip(cv2.GaussianBlur(cv2.dilate(tout, np.ones((3, 3), np.uint8)), (0, 0), rr) * fo, 0, 1); X._sur(out, col, g)
    if ombre:
        dx, dy, fl, col, op = ombre; m = np.roll(np.roll(tout, dy, 0), dx, 1); m = cv2.GaussianBlur(m, (0, 0), fl) if fl else m; X._sur(out, col, m * op)
    for col, m in reversed(couches): X._sur(out, col, m)
    if lignes:
        for (x0, y0, x1, y1), rf in lignes:
            sub = np.zeros_like(A); sub[y0:y1, x0:x1] = A[y0:y1, x0:x1]; c = np.zeros((H, W, 3), np.float32)
            c[y0:y1, x0:x1] = rf(y1 - y0, x1 - x0); X._sur(out, c, sub)
    else:
        ys, xs = np.where(A > 0.3); c = np.zeros((H, W, 3), np.float32)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; c[y0:y1, x0:x1] = remplir(y1 - y0, x1 - x0); X._sur(out, c, A)
    if fond is not None:
        base = fond.astype(np.float32).copy(); X._sur(base, out[..., :3], out[..., 3] / 255); out = base
    out[..., 3] = np.clip(out[..., 3], 0, 255); return Image.fromarray(out.astype(np.uint8))

def arc_en_ciel(H, W):
    """Remplissage arc-en-ciel horizontal (rouge, magenta, bleu, cyan, vert, jaune, orange, rouge) des textes « Perfect »."""
    st = [(0, (255, 40, 40)), (0.16, (240, 40, 255)), (0.32, (80, 70, 255)), (0.48, (40, 230, 255)), (0.62, (60, 255, 90)),
          (0.78, (255, 240, 40)), (0.9, (255, 140, 30)), (1, (255, 40, 40))]
    x = np.linspace(0, 1, W); out = np.zeros((H, W, 3), np.float32); ps = [p for p, _ in st]
    for c in range(3): out[..., c] = np.interp(x, ps, [s[c] for _, s in st])[None, :]
    y = np.linspace(0, 1, H)[:, None, None]; return out * (0.75 + 0.25 * (1 - np.abs(y - 0.35) * 1.6)).clip(0.6, 1.1)

def vide(a): return np.zeros(a.shape[:2], np.float32)

# ---------- course ----------
def kaiji_course_300():
    """(16/12, 3.00) Collab Kaiji, textes de course : notes de drift (Bon / Super / Remarquable / Prodigieux drift….!),
    « Drift ultime, écrasant….! » et « +10 000 Perica » (texte, masque et halo alignés), RATÉ, Bonus combo, Bonus vitesse,
    Perica gagnés en drift, Conditions pour gagner des Perica (japonais et anglais), « Tourne….! », répliques du chef
    (« En route…… », « Les dés Shigoro…… ! »), mots « Perica » et « reste » des compteurs, suffixe de rang « e »."""
    R = S + 'Race__Textures__'; RS = S + 'Result__Textures__'; C = S + 'Common__Textures__'
    # notes de drift : atlas de 4 bandes de 128 px
    f = C + 'T_Expansion_Kaiji_ComboText.png'; a = lire_in(f); A = vide(a); lignes = []
    for i, txt in enumerate(('Bon drift', 'Super drift', 'Drift remarquable', 'Drift prodigieux')):
        y0 = 128 * i; prof, cerne = releve(a, (0, y0, 700, y0 + 128))
        b = poser(A, glyphes(txt + ' • • • •!', GEOI, 120, 0.04), (14, y0 + 26, 690, y0 + 102), ancre='g', cmin=0.92); lignes.append((b, remplir_prof(prof)))
    yield f, styler(A, None, [((25, 18, 14), 5), ((235, 228, 215), 3)], ombre=(4, 5, 3, (0, 0, 0), 0.7), lignes=lignes)
    # « 圧倒的究極ドリフト….! » : texte + masque (lettres blanches sur noir) + halo jaune sur noir, mêmes positions
    for base, l1, l2, box1, box2 in ((C + 'T_Expansion_Kaiji_ComboText_Perfect01', 'Drift ultime,', 'écrasant • • • •!', (24, 26, 500, 108), (150, 116, 676, 198)),):
        a = lire_in(base + '.png'); A = vide(a); poser(A, glyphes(l1, GEOI, 120, 0.04), box1, cmin=0.9); poser(A, glyphes(l2, GEOI, 120, 0.04), box2, cmin=0.9)
        yield base + '.png', styler(A, arc_en_ciel, [((20, 20, 60), 5), ((215, 215, 225), 3)], ombre=(3, 4, 3, (0, 0, 0), 0.6))
        yield base + 'Mask.png', masque_noir(A)
        yield base + '_Eff.png', halo_noir(A)
    base = C + 'T_Expansion_Kaiji_ComboText_Perfect02'; a = lire_in(base + '.png'); A = vide(a); poser(A, glyphes('+10 000 Perica', GEOI, 120, 0.03), (16, 40, 504, 140), cmin=0.85)
    yield base + '.png', styler(A, arc_en_ciel, [((20, 20, 60), 5), ((215, 215, 225), 3)], ombre=(3, 4, 3, (0, 0, 0), 0.6))
    yield base + '_Mask.png', masque_noir(A); yield base + '_Eff.png', halo_noir(A)
    # RATÉ (« MISS ») : lettres rouge sombre cernées de blanc, lueur rouge
    f = R + 'T_Expansion_Kaiji_Race_ComboMiss.png'; a = lire_in(f); prof, cerne = releve(a, sombre=40); A = vide(a)
    poser(A, glyphes('RATÉ', GEOI, 120), (16, 14, 144, 54), cmin=0.85)
    # relevé : lettres noires (dégradé vers le gris en bas), fin cerne noir, liseré blanc, bande rouge sombre, lueur rouge
    NOIR_ = H2._degv((0, (8, 8, 8)), (0.6, (38, 38, 40)), (1, (95, 95, 100)))
    yield f, styler(A, NOIR_, [((0, 0, 0), 1), ((255, 255, 255), 2), ((150, 0, 0), 3)], lueur=((220, 10, 10), 4, 1.3))
    # fenêtres : libellés blancs à cerne rouge sombre sur fond rouge et noir
    def lib(f, boites, textes, t=60, it=GEOI, tr=((60, 0, 0), 4), cmin=0.7, lu=((200, 0, 0), 4, 1.2)):
        a = X._eff2(lire_in(f), boites, pad=3); A = vide(a)
        for b, txt in zip(boites, textes): poser(A, glyphes(txt, it, t), b, ancre='g', cmin=cmin)
        return styler(A, H2._degv((0, (255, 255, 255)), (1, (235, 235, 235))), [tr], lueur=lu, fond=a)
    f = R + 'T_Expansion_Kaiji_Race_ComboWindow.png'; yield f, lib(f, [(66, 54, 150, 78), (84, 80, 166, 104)], ['Bonus', 'combo'])
    f = R + 'T_Expansion_Kaiji_Race_SpeedBonusWindow.png'; yield f, lib(f, [(44, 30, 196, 54)], ['Bonus vitesse'])
    f = R + 'T_Expansion_Kaiji_Race_PericaWindow.png'; yield f, lib(f, [(298, 46, 600, 86)], ['Perica gagnés en drift'])
    for f in (S + 'Race__Story__Textures__T_Race_StoryClearTask_Kaiji.png',
              'L10N__en__IND__Expansion__03_SOZO__UI__Race__Story__Textures__T_Race_StoryClearTask_Kaiji.png'):
        if not os.path.exists(os.path.join(ICI, 'in', f)): continue
        yield f, lib(f, [(60, 4, 470, 30)], ['Conditions pour gagner des Perica'], cmin=0.75)
    # « まわせっ‥‥! » : orange pâle, cerne brun, ombre
    f = RS + 'T_Expansion_Kaiji_Result_SteerText.png'; a = lire_in(f); prof, cerne = releve(a); A = vide(a)
    poser(A, glyphes('Tourne • • • •!', GEOI, 90, 0.03), (14, 16, 266, 62), cmin=0.9)
    yield f, styler(A, remplir_prof(prof), [(cerne, 3)], ombre=(3, 4, 3, (0, 0, 0), 0.7))
    # répliques du chef (vertical) : lettres violettes très pâles cernées de violet, points violets
    # la colonne de points (à gauche) est gardée, la colonne de lettres (x >= 48) est refaite en mots empilés
    for f, lignes_ in ((RS + 'T_Expansion_Kaiji_Hancho_Txt_1.png', ['En', 'route']),
                       (RS + 'T_Expansion_Kaiji_Hancho_Txt_2.png', ['Les', 'dés', 'Shi-', 'goro'])):
        a = lire_in(f); prof, cerne = releve(a, (50, 0, 160, 340)); a[:, 48:] = 0; A = vide(a); H, W = A.shape; n = len(lignes_)
        h = 66; y = max(14, (H - n * h) // 2)
        for l in lignes_: yy = y + max(0, (h - 56) // 2); poser(A, glyphes(l, GEO, 90), (54, yy, W - 12, yy + min(h - 10, 56)), cmin=0.8); y += h
        yield f, styler(A, remplir_prof(prof), [(cerne, 3), ((255, 255, 255), 3)], ombre=(3, 4, 3, (40, 0, 60), 0.6), fond=a)

def masque_noir(A):
    m = (np.clip(A, 0, 1) * 255).astype(np.uint8); return Image.fromarray(np.dstack([m, m, m, np.full_like(m, 255)]))

def halo_noir(A):
    g = cv2.GaussianBlur(cv2.dilate(A, np.ones((9, 9), np.uint8)), (0, 0), 7) * 1.6
    core = cv2.GaussianBlur(cv2.dilate(A, np.ones((5, 5), np.uint8)), (0, 0), 2)
    rgb = np.zeros(A.shape + (3,), np.float32); rgb[..., 0] = 255 * np.clip(g, 0, 1); rgb[..., 1] = 200 * np.clip(g, 0, 1); rgb[..., 2] = 60 * np.clip(g, 0, 1)
    rgb = rgb * (1 - np.clip(core, 0, 1)[..., None]) + 255 * np.clip(core, 0, 1)[..., None]
    return Image.fromarray(np.dstack([rgb.clip(0, 255).astype(np.uint8), np.full(A.shape, 255, np.uint8)]))

# ---------- chinchiro ----------
def _mot(a, box, txt, police=GEOI, remplir=None, traits=(), ombre=(3, 4, 2, (0, 0, 0), 0.85), lueur=None, ancre='g', cmin=0.8, esp=0.02, effacer=True):
    """Efface la boîte (fond transparent) et y écrit txt dans le style relevé sur l'original (sauf remplissage donné)."""
    x0, y0, x1, y1 = box
    if remplir is None: prof, _ = releve(a, box); remplir = remplir_prof(prof)
    if effacer: a[y0:y1, x0:x1] = 0
    A = vide(a); poser(A, glyphes(txt, police, 120, esp), (x0 + 2, y0 + 3, x1 - 2, y1 - 3), ancre=ancre, cmin=cmin)
    return np.array(styler(A, remplir, list(traits), ombre=ombre, lueur=lueur, fond=a))

BLANC_ = H2._degv((0, (255, 255, 255)), (1, (238, 238, 238)))

def _bai(f, txt2=('fois', 'la mise')):
    """« N倍づけ » (métal or ou rouge, en relief) et son masque (blanc sur noir) : le chiffre d'origine est gardé tel quel
    (composantes du masque à gauche de la coupure), « 倍づけ » est remplacé par « fois / la mise » sur deux lignes."""
    a = lire_in(f + '.png'); mk = lire_in(f + '_Mask.png' if os.path.exists(os.path.join(ICI, 'in', f + '_Mask.png')) else f + 'Mask.png')
    H, W = a.shape[:2]; m = (mk[..., 0] > 128).astype(np.uint8); n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    # coupure : creux de la projection verticale du masque entre 20 % et 55 % de la largeur
    pr = m.sum(0).astype(float); lo, hi = (int(W * 0.3), int(W * 0.5)) if '10bai' in f else (int(W * 0.18), int(W * 0.34)); cut = lo + int(np.argmin(cv2.blur(pr[None], (9, 1))[0][lo:hi]))
    dig = np.isin(lab, [i for i in range(1, n) if cen[i][0] < cut and st[i][4] > 30]).astype(np.uint8)
    garde = cv2.dilate(dig, np.ones((31, 31), np.uint8)) > 0
    ys, xs = np.where(dig > 0); dx1 = xs.max() + 6; ty0, ty1 = ys.min(), ys.max()
    prof, cerne = releve(a, (cut, 0, W, H))
    a2 = a.copy(); a2[~garde] = 0; A = vide(a)
    h = (ty1 - ty0); poser(A, glyphes(txt2[0], GEOI, 120, 0.02), (dx1, ty0 + int(h * 0.02), W - 10, ty0 + int(h * 0.5)), ancre='g', cmin=0.85)
    poser(A, glyphes(txt2[1], GEOI, 120, 0.02), (dx1, ty0 + int(h * 0.55), W - 10, ty1 - int(h * 0.02)), ancre='g', cmin=0.85)
    img = styler(A, remplir_prof(prof), [((60, 30, 5), 4), ((255, 230, 150), 2), ((40, 20, 5), 3)], ombre=(5, 7, 3, (20, 10, 0), 0.9),
                 lueur=((255, 200, 80), 8, 0.7), fond=a2)
    mm = mk.copy(); mm[..., :3][~garde] = 0; mm[..., 3] = 255
    msk = masque_noir(A); mm = np.maximum(mm, np.array(msk)); mm[..., 3] = 255
    return [(f + '.png', img), (f + ('_Mask.png' if os.path.exists(os.path.join(ICI, 'in', f + '_Mask.png')) else 'Mask.png'), Image.fromarray(mm))]

def kaiji_chinchiro_300():
    """(16/12, 3.00) Collab Kaiji, chinchiro : noms des combinaisons (Pinzoro, Shigoro, Triple, Hifumi, Aucun point, « point »),
    gains « N fois la mise » (chiffres d'origine gardés, masques alignés), Mise rendue, Moitié confisquée, tableau des
    multiplicateurs (倍 retiré : ×10, ×8…) et table papier « Chinchirorin souterraine : table des gains »."""
    T = S + 'Result__Textures__T_Expansion_Kaiji_Tintiro_'
    # noms en métal (or) : texte complet refait dans le style relevé
    for nom, txt in (('Deme10', 'Pinzoro'), ('Deme7', 'Shigoro'), ('Deme8', 'Triple')):
        f = T + nom + '.png'; a = lire_in(f); prof, cerne = releve(a); A = vide(a); H, W = A.shape
        ys, xs = np.where(a[..., 3] > 150); poser(A, glyphes(txt, GEOI, 120, 0.03), (xs.min() + 10, ys.min() + 10, xs.max() - 10, ys.max() - 14), cmin=0.85)
        yield f, styler(A, remplir_prof(prof), [((60, 30, 5), 4), ((255, 235, 170), 3), ((30, 15, 5), 3)], ombre=(5, 7, 3, (20, 10, 0), 0.9), lueur=((255, 200, 80), 8, 0.6))
    # gris argent sur halo sombre : Hifumi (dés gardés), Aucun point, point, Mise rendue, Moitié confisquée, fois la mise
    GRIS = H2._degv((0, (220, 220, 224)), (1, (190, 190, 196)))
    def gris(f, box, txt, cmin=0.8, garde=0):
        a = lire_in(f); a[:, garde:] = 0   # tout le texte et son halo sombre ; à gauche de « garde » : dés gardés
        if garde:   # le halo des dés s'estompe vers la coupure ; la nappe sombre du mot prend le relais
            r = np.linspace(1, 0, 70)[None, :]; z = a[:, garde - 70:garde, 3].astype(np.float32); m = a[:, garde - 70:garde, :3].max(-1) < 90   # halo noir seulement
            a[:, garde - 70:garde, 3] = np.where(m, z * r, z).astype(np.uint8)
        A = vide(a); poser(A, glyphes(txt, GEO, 120, 0.02), box, ancre='g', cmin=cmin)
        # large halo noir flou comme l'original : nappe sous tout le mot, pas seulement autour des lettres
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)); hal = np.clip(cv2.GaussianBlur(cv2.dilate(A, k), (0, 0), 14) * 1.15, 0, 0.92)
        fa = np.zeros(a.shape, np.float32); X._sur(fa, (0, 0, 0), hal); X._sur(fa, a[..., :3].astype(np.float32), a[..., 3] / 255)   # nappe SOUS les dés
        return styler(A, GRIS, [], lueur=((0, 0, 0), 4, 1.0), fond=np.clip(fa, 0, 255).astype(np.uint8))
    yield T + 'Deme123.png', gris(T + 'Deme123.png', (288, 30, 500, 100), 'Hifumi', garde=282)
    for nom, txt in (('DemeMenasi', 'Aucun point'), ('DemeName_123', 'Moitié confisquée'), ('DemeName_Menasi', 'Mise rendue'), ('DemeName_Bai', 'fois la mise')):
        f = T + nom + '.png'; a = lire_in(f); ys, xs = np.where(a[..., 3] > 150); H, W = a.shape[:2]
        yield f, gris(f, (max(4, xs.min()), max(4, ys.min() + 4), min(W - 4, xs.max()), min(H - 4, ys.max() - 4)), txt, cmin=0.6)
    yield T + 'DemeTxt.png', gris(T + 'DemeTxt.png', (146, 60, 300, 128), 'point', garde=143)
    # N倍づけ (or / rouge) + masques
    for n in (4, 5, 6, 7, 8, 10):
        for r in _bai(T + 'DemeName_%dbai' % n): yield r
    # tableau des multiplicateurs (fond transparent) : 倍 retiré, libellés refaits
    f = S + 'Result__Textures__T_Expansion_Kaiji_Result_Deme.png'; a = lire_in(f)
    # 倍 seul : composantes qui commencent après la fin des chiffres (379 / 803) ; les chiffres et leur ombre sont gardés
    for x0, x1, lim in ((360, 430, 378), (785, 848, 803)):
        z = (a[:, x0:x1, 3] > 20).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(z)
        for i in range(1, n):
            if st[i][0] + x0 >= lim: a[:, x0:x1][lab == i] = 0
    a = _mot(a, (0, 0, 168, 60), 'Pinzoro', remplir=arc_en_ciel); a = _mot(a, (0, 60, 132, 122), 'Shigoro', remplir=arc_en_ciel)
    a = _mot(a, (424, 0, 566, 60), 'Triple', remplir=arc_en_ciel)
    for box, coul in (((56, 132, 150, 186), None), ((56, 196, 150, 248), BLANC_), ((56, 260, 150, 312), BLANC_),
                      ((484, 70, 570, 122), None), ((484, 132, 570, 186), None), ((484, 196, 570, 248), BLANC_)):
        a = _mot(a, box, 'point', remplir=coul)
    a = _mot(a, (428, 258, 640, 314), 'Aucun point', remplir=BLANC_); a = _mot(a, (0, 322, 120, 378), 'Hifumi', remplir=BLANC_)
    yield f, Image.fromarray(a)
    # table papier
    f = S + 'Result__Textures__T_Expansion_Kaiji_Result_List.png'; a = lire_in(f)
    boites = [(88, 58, 500, 100), (72, 112, 116, 292), (72, 296, 116, 476), (72, 524, 116, 572), (140, 136, 220, 154), (178, 212, 242, 234),
              (136, 268, 218, 290), (120, 492, 162, 514), (212, 492, 242, 514), (140, 550, 218, 570)] + \
             [(184, y - 12, 242, y + 12) for y in (311, 341, 371, 401, 431, 460)] + \
             [(366, y - 16, 500, y + 16) for y in (135, 197, 267, 311, 341, 371, 401, 431, 460, 505, 548)]
    a = H2._effacer(a, boites, pad=2); img = Image.fromarray(a); ENC = [(0, (32, 26, 22)), (1, (32, 26, 22))]
    def ecr(txt, box, t=60, ancre='c', rot=0, cmin=0.6, coul=ENC):
        c = F.texte_couches(txt, 'gothique', t, [], coul, 0.0)
        if rot: c = c.rotate(rot, Image.BICUBIC, expand=True)
        H2._poser_h(img, c, *box, cmin=cmin, ancre=ancre)
    ecr('Chinchirorin souterraine : table des gains', (92, 64, 496, 94), coul=[(0, (240, 236, 226)), (1, (240, 236, 226))], cmin=0.5)
    ecr('Combinaisons', (76, 118, 112, 288), rot=90); ecr('Points normaux', (76, 300, 112, 472), rot=90)
    ecr('Perte', (74, 534, 114, 562), cmin=0.5)
    ecr('(Pinzoro)', (140, 138, 220, 153)); ecr('(Triple)', (190, 215, 242, 231)); ecr('(Shigoro)', (138, 270, 218, 289))
    ecr('Rien', (120, 495, 162, 512)); ecr('etc.', (212, 495, 242, 512)); ecr('(Hifumi)', (140, 552, 218, 569))
    for y, n in zip((311, 341, 371, 401, 431, 460), ('6', '5', '4', '3', '2', '1')): ecr('(pt %s)' % n, (192, y - 8, 240, y + 8))
    for y, n in zip((135, 197, 267, 311, 341, 371, 401, 431, 460), ('10', '8', '7', '6', '5', '4', '3', '2', '1,5')):
        ecr('%s fois la mise' % n, (370, y - 11, 498, y + 11), cmin=0.55)
    ecr('Mise rendue', (370, 492, 498, 518), cmin=0.55); ecr('Moitié confisquée', (370, 535, 498, 561), cmin=0.5)
    yield f, img

# ---------- menus ----------
def eff_glyphes(a, box, cond, dil=7):
    """LaMa sur les seuls pixels de lettrage (cond(rgb int) -> bool) de la boîte, dilatés : le dessin autour reste intact."""
    x0, y0, x1, y1 = box; z = a[y0:y1, x0:x1, :3].astype(int); mk = np.zeros(a.shape[:2], np.uint8)
    mk[y0:y1, x0:x1] = cv2.dilate(cond(z).astype(np.uint8), np.ones((dil, dil), np.uint8)); al = a[..., 3].copy(); F.lama_ia(a, mk)
    g = np.repeat(al[..., None], 3, -1).astype(np.uint8); F.lama_ia(g, mk); a[..., 3] = np.where(mk > 0, g[..., 0], al); return a
def kaiji_menus_300():
    """(16/12, 3.00) Collab Kaiji, menus : Accueil collab, « Que le drift / commence…!! », Infos classement / Record de Perica /
    Classement, « Si tu le veux, fais-toi une Aime… ! », Prochaine récompense, Objets collab à gagner !, Compteur / Tampon de chat,
    panneau Aime, Perica gagnés en drift, mots « Perica » et « reste » des compteurs, suffixe de rang « e ».
    Gardés : logo Kaiji, logo de l'événement « "圧倒的" チンチロドリフトフェス » (aussi sur les fonds d'avatar), grands kanji
    animés 圧/倒/的 et 喰らえっ! lettre par lettre, chiffres et unités 千/万/億 (le compteur les assemble), onomatopées (ざわ, ハハハッ)."""
    MI = S + 'MapIDSelect__Textures__T_Expansion_Kaiji_MapID_'; RS = S + 'Result__Textures__T_Expansion_Kaiji_Result_'
    C = S + 'Common__Textures__T_Expansion_Kaiji_'
    def ecrire(img_a, box, txt, police=GEOI, remplir=BLANC_, traits=((0, 0, 0), 4), ombre=(3, 4, 2, (0, 0, 0), 0.8), lueur=None,
               ancre='g', cmin=0.75, ang=0, releve_box=None):
        if releve_box is not None: prof, _ = releve(lire_in(releve_box[0]), releve_box[1]); remplir = remplir_prof(prof)
        A = vide(img_a); g = glyphes(txt, police, 120, 0.02)
        if ang: g = np.array(Image.fromarray((g * 255).astype(np.uint8)).rotate(ang, Image.BICUBIC, expand=True)).astype(np.float32) / 255
        poser(A, g, box, ancre=ancre, cmin=cmin)
        return np.array(styler(A, remplir, [traits] if traits else [], ombre=ombre, lueur=lueur, fond=img_a))
    # Accueil collab (logo argenté comme « VS. CHOIX »)
    f = S + 'Continue__Textures__T_Expansion_Kaiji_Continue_mozi.png'; a = lire_in(f); ys, xs = np.where(a[..., 3] > 120)
    img = Image.new('RGBA', (a.shape[1], a.shape[0]), (0, 0, 0, 0)); H2._poser_h(img, K8._logo_vs('Accueil collab'), 4, ys.min(), a.shape[1] - 4, ys.max(), cmin=0.6)
    yield f, img
    # vignette « ドリフト開始っ…!! » : rouge orangé cerné de blanc
    f = MI + 'PanelBG.png'; a0 = lire_in(f); a = X._eff2(a0.copy(), [(64, 14, 240, 96)], pad=3)
    prof, _ = releve(a0, (64, 14, 240, 96), sombre=60)
    a = ecrire(a, (70, 16, 210, 52), 'Que le drift', remplir=remplir_prof(prof), traits=((255, 255, 255), 3), ombre=(3, 3, 2, (0, 0, 0), 0.8), cmin=0.7)
    a = ecrire(a, (70, 54, 236, 92), 'commence…!!', remplir=remplir_prof(prof), traits=((255, 255, 255), 3), ombre=(3, 3, 2, (0, 0, 0), 0.8), cmin=0.7)
    yield f, Image.fromarray(a)
    # fenêtre de classement
    f = MI + 'RankingWindow_Base.png'; a0 = lire_in(f); a = X._eff2(a0.copy(), [(428, 38, 706, 88), (42, 144, 170, 168), (62, 256, 156, 280)], pad=3)
    a = ecrire(a, (432, 42, 704, 84), 'Infos classement', traits=((0, 0, 0), 4), releve_box=(f, (430, 40, 700, 86)), ancre='d', cmin=0.7)
    a = ecrire(a, (40, 146, 172, 166), 'Record de Perica', traits=((0, 0, 0), 3), ombre=None, ancre='c', cmin=0.6)
    a = ecrire(a, (58, 258, 160, 280), 'Classement', traits=((0, 0, 0), 3), ombre=None, ancre='c', cmin=0.6)
    yield f, Image.fromarray(a)
    # « 欲しければAimeを作りな…! » : blanc à lueur orange, incliné
    f = MI + 'RewardWindow_Guest.png'; a = lire_in(f); z = a[..., :3].astype(int); mk = np.zeros(a.shape[:2], np.uint8)
    t = (z.min(-1) > 205) | ((z[..., 0] - z[..., 2] > 30) & (z[..., 0] - z[..., 1] > 22) & (z[..., 0] > 60))
    t[:196] = 0; t[:, :300] = 0; mk = cv2.dilate(t.astype(np.uint8), np.ones((17, 17), np.uint8))
    mk[196:340, 440:692] = 1   # à droite de la chemise : fond uni, effacé en entier
    sh = (z.min(-1) > 150) & (z.max(-1) - z.min(-1) < 60); sh[:, 440:] = 0; mk[(sh) & (z.min(-1) <= 205)] = 0   # chemise gardée
    al = a[..., 3].copy(); F.lama_ia(a, mk); g = np.repeat(al[..., None], 3, -1).astype(np.uint8); F.lama_ia(g, mk)
    a[..., 3] = np.where(mk > 0, g[..., 0], al)   # l'alpha garde aussi la forme du texte
    a = ecrire(a, (316, 236, 672, 312), 'Si tu la veux,', traits=None, ombre=(3, 4, 2, (0, 0, 0), 0.6), lueur=((235, 110, 10), 6, 1.6), ang=9, cmin=0.8)
    a = ecrire(a, (316, 300, 640, 376), 'fais-toi une Aime… !', traits=None, ombre=(3, 4, 2, (0, 0, 0), 0.6), lueur=((235, 110, 10), 6, 1.6), ang=9, cmin=0.8)
    yield f, Image.fromarray(a)
    # « 次の報酬・・・・ » (fenêtre et titre de résultat)
    f = MI + 'RewardWindowbase.png'; a = eff_glyphes(lire_in(f), (140, 300, 490, 398), lambda z: (z.min(-1) > 215) | (z.max(-1) < 45), 7)
    yield f, Image.fromarray(ecrire(a, (148, 318, 470, 366), 'Prochaine récompense', traits=((0, 0, 0), 4), ombre=(4, 4, 2, (0, 0, 0), 0.9), cmin=0.7))
    f = RS + 'RewardTitle.png'; a0 = lire_in(f); prof, _ = releve(a0, (0, 0, 215, 64)); a = a0.copy(); a[:, :424] = 0
    yield f, Image.fromarray(ecrire(a, (4, 8, 400, 58), 'Prochaine récompense', remplir=remplir_prof(prof), traits=((0, 0, 0), 4), ombre=(3, 3, 2, (0, 0, 0), 0.9), cmin=0.7))
    # vignette « コラボアイテムをゲット! » (comme KANDO, validé)
    f = S + 'ModeSelect__Textures__T_Expansion_Kaiji_ModeRewardImage.png'; img = Image.fromarray(X._eff2(lire_in(f), [(130, 308, 596, 368)], pad=3))
    c = H2._relief('Objets collab à gagner !', 90, H2._degv((0, (14, 10, 40)), (1, (3, 1, 27))), [((251, 223, 46), 4), ((243, 182, 19), 3)], it=0.22)
    H2._poser_h(img, F.lueur(c.crop(c.getbbox()), (202, 105, 0), 7, 0.9, 1), 134, 312, 594, 364, cmin=0.7); yield f, img
    # étiquettes des récompenses (comme KANDO)
    f = S + 'ModeSelect__Textures__T_Expansion_Kaiji_ModeRewardName.png'; img = Image.fromarray(X._eff2(lire_in(f), [(146, 32, 222, 58), (426, 32, 574, 58)], pad=3))
    for txt, (x0, x1) in (('Compteur', (120, 250)), ('Tampon de chat', (410, 590))):
        H2._poser_h(img, H2._relief(txt, 70, K8.BLANC, [((25, 25, 30), 5)], extru=(2, 3, (0, 0, 0)), it=0.2), x0, 34, x1, 56, cmin=0.65)
    yield f, img
    # panneau Aime des résultats (même phrase que MF Ghost, validé)
    f = RS + 'Aime.png'; img = Image.fromarray(X._eff2(lire_in(f), [(118, 56, 446, 130)], pad=3))
    c = H2._relief('Obtiens les récompenses', 70, K8.BLANC, [((10, 30, 70), 5)], it=0.1); H2._poser_h(img, c, 124, 62, 444, 90, cmin=0.65)
    c = H2._relief('collab avec Aime !', 70, K8.BLANC, [((10, 30, 70), 5)], it=0.1); H2._poser_h(img, c, 124, 94, 444, 124, cmin=0.65)
    yield f, img
    # titres argentés des résultats
    for f, txt, box in ((RS + 'GetPelicaTitle.png', 'Record de Perica', (2, 2, 178, 34)), (RS + 'Title.png', 'Perica gagnés en drift', (10, 8, 392, 72))):
        a0 = lire_in(f); prof, cerne = releve(a0); a = np.zeros_like(a0)
        yield f, Image.fromarray(ecrire(a, box, txt, remplir=remplir_prof(prof), traits=(cerne, 3), ombre=(3, 4, 3, (0, 0, 0), 0.8), cmin=0.6))
    f = RS + 'RankIcon.png'; a0 = lire_in(f); prof, _ = releve(a0, (108, 56, 272, 112)); a = a0.copy()
    n, lab, st, _ = cv2.connectedComponentsWithStats((a0[..., 3] > 150).astype(np.uint8))   # « ランキング » seul ; trophée gardé
    txt = np.isin(lab, [i for i in range(1, n) if st[i][0] >= 108]).astype(np.uint8); mk = cv2.dilate(txt, np.ones((13, 13), np.uint8)) > 0
    # l'aura du trophée passe sous le texte : chaque pixel effacé reprend la valeur médiane de l'aura à la même distance du centre
    tro = lab == next(i for i in range(1, n) if st[i][0] < 108); ys, xs = np.where(tro); cy, cx = ys.mean(), xs.mean()
    Y, Xg = np.mgrid[:a.shape[0], :a.shape[1]]; R = np.hypot(Y - cy, Xg - cx).astype(int)
    src = ~mk & ~cv2.dilate(tro.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    for r in np.unique(R[mk]):
        ring = src & (np.abs(R - r) <= 1)
        a[mk & (R == r)] = np.median(a[ring], 0).astype(np.uint8) if ring.any() else 0
    # mieux : l'aura est presque symétrique de part et d'autre de l'horizontale du centre -> reflet de la partie au-dessus du texte
    # (garde l'anneau et les rayons continus) ; puis raccord adouci sur 4 px au bord de la zone refaite
    ym = (2 * cy - Y).round().astype(int); ok = mk & (ym >= 0) & (ym < a.shape[0])
    ok &= ~mk[ym.clip(0, a.shape[0] - 1), Xg] & src[ym.clip(0, a.shape[0] - 1), Xg]
    a[ok] = a[ym[ok], Xg[ok]]
    w = cv2.GaussianBlur(mk.astype(np.float32), (0, 0), 2.5); fl = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 1.5)
    bord = (w > 0.05) & (w < 0.95); a[bord] = (a[bord] * (1 - 0.6 * (1 - np.abs(2 * w[bord] - 1)))[:, None] + fl[bord] * (0.6 * (1 - np.abs(2 * w[bord] - 1)))[:, None]).astype(np.uint8)
    yield f, Image.fromarray(ecrire(a, (118, 62, 268, 106), 'Classement', remplir=remplir_prof(prof), traits=((0, 0, 0), 4), ombre=(3, 3, 2, (0, 0, 0), 0.8), cmin=0.6))
    # mots des compteurs : « Perica », « reste », suffixe de rang
    for f in sorted(x for x in os.listdir(os.path.join(ICI, 'in')) if x.startswith(C) and any(k in x for k in
                    ('ColorEff_NumUnit02_', 'Kaiji_NumUnit02', 'Silver_Num_Unit02', 'White_Num_Unit02', 'Yellow_Num_Unit02', 'Yellow_Num_Unit00'))):
        a0 = lire_in(f); prof, cerne = releve(a0); ys, xs = np.where(a0[..., 3] > 150); H, W = a0.shape[:2]
        rim = 'ColorEff' in f; t = ys.max() - ys.min()
        A = vide(a0); poser(A, glyphes('reste' if 'Unit00' in f else 'Perica', GEOI, 120, 0.02), (2, max(1, ys.min()), W - 2, min(H - 1, ys.max())), cmin=0.6)
        tr = [(cerne, max(1, t // 16))] + ([((235, 230, 220), max(1, t // 22))] if rim else [])
        yield f, styler(A, remplir_prof(prof), tr, ombre=(max(1, t // 20), max(1, t // 14), 1, (0, 0, 0), 0.7))
    f = C + 'Gold_NumUnit01.png'; a0 = lire_in(f); prof, cerne = releve(a0, (0, 0, 110, 120)); a = a0.copy(); a[:, :120] = 0
    A = vide(a); poser(A, glyphes('e', GEOI, 120), (24, 44, 96, 112), cmin=0.9)
    yield f, styler(A, remplir_prof(prof), [(cerne, 4)], ombre=(3, 4, 2, (0, 0, 0), 0.8), fond=a)

# ---------- collab Touhou 2e partie (retour EX) : les deux venus de Tokyo ----------
def _outils_affiche(T_):
    BLC = [(0, (255, 255, 255)), (1, (244, 240, 248))]
    def titre(txt, t, bord=(40, 8, 60), om=(25, 0, 40), deg=BLC, it=0.14):
        c = F.texte_couches(txt, 'gothique', t, [(bord, max(3, t // 12))], deg, it)
        return F.ombre(c, max(2, t // 16), max(3, t // 11), max(2, t // 16), om, 0.9)
    def vs(txt, t):   # « VS. … » : comme KANDO / Touhou 3 (validés)
        c = F.texte_couches(txt, 'serif_gi', t, [((255, 255, 255), max(3, t // 16))], [(0, (70, 94, 110)), (0.45, (32, 44, 52)), (1, (0, 0, 0))], 0.0)
        return F.lueur(c, (255, 255, 255), 6, 1.0, 1)
    def P(img, c, box, ancre='c', cmin=0.72, ang=0):
        if ang: c = c.rotate(ang, Image.BICUBIC, expand=True)
        x0, y0, x1, y1 = box; H2._poser_h(img, c, x0, y0, x1, y1, cmin=cmin, ancre=ancre)
    def efface(f, gros, petits=(), ext=(10, 8, 22, 26)):
        a = lire_in(f); H, W = a.shape[:2]
        bb = [(max(0, x0 - ext[0]), max(0, y0 - ext[1]), min(W, x1 + ext[2]), min(H, y1 + ext[3])) for x0, y0, x1, y1 in gros]
        return Image.fromarray(H2._effacer(a, bb + list(petits), pad=4))
    def cerne(f, box): return releve(lire_in(f), box, sombre=90)[1]
    return titre, vs, P, efface, cerne

def eveil(t):
    """« ~Éveil~ » : argent métallique en serif italique, cerne noir, lueur orangée (rendu du 覚醒 d'origine, comme la 1.50)."""
    c = F.texte_couches('~Éveil~', 'serif_gi', t, [((10, 10, 14), max(4, t // 12)), ((230, 230, 236), max(2, t // 30))],
                        [(0, (255, 255, 255)), (0.45, (225, 228, 235)), (0.55, (120, 125, 140)), (1, (235, 238, 245))], 0.0)
    return F.lueur(c, (255, 170, 60), 8, 0.8, 1)

def taiken_menus_300():
    """(16/12, 3.00) Collab Touhou 2e partie (retour EX) : étiquettes « Les deux venus de Tokyo » / « Les assassins de Tokyo » des
    chargements et des fonds de sélection, « ~Éveil~ » (comme la 1.50), Objets collab à gagner !. Même rendu que KANDO (validé).
    Repris tels quels (identiques au pixel près à des images déjà validées) : vignettes ~Éveil~ (1.50), étiquettes des récompenses,
    panneau Aime, VS. CHOIX, CHOIX DU VS (2.80)."""
    for n in range(1, 7):
        f = TK + 'Load__Texture__T_Expansion_Toho02_Load_%02d.png' % n; a = X._eff2(lire_in(f), [(1330, 632, 1562, 676)], pad=2); img = Image.fromarray(a)
        c = F.texte_couches('Les deux venus de Tokyo', 'gothique', 70, [((10, 10, 12), 7)], [(0, (255, 255, 255)), (1, (240, 240, 240))], 0.2)
        H2._poser_h(img, F.ombre(c, 3, 4, 2, (0, 0, 0), 0.7), 1330, 634, 1720, 674, cmin=0.8, ancre='g'); yield f, img
    for n in range(1, 7):
        f = TK + 'MapIdSelect__Textures__T_Expansion_Toho02_MapID_BG_%02d.png' % n
        if n <= 3: b1, b2, ev = (1620, 352, 1862, 400), (1395, 402, 1860, 484), None
        else: b1, b2, ev = (1615, 284, 1795, 318), (1440, 320, 1800, 370), (1370, 378, 1812, 548)
        a = X._eff2(lire_in(f), [b1, b2] + ([ev] if ev else []), pad=3); img = Image.fromarray(a)
        c = F.texte_couches('Les assassins de Tokyo', 'gothique', 70, [((10, 10, 12), 5)], [(0, (255, 255, 255)), (1, (236, 238, 240))], 0.2)
        H2._poser_h(img, F.ombre(c, 3, 4, 2, (0, 0, 0), 0.8), b1[0] - 60, b1[1] + 6, b1[2] - 2, b1[3] - 4, cmin=0.7, ancre='d')
        c = F.texte_couches('Les deux venus de Tokyo', 'gothique', 120, [((10, 10, 12), 6)], [(0, (255, 255, 255)), (1, (236, 238, 240))], 0.2)
        H2._poser_h(img, F.ombre(c, 5, 7, 4, (0, 0, 0), 0.8), b2[0] - 150, b2[1] + 6, b2[2], b2[3] - 6, cmin=0.7, ancre='d')
        if ev: H2._poser_h(img, eveil(150), ev[0], ev[1] + 10, ev[2], ev[3] - 10, cmin=0.8)
        yield f, img
    f = TK + 'ModeSelect__Textures__T_Expansion_Toho02_ModeRewardImage.png'; a0 = lire_in(f)
    box = (130, 314, 594, 368); img = Image.fromarray(X._eff2(a0.copy(), [box], pad=1))   # le cadre orange autour est gardé
    c = H2._relief('Objets collab à gagner !', 90, H2._degv((0, (14, 10, 40)), (1, (3, 1, 27))), [((251, 223, 46), 4), ((243, 182, 19), 3)], it=0.22)
    H2._poser_h(img, F.lueur(c.crop(c.getbbox()), (202, 105, 0), 7, 0.9, 1), box[0] + 2, box[1] + 4, box[2] - 2, box[3] - 4, cmin=0.7); yield f, img

def reprises_exp_300():
    """(16/12, 3.00) Images d'extension identiques au pixel près à des images déjà validées : traduction reprise telle quelle."""
    R = {TK + 'MapIdSelect__Textures__T_Expansion_Toho02_MapID_PanelBG_04.png': 'idac150/ui/valide/Select__Story__Special__Textures__T_Special_mode_VSType_Select_BG09.png',
         TK + 'MapIdSelect__Textures__T_Expansion_Toho02_MapID_PanelBG_05.png': 'idac150/ui/valide/Select__Story__Special__Textures__T_Special_mode_VSType_Select_BG10.png',
         TK + 'MapIdSelect__Textures__T_Expansion_Toho02_MapID_PanelBG_06.png': 'idac150/ui/valide/Select__Story__Special__Textures__T_Special_mode_VSType_Select_BG11.png',
         TK + 'ModeSelect__Textures__T_Expansion_Toho02_ModeRewardName.png': 'idac280/ui/valide/IND__Expansion__02_KANDO__UI__ModeSelect__Texture__T_Expansion_DIVA_ModeRewardName.png',
         TK + 'Result__Textures__T_Expansion_Toho02_Result_Guest.png': 'idac280/ui/valide/IND__Expansion__02_KANDO__UI__Result__Texture__T_Expansion_DIVA_Result_Guest.png',
         'IND__Expansion__Common__UI__Texture__T_Expansion_Continue_mozi.png': 'idac280/ui/valide/IND__Expansion__02_KANDO__UI__Continue__Texture__T_Expansion_DIVA_Continue_mozi.png',
         'IND__Expansion__Common__UI__Texture__T_Expansion_MenuTitle_01.png': 'idac280/ui/valide/IND__Expansion__02_KANDO__UI__MapIdSelect__Texture__T_Expansion_DIVA_MenuTitle_01.png'}
    for f, src in R.items(): yield f, Image.open('@RACINE@/' + src)

def taiken_astuces_300():
    """(16/12, 3.00) Affiches de la collab Touhou 2e partie (retour EX). Mêmes phrases que les affiches Touhou 2 de la 1.50 et que
    KANDO (validés) ; arcs nommés comme dans les textes (VS. Arc Akina / Irohazaka / Tsukuba). Logo Touhou Project, titres des
    musiques (HEARTSTRINGS, PRESERVED VAMPIRE), badges CLEAR / Locked et mentions légales gardés."""
    T = TK + 'Tips__Textures__T_Expansion_Tips_Toho02_Tips_%02d.png'
    titre, vs, P, efface, cerne = _outils_affiche(TK)
    # 01 : « 東方Project コラボ 第2弾 EX復刻 開催中！ »
    f = T % 1; img = efface(f, [(800, 750, 1092, 866), (1135, 680, 1495, 805), (1145, 805, 1475, 885), (1515, 755, 1825, 855)])
    CY = [(0, (190, 255, 255)), (0.5, (60, 230, 245)), (1, (20, 170, 200))]
    P(img, titre('collab', 120, bord=(120, 0, 30), om=(60, 0, 10)), (808, 770, 1085, 856))
    P(img, titre('2e édition', 130, bord=(10, 40, 70), om=(0, 20, 40), deg=CY), (1140, 690, 1495, 800))
    P(img, titre('retour EX', 90, bord=(10, 40, 70), om=(0, 20, 40), deg=CY), (1150, 812, 1475, 880))
    P(img, titre('en cours !', 100, bord=(120, 0, 30), om=(60, 0, 10)), (1515, 762, 1825, 850))
    yield f, img
    # 02 : « 東京から来た二人が北関東各地に出没！？ », trois VS
    f = T % 2; bd = cerne(f, (150, 75, 1000, 185))
    img = efface(f, [(150, 72, 1005, 188), (1008, 108, 1805, 188), (1045, 212, 1805, 272), (640, 556, 1175, 704), (375, 812, 910, 924), (1055, 762, 1435, 872)])
    P(img, titre('Les deux venus de Tokyo', 130, bord=bd), (155, 80, 1000, 184), 'g')
    P(img, titre('débarquent au nord du Kanto !?', 80, bord=bd), (1010, 116, 1800, 184), 'g')
    P(img, titre('Bats-les en course et monte ton VS Lv. !', 60, bord=(110, 0, 20), om=(50, 0, 10)), (1050, 218, 1800, 268), 'd')
    P(img, vs('VS. Arc Akina', 120), (645, 570, 1170, 695)); P(img, vs('VS. Arc Irohazaka', 100), (380, 822, 905, 915)); P(img, vs('VS. Arc Tsukuba', 90), (1060, 772, 1430, 865))
    yield f, img
    # 03 : récompenses
    f = T % 3; a = lire_in(f); mk = np.zeros(a.shape[:2], np.uint8)
    for x0, y0, x1, y1 in ((648, 460, 1062, 604), (1232, 456, 1682, 604), (88, 508, 254, 588)):
        z = a[y0:y1, x0:x1, :3].astype(int); mx = z.max(-1); sat = mx - z.min(-1)
        t_ = ((sat < 60) & (mx > 190)) | (mx < 110) | ((z[..., 0] > 200) & (z[..., 2] < 120))
        t_ = cv2.morphologyEx(t_.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); mk[y0:y1, x0:x1] = cv2.dilate(t_, np.ones((11, 11), np.uint8))
    al = a[..., 3].copy(); F.lama_ia(a, mk); a[..., 3] = al; H, W = a.shape[:2]
    gros = [(275, 96, 1690, 200), (478, 682, 1445, 762)]
    petits = [(800, 598, 1112, 684), (608, 844, 926, 906), (1026, 844, 1262, 906), (304, 320, 378, 344), (444, 410, 508, 434), (1456, 954, 1774, 1044),
              (278, 786, 620, 880), (1540, 786, 1872, 882)]
    bb = [(max(0, x0 - 10), max(0, y0 - 8), min(W, x1 + 22), min(H, y1 + 26)) for x0, y0, x1, y1 in gros]
    img = Image.fromarray(H2._effacer(a, bb + petits, pad=3))
    P(img, titre('Monte ton VS Lv. et gagne des objets !', 120), (280, 102, 1685, 196))
    def recomp(txt, t, fill=None, halo=(70, 200, 245)):
        fill = fill or H2._degv((0, (255, 255, 255)), (0.46, (236, 252, 252)), (0.52, (150, 214, 220)), (1, (205, 246, 246)))
        return H2._relief(txt, t, fill, [((14, 21, 58), max(4, t // 10)), ((140, 222, 244), max(2, t // 26))], extru=(max(2, t // 26), max(3, t // 18), (6, 10, 34)), it=0.22, halo=(halo, 7))
    P(img, recomp('Musique', 90), (96, 516, 250, 580), ang=5, cmin=0.62)
    P(img, recomp('Figurine acrylique', 90), (650, 464, 1060, 546), ang=8, cmin=0.58); P(img, recomp('(Sakuya Izayoi)', 80), (690, 536, 1040, 602), ang=8, cmin=0.6)
    P(img, recomp('Sticker vinyle', 90), (1250, 458, 1670, 540), ang=8, cmin=0.6); P(img, recomp('(Sakuya Izayoi)', 80), (1290, 530, 1650, 596), ang=8, cmin=0.6)
    ROSE = H2._degv((0, (255, 230, 250)), (0.5, (255, 140, 230)), (1, (250, 90, 200))); OR = H2._degv((0, (255, 250, 200)), (0.5, (255, 220, 60)), (1, (250, 170, 20)))
    P(img, recomp('Sticker vinyle', 80, ROSE, (255, 80, 200)), (290, 790, 590, 834), ang=5, cmin=0.6); P(img, recomp('(Flandre Scarlet)', 70, ROSE, (255, 80, 200)), (285, 830, 615, 872), ang=5, cmin=0.6)
    P(img, recomp('Sticker vinyle', 80, OR, (255, 170, 40)), (1560, 790, 1860, 834), ang=5, cmin=0.6); P(img, recomp('(Remilia Scarlet)', 70, OR, (255, 170, 40)), (1548, 830, 1866, 872), ang=5, cmin=0.6)
    for (x0, y0, x1, y1) in ((306, 324, 374, 340), (446, 414, 504, 430)): P(img, titre('- Musique -', 30, bord=(8, 30, 45)), (x0 - 8, y0, x1 + 8, y1), cmin=0.6)
    P(img, vs('VS. Arc Akina', 70), (818, 624, 1100, 676))
    P(img, titre('Les récompenses changent selon le VS !', 110), (482, 688, 1440, 758))
    P(img, vs('VS. Arc Irohazaka', 60), (612, 858, 912, 902)); P(img, vs('VS. Arc Tsukuba', 60), (1030, 858, 1255, 902))
    P(img, titre("Plus d'infos sur le web !", 24), (1460, 958, 1700, 982), 'g', cmin=0.6)
    P(img, titre('Initial D THE ARCADE', 34), (1460, 986, 1760, 1018), 'g', cmin=0.6)
    P(img, titre('Site officiel', 22), (1460, 1022, 1600, 1042), 'g', cmin=0.6)
    yield f, img
    # 04 : « Toi qui as joué au dernier mode spécial ! Reprends où tu en étais ! » (comme KANDO)
    f = T % 4; img = efface(f, [(55, 90, 1840, 200), (476, 270, 1460, 490), (560, 770, 1330, 880)])
    P(img, titre('Toi qui as joué au dernier mode spécial !', 120, bord=(15, 10, 25)), (65, 100, 1835, 196))
    P(img, titre('Reprends où tu en étais !', 220, bord=(90, 20, 0), om=(60, 10, 0)), (480, 306, 1445, 484), ang=4)
    P(img, titre("Tu repars avec ta progression d'alors !", 70, bord=(110, 0, 70)), (575, 778, 1320, 870), ang=4)
    yield f, img
    # 05 : « あの二人がまさかの覚醒‥!? », bulles, 覚醒, « 覚醒した二人を撃破することはできるか‥ » (phrases de la 1.50)
    f = T % 5; bd = cerne(f, (400, 95, 1500, 195))
    img = efface(f, [(395, 92, 1505, 196), (690, 555, 1230, 805), (395, 845, 1525, 915)], petits=[(338, 352, 394, 478), (1488, 286, 1546, 566)])
    P(img, titre('Ces deux-là… éveillés !?', 130, bord=bd), (420, 100, 1490, 190))
    P(img, eveil(170), (700, 590, 1225, 770), cmin=0.85)
    P(img, titre('Pourras-tu battre ces deux éveillés… ?', 90, bord=bd), (420, 852, 1500, 910))
    NOIR = [(0, (20, 20, 20)), (1, (20, 20, 20))]
    for lignes, (x0, y0, x1, y1) in ((['On', 'y', 'va.'], (318, 330, 414, 500)), (['Tu vas', 'sortir…', 'ÇA ?'], (1466, 300, 1570, 552))):
        h = (y1 - y0) // len(lignes)
        for i, l in enumerate(lignes): P(img, F.texte_couches(l, 'gothique', 50, [], NOIR, 0.0), (x0, y0 + i * h + 6, x1, y0 + i * h + min(h - 6, 42)), cmin=0.7)
    yield f, img

def kaiji_astuce_300():
    """(16/12, 3.00) Affiche des règles de la collab Kaiji. Phrases reprises des textes traduits (témoin de drift, Perica,
    Chinchiro). Gardés : logo de l'événement, onomatopées (ざわ, ドドド), compteurs, mentions légales."""
    f = S + 'Tips__Textures__T_Tips_Kaiji_Tips_02.png'; a0 = lire_in(f)
    titre, vs, P, efface, cerne = _outils_affiche(S)
    prof, cr = releve(a0, (829, 57, 1714, 264), sombre=60)
    gros = [(822, 50, 1722, 160), (940, 164, 1575, 272), (255, 360, 852, 506), (1212, 360, 1758, 506), (1496, 830, 1800, 892),
            (1158, 950, 1558, 1002), (1206, 1002, 1672, 1068)]
    petits = [(143, 336, 225, 360), (1082, 336, 1161, 360), (110, 560, 190, 582), (296, 518, 418, 546), (232, 692, 440, 762), (1196, 608, 1275, 653)]
    img = efface(f, gros, petits, ext=(4, 4, 10, 12)); a = np.array(img)
    def serif(a, box, txt, remplir, traits, ombre=(4, 5, 3, (0, 0, 0), 0.85), lueur=None, ancre='c', cmin=0.8):
        A = vide(a); poser(A, glyphes(txt, GEO, 120, 0.02), box, ancre=ancre, cmin=cmin)
        return np.array(styler(A, remplir, traits, ombre=ombre, lueur=lueur, fond=a))
    ROUGE = H2._degv((0, (255, 95, 75)), (0.5, (228, 22, 28)), (1, (255, 150, 60)))   # rouge vif -> orangé en bas, liseré clair
    a = serif(a, (836, 62, 1712, 152), 'Allume le témoin de drift', ROUGE, [((255, 240, 220), 3), ((60, 0, 0), 4)], lueur=((200, 0, 0), 8, 0.9))
    a = serif(a, (950, 172, 1566, 262), 'et gagne des Perica !', ROUGE, [((255, 240, 220), 3), ((60, 0, 0), 4)], lueur=((200, 0, 0), 8, 0.9))
    JAUNE = H2._degv((0, (255, 252, 200)), (0.5, (255, 230, 60)), (1, (240, 180, 20)))
    a = serif(a, (1500, 836, 1795, 888), 'Après la course…', JAUNE, [((0, 0, 0), 4)])
    a = serif(a, (1160, 956, 1556, 1000), 'Mise tes Perica gagnés en drift', JAUNE, [((0, 0, 0), 3)], cmin=0.7)
    a = serif(a, (1210, 1008, 1668, 1064), 'dans une partie de Chinchiro !', JAUNE, [((0, 0, 0), 4)], cmin=0.7)
    img = Image.fromarray(a); B = [(0, (255, 255, 255)), (1, (240, 240, 240))]
    def g(txt, t, box, bord=(0, 0, 0), deg=B, ancre='g', cmin=0.7):
        c = F.texte_couches(txt, 'gothique', t, [(bord, max(2, t // 14))], deg, 0.0); P(img, F.ombre(c, 2, 3, 2, (0, 0, 0), 0.8), box, ancre, cmin)
    g('Règle', 30, (140, 338, 228, 358), ancre='c'); g('Règle', 30, (1080, 338, 1164, 358), ancre='c')
    g('Allume le témoin en drift rapide :', 60, (262, 392, 850, 440)); g('tes Perica augmentent !', 60, (262, 452, 850, 500))
    g('Enchaîne les drifts :', 60, (1222, 392, 1756, 440)); g('combo et Perica à gogo !', 60, (1222, 452, 1756, 500))
    RG = [(0, (255, 80, 60)), (1, (220, 20, 20))]
    g('Bonus vitesse', 24, (104, 562, 196, 580), bord=(60, 0, 0), deg=RG, ancre='c', cmin=0.6); g('Bonus vitesse', 30, (294, 520, 420, 544), bord=(60, 0, 0), deg=RG, ancre='c', cmin=0.6)
    g('Témoin rouge allumé :', 36, (236, 698, 438, 726), ancre='c', cmin=0.6); g('gains encore plus élevés !', 36, (236, 730, 438, 758), ancre='c', cmin=0.6)
    g('Bonus', 26, (1196, 612, 1276, 630), bord=(60, 0, 0), deg=RG, ancre='c', cmin=0.6); g('combo', 26, (1196, 632, 1276, 652), bord=(60, 0, 0), deg=RG, ancre='c', cmin=0.6)
    yield f, img

FAMILLES = {'kaiji_astuce_300': kaiji_astuce_300, 'taiken_menus_300': taiken_menus_300, 'taiken_astuces_300': taiken_astuces_300, 'reprises_exp_300': reprises_exp_300, 'kaiji_menus_300': kaiji_menus_300, 'kaiji_course_300': kaiji_course_300, 'kaiji_chinchiro_300': kaiji_chinchiro_300}
if __name__ == '__main__':
    fam = sys.argv[1]; dst = os.path.join(ICI, 'familles', fam); os.makedirs(dst, exist_ok=True)
    for f, img in FAMILLES[fam](): img.save(os.path.join(dst, f))
    F.a_valider(fam); print(fam, len(os.listdir(dst)))
