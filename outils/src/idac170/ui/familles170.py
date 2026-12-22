"""Familles d'images de la 1.70 : mêmes outils que la 1.50 (idac150/ui/familles.py), originaux pris dans idac170/ui/in."""
import os, sys
sys.path.insert(0, r'@RACINE@\idac150\ui')
import numpy as np, cv2
from PIL import Image
import familles as F
from familles import *
ICI = os.path.dirname(os.path.abspath(__file__)); F.ICI = ICI
from scipy import ndimage as ndi

NOIR = [(0, (12, 12, 12)), (1, (12, 12, 12))]
BLANC = [(0, (255, 255, 255)), (1, (255, 255, 255))]

def _bloc(lignes, deg=NOIR, cont=None, taille=80, interligne=1.12):
    cs = [texte_couches(l, 'gothique', taille, [(cont, 8)] if cont else [], deg, 0.0) for l in lignes]
    cs = [c.crop(c.getbbox()) for c in cs]
    pas = int(max(c.height for c in cs) * interligne); bw = max(c.width for c in cs)
    b = Image.new('RGBA', (bw, pas * (len(cs) - 1) + cs[-1].height), (0, 0, 0, 0))
    for j, c in enumerate(cs): b.alpha_composite(c, ((bw - c.width) // 2, j * pas))
    return b

def _meilleur_bloc(texte, bw, bh):
    """Coupe le texte en 1 à 7 lignes (coupe la plus équilibrée pour chaque nombre de lignes, ponctuation collée au mot précédent)
    et garde celle qui permet le plus gros corps dans la zone bw × bh."""
    mots = []
    for w in texte.split():
        if mots and all(c in '!?！？…・.,:' for c in w): mots[-1] += ' ' + w
        else: mots.append(w)
    import itertools
    best = None
    for n in range(1, min(7, len(mots)) + 1):
        meil = None
        for cuts in itertools.combinations(range(1, len(mots)), n - 1):
            b_ = (0,) + cuts + (len(mots),); L = [' '.join(mots[b_[q]:b_[q + 1]]) for q in range(n)]
            m = max(len(x) for x in L)
            if meil is None or m < meil[0]: meil = (m, L)
        b = _bloc(meil[1]); k = min(bw / b.width, bh / b.height)
        if best is None or k > best[0] * 1.04: best = (k, b)
    return best[1]

def _poser(img, bloc, zx0, zy0, zx1, zy1, kmax=1.0):
    k = min((zx1 - zx0) / bloc.width, (zy1 - zy0) / bloc.height, kmax)
    bloc = bloc.resize((max(1, int(bloc.width * k)), max(1, int(bloc.height * k))), Image.LANCZOS)
    img.alpha_composite(bloc, ((zx0 + zx1 - bloc.width) // 2, (zy0 + zy1 - bloc.height) // 2))

def _bulle(f, lignes, marge=0.04, rect=False, zone=None, wfs=(0.55, 0.62, 0.707, 0.78, 0.84, 0.9)):
    """Bulle blanche : le texte noir est blanchi, puis le français est centré dans le plus grand rectangle de l'intérieur."""
    a = lire_in(f); H, W = a.shape[:2]
    z = a[..., :3].astype(int); op = a[..., 3] > 200
    blanc = op & (z.min(-1) > 200)
    # le texte (colonne verticale) peut couper le blanc en deux : on referme avant de prendre la plus grande zone
    ferme = cv2.morphologyEx(blanc.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8)).astype(bool) & op
    lab, n = ndi.label(ferme); tailles = ndi.sum(ferme, lab, range(1, n + 1)); grand = lab == (1 + int(np.argmax(tailles)))
    inter = ndi.binary_fill_holes(grand) & ndi.binary_fill_holes(blanc | ~op) if False else ndi.binary_fill_holes(grand)
    inter = ndi.binary_erosion(inter, iterations=3)
    txt = inter & ~blanc
    txt = cv2.dilate(txt.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & inter
    a[txt, :3] = 255
    # zone d'écriture : intérieur rétréci (distance au bord), boîte des points les plus profonds
    # zone d'écriture : rectangle inscrit dans l'ellipse de l'intérieur ; on essaie plusieurs proportions et on garde la meilleure
    ys, xs = np.where(ndi.binary_erosion(inter, iterations=6)); cx, cy = xs.mean(), ys.mean()
    ax, ay = (xs.max() - xs.min()) / 2, (ys.max() - ys.min()) / 2
    img = Image.fromarray(a)
    if zone:
        x0, y0, x1, y1 = zone; b = _bloc(lignes) if isinstance(lignes, list) else _meilleur_bloc(lignes, x1 - x0, y1 - y0)
        _poser(img, b, x0, y0, x1, y1, 1.6); return img
    best = None
    for wf in ((0.9,) if rect else wfs):
        hf = 0.8 if rect else (1 - wf * wf) ** 0.5
        bw, bh = 2 * ax * wf * (1 - marge), 2 * ay * hf * (1 - marge)
        b = _bloc(lignes) if isinstance(lignes, list) else _meilleur_bloc(lignes, bw, bh)
        k = min(bw / b.width, bh / b.height)
        if best is None or k > best[0]: best = (k, b, bw, bh)
    k, b, bw, bh = best
    _poser(img, b, int(cx - bw / 2), int(cy - bh / 2), int(cx + bw / 2), int(cy + bh / 2), 1.6)
    return img

def tampons_170():
    """(15/12, 1.70) Nouveaux tampons de chat : bulles manga en noir sur blanc, texte français centré.
    Les tampons qui citent des paroles de chansons (collab DIVA 0556-0565, 0569, et 0523) sont laissés tels quels."""
    P = 'Common__ChatStamp__Texture__T_ChatStamp_%s.png'
    B = {'0473': ['Sûr de tenir', "jusqu'au bout !"], '0516': ['▷COMBATTRE', '   FUIR'],
         '0517': ['Ça, ils ne vont', 'pas te le', 'pardonner'], '0518': ['Hein !', 'Quoi ??'],
         '0519': ['Ça,', "c'est", 'impar-', 'donnable !'], '0520': ['T\'as une belle voiture,', "c'est une Hachi-Roku ?"],
         '0521': ["C'est", 'une', 'Hachi-', 'Roku'], '0525': ['LOL'], '0527': ['mdr'],
         '0528': ['Essaie de freiner,', 'pour voir ?'], '0529': ['azertyuiop', 'qsdfghjklm'],
         '0530': ["Ouah, qu'est-ce", 'que tu fais'],
         '0548': ['Ni oui ni non,', 'je préfère', 'ne pas répondre…'], '0549': ['Le vrai,', 'il est classe', 'à en mourir…'],
         '0550': ["Mais qu'est-ce", "qu'il fabrique,", 'Kenta…'], '0551': ['Il se fait', 'bronzer à', "l'huile solaire"],
         '0552': ['Quels jeunes', 'gens bien', 'élevés'], '0553': ['Ça faisait', 'longtemps…', "La nuit s'annonce", 'amusante'],
         '0554': ['Vivre vite', 'et intensément,', "c'est ma devise"], '0555': ['Je vais leur', 'montrer la', "technique", "d'un quadra… !!"]}
    J = {'0531': "Le lac d'Akina,", '0532': 'Usui,', '0533': 'Myogi,', '0534': 'Akagi,', '0535': 'Akina,', '0536': 'Irohazaka,',
         '0537': 'Tsukuba,', '0538': 'La Momiji Line,', '0539': 'Happogahara,', '0540': 'Sadamine,', '0541': 'Tsuchisaka,',
         '0542': 'Akina (neige),', '0543': 'Odawara,', '0544': 'Hakone,', '0545': 'Nagao,', '0546': 'Nanamagari,', '0547': 'La Tsubaki Line,'}
    for n, t in J.items(): B[n] = [t, "c'est mon jardin"]
    RECT = {'0516', '0520', '0528', '0529', '0530'}
    for n, l in sorted(B.items()):
        yield P % n, _bulle(P % n, l if (n in RECT or n in J or len(l) == 1 or n in ('0518', '0519', '0521')) else ' '.join(l), rect=n in RECT,
                            zone=(120, 165, 392, 345) if n == '0473' else None, wfs=(0.707,) if n in J else (0.55, 0.62, 0.707, 0.78, 0.84, 0.9))

def _contour(lignes, fill, cont, ep=8, taille=80, cont2=None):
    cs = [texte_couches(l, 'gothique', taille, [(cont, ep)] + ([(cont2, ep // 2)] if cont2 else []), fill, 0.0) for l in lignes]
    cs = [c.crop(c.getbbox()) for c in cs]
    pas = int(max(c.height for c in cs) * 1.0); bw = max(c.width for c in cs)
    b = Image.new('RGBA', (bw, pas * (len(cs) - 1) + cs[-1].height), (0, 0, 0, 0))
    for j, c in enumerate(cs): b.alpha_composite(c, ((bw - c.width) // 2, j * pas))
    return b

def tampons_170_speciaux():
    """(15/12, 1.70) Tampons spéciaux : éclaboussure noire (え?), « ア"ア"… », bulles roses lumineuses (笑, 草),
    panneaux de la collab DIVA (phrases du jeu de rythme et « Team … ») ; texte d'origine effacé par LaMa."""
    P = 'Common__ChatStamp__Texture__T_ChatStamp_%s.png'
    # 0515 : texte blanc sur l'éclaboussure noire
    f = P % '0515'; a = lire_in(f); z = a[..., :3].astype(int)
    mk = np.zeros(a.shape[:2], bool); mk[180:330, 170:340] = True; t = mk & (z.min(-1) > 90) & (a[..., 3] > 200)
    t = cv2.dilate(t.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & mk; a[t, :3] = 0
    img = Image.fromarray(a); _poser(img, _bloc(['Hein ?'], BLANC), 165, 215, 350, 295, 1.0); yield f, img
    # 0522 : « AAAH » sur toute la bulle
    f = P % '0522'; yield f, _bulle(f, ['AAAAAAAH', 'AAAAAAAAH', 'AAAAAAAAH', 'AAAAAAH'], rect=True, zone=(100, 150, 430, 350))
    # 0524 / 0526 : idéogramme rose au centre d'une bulle blanche lumineuse
    ROSE = [(0, (255, 160, 205)), (1, (245, 90, 160))]
    for n, txt in (('0524', 'MDR'), ('0526', 'XD')):
        f = P % n; a = lire_in(f); z = a[..., :3].astype(int)
        zone = np.zeros(a.shape[:2], bool); zone[200:310, 200:312] = True
        t = zone & ((z[..., 0] - z[..., 1]) > 25); t = cv2.dilate(t.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool) & zone
        al = a[..., 3].copy(); lama_ia(a, t.astype(np.uint8)); a[..., 3] = al; img = Image.fromarray(a)
        _poser(img, ombre(_contour([txt], ROSE, (255, 255, 255), 10), 0, 0, 6, (255, 120, 190), 0.8), 175, 215, 337, 300, 1.0); yield f, img
    # panneaux DIVA : boîte du texte (x0, y0, x1, y1), lignes, remplissage, cerne
    MARINE = [(0, (30, 50, 120)), (1, (15, 25, 80))]; GRIS = [(0, (70, 70, 70)), (1, (25, 25, 25))]
    D = {'0566': ((45, 218, 462, 298), ["Dommage, c'est SAFE"], MARINE), '0567': ((72, 188, 420, 322), ['Parfait', 'PERFECT !'], MARINE),
         '0568': ((118, 192, 378, 322), ['Enchantée,', 'Master !'], MARINE), '0570': ((55, 220, 446, 296), ['Team Hatsune Miku !'], GRIS),
         '0571': ((55, 200, 460, 316), ['Team Kagamine', 'Rin & Len !'], GRIS), '0572': ((60, 220, 452, 296), ['Team Megurine Luka !'], GRIS)}
    for n, ((x0, y0, x1, y1), lignes, deg) in D.items():
        f = P % n; a = lire_in(f); mk = np.zeros(a.shape[:2], np.uint8); mk[y0:y1, x0:x1] = 1
        al = a[..., 3].copy(); lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a)
        b = ombre(_contour(lignes, deg, (255, 255, 255), 9), 2, 3, 2, (0, 0, 0), 0.5)
        _poser(img, b, x0 + 4, y0 + 4, x1 - 4, y1 - 4, 1.0); yield f, img

def noms_170():
    """(15/12, 1.70) Noms des nouveaux compteurs, fonds de menu et gobelets (collab DIVA + compteurs « Large » / Phénix) :
    grands noms chromés (même rendu que noms_oublis, validé) et petits noms blancs des listes."""
    M = 'Select__MeterCustomize__'; B = 'Select__MenuBGCustomize__'; C = 'Select__PaperCupCustomize__'
    noms = {63: 'Large (blanc)', 64: 'Large (bleu)', 65: 'Large (rose clair)', 67: 'Phénix', 68: 'Spécial (Hatsune Miku)',
            69: 'Spécial (Kagamine Rin & Len)', 70: 'Spécial (Megurine Luka)', 71: 'Silhouette (Hatsune Miku)',
            72: 'Silhouette (Kagamine Rin & Len)', 73: 'Silhouette (Megurine Luka)'}   # le 66 est vide dans le jeu
    import glob
    def trouve(motif):
        r = [os.path.basename(x) for x in glob.glob(os.path.join(ICI, 'in-nouveau', motif))]; return r[0] if r else None
    T = {}
    for n, t in noms.items():
        g = trouve('%s*meter_custmize_mozi_%d.png' % (M, n)); p_ = trouve('%s*meter_name_text_%d.png' % (M, n))
        if g: T[g] = ('chrome', t)
        if p_: T[p_] = ('plat', t)
    for n, t in {12: 'Scène (Hatsune Miku)', 13: 'Scène (Kagamine Rin & Len)', 14: 'Scène (Megurine Luka)'}.items():
        g = trouve('%s*PanelItemName_%d.png' % (B, n)); p_ = trouve('%s*ItemNameText_%d.png' % (B, n))
        if g: T[g] = ('chrome', t)
        if p_: T[p_] = ('plat', t)
    for n, t in {61: 'Figurine acrylique (Hatsune Miku)', 62: 'Figurine acrylique (Kagamine Rin & Len)', 63: 'Figurine acrylique (Megurine Luka)'}.items():
        g = trouve('%s*Cup_Customize_Mozi_%d.png' % (C, n)); p_ = trouve('%s*Cup_Name_Text_%d.png' % (C, n))
        if g: T[g] = ('chrome', t)
        if p_: T[p_] = ('plat', t)
    for f, (genre, txt) in sorted(T.items()):
        if genre == 'plat':
            if (lire_in(f)[..., 3] > 200).sum() < 50: print('vide, laissée telle quelle :', f); continue
            yield f, F._plat_barre(f, txt); continue
        a = lire_in(f); H, W = a.shape[:2]; ys, xs = np.where(a[..., 3] > 150)
        if len(xs) < 50: print('vide, laissée telle quelle :', f); continue
        yield f, F._chrome_lignes(txt, W, H, xs.min(), xs.max(), ys.min(), ys.max())

def _mozi_trace(f, txt):
    """Même rendu que mozi() (validé) pour les noms de tracé de la sélection : argent italique, cerne gris très sombre."""
    o = lire_in(f); H, W = o.shape[:2]; ys, xs = np.where(o[..., 3] > 200)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); bh = y1 - y0
    c = texte_couches(txt, 'gothique', 64, [((37, 37, 37), 6)], CHROME, 0.26)
    c = ombre(c, 2, 3, 3, (0, 0, 0), 0.55); c = c.crop(c.getbbox())
    k = bh / c.height; w = c.width * k; larg = W - 6; sx = min(1.0, larg / w)
    if sx < 0.6: k *= max(sx / 0.6, 0.5); w = c.width * k; sx = min(1.0, larg / w)
    c = c.resize((max(1, int(c.width * k * sx)), max(1, int(c.height * k))), Image.LANCZOS)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); x = max(0, min(W - c.width, min(x0, W - c.width)))
    img.alpha_composite(c, (int(x), int(max(0, (y0 + y1) // 2 - c.height // 2)))); return img

def _blanc_pur(f, txt, police='gothique_b', it=0.0, cmin=0.55):
    """Même rendu que les sous-titres de chapitre validés : masque blanc pur, le jeu ajoute l'ombre."""
    a = lire_in(f); H, W = a.shape[:2]; ys, xs = np.where(a[..., 3] > 120); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    c = texte_couches(txt, police, 80, [], [(0, (255, 255, 255)), (1, (255, 255, 255))], it); c = c.crop(c.getbbox())
    k = (y1 - y0 + 1) / c.height; c = c.resize((max(1, int(c.width * k)), y1 - y0 + 1), Image.LANCZOS)
    larg = W - x0 - 2
    if c.width > larg:
        sx = larg / c.width
        if sx < cmin: k2 = sx / cmin; c = c.resize((max(1, int(c.width * k2)), max(1, int(c.height * k2))), Image.LANCZOS); sx = min(1, larg / c.width)
        c = c.resize((max(1, int(c.width * sx)), c.height), Image.LANCZOS)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); img.alpha_composite(c, (int(x0), int(y1 + 1 - c.height))); return img

def menus_170():
    """(15/12, 1.70) Menus nouveaux : tracé « 筑波(雪) », mode spécial « VS … 遠征編 », chapitre 11 « 峠神 »
    (sélection, fiche, fin de chapitre). Mêmes rendus que les familles validées de la 1.50 (mozi, histoire_sel, mozi2, fin_histoire)."""
    f = 'Select__Course__Texture__moji__touge_course_focus_20.png'; yield f, _mozi_trace(f, 'Tsukuba (neige)')
    S = 'Select__Story__Special__Textures__T_sel_VSType_mozi_%s.png'
    for n, txt in (('09', 'VS Expédition Kanto Nord'), ('10', 'VS Expédition Kanagawa'), ('11', 'VS Expédition sur neige')):
        yield S % n, F.legende(S % n, txt, fort=True)
    f = 'Select__Story__select__Texture__sel_chapter_mozi_11.png'; a = lire_in(f); H, W = a.shape[:2]
    ys, xs = np.where(a[..., 3] > 150); img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    caser(img, F.chrome_parts([('Chapitre 11', 0.55), ('Dieux du col', 1.0)]), xs.min(), W - 6, ys.min(), ys.max(), centre=False, cmin=0.75)
    yield f, img
    I = 'Select__Story__StorySelInfo__Texture__T_SelStory_'
    yield I + 'InfoChapter11.png', _blanc_pur(I + 'InfoChapter11.png', 'Chapitre 11')
    yield I + 'InfoChapterSub11.png', _blanc_pur(I + 'InfoChapterSub11.png', 'Dieux du col', 'gothique', cmin=0.5)
    f = 'StoryClear__Texture__ChapterTitle__T_StoryClear_ChapterTitle11.png'; txt = 'Dieux du col'
    yield f, F.titre_style(f, txt, lambda t, x=txt: F.argent(x, 'gothique', t, 0.0, fort=True), marge=30, cond=0.7)

def _neon(f, txt, halo=(26, 235, 254), police='gothique_b', cmin=0.6):
    """Texte blanc à halo cyan (titres de musique) : hauteur des lettres et bord gauche de l'original, halo mesuré sur l'original."""
    from PIL import ImageFilter
    a = lire_in(f); H, W = a.shape[:2]; ys, xs = np.where(a[..., 3] > 200); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    c = texte_couches(txt, police, 80, [], BLANC, 0.0); c = c.crop(c.getbbox()); ref = texte_couches('Hx', police, 80, [], BLANC, 0.0).getbbox()
    k = (y1 - y0 + 1) / (ref[3] - ref[1]); w = c.width * k; larg = W - x0 - 3; sx = min(1.0, larg / w)
    if sx < cmin: k *= sx / cmin; w = c.width * k; sx = min(1.0, larg / w)
    c = c.resize((max(1, int(w * sx)), max(1, int(c.height * k))), Image.LANCZOS)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); pos = (int(x0), int(y1 + 1 - c.height))
    al = Image.new('L', (W, H), 0); al.paste(c.getchannel('A'), pos)
    r = max(2, int((y1 - y0) * 0.14)); g = al.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(r))
    g = g.point(lambda v: min(255, int(v * 0.75)))
    hl = Image.new('RGBA', (W, H), halo + (0,)); hl.putalpha(g); img.alpha_composite(hl); img.alpha_composite(c, pos); return img

def musique_170():
    """(15/12, 1.70) Musiques de la collab DIVA : titres de chansons et artistes en lettres latines (titres usuels),
    même rendu que music_name_99 validé (blanc, fin cerne cyan, halo cyan). Les « #36 »… et DEEP IN THE HEATWAVE restent tels quels."""
    M = 'Select__Course__MusicInfo__Texture__music_name_%s.png'; A = 'Select__Course__MusicInfo__Texture__artist_name_%s.png'
    T = {M % 'AkatsukiArrilval': 'Akatsuki Arrival', M % 'KodokuNoHate': 'Kodoku no Hate', M % 'LostOneGoukoku': "The Lost One's Weeping",
         M % 'LukaLukaNightFever': 'Luka Luka★Night Fever', M % 'MigikataNoChou': 'Migikata no Chou',
         M % 'NetgeHaijin': 'Netoge Haijin Sprechchor', M % 'RomeoAndCinderella': 'Romeo and Cinderella', M % 'Teo': 'Teo',
         M % 'WorldsEndDancehall': "World's End Dancehall",
         A % 'Hikarishuuyou_rin': 'Hikarishuuyou   Vo: Kagamine Rin', A % 'LastNote_miku_luka': 'Last Note.   Vo: Hatsune Miku / Megurine Luka',
         A % 'Neru_rin': 'Neru   Vo: Kagamine Rin', A % 'Noripi_ren': 'Noripy   Vo: Kagamine Len', A % 'Omoi_miku': 'Omoi   Vo: Hatsune Miku',
         A % 'SOUNDHOLIC_koterakanako': 'SOUND HOLIC   Vo: Kanako Kotera', A % 'SatsukiGaTenkomori_miku': 'Satsuki ga Tenkomori   Vo: Hatsune Miku',
         A % 'doriko_miku': 'doriko   Vo: Hatsune Miku', A % 'samfree_luka': 'samfree   Vo: Megurine Luka',
         A % 'wawaka_miku_luka': 'wowaka   Vo: Hatsune Miku / Megurine Luka'}
    for f, t in T.items():
        yield f, _neon(f, t)

def _reprendre(nom, remplacements):
    """Reprend une famille validée de la 1.50 telle quelle, en changeant seulement sa liste de fichiers et de textes."""
    import inspect, textwrap
    src = textwrap.dedent(inspect.getsource(getattr(F, nom)))
    for a_, b_ in remplacements:
        assert a_ in src, (nom, a_[:60]); src = src.replace(a_, b_)
    ns = dict(F.__dict__); exec(src, ns); return ns[nom]

def _colonnes(f, cols, deg=BLANC, cont=(10, 10, 10)):
    """Colonnes de texte vertical d'une case de manga (porte-clés) : lettres effacées par LaMa dans chaque colonne,
    ligne française tournée de 90° à la même place (même rendu que porte_cles_manga2, validé)."""
    a = lire_in(f); al = a[..., 3].copy(); mk = np.zeros(a.shape[:2], np.uint8)
    for x, y, w, h, *_r in cols:
        z = a[y:y + h, x:x + w, :3].astype(int); mx = z.max(-1); sat = mx - z.min(-1)
        t = ((z.min(-1) > 170) & (sat < 70)) | (mx < 80)
        if _r[1:] and _r[1] == 'plein': t[:] = True
        d = 5 if _r[1:] and _r[1] == 'gros' else 3
        mk[y:y + h, x:x + w] |= cv2.dilate(cv2.morphologyEx(t.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)), np.ones((d, d), np.uint8))
    lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a)
    cs = [texte_couches(c_[4], 'gothique', 40, [(cont, 6)], deg, 0.15) for c_ in cols]
    kh = min((c_[2] - 1) / c.height for c_, c in zip(cols, cs))   # même corps pour toutes les colonnes…
    for (x, y, w, h, *_r), c in zip(cols, cs):
        kk = min(kh, (h - 4) / c.width)   # …sauf si la colonne est trop courte
        c = c.resize((max(1, int(c.width * kk)), max(1, int(c.height * kk))), Image.LANCZOS).rotate(-90, Image.BICUBIC, expand=True)
        img.alpha_composite(c, (int(x + w / 2 - c.width / 2), y + 2))
    return img

def speciaux_170():
    """(15/12, 1.70) Porte-clés (plaques Tsukuba (neige), cases de manga, bulles, plaque « 練習中 »), en-têtes « スペシャル »,
    bandeau « クリア条件 » et « LUCKY NUMBER をチェック！ ». Les familles validées de la 1.50 sont reprises telles quelles quand elles existent."""
    yield from F.porte_cles_traces({218: 'Tsukuba (neige)', 243: 'Tsukuba (neige)', 268: 'Tsukuba (neige)'})
    P = 'Common__KeyChainIcon__Texture__T_KeyCheinIcon_%s.png'
    yield from _reprendre('porte_cles_bulles', [(
        "D = {'302': ['Allez, allez !!', 'Attaque', 'à fond !!'], '303': [\"C'est la R\", 'invaincue !!'],",
        "D = {'328': ['Bon,', 'tout le', 'monde…'], '329': ['Quel idiot,', 'celui-là…'], '330': ['Le pilotage,', \"c'est de la\", 'physique !!'], '331': ['Hyaaa !']}\n    _ = {")])()
    yield P % '1011', _colonnes(P % '1011', [(76, 79, 19, 110, 'Une ligne tracée', 'plein'), (56, 79, 20, 108, 'dans les airs !!')])
    yield P % '1012', _colonnes(P % '1012', [(137, 82, 21, 100, "J'en finis dès"), (58, 85, 22, 97, 'la 1re manche !!')])
    yield P % '1013', _colonnes(P % '1013', [(140, 79, 21, 106, 'Pour le Todo Juku,'), (57, 86, 25, 102, 'je dois gagner !', 'gros')])
    # plaque « 急ブレーキ注意 / 練習中 » : bande orange et grand texte noir
    f = P % '1113'; a = lire_in(f); al = a[..., 3].copy(); mk = np.zeros(a.shape[:2], np.uint8)
    z = a[..., :3].astype(int); zone = np.zeros(a.shape[:2], bool); zone[88:162, 62:184] = True
    t = zone & (z.max(-1) < 110); mk[cv2.dilate(t.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)] = 1
    lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a); NO = [(0, (25, 20, 15)), (1, (25, 20, 15))]
    _poser(img, _bloc(['Freinage brusque !'], NO), 68, 92, 178, 111, 1.0); _poser(img, _bloc(['En rodage'], NO), 66, 121, 180, 158, 1.0); yield f, img
    # en-têtes « スペシャル » (01 et 02 modifiés en 1.70, 03 nouveau) : même traitement que bandeaux_course (validé)
    yield from _reprendre('bandeaux_course', [(
        "    for f, txt in [('Race__Texture__T_Race_HeadBunta.png', 'Défi Bunta'), ('Race__Texture__T_Race_HeadOnBtl.png', 'Course en ligne'),\n"
        "                   ('Race__Texture__T_Race_HeadShop.png', 'Course en salle'), ('Race__Texture__T_Race_HeadSpecial.png', 'Spécial'),\n"
        "                   ('Race__Texture__T_Race_HeadSpecial02.png', 'Spécial'), ('Race__Texture__T_Race_HeadTA.png', 'Contre-la-montre'),\n"
        "                   ('Race__Texture__T_Race_HeadTheory.png', 'Théorie'), ('Race__Story__Texture__T_Race_HeadStory.png', 'Histoire')]:",
        "    for f, txt in [('Race__Texture__T_Race_HeadSpecial.png', 'Spécial'), ('Race__Texture__T_Race_HeadSpecial02.png', 'Spécial'),\n"
        "                   ('Race__Texture__T_Race_HeadSpecial03.png', 'Spécial')]:"),
        ("        c = ajuster(txt, 'gothique', 22, X2 - X1 - 14, fill=coul, italique=0.3)",
         "        c = texte_couches(txt, 'gothique', 88, [], [(0, coul), (1, coul)], 0.3); c = c.crop(c.getbbox())\n"
         "        c = c.resize((max(1, int(c.width * 23 / c.height)), 23), Image.LANCZOS)\n"
         "        if c.width > X2 - X1 - 14: c = c.resize((X2 - X1 - 14, c.height), Image.LANCZOS)")])()
    yield from _reprendre('objectif', [("st = dict(fill=(255, 240, 150), contour=(70, 35, 0), ep=2, italique=0.28, degrade=((255, 252, 215), (225, 160, 20)))",
        "st = dict(fill=(240, 255, 248), contour=(5, 25, 20), ep=2, italique=0.28, degrade=((255, 255, 255), (200, 240, 225)))"), (
        "    for f, box, ref in [('Race__Story__Texture__T_Race_StoryClearTask.png', (58, 0, 192, 33), 205),",
        "    for f, box, ref in [('Race__Story__Texture__T_Race_SpecialClearTask03.png', (58, 0, 192, 33), 205)]:\n        pass\n    for f, box, ref in [('Race__Story__Texture__T_Race_SpecialClearTask03.png', (58, 0, 192, 33), 205)] or [")])()

def astuces_170():
    """(15/12, 1.70) Astuces de tracé (Nagao, Tsukuba, Tsukuba neige), astuce « voitures techniques » modifiée en 1.70,
    fonds du mode spécial « 東京から来た二人 » 12 à 14 : mêmes familles validées de la 1.50 (tips_parcours, tips_voitures, vs_fonds)."""
    yield from _reprendre('tips_parcours', [("    D = {'Akagi': (", """    D = {'Nagao': (['Petits virages en S en série :'], TEC, 'Adapte-toi aux vitesses qui changent entre la 1re et la 2e moitié !'),
         'Tsukuba': (['Virages en S sans visibilité en série :'], RAP, 'Attaque en coupant par les caniveaux !'),
         'TsukubaSnow': (['Virages en S sans visibilité en série :'], RAP, 'Ça glisse : freine plus tôt que par temps sec !')}
    _ = {'Akagi': (""")])()
    for f, img in F.tips_voitures():
        if 'CarLayout_Technical' in f: yield f, img
    B = ((1535, 538, 310, 58), 'Les assassins de Tokyo', (1225, 612, 600, 85), 'Les deux de Tokyo')
    yield from F.vs_fonds({'12': B, '13': B, '14': B})

def _zones(f, zones, cond=None):
    """Efface (LaMa) le texte de chaque boîte, puis écrit le français centré dans la boîte.
    zones : [(x0, y0, x1, y1, rendu)] où rendu est une image RGBA (ou None : on efface seulement)."""
    a = lire_in(f); al = a[..., 3].copy(); mk = np.zeros(a.shape[:2], np.uint8)
    for x0, y0, x1, y1, *r_ in zones:
        z = a[y0:y1, x0:x1, :3].astype(int)
        if r_[1:] and r_[1] == 'plein': mk[y0:y1, x0:x1] = 1; continue
        if r_[1:] and r_[1] == 'bande': continue   # traité après LaMa, rangée par rangée
        t = cond(z) if cond else ((z.min(-1) > 185) | (z.max(-1) < 75) | ((z.max(-1) - z.min(-1)) > 120) & (z[..., 0] > 180) & (z[..., 1] > 150))
        t = cv2.morphologyEx(t.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        mk[y0:y1, x0:x1] |= cv2.dilate(t, np.ones((7, 7), np.uint8))
    lama_ia(a, mk); a[..., 3] = al
    for x0, y0, x1, y1, r, *m_ in zones:
        if m_ and m_[0] == 'bande': F.effacer_bandeau(a, (x0, y0, x1, y1))
    img = Image.fromarray(a)
    for x0, y0, x1, y1, r, *_ in zones:
        if r is not None: _poser(img, r, x0, y0, x1, y1, 3.0)
    return img

def _gros(lignes, fill=BLANC, cont=(15, 45, 55), ep=10, it=0.18, t=110, ombre_=True, police='gothique', inter=1.05, couches=None):
    cs = [texte_couches(l, police, t, couches or [(cont, ep)], fill, it) for l in lignes]; cs = [c.crop(c.getbbox()) for c in cs]
    pas = int(max(c.height for c in cs) * inter); bw = max(c.width for c in cs)
    b = Image.new('RGBA', (bw, pas * (len(cs) - 1) + cs[-1].height), (0, 0, 0, 0))
    for j, c in enumerate(cs): b.alpha_composite(c, ((bw - c.width) // 2, j * pas))
    return ombre(b, 4, 5, 3, (0, 0, 0), 0.55) if ombre_ else b

def diva_170():
    """(15/12, 1.70) Collab DIVA : affiches d'astuces 01 à 03, cut-in du mode spécial, légende des chargements spéciaux 19 à 21.
    Logos, mentions légales et noms propres gardés ; titres des chansons en lettres latines."""
    T = 'Common__Tips__Texture__T_Tips_DIVA_Tips_%s.png'
    JAUNE = [(0, (255, 250, 170)), (0.5, (255, 225, 40)), (1, (245, 170, 0))]
    # couleurs échantillonnées sur les originaux (k-moyennes sur chaque zone de texte)
    BL = [(0, (253, 254, 254)), (1, (253, 254, 254))]
    C01 = [((53, 243, 210), 16), ((4, 65, 74), 11)]                  # 01 : blanc, contour pétrole, halo cyan
    CTIT = [((36, 169, 144), 15), ((13, 87, 87), 10)]                # titres 02/03 : blanc, contour vert foncé
    VSN = [(0, (32, 44, 52)), (0.45, (19, 24, 28)), (1, (6, 6, 7))]  # « VS 北関東遠征編 » : noir dégradé, liseré blanc
    CVS = [((241, 246, 247), 5)]
    NAVY = [(0, (146, 220, 222)), (0.5, (117, 188, 191)), (1, (70, 108, 128))]   # noms d'objets : bleu-vert dégradé, contour bleu nuit, liseré clair
    CNAV = [((226, 249, 249), 14), ((14, 23, 59), 9)]
    CGAIN = [((126, 230, 237), 15), ((17, 84, 85), 10)]              # « 獲得できる報酬… » : blanc, contour vert d'eau sombre, halo cyan
    yield T % '01', _zones(T % '01', [(940, 735, 1770, 900, _gros(['Collab en cours !'], fill=BL, couches=C01), 'plein')])
    yield T % '02', _zones(T % '02', [
        (160, 80, 1780, 212, _gros(['Les deux de Tokyo rôdent sur les cols !?'], fill=BL, couches=CTIT), 'plein'),
        (925, 200, 1805, 284, _gros(['Bats les rivaux de chaque col et monte ton VS Lv. !'], fill=BL, t=80, couches=[((36, 169, 144), 11), ((13, 87, 87), 7)]), 'plein'),
        (505, 570, 1350, 700, _gros(['VS Expédition Kanto Nord'], police='serif_g', fill=VSN, couches=CVS, it=0.0), 'plein'),
        (796, 846, 866, 924, None, 'bande'), (1386, 800, 1462, 870, None, 'bande')])
    B = lambda txt: _gros([txt], t=60, ep=5, it=0.1, ombre_=False)
    yield T % '03', _zones(T % '03', [
        (265, 100, 1712, 208, _gros(['Monte ton VS Lv. et gagne des objets !'], fill=BL, couches=CTIT), 'plein'),
        (262, 326, 440, 362, B('Romeo and Cinderella')), (342, 403, 522, 454, B('Netoge Haijin Sprechchor')), (470, 490, 530, 527, B('Teo')),
        (668, 458, 1032, 604, _gros(['Figurine acrylique', '(Hatsune Miku)'], fill=NAVY, couches=CNAV, t=80), 'plein'),
        (1248, 465, 1665, 590, _gros(['Vinyle', '(Hatsune Miku)'], fill=NAVY, couches=CNAV, t=80), 'plein'),
        (728, 606, 1210, 694, _gros(['VS Expédition Kanto Nord'], police='serif_g', fill=VSN, couches=CVS, it=0.0, t=70), 'plein'),
        (470, 694, 1452, 802, _gros(['Les gains changent à chaque VS !'], fill=BL, couches=CGAIN), 'plein'),
        (866, 852, 914, 912, None, 'plein'), (1220, 852, 1270, 912, None, 'plein'),
        (1452, 952, 1765, 1047, _gros(['Plus d\'infos sur le web !', 'Initial D THE ARCADE', 'site officiel'], t=50, ep=4, it=0.0, ombre_=False))])
    f = 'Select__Mode__BaseWindow__Texture__T_SpecilaMode_DIVACutin.png'
    yield f, _zones(f, [(622, 330, 870, 400, _gros(['Collab en cours !'], t=80, ep=8), 'plein'),
                        (985, 300, 1250, 352, _gros(['Bats les rivaux et'], t=70, ep=7), 'plein'),
                        (930, 352, 1290, 402, _gros(['gagne des objets collab !'], fill=JAUNE, t=70, ep=7), 'plein')])
    # loterie de plaque : « をチェック！ » blanc italique cerné sombre, à droite de LUCKY NUMBER (gardé)
    f = 'NumberLottery__Texture__T_NumberPlateLottrey_LuckyNumCheck.png'
    yield f, _zones(f, [(380, 22, 530, 60, _gros(['à vérifier !'], cont=(35, 15, 10), ep=7, it=0.2, t=80), 'plein')])
    # chargements spéciaux 19 à 21 : légende sous les deux personnages (même rendu que Load_Special_13, validé)
    for n in ('19', '20', '21'):
        f = 'Load__Texture__Special__T_Load_Special_%s.png' % n; a = lire_in(f)
        F.effacer_lama(a, [((1320, 630, 1570, 685), lambda z: (z[..., :3].mean(-1) < 200))]); img = Image.fromarray(a)
        F.poser_base(img, F.texte_base('Les deux venus de Tokyo', 'gothique', 17, [((0, 0, 0), 4), ((255, 255, 255), 2)], [(0, (20, 20, 20)), (1, (20, 20, 20))], 0.15), 668, 1445, 330, 'c')
        yield f, img
    # fond d'avatar « salle de classe » : boîte de dialogue façon jeu, texte blanc sur bleu
    f = 'Common__AvatarIcon__BG__T_AvatarIcon_BG_U0363.png'
    yield f, _zones(f, [(18, 153, 166, 168, _gros(['Encore un jour sans entrain.'], cont=(15, 25, 80), ep=5, it=0.0, t=60, ombre_=False, police='gothique_b'), 'plein')])

FAMILLES = {'tampons_170': tampons_170, 'tampons_170_speciaux': tampons_170_speciaux, 'noms_170': noms_170, 'menus_170': menus_170, 'musique_170': musique_170, 'speciaux_170': speciaux_170, 'astuces_170': astuces_170, 'diva_170': diva_170}

if __name__ == '__main__':
    fam = sys.argv[1]; dst = os.path.join(ICI, 'familles', fam); os.makedirs(dst, exist_ok=True)
    for f, img in FAMILLES[fam](): img.save(os.path.join(dst, f))
    F.a_valider(fam); print(fam, len(os.listdir(dst)))
