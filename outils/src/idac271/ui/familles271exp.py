"""Familles de l'extension MF Ghost de la 2.71 (IND/Expansion/01_MFG02, oubliée par la 1re extraction) : originaux dans
idac271/ui/in/Expansion__*.png (copiés depuis idac271/exp/in, voir extraire271-exp.py). Mêmes outils que familles271."""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from familles271 import *
import familles271 as T7
from PIL import ImageFont, ImageDraw
E = 'Expansion__'
W_ = 'Expansion__01_MFG02__StoryDrama__Textures__Word__VS%s__T_MFG02_Drama_Word_VS_%s.png'
GEO, GEOI = 'C:/Windows/Fonts/georgiab.ttf', 'C:/Windows/Fonts/georgiaz.ttf'

# Répliques des drames MF Ghost (bandeaux à traînée). [mot] = plus gros, en blanc ; {mot} = plus gros, doré, italique.
# Termes repris des textes déjà traduits (« Fierté de Gunma », « Ogata », ADN de la vitesse sur route).
REPLIQUES = {
    '1_3-1_2': ['…Rien d\'anormal côté machine'],
    '1_3-1_3': ["Et de mon côté, je n'ai aucun mal", 'à piloter la machine'],
    '1_3-1_4': ['Sans même avoir à [forcer]…'],
    '1_3-1_5': ['Je devrais être sacré {champion} cette saison'],
    '1_3-1_6': ['…Elle est ennuyeuse, la MFG'],
    '2_10-2_1': ["Ce que tu as, c'est la même chose que moi…", 'un sens de la [route] hors du commun… !!'],
    '2_10-2_2': ['Mais… je ne peux [pas perdre] !!'],
    '2_10-2_3': ["Cet [ADN] de la [vitesse sur route], transmis sans faille…"],
    '2_10-2_4': ["Du boss [Keisuke Takahashi] jusqu'à moi, il a été [transmis] !!"],
    '2_10-2_4_a': ["Du boss [Keisuke Takahashi] jusqu'à moi,"],
    '2_10-2_4_b': ['il a été [transmis] !!'],
    '2_10-2_5': ['Je vais te la montrer,', 'la [Fierté de Gunma] !!'],
    '2_10-2_6': ['Je ne vise que le {sommet} !!'],
    '3_10-2_2': ['[Ogata !!]'],
    '3_10-2_3': ['Je lance ma revanche.   [Over]'],
    '3_10-2_4': ['Quoi !? Attends… [calme-toi]…'],
    '3_10-2_5': ['Pitié, Kanata !! Ménage ton coude'],
    '3_10-2_6': ['{Pas question !!}'],
    '3_10-2_7': ["Tant que je n'aurai pas [repassé] toutes les voitures… !!"],
    '3_10-2_8_a': ["{Cette course} ne peut pas {s'arrêter là} !!"],
    '3_9-2_1': ['…Il me suit toujours, hein'],
    '3_9-2_2': ['Son niveau a monté', "depuis la manche d'ouverture"],
    '3_9-2_3': ['Mais au fond, ce qui vole autour de mon visage…'],
    '3_9-2_4': ["…n'est qu'un [moucheron] agaçant de plus…"],
    '3_9-2_5': ["S'il me gêne, je l'{écrase}… !!"],
}
# gardés tels quels : 3_10-2_1 (« ・・!! », ponctuation seule) et 3_10-2_8_b (« OVER!! », anglais de la réplique radio)

BLANC_ = [(0, (255, 255, 255)), (0.85, (255, 255, 255)), (1, (250, 244, 244))]   # relevé : blanc pur
OR_ = [(0, (255, 255, 250)), (0.3, (254, 247, 177)), (0.6, (254, 229, 117)), (0.85, (255, 174, 36)), (1, (255, 160, 28))]   # relevé sur « チャンピオン », « イヤです!! »

def _sur(out, rgb, a):
    """« over » en alpha non prémultiplié : out (H, W, 4) float, rgb (3,) ou (H, W, 3), a (H, W) 0..1."""
    oa = out[..., 3] / 255; na = a + oa * (1 - a); n = np.maximum(na, 1e-6)[..., None]
    out[..., :3] = (np.asarray(rgb, np.float32) * a[..., None] + out[..., :3] * (oa * (1 - a))[..., None]) / n
    out[..., 3] = na * 255

def _segments(l):
    out = []
    for m in re.finditer(r'\[([^\]]*)\]|\{([^}]*)\}|([^\[\{]+)', l):
        if m.group(1) is not None: out.append((m.group(1), 'gros'))
        elif m.group(2) is not None: out.append((m.group(2), 'or'))
        else: out.append((m.group(3), 'n'))
    return out

def _degrade_masque(m, deg, y0, y1):
    H, W = m.shape; g = np.zeros((H, W, 4), np.uint8)
    pos = [p for p, _ in deg]; cols = np.array([c for _, c in deg], np.float32)
    for y in range(H):
        k = min(1, max(0, (y - y0) / max(1, y1 - y0)))
        g[y, :, :3] = [np.interp(k, pos, cols[:, i]) for i in range(3)]
    g[..., 3] = m; return g

def _ligne(l, t, k_gros=1.28):
    """Une ligne de réplique : lettres seules (dégradé), segments sur une même ligne de base."""
    segs = _segments(l); parts = []
    for s, sorte in segs:
        tt = int(t * (k_gros if sorte != 'n' else 1)); f = ImageFont.truetype(GEOI if sorte == 'or' else GEO, tt)
        parts.append((s, sorte, f))
    asc = max(f.getmetrics()[0] for *_, f in parts); desc = max(f.getmetrics()[1] for *_, f in parts)
    W = int(sum(f.getlength(s) for s, _, f in parts)) + 40; H = asc + desc + 20
    out = np.zeros((H, W, 4), np.uint8); x = 10
    for s, sorte, f in parts:
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text((x, 10 + asc), s, font=f, fill=255, anchor='ls')
        m = np.array(m); bb = f.getbbox(s, anchor='ls')
        g = _degrade_masque(m, OR_ if sorte == 'or' else BLANC_, 10 + asc + bb[1], 10 + asc + bb[3])
        a = out[..., 3:].astype(np.float32) / 255; b = g[..., 3:].astype(np.float32) / 255
        out[..., :3] = (g[..., :3] * b + out[..., :3] * (1 - b)).astype(np.uint8); out[..., 3] = np.maximum(out[..., 3], g[..., 3])
        x += f.getlength(s)
    im = Image.fromarray(out); return im.crop(im.getbbox())

def _effets(c, lueur, ombre_c, k=1.0):
    """Ombre portée sombre en bas à droite + lueur colorée autour des lettres (comme les originaux)."""
    pad = int(24 * k) + 6; W, H = c.width + 2 * pad, c.height + 2 * pad
    al = np.zeros((H, W), np.float32); al[pad:pad + c.height, pad:pad + c.width] = np.array(c)[..., 3] / 255
    # relevé sur l'original (opacité de la lueur selon la distance aux lettres : 219 à 1 px, 131 à 3, 42 à 6, 8 à 11) ;
    # ombre rouge très sombre décalée en bas à droite
    gl = np.clip(cv2.GaussianBlur(cv2.dilate(al, np.ones((3, 3), np.uint8)), (0, 0), 2.6 * k) * 1.9, 0, 1)
    om = np.roll(np.roll(cv2.GaussianBlur(cv2.dilate(al, np.ones((3, 3), np.uint8)), (0, 0), 1.5 * k), int(3 * k), 0), int(3 * k), 1)
    out = np.zeros((H, W, 4), np.float32)
    _sur(out, lueur, gl * 0.95); _sur(out, ombre_c, om * 0.85)
    lay = np.zeros((H, W, 4), np.float32); lay[pad:pad + c.height, pad:pad + c.width] = np.array(c).astype(np.float32)
    _sur(out, lay[..., :3], lay[..., 3] / 255)
    o = np.zeros((H, W, 4), np.uint8); o[..., :3] = np.clip(out[..., :3], 0, 255); o[..., 3] = np.clip(out[..., 3], 0, 255)   # _sur garde l'alpha en 0..255
    return Image.fromarray(o), pad

def _lignes_orig(a):
    """Lignes de texte de l'original (furigana ignorés) : [(x0, y0, x1, y1)]."""
    core = (a[..., 3] >= 250) & (a[..., :3].max(-1) > 200)
    rows = core.sum(1) > 3; bandes = []; y = 0; H = len(rows)
    while y < H:
        if rows[y]:
            y0 = y
            while y < H and rows[y]: y += 1
            if bandes and y0 - bandes[-1][1] < 6: bandes[-1][1] = y
            else: bandes.append([y0, y])
        else: y += 1
    hmax = max(b - a_ for a_, b in bandes)
    out = []
    for y0, y1 in bandes:
        if y1 - y0 < 0.45 * hmax: continue   # furigana
        xs = np.where(core[y0:y1].any(0))[0]; out.append((xs.min(), y0, xs.max(), y1))
    return out

def _trainee(a, ligne, zone):
    """Traînée (couleur unie, alpha en toit horizontal x profil vertical) refaite d'après les colonnes sans texte."""
    x0, y0, x1, y1 = ligne; za, zb = zone; H, W = a.shape[:2]
    al = a[za:zb, :, 3].astype(np.float32)
    core = (a[za:zb, :, 3] >= 250) & (a[za:zb, :, :3].max(-1) > 200)
    occ = cv2.dilate(core.any(0).astype(np.uint8)[None], np.ones((1, 61), np.uint8))[0] > 0
    M = al.max(0); xs = np.arange(W)
    g_ = (M > 8) & (M < 200) & ~occ
    gauche = g_ & (xs < x0); droite = g_ & (xs > x1)
    if gauche.sum() > 10: pg = np.polyfit(xs[gauche], M[gauche], 1)
    else: pg = None
    if droite.sum() > 10: pd = np.polyfit(xs[droite], M[droite], 1)
    else: pd = None
    if pg is None: pg = (-pd[0], pd[1] + 2 * pd[0] * (x0 + x1) / 2)
    if pd is None: pd = (-pg[0], pg[1] + 2 * pg[0] * (x0 + x1) / 2)
    toit = np.clip(np.minimum(np.polyval(pg, xs), np.polyval(pd, xs)), 0, 255)
    cols = np.where(g_ & (M > 25))[0]
    prof = (al[:, cols] / M[cols][None]).mean(1) if len(cols) else np.exp(-((np.arange(zb - za) - (y0 + y1) / 2 + za) / 8.0) ** 2)
    sel = (a[za:zb, :, 3] > 10) & (a[za:zb, :, 3] < 150) & ~occ[None]
    coul = np.median(a[za:zb][sel][:, :3], 0) if sel.sum() else np.array([222, 38, 58])
    t = np.zeros((H, W, 4), np.float32); t[za:zb, :, :3] = coul; t[za:zb, :, 3] = np.clip(prof[:, None] * toit[None], 0, 255)
    return t, tuple(int(v) for v in coul)

def mfg_repliques_271():
    """(16/12, 2.71) Répliques des drames MF Ghost : bandeaux transparents, lettres blanches (mots forts plus gros ou dorés en italique),
    ombre sombre, lueur rouge (ou cyan pour la radio d'Ogata) et traînée horizontale. La traînée est refaite d'après l'original
    (couleur, pente du toit, profil vertical relevés hors du texte) ; le français en Georgia gras est centré sur chaque ligne d'origine."""
    for k, lignes in REPLIQUES.items():
        vs = k.split('_')[0]; f = W_ % (vs, k); a = lire_in(f); H, W = a.shape[:2]
        L = _lignes_orig(a)
        if len(L) != len(lignes): print('lignes', k, len(L), 'au lieu de', len(lignes))
        L = L[:len(lignes)]
        bornes = [0] + [(L[i][3] + L[i + 1][1]) // 2 for i in range(len(L) - 1)] + [H]
        out = np.zeros((H, W, 4), np.float32); textes = []
        for i, (lg, txt) in enumerate(zip(L, lignes)):
            t, coul = _trainee(a, lg, (bornes[i], bornes[i + 1]))
            _sur(out, t[..., :3], t[..., 3] / 255)
            bleu = coul[2] > coul[0]
            lueur = (0, 198, 254) if bleu else (240, 4, 6); ombre_c = (14, 52, 62) if bleu else (60, 14, 14)   # relevés sur l'original
            x0, y0, x1, y1 = lg; h = y1 - y0
            gros = any(s != 'n' for _, s in _segments(txt))
            tout_gros = all(s_ != 'n' for t_, s_ in _segments(txt) if t_.strip())
            taille = int(h * (0.9 / 1.28 if tout_gros else 1.0 / 1.25 if gros else 1.0)); wmax = W - 90
            c = _ligne(txt, taille)
            if c.width > wmax: c = _ligne(txt, int(taille * wmax / c.width))
            cx = min(max((x0 + x1) / 2, c.width / 2 + 45), W - c.width / 2 - 45)
            textes.append((c, cx, (y0 + y1) / 2, lueur, ombre_c))
        img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
        for c, cx, cy, lueur, ombre_c in textes:
            e, pad = _effets(c, lueur, ombre_c, max(0.6, c.height / 50))
            img.alpha_composite(e, (int(cx - e.width / 2), int(cy - e.height / 2)))
        yield f, img

U_ = 'Expansion__01_MFG02__UI__'
def _eff2(a, boites, pad=4, transp=False):
    """Efface des boîtes par LaMa, couleurs ET alpha (fond transparent ou semi-transparent) ; transp=True : alpha mis à 0."""
    al = a[..., 3].copy(); mk = np.zeros(a.shape[:2], np.uint8)
    for x0, y0, x1, y1 in boites: mk[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad] = 1
    if transp: a[mk > 0] = 0; return a
    F.lama_ia(a, mk)
    g = np.repeat(al[..., None], 3, -1).astype(np.uint8); F.lama_ia(g, mk); a[..., 3] = np.where(mk > 0, g[..., 0], al)
    return a

def _texture(a, sel):
    """Remplissage pris dans l'original : pixels « sel » étendus à toute l'image (inpaint), pour remplir les nouvelles lettres."""
    z = a[..., :3].copy(); m = (~sel).astype(np.uint8)
    t = cv2.inpaint(z, m, 9, cv2.INPAINT_TELEA)
    def f(H, W): return np.array(Image.fromarray(t).resize((W, H), Image.LANCZOS)).astype(np.float32)
    return f

def _logo_feu(f, txt, it=0.0):
    """Logos ALL / CLEARED! / FAILED : intérieur texturé (feu ou bleu) repris de l'original, cerne noir, épais liseré blanc, ombre."""
    a = lire_in(f); H, W = a.shape[:2]; z = a[..., :3].astype(int)
    sat = z.max(-1) - z.min(-1); inte = (a[..., 3] > 200) & (sat > 60)
    ys, xs = np.where(a[..., 3] > 120); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    rem = _texture(a, inte)
    t = 160; c = H2._relief(txt, t, rem, [((10, 8, 8), 5), ((255, 255, 255), 9), ((30, 30, 30), 3)], extru=(5, 6, (0, 0, 0)), it=it)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); H2._poser_h(img, c, x0, y0, x1, y1, cmin=0.7); return img

def mfg_menus_271():
    """(16/12, 2.71) Menus de l'extension MF Ghost : logos de fin (TOUT / RÉUSSI ! / ÉCHEC, intérieur texturé repris de l'original),
    « PROCHAINE RÉCOMPENSE », étiquettes de mode et de résultat, tampons « Obtenu ! », panneau Aime, bandeaux « Objectif ».
    Termes repris des versions validées (RÉUSSI !, ÉCHEC, COMPLET!!, Objectif, Tout obtenu !, Objets collab à gagner !, Tampon de chat,
    Pièces d'accessoires, Musique, panneau Aime de aime_271). Logos MF Ghost / MFG, personnages, voitures et décors gardés."""
    C = U_ + 'Clear__Textures__T_Expantion_MFG02_Clear_%s.png'
    for n, txt in (('All', 'TOUT'), ('Cleared', 'RÉUSSI !'), ('Failed', 'ÉCHEC')):
        yield C % n, _logo_feu(C % n, txt, it=0.0)
    BLANC = H2._degv((0, (255, 255, 255)), (1, (240, 240, 244)))
    # PROCHAINE >>> / RÉCOMPENSE : blanc italique, flèches gardées
    f = U_ + 'Common__StorySelect_Big__T_Expansion_MFG02_RewardText.png'; a = lire_in(f)
    a[:, :222] = 0; a[:22, :240] = 0; a[96:] = 0; img = Image.fromarray(a)
    H2._poser_h(img, H2._relief('PROCHAINE', 90, BLANC, [((20, 20, 30), 3)], it=0.2), 4, 18, 220, 88, cmin=0.5, ancre='g')
    H2._poser_h(img, H2._relief('RÉCOMPENSE', 90, BLANC, [((20, 20, 30), 3)], it=0.2), 4, 112, 356, 190, cmin=0.5, ancre='g')
    yield f, img
    # bouton « ▶ HISTOIRE » (drame)
    f = U_ + 'MapIdSelect__Texture__T_Expansion_MFG02_Focus_Icon_Movie.png'; a = lire_in(f)
    sel = (a[16:42, 58:152, 3] > 200) & (a[16:42, 58:152, :3].max(-1) < 110)
    coul = tuple(int(v) for v in np.median(a[16:42, 58:152][sel][:, :3], 0))
    a = _eff2(a, [(58, 15, 152, 42)], pad=1); img = Image.fromarray(a)
    H2._poser_h(img, H2._relief('HISTOIRE', 80, H2._degv((0, coul), (1, coul)), [], it=0.0), 58, 17, 154, 40, cmin=0.6, ancre='g')
    yield f, img
    # MFG INFO + « Infos course » (lettres sombres cernées de jaune)
    f = U_ + 'MapIdSelect__Texture__T_Expansion_MFG02_MapID_InfoIcon.png'; a = lire_in(f)
    a[0:21, 132:] = 0; img = Image.fromarray(a)
    H2._poser_h(img, H2._relief('Infos course', 60, H2._degv((0, (40, 38, 20)), (1, (40, 38, 20))), [((250, 225, 30), 6)], it=0.0), 134, 1, 238, 20, cmin=0.6)
    yield f, img
    # « Driver's Information » -> « Infos pilote » (même police à chasse fixe, mêmes couleurs)
    for f, cf, cc in ((U_ + 'MapPositionIdSelect__Texture__T_Expansion_MFG02_MapPosition_DriversInfo.png', (250, 230, 40), (40, 40, 20)),
                      (U_ + 'Result__Texture__T_Expansion_MFG02_Result_DriversInfo.png', (245, 120, 30), None)):
        a = lire_in(f); H, W = a.shape[:2]; img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        c = H2._relief('Infos pilote', 80, H2._degv((0, cf), (1, cf)), [(cc, 8)] if cc else [], it=0.0, police='C:/Windows/Fonts/consolab.ttf')
        H2._poser_h(img, c, 0, 1, W, H - 1, cmin=0.7, ancre='g'); yield f, img
    # « 高難度 » -> « Difficile »
    f = U_ + 'MapPositionIdSelect__Texture__T_Expansion_MFG02_MapPosition_PanelIcon_01.png'; a = _eff2(lire_in(f), [(22, 9, 92, 35)], pad=2)
    img = Image.fromarray(a); H2._poser_h(img, H2._relief('Difficile', 80, BLANC, [((20, 5, 5), 5)], it=0.15), 14, 11, 104, 34, cmin=0.6); yield f, img
    # étiquettes des récompenses du mode
    f = U_ + 'ModeSelect__Texture__T_Expansion_MFG02_ModeRewardName.png'; a = _eff2(lire_in(f), [(48, 32, 160, 58), (270, 32, 420, 58), (530, 32, 590, 58)], pad=3)
    img = Image.fromarray(a)
    for txt, (x0, x1) in (('Tampon de chat', (40, 172)), ("Pièces d'accessoires", (258, 432)), ('Musique', (512, 610))):
        H2._poser_h(img, H2._relief(txt, 70, BLANC, [((25, 25, 30), 5)], extru=(2, 3, (0, 0, 0)), it=0.2), x0, 34, x1, 56, cmin=0.65)
    yield f, img
    # vignette « コラボアイテムをゲット! » -> « Objets collab à gagner ! »
    f = U_ + 'ModeSelect__Texture__T_Expansion_MFG02_ModeRewardImage.png'; a = _eff2(lire_in(f), [(128, 316, 575, 362)], pad=3)
    img = Image.fromarray(a)
    H2._poser_h(img, H2._relief('Objets collab à gagner !', 90, H2._degv((0, (255, 245, 120)), (0.55, (255, 200, 30)), (1, (240, 130, 10))), [((20, 10, 5), 7)], extru=(3, 4, (0, 0, 0)), it=0.22), 128, 318, 578, 360, cmin=0.7)
    yield f, img
    # onglet « New! » -> « Nouveau ! »
    f = U_ + 'ModeSelect__Texture__T_Expansion_MFG02_mode_Pop.png'; a = lire_in(f)
    z = a[8:34, 20:95]; rouge = np.median(z[(z[..., 0] > 150) & (z[..., 1] < 90)][:, :3], 0).astype(np.uint8)
    m = (z[..., 3] > 150) & (z[..., :3].min(-1) > 170); m = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; z[m, :3] = rouge
    img = Image.fromarray(a); H2._poser_h(img, H2._relief('Nouveau !', 70, BLANC, [], it=0.2), 25, 14, 90, 29, cmin=0.4); yield f, img
    # « スペシャル » du bandeau de course -> « Spécial »
    f = U_ + 'Race__Textures__T_Race_HeadTheory_MFG02.png'; a = lire_in(f)
    sel = (a[34:66, 395:530, :3].min(-1) > 120); grise = tuple(int(v) for v in np.median(a[34:66, 395:530][sel][:, :3], 0))
    a = _eff2(a, [(395, 34, 530, 66)], pad=2); img = Image.fromarray(a)
    H2._poser_h(img, H2._relief('Spécial', 80, H2._degv((0, grise), (1, grise)), [], it=0.25), 400, 36, 528, 64, cmin=0.7, ancre='d'); yield f, img
    # bandeaux « クリア条件 » -> « Objectif »
    for f, box in ((U_ + 'Race__Story__Textures__T_Race_StoryClearTaskB_MFG02.png', (28, 5, 216, 45)),
                   (U_ + 'Race__Story__Textures__T_Race_StoryClearTask_MFG02.png', (60, 5, 186, 32))):
        a = _eff2(lire_in(f), [box], pad=3); img = Image.fromarray(a); x0, y0, x1, y1 = box
        H2._poser_h(img, H2._relief('Objectif', 90, BLANC, [((15, 15, 20), 6)], extru=(2, 3, (0, 0, 0)), it=0.22), x0, y0 + 2, x1, y1 - 1, cmin=0.7, ancre='g'); yield f, img
    # « LIVE » -> « DIRECT » (rouge italique, ombre grise)
    f = U_ + 'RaceStart__Textures__T_Expantion_RaceStart_CharaBG_Live.png'; a = lire_in(f); H, W = a.shape[:2]
    rouge = tuple(int(v) for v in np.median(a[(a[..., 3] > 200) & (a[..., 0] > 150)][:, :3], 0))
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    H2._poser_h(img, H2._relief('DIRECT', 90, H2._degv((0, rouge), (1, rouge)), [], extru=(3, 4, (110, 110, 115)), it=0.25), 2, 4, W - 2, H - 4, cmin=0.6); yield f, img
    # « INTRODUCTION » (lettres rouge sombre sur fond grainé) -> « PRÉSENTATION »
    f = U_ + 'NovelMode__Overview__Textures__T_Expantion_NovelMode_Overview_MFG02_IntroBase.png'; a = lire_in(f)
    z = a[0:90, 20:670]; lum = z[..., :3].astype(int); rs = (lum[..., 0] - lum[..., 2] > 25)
    rouge = tuple(int(v) for v in np.percentile(z[rs][:, :3], 70, 0))
    a[0:94] = a[96:190]; img = Image.fromarray(a)   # fond grainé sans texte, recopié depuis les rangées du dessous
    c = H2._relief('PRÉSENTATION', 120, H2._degv((0, rouge), (1, rouge)), [], it=0.22)
    H2._poser_h(img, c, 22, 6, 680, 86, cmin=0.6, ancre='g'); yield f, img
    # tampons « 全獲得! » / « 獲得! » : cadre et lettres collés -> tampon redessiné : rectangle incliné à l'angle et aux
    # dimensions de l'original, même texture rouge (reprise de l'original), même halo jaune ; texte français incliné pareil
    for f, txt in ((U_ + 'Result__Texture__T_Expansion_MFG02_AllGetStamp.png', 'TOUT OBTENU !'),
                   (U_ + 'Result__Texture__T_Expansion_MFG02_Stamp.png', 'OBTENU !')):
        a = lire_in(f); H, W = a.shape[:2]; z = a[..., :3].astype(int)
        rs = (a[..., 3] > 220) & (z[..., 0] > 140) & (z[..., 1] < 110); rem = _texture(a, rs)
        pts = np.column_stack(np.where(a[..., 3] > 200))[:, ::-1].astype(np.float32)
        (cx, cy), (rw, rh), _ = cv2.minAreaRect(pts); box = cv2.boxPoints(((cx, cy), (rw, rh), _))
        ang = 0
        for k_ in range(4):
            v = box[(k_ + 1) % 4] - box[k_]; t_ = np.degrees(np.arctan2(v[1], v[0]))
            t_ = (t_ + 90) % 180 - 90
            if abs(t_) < 45: ang = t_; L = np.hypot(*v)
        long_, court = max(rw, rh), min(rw, rh); ep = max(8, int(court * 0.085))
        Rin = ((cx, cy), (long_ - ep, court - ep), ang); bx = cv2.boxPoints(Rin).astype(np.int32)
        m = np.zeros((H, W), np.uint8); cv2.polylines(m, [bx], True, 255, ep, cv2.LINE_AA)
        tex = rem(H, W)
        lay = np.zeros((H, W, 4), np.float32); lay[..., :3] = tex; lay[..., 3] = m
        c = H2._relief(txt, 110, rem, [], it=0.0)
        Wi, Hi = int(long_ - 3 * ep), int(court - 3.2 * ep)
        tb = Image.new('RGBA', (Wi, Hi), (0, 0, 0, 0)); H2._poser_h(tb, c, 0, 0, Wi, Hi, cmin=0.62)
        tb = tb.rotate(-ang, Image.BICUBIC, expand=True)
        txt_l = Image.new('RGBA', (W, H), (0, 0, 0, 0)); txt_l.alpha_composite(tb, (int(cx - tb.width / 2), int(cy - tb.height / 2)))
        t_a = np.array(txt_l).astype(np.float32)
        out = np.zeros((H, W, 4), np.float32)
        tout = np.maximum(m / 255, t_a[..., 3] / 255)
        gl = np.clip(cv2.GaussianBlur(cv2.dilate(tout, np.ones((5, 5), np.uint8)), (0, 0), 6) * 1.3, 0, 1)
        _sur(out, (250, 225, 90), gl * 0.75)
        _sur(out, lay[..., :3], lay[..., 3] / 255); _sur(out, t_a[..., :3], t_a[..., 3] / 255)
        yield f, Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    # « COMPLETE!! 全獲得! » -> « COMPLET !! » + « Tout obtenu ! »
    f = U_ + 'Result__Texture__T_Expansion_MFG02_Result_Allget.png'; a = lire_in(f); H, W = a.shape[:2]
    z = a[..., :3].astype(int); rs = (a[..., 3] > 220) & (z[..., 0] > 140) & (z[..., 1] < 110); rem = _texture(a, rs)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c = H2._relief('COMPLET!!', 140, BLANC, [((30, 30, 35), 3)], it=0.0).rotate(9, Image.BICUBIC, expand=True)
    H2._poser_h(img, c, 2, 4, W - 4, 150, cmin=0.7)
    H2._poser_h(img, H2._relief('Tout obtenu !', 80, rem, [((250, 240, 220), 3)], it=0.0), 120, 120, 360, 172, cmin=0.7); yield f, img
    # panneau Aime des résultats (mêmes phrases que aime_271)
    f = U_ + 'Result__Texture__T_Expansion_MFG02_Result_Guest.png'; a = lire_in(f)
    a = _eff2(a, [(6, 10, 592, 78), (350, 259, 492, 314), (188, 338, 396, 368)], pad=0, transp=True); img = Image.fromarray(a)
    H2._poser_h(img, H2._relief('Obtiens les récompenses collab avec Aime !', 70, BLANC, [((25, 25, 30), 5)], it=0.0), 10, 22, 572, 60, cmin=0.7)
    H2._poser_h(img, H2._relief('Cette marque', 50, BLANC, [((25, 25, 30), 4)], it=0.0), 352, 270, 472, 288, cmin=0.7)
    H2._poser_h(img, H2._relief('suffit !', 50, BLANC, [((25, 25, 30), 4)], it=0.0), 352, 292, 472, 310, cmin=0.7)
    H2._poser_h(img, H2._relief('Une question ? Demande au personnel', 50, BLANC, [((25, 25, 30), 3)], it=0.0), 160, 344, 422, 364, cmin=0.7)
    yield f, img
    # plaques de noms (romaji, prénom puis nom comme dans les textes traduits)
    N = U_ + 'NovelMode__Common__Textures__Chara__T_MFG02_Common_Name_%s.png'
    for n, txt in (('01_Kanata', 'Kanata Katagiri'), ('02_Aiba', 'Shun Aiba'), ('03_Michael', 'M. Beckenbauer'), ('04_Sena', 'Sena Morohoshi'),
                   ('05_Nozomi', 'Nozomi Kitahara'), ('06_Ishigami', 'Fûjin Ishigami')):
        # seules les lettres sont effacées (pixels blancs de la bande centrale), pas les rayures du bord ni le fond grunge
        f = N % n; a = lire_in(f); z = a[..., :3].astype(int); al = a[..., 3].copy()
        bl = (z.min(-1) > 185) & (al > 150); zone = np.zeros_like(bl); zone[14:60, 18:286] = True
        mk = cv2.dilate((bl & zone).astype(np.uint8), np.ones((5, 5), np.uint8)); F.lama_ia(a, mk); a[..., 3] = al
        img = Image.fromarray(a)
        c = H2._relief(txt, 80, BLANC, [], extru=(1, 2, (70, 0, 0)), it=0.0, police=GEO)   # blanc sans cerne, légère ombre, comme l'original
        H2._poser_h(img, c, 44, 19, 262, 53, cmin=0.85); yield f, img

def mfg_astuces_271():
    """(16/12, 2.71) Affiches d'astuces MF Ghost : titres blancs cernés de rouge à ombre rouge sombre, libellés serif rouges,
    noms d'objets en serif blanc, « Manazuru » en dégradé turquoise. Mentions légales, logos, titres de musique, calligraphies des
    tampons et captures d'écran d'interface gardés. Termes repris des versions validées (Vis l'univers de l'anime !, Nouveau contenu
    ajouté !, Les récompenses changent selon le VS !, Arc Fierté de Gunma, Événement de classement, Tampon de chat…)."""
    T = U_ + 'Tips__T_Tips_MFG02_Tips_%02d.png'
    BLC = [(0, (255, 255, 255)), (1, (244, 240, 244))]
    def titre(txt, t, deg=BLC, bord=(205, 20, 35), om=(95, 0, 12)):
        c = F.texte_couches(txt, 'gothique', t, [(bord, max(3, t // 12))], deg, 0.14)
        return F.ombre(c, max(2, t // 16), max(3, t // 11), max(2, t // 16), om, 0.9)
    def rouge_bl(txt, t):   # lettres rouges cernées de blanc (« 完全新規コース »)
        c = F.texte_couches(txt, 'gothique', t, [((255, 255, 255), max(3, t // 11))], [(0, (240, 50, 55)), (1, (200, 15, 30))], 0.14)
        return F.ombre(c, 3, 5, 3, (90, 0, 10), 0.8)
    def serif(txt, t, coul):
        c = F.texte_couches(txt, 'serif_g', t, [((20, 10, 10), max(2, t // 14))], [(0, coul), (1, coul)], 0.0)
        return c
    def P(img, c, box, ancre='c', cmin=0.72): x0, y0, x1, y1 = box; H2._poser_h(img, c, x0, y0, x1, y1, cmin=cmin, ancre=ancre)
    def efface(f, boites, pad=6, ext=(10, 8, 26, 30), petits=()):
        # les titres japonais ont une épaisse ombre rouge sombre décalée en bas à droite : boîtes agrandies de ce côté
        a = lire_in(f); H, W = a.shape[:2]
        bb = [(max(0, x0 - ext[0]), max(0, y0 - ext[1]), min(W, x1 + ext[2]), min(H, y1 + ext[3])) for x0, y0, x1, y1 in boites]
        return Image.fromarray(H2._effacer(a, bb + list(petits), pad=pad))   # petits libellés : boîtes serrées
    # 01 : « Collab avec l'anime TV MF Ghost, en cours ! »
    f = T % 1; img = efface(f, [(1185, 742, 1760, 788), (1150, 800, 1725, 938)])
    P(img, titre("Collab avec l'anime TV « MF Ghost »", 70, bord=(110, 0, 12)), (1190, 748, 1755, 786))
    P(img, titre('EN COURS !', 150, bord=(110, 0, 12), om=(70, 0, 8)), (1160, 812, 1745, 930)); yield f, img
    # 02 : « Vis l'univers de l'anime ! », fiche pilotes, « Affronte les pilotes de la MFG… Over ! »
    f = T % 2; img = efface(f, [(318, 55, 1605, 197), (130, 790, 1792, 872)], petits=[(147, 674, 471, 706)])
    a = np.array(img); mk = F.masque_gris(a, [(127, 620, 160, 36), (373, 620, 160, 36), (620, 620, 193, 36)], smax=60, clair=170, dil=5)
    al = a[..., 3].copy(); F.lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a)
    P(img, titre("Vis l'univers de l'anime !", 150), (330, 62, 1600, 192))
    P(img, titre("Affronte les pilotes de la MFG ! Over !", 110), (135, 797, 1785, 885))
    for txt, box in (('Shun Aiba', (140, 624, 285, 652)), ('Kanata Katagiri', (385, 624, 532, 652)), ('M. Beckenbauer', (632, 624, 810, 652))):
        P(img, serif(txt, 60, (255, 255, 255)), box, cmin=0.6)
    P(img, H2._relief('Infos pilote', 80, H2._degv((0, (60, 70, 70)), (1, (60, 70, 70))), [], it=0.0, police='C:/Windows/Fonts/consolab.ttf'), (149, 678, 470, 703), 'g')
    yield f, img
    # 03 : « Monte ton VS Lv. et gagne des objets ! », trois récompenses, « Les récompenses changent selon le VS ! », renvoi au site
    f = T % 3
    img = efface(f, [(125, 82, 1815, 185), (125, 797, 1290, 872)], pad=4,
                 petits=[(126, 659, 186, 688), (767, 659, 955, 688), (1387, 659, 1599, 688), (761, 690, 1186, 742), (1387, 687, 1759, 742), (1574, 805, 1772, 888)])
    P(img, titre('Monte ton VS Lv. et gagne des objets !', 120), (130, 88, 1810, 180))
    for txt, box in (('Musique', (133, 665, 240, 685)), ('Tampon de chat', (773, 665, 960, 685)), ("Pièces d'accessoires", (1393, 665, 1640, 685))):
        P(img, serif(txt, 50, (225, 25, 35)), box, 'g')
    P(img, serif("« L'âme du Japon, montrons-la ! »", 80, (255, 255, 255)), (767, 697, 1250, 736), 'g')
    P(img, serif('Numéro de course 86', 80, (255, 255, 255)), (1393, 696, 1800, 736), 'g')
    P(img, titre('Les récompenses changent selon le VS !', 110), (130, 803, 1290, 885), 'g')
    P(img, titre("Plus d'infos", 50, bord=(150, 0, 15)), (1585, 815, 1755, 845), cmin=0.6)
    P(img, titre('sur le site !', 50, bord=(150, 0, 15)), (1585, 848, 1755, 878), cmin=0.6)
    yield f, img
    # 04 / 05 : « Événement de classement : VS. EX Round Odawara / Manazuru, c'est parti ! », récompenses selon le classement
    for n, lieu, x0 in ((4, 'Odawara', 153), (5, 'Manazuru', 200)):
        f = T % n
        img = efface(f, [(x0, 25, x0 + 460, 76), (x0, 78, 1750, 203), (130, 730, 990, 872)], pad=4,
                     petits=[(1107, 867, 1154, 899), (1107, 890, 1344, 962), (1491, 865, 1644, 899), (1497, 890, 1756, 962)])
        P(img, titre('Événement de classement', 60), (x0, 28, x0 + 520, 74), 'g')
        P(img, titre("VS. EX Round %s : c'est parti !" % lieu, 140), (x0, 85, 1750, 198), 'g')
        P(img, titre('Gagne des objets', 110), (133, 735, 800, 800), 'g')
        P(img, titre('selon ton classement !', 110), (300, 808, 990, 885), 'g')
        P(img, serif('Titre', 50, (225, 25, 35)), (1113, 873, 1200, 893), 'g')
        P(img, serif('VS. EX Round', 60, (255, 255, 255)), (1113, 897, 1330, 922), 'g')
        P(img, serif('%s, classé' % lieu, 60, (255, 255, 255)), (1113, 928, 1330, 954), 'g')
        P(img, serif("Fond d'avatar", 50, (225, 25, 35)), (1516, 873, 1690, 893), 'g')
        P(img, serif('VS. EX Round', 60, (255, 255, 255)), (1503, 897, 1749, 922), 'g')
        P(img, serif('%s Champion' % lieu, 60, (255, 255, 255)), (1503, 928, 1760, 954), 'g')
        yield f, img
    # 06 : « Nouveau contenu ajouté ! », deux VS, « Et en plus… un tout nouveau parcours, « Manazuru », débarque ! »
    f = T % 6
    img = efface(f, [(390, 55, 1525, 190), (420, 595, 1265, 702), (655, 688, 1245, 885), (1284, 796, 1516, 884)], pad=4,
                 petits=[(194, 422, 520, 476), (700, 422, 1000, 476), (1254, 446, 1800, 494)])
    P(img, titre('Nouveau contenu ajouté !', 140), (395, 62, 1520, 185))
    P(img, serif('VS. Arc Fierté de Gunma', 70, (255, 255, 255)), (205, 431, 512, 467))
    P(img, serif('VS. MFG, 3e manche', 70, (255, 255, 255)), (712, 431, 990, 467))
    P(img, titre('Monte ton VS Lv. et gagne des objets !', 60), (1262, 455, 1792, 486))
    P(img, titre('Et en plus…', 80), (424, 615, 640, 665), 'g')
    P(img, rouge_bl('un tout nouveau parcours', 90), (650, 598, 1260, 672), 'g')
    CYA = [(0, (250, 255, 255)), (0.45, (170, 245, 240)), (1, (40, 190, 200))]
    c = F.texte_couches('« Manazuru »', 'gothique', 200, [((255, 255, 255), 6)], CYA, 0.18); c = F.ombre(c, 6, 9, 6, (0, 60, 80), 0.7)
    P(img, c, (640, 700, 1260, 875))
    P(img, titre('débarque !', 90), (1270, 805, 1560, 878), 'g')
    yield f, img

FAMILLES = {'mfg_repliques_271': mfg_repliques_271, 'mfg_menus_271': mfg_menus_271, 'mfg_astuces_271': mfg_astuces_271}
if __name__ == '__main__':
    fam = sys.argv[1]; dst = os.path.join(ICI, 'familles', fam); os.makedirs(dst, exist_ok=True)
    for f, img in FAMILLES[fam](): img.save(os.path.join(dst, f))
    F.a_valider(fam); print(fam, len(os.listdir(dst)))
