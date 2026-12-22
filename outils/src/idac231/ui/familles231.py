"""Familles d'images de la 2.31 : mêmes outils que la 1.50, la 1.70 et la 2.10, originaux pris dans idac231/ui/in."""
import os, sys, json
sys.path.insert(0, r'@RACINE@\idac150\ui'); sys.path.insert(0, r'@RACINE@\idac170\ui'); sys.path.insert(0, r'@RACINE@\idac210\ui')
import numpy as np, cv2
from PIL import Image, ImageFilter
import scipy.ndimage as ndi
import familles as F
import familles170 as G
import familles210 as H2
from familles170 import *
ICI = os.path.dirname(os.path.abspath(__file__)); F.ICI = ICI; G.ICI = ICI; H2.ICI = ICI
P = 'Common__ChatStamp__Texture__T_ChatStamp_%s.png'

def _efface_texte(a, boite, coeur, dil):
    """Masque = pixels « cœur » du texte dans la boîte, dilatés pour prendre contour et lueur ; effacé par LaMa (alpha gardé)."""
    x0, y0, x1, y1 = boite; z = a[y0:y1, x0:x1].astype(int)
    t = (coeur(z) & (z[..., 3] > 150)).astype(np.uint8)
    t = cv2.morphologyEx(t, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    mk = np.zeros(a.shape[:2], np.uint8); mk[y0:y1, x0:x1] = cv2.dilate(t, np.ones((dil, dil), np.uint8))
    al = a[..., 3].copy(); F.lama_ia(a, mk); a[..., 3] = al
    ys, xs = np.where(mk > 0); return (xs.min(), ys.min(), xs.max(), ys.max())

def _txt_lueur(lignes, fill, cont, ep, halo, r=7, force=1.2, taille=80):
    b = G._contour(lignes, fill, cont, ep, taille)
    return F.lueur(b, halo, r, force, 2) if halo else b

def _masque(a, boite, coeur, dil):
    x0, y0, x1, y1 = boite; z = a[y0:y1, x0:x1].astype(int)
    t = (coeur(z) & (z[..., 3] > 150)).astype(np.uint8); t = cv2.morphologyEx(t, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    m = np.zeros(a.shape[:2], np.uint8); m[y0:y1, x0:x1] = cv2.dilate(t, np.ones((dil, dil), np.uint8)); return m > 0

def _fonds_groupe(noms, boite, coeur, dil, ors=()):
    """Tampons d'un même cadre (fond identique hors texte) : chaque pixel caché par le texte est repris d'un autre tampon du groupe
    où il est visible ; ce que tous cachent est comblé par LaMa. Variantes dorées (ors) : même fond passé par la correspondance
    de couleurs régulier → doré, apprise sur les pixels visibles des deux. Rend {nom: (image nettoyée, boîte du texte)}."""
    A = {n: lire_in(P % n) for n in noms}; M = {n: _masque(A[n], boite, coeur, dil) for n in noms}
    propre = A[noms[0]].copy(); reste = M[noms[0]].copy()
    for n in noms[1:]:
        k = reste & ~M[n]; propre[k] = A[n][k]; reste &= M[n]
    al = propre[..., 3].copy(); F.lama_ia(propre, reste.astype(np.uint8)); propre[..., 3] = al
    out = {}
    for n in noms:
        a = A[n].copy(); a[M[n]] = propre[M[n]]; ys, xs = np.where(M[n]); out[n] = (a, (xs.min(), ys.min(), xs.max(), ys.max()))
    for n_or, n_ref in ors:   # variante dorée : fond différent (dégradé, étincelles) → LaMa sur le texte et sa lueur
        g = lire_in(P % n_or); mg = _masque(g, boite, coeur, dil); al = g[..., 3].copy()
        F.lama_ia(g, mg.astype(np.uint8)); g[..., 3] = al; ys, xs = np.where(mg); out[n_or] = (g, (xs.min(), ys.min(), xs.max(), ys.max()))
    return out

def _bulle2(f, l, **k):
    """_bulle (validée), puis le trait noir du contour de la bulle est remis d'origine là où le blanchiment l'a touché
    (composantes sombres reliées à l'extérieur transparent)."""
    img = G._bulle(f, l, **k); a = np.array(img); o = lire_in(f)
    op = o[..., 3] > 200; sombre = op & (o[..., :3].max(-1) < 110)
    dehors = cv2.dilate((~op).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    lab, n = ndi.label(sombre); bord = np.unique(lab[dehors & sombre]); bord = bord[bord > 0]
    trait = np.isin(lab, bord); trait = cv2.dilate(trait.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & op & (o[..., :3].max(-1) < 200)
    a[trait] = o[trait]; return Image.fromarray(a)

def tampons_231():
    """(16/12, 2.31) Tampons de chat : collab Touhou 3 (Youmu : flamme turquoise, Yuyuko : bulle de cerisiers, Yukari : bulle à ombrelle),
    fond sous le texte repris des autres tampons du même cadre (pixels identiques), puis bulles manga blanches (rendu de tampons_170/210)."""
    NOIR_ = [(0, (14, 14, 14)), (1, (14, 14, 14))]; BL = [(0, (255, 255, 255)), (1, (255, 255, 255))]
    noir = lambda z: z[..., :3].max(-1) < 70
    blanc = lambda z: z[..., :3].min(-1) > 225
    Y = {'0622': ["Je ne suis", "qu'à moitié", 'fantôme !'], '0623': ["J'ai été", 'bête de', "m'inquiéter."], '0624': ["C'est", 'injuste !'],
         '0625': ["Il n'y a", 'presque rien', 'que je ne', 'puisse', 'trancher !'], '0626': ["Il n'y a", 'presque rien', 'que je ne', 'puisse', 'trancher !']}
    R = _fonds_groupe(['0622', '0623', '0624', '0625'], (190, 50, 330, 470), noir, 33, ors=(('0626', '0625'),))
    for n, l in Y.items():
        a, bb = R[n]; img = Image.fromarray(a)
        G._poser(img, _txt_lueur(l, NOIR_, (255, 255, 255), 10, (40, 190, 185), 7, 1.0), 140, 70, 350, 420, 1.0); yield P % n, img
    Yu = {'0627': ['Tu perds', 'la tête.'], '0628': ['Oh là là,', 'un', 'visiteur ?'], '0629': ["C'est", 'la fin qui', 'compte.'],
          '0630': ['Dors sous', 'les fleurs,', 'papillon', 'rouge', 'et blanc !'], '0631': ['Dors sous', 'les fleurs,', 'papillon', 'rouge', 'et blanc !']}
    R = _fonds_groupe(['0627', '0628', '0629', '0630'], (150, 60, 380, 470), noir, 33, ors=(('0631', '0630'),))
    for n, l in Yu.items():
        a, bb = R[n]; img = Image.fromarray(a)
        G._poser(img, _txt_lueur(l, NOIR_, (255, 255, 255), 10, (240, 90, 190), 7, 1.0), 130, 80, 385, 440, 1.0); yield P % n, img
    Yk = {'0632': ["Il n'y a pas de loi", "dans l'au-delà."], '0633': ['Le coupable', 'serait-il là ?'], '0634': ["Tu ne t'en rends", 'pas compte.'],
          '0635': ['Tu ne trouveras', 'jamais ma barrière !'], '0636': ['Tu ne trouveras', 'jamais ma barrière !']}
    R = _fonds_groupe(['0632', '0633', '0634', '0635'], (40, 195, 485, 335), blanc, 25, ors=(('0636', '0635'),))
    for n, l in Yk.items():
        a, (x0, y0, x1, y1) = R[n]; img = Image.fromarray(a)
        G._poser(img, _txt_lueur(l, BL, (10, 5, 20), 9, (170, 60, 230), 6, 1.0), 60, 210, 465, 320, 1.0); yield P % n, img
    # bulles manga blanches
    B = {'0637': 'Bonne course !', '0638': 'Vas-y doucement…', '0639': ['En ligne,', 'je suis…'], '0640': ['En salle,', 'je suis…'],
         '0641': ['Je', "m'entraîne !"], '0642': ["J'y mets", 'du cœur !'], '0643': ['Pour les', 'rencontres !'], '0644': ["À l'instinct", 'et à fond !!'],
         '0645': ['Plutôt doué,', 'je dirais'], '0646': ['Plutôt nul,', 'je dirais'], '0647': ['Ouvert !'], '0648': ['Fermé !'],
         '0649': ['Points', 'du jour :', 'dans', 'le rouge'], '0650': ['Points', 'du jour :', 'dans', 'le vert'],
         '0651': ["T'as la pêche,", 'dis donc'], '0652': ['Bon', 'courage !'], '0653': ['Encore', 'celle-là', 'et je rentre'],
         '0654': ["Plus qu'une", 'seule…'], '0655': ['Je veux juste une', 'Battle brûlante…'], '0656': ["Le fair-play,", "c'est ma Rule…"],
         '0657': ["T'es toujours", 'aussi classe'], '0658': ['Je crois', 'vraiment pas,', 'non'], '0659': ["J'arrive aussi,", "l'Evo !!"],
         '0660': ['Faut que', 'je le', 'rattrape !!'], '0661': ['Une vie', 'sans défi,', 'autant', 'être mort'], '0662': ['Merchi !'],
         '0663': ['Approchez,', 'approchez !'], '0664': ['Quoiiii !?'], '0665': ['Quand elle est', 'bien réglée,', 'quel pied', 'cette caisse'],
         '0666': ['Bon, ça va…', 'Mais tu me', 'la rends', 'avec le plein']}
    RECT = {'0655', '0656'}; PIQUE = {'0641', '0642', '0643', '0644', '0647', '0648', '0659', '0660', '0662', '0664'}
    for n, l in sorted(B.items()):
        try: yield P % n, _bulle2(P % n, l, rect=n in RECT, marge=(0.12 if n in ('0641', '0642', '0643', '0644') else 0.26) if n in PIQUE else 0.04)
        except Exception as e: print('ECHEC', n, repr(e)[:150])

def porte_cles_231():
    """(16/12, 2.31) Porte-clés : plaques des tracés (bois, rouge, noire) Tsukuba (neige), Tsuchisaka (neige), Yabitsu, même rendu que
    porte_cles_traces (validé) ; porte-clés « bulle de manga » (même rendu que porte_cles_bulles, validé). La voiture GR86 et la clé restent."""
    import shutil
    K = 'Common__KeyChainIcon__Texture__T_KeyCheinIcon_%s.png'
    # porte_cles_traces choisit le type de plaque d'après le numéro (<220 bois, <250 rouge, sinon noire) : la plaque en bois 220
    # passe par le numéro libre 217 le temps du calcul
    shutil.copy(os.path.join(ICI, 'in', K % '220'), os.path.join(ICI, 'in', K % '217'))
    # plaques en bois 218/219 : le « (雪) » descend trop bas pour le masque commun et laissait une trace. On efface d'abord
    # tout le relief clair du panneau sombre (rectangle du panneau rentré de 10 px, donc sans le liseré) avec LaMa.
    sauve = {}
    for n in ('218', '219'):
        p_ = os.path.join(ICI, 'in', K % n); sauve[n] = open(p_, 'rb').read(); a = lire_in(K % n)
        lum = a[..., :3].astype(int).mean(-1)
        dk = ((lum < 72) & (a[..., 3] > 200)).astype(np.uint8); dk[:40] = 0
        dk = cv2.morphologyEx(dk, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        nb, lab, st, _ = cv2.connectedComponentsWithStats(dk); i = 1 + np.argmax(st[1:, 4])
        cnt, _ = cv2.findContours((lab == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        (cx, cy), (w, h), ang = cv2.minAreaRect(cnt[0])
        m = np.zeros(a.shape[:2], np.uint8)
        cv2.fillPoly(m, [cv2.boxPoints(((cx, cy), (w - 10, h - 10), ang)).astype(np.int32)], 1)
        med = cv2.medianBlur(np.ascontiguousarray(a[..., :3]), 31).astype(int).mean(-1)
        mk = cv2.dilate((((lum - med) > 10) & m.astype(bool)).astype(np.uint8), np.ones((5, 5), np.uint8)) & m
        al = a[..., 3].copy(); F.lama_ia(a, mk); a[..., 3] = al; Image.fromarray(a).save(p_)
    N = {218: 'Tsukuba (neige)', 219: 'Tsuchisaka (neige)', 217: 'Yabitsu', 244: 'Tsuchisaka (neige)', 245: 'Yabitsu',
         268: 'Tsukuba (neige)', 269: 'Tsuchisaka (neige)', 270: 'Yabitsu'}
    try:
        for f, img in F.porte_cles_traces(N):
            yield (K % '220' if f == K % '217' else f), img
    finally:
        os.remove(os.path.join(ICI, 'in', K % '217'))
        for n, b in sauve.items(): open(os.path.join(ICI, 'in', K % n), 'wb').write(b)
    yield from G._reprendre('porte_cles_bulles', [(
        "D = {'302': ['Allez, allez !!', 'Attaque', 'à fond !!'], '303': [\"C'est la R\", 'invaincue !!'],",
        "D = {'332': ['Trop', \"d'émotion\"], '333': ['Faut que', 'je le', 'rattrape !!'], '334': ['Merchi !'], '335': ['Le', 'turbo…'], '336': ['Bon', 'entraî-', 'nement…']}\n    _ = {")])()

def reprises_231():
    """(16/12, 2.31) Titres d'écran déplacés dans Common/MenuTitle (pixels identiques aux originaux déjà traduits) : version française
    validée reprise telle quelle (titres_anglais, rattrapage_menus de la 1.50)."""
    import shutil
    R = json.load(open(os.path.join(os.path.dirname(ICI), 'reprises-candidates.json'), encoding='utf-8'))
    for k, (src, d) in R.items():
        if d == 0.0: yield k, Image.open(os.path.join(r'@RACINE@\idac210\ui\valide', src)).convert('RGBA')
    T = 'Select__CarModel__Select__Carmodel__'
    for n in ('car_select_title_01', 'car_select_title_02', 'car_select_title_03', 'car_selelct_title_04'):
        yield 'Common__MenuTitle__' + n + '.png', Image.open(os.path.join(r'@RACINE@\idac150\ui\valide', T + n + '.png')).convert('RGBA')

def noms_231():
    """(16/12, 2.31) Noms et mots de menu : compteurs et gobelets (chromés, comme noms_210), tracés (argent italique, comme mozi),
    menu Bunta et mode spécial (legende, comme bunta_cadeau / menus_170), chapitre 12 (comme menus_170), titre BGM (comme titres_210),
    bouton « Musique de course » (chromé, comme rattrapage_menus), en-tête « Spécial » et bandeau « Conditions » (comme speciaux_170)."""
    M = 'Select__MeterCustomize__Select__Texture__meter_custmize_mozi_%d.png'; C = 'Select__PaperCupCustomize__Select__Texture__T_Cup_Customize_Mozi_%d.png'
    T = {M % 82: 'Future (tournoi 2023)', M % 83: 'Halloween', M % 84: 'Spécial (Youmu Konpaku)', M % 85: 'Spécial (Yuyuko Saigyouji)',
         M % 86: 'Spécial (Yukari Yakumo)', M % 87: 'Silhouette (Youmu Konpaku)', M % 88: 'Silhouette (Yuyuko Saigyouji)', M % 89: 'Silhouette (Yukari Yakumo)',
         C % 44: 'Figurine acrylique (Youmu Konpaku)', C % 45: 'Figurine acrylique (Yuyuko Saigyouji)', C % 46: 'Figurine acrylique (Yukari Yakumo)',
         'Select__CarCustomize__Select__PlayerCustomize__shop_custmize_mozi_17.png': 'Musique de course'}
    for f, txt in T.items():
        a = lire_in(f); H, W = a.shape[:2]; ys, xs = np.where(a[..., 3] > 150)
        yield f, F._chrome_lignes(txt, W, H, xs.min(), xs.max(), ys.min(), ys.max())
    R = 'Select__Course__Texture__moji__touge_course_focus_%d.png'
    yield R % 21, G._mozi_trace(R % 21, 'Tsuchisaka (neige)'); yield R % 22, G._mozi_trace(R % 22, 'Yabitsu')
    B = 'Select__Story__Bunta__Textures__mozi__T_Bunta_Select_mozi%s.png'
    yield B % '09', F.legende(B % '09', 'Usui / Sens gauche', fort=True); yield B % '10', F.legende(B % '10', 'Sadamine / Descente', fort=True)
    S = 'Select__Story__Special__Textures__Toho03__T_sel_VSType_mozi_%d.png'
    for n, txt in ((17, 'VS Expédition Gunma'), (18, 'VS Expédition Tochigi'), (19, 'VS Expédition Kanagawa')): yield S % n, F.legende(S % n, txt, fort=True)
    f = 'Select__Story__select__Texture__sel_chapter_mozi_12.png'; a = lire_in(f); H, W = a.shape[:2]
    ys, xs = np.where(a[..., 3] > 150); img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    F.caser(img, F.chrome_parts([('Chapitre 12', 0.55), ('Terre sainte', 1.0)]), xs.min(), W - 6, ys.min(), ys.max(), centre=False, cmin=0.75); yield f, img
    I = 'Select__Story__StorySelInfo__Texture__T_SelStory_'
    yield I + 'InfoChapter12.png', G._blanc_pur(I + 'InfoChapter12.png', 'Chapitre 12')
    yield I + 'InfoChapterSub12.png', G._blanc_pur(I + 'InfoChapterSub12.png', 'Terre sainte', 'gothique', cmin=0.5)
    f = 'StoryClear__Texture__ChapterTitle__T_StoryClear_ChapterTitle12.png'; txt = 'Terre sainte'
    yield f, F.titre_style(f, txt, lambda t, x=txt: F.argent(x, 'gothique', t, 0.0, fort=True), marge=30, cond=0.7)
    f = 'Common__MenuTitle__T_MenuTitle_BGM_Customize.png'; yield f, H2._titre_chrome(f, 'PERSO. DE LA MUSIQUE')
    import inspect, textwrap
    src = textwrap.dedent(inspect.getsource(G.speciaux_170)).split('\n')
    i = next(k for k, l in enumerate(src) if "_reprendre('bandeaux_course'" in l)
    j = next(k for k, l in enumerate(src) if "_reprendre('objectif'" in l)
    k_ = next(k for k in range(j, len(src)) if src[k].rstrip().endswith('])()'))
    bloc = '\n'.join(src[i:k_ + 1])
    bloc = bloc.replace("(\'Race__Texture__T_Race_HeadSpecial.png\', \'Spécial\'), (\'Race__Texture__T_Race_HeadSpecial02.png\', \'Spécial\'),\\n\"", "\"")
    bloc = bloc.replace('HeadSpecial03', 'HeadSpecial05').replace('SpecialClearTask03', 'SpecialClearTask05')
    ns = dict(G.__dict__); exec('def _sp():\n' + textwrap.indent(textwrap.dedent(bloc), '    ') + '\n', ns)
    for f, img in ns['_sp']():
        if '05' in f: yield f, img

def astuces_231():
    """(16/12, 2.31) Astuces de tracé du mode Théorie : Yabitsu (Coute101) et Tsuchisaka (neige), même famille que tips_parcours (validée)."""
    yield from G._reprendre('tips_parcours', [("    D = {'Akagi': (", """    D = {'Coute101': (['Pentes raides et', 'largeur variable :'], TEC, 'Adapte ta trajectoire à la largeur de la route !'),
         'TsuchisakaSnow': (['Après le tunnel,', 'les virages changent :'], RAP, 'Ça glisse : freine plus tôt que par beau temps !')}
    _ = {'Akagi': (""")])()

def tohou_231():
    """(16/12, 2.31) Affiches de la collab Touhou 3 (même rendu que tips_tohou, collab 2, validé) et vignette « Objets collab »."""
    C = 'Common__Tips__Texture__T_Tips_Tohou3rd_Tips_'
    BLC = [(0, (255, 255, 255)), (1, (244, 240, 248))]
    CHR = [(0, (255, 255, 255)), (0.45, (235, 238, 245)), (0.55, (175, 180, 195)), (1, (240, 242, 248))]
    JAU = [(0, (255, 250, 170)), (0.45, (255, 220, 40)), (1, (255, 150, 10))]
    def titre(txt, t, deg=BLC, bord=(20, 25, 90), om=(10, 10, 60)):   # blanc, liseré bleu nuit, ombre portée (relevé sur l'original)
        c = F.texte_couches(txt, 'gothique', t, [(bord, max(2, t // 14))], deg, 0.12)
        return F.ombre(c, max(2, t // 18), max(3, t // 14), max(2, t // 16), om, 0.9)
    def vs(txt, t):
        # relevé sur l'original : lettres ardoise (66,88,104) en haut -> noir en bas, fin liseré blanc, halo blanc
        c = F.texte_couches(txt, 'serif_gi', t, [((255, 255, 255), max(3, t // 16))], [(0, (70, 94, 110)), (0.45, (32, 44, 52)), (1, (0, 0, 0))], 0.0)
        return F.lueur(c, (255, 255, 255), 6, 1.0, 1)
    # 02 : « Les deux venus de Tokyo débarquent dans tout le Kanto !? », trois VS
    f = C + '02.png'; a = lire_in(f)
    mk = F.masque_gris(a, [(180, 70, 870, 135), (1035, 95, 735, 110), (1030, 215, 690, 90)], smax=70, dil=27)
    mk |= F.masque_gris(a, [(665, 570, 720, 140), (335, 805, 550, 125), (1035, 750, 650, 125)], smax=60, clair=120, ferme=11, dil=35)
    al = a[..., 3].copy(); F.lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a)
    F.poser_txt(img, titre('Les deux venus de Tokyo', 92), 185, 140, 'g', 0, 800)
    F.poser_txt(img, titre('débarquent dans tout le Kanto !?', 54), 1765, 152, 'd', 0, 740)
    F.poser_txt(img, titre('Bats-les en course et monte ton VS Lv. !', 44), 1715, 255, 'd', 0, 700)
    F.poser_txt(img, vs('VS Expédition Gunma', 100), 1020, 640, 'c', 0, 760)
    F.poser_txt(img, vs('VS Expédition Tochigi', 76), 610, 870, 'c', 0, 560)
    F.poser_txt(img, vs('VS Expédition Kanagawa', 76), 1360, 810, 'c', 0, 640)
    yield f, img
    # 01 : bandeau « Collab Touhou Project, 3e partie, en cours ! » (le logo « 東方Project » reste)
    f = C + '01.png'; a = lire_in(f)
    # lettres blanches ou jaunes à épais contour bleu marine et relief : chaque mot est effacé en entier (rectangle)
    mk = np.zeros(a.shape[:2], np.uint8)
    for x0, y0, x1, y1 in ((778, 796, 1040, 895), (1062, 718, 1540, 918), (1542, 796, 1875, 895)): mk[y0:y1, x0:x1] = 1
    al = a[..., 3].copy(); F.lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a)
    F.poser_txt(img, titre('Collab', 78, bord=(15, 20, 110)), 908, 843, 'c', 0, 270)
    c = F.texte_couches('3e partie', 'gothique', 130, [((15, 20, 110), 11)], JAU, 0.12); c = F.ombre(c, 5, 7, 4, (10, 10, 60), 0.9)
    F.poser_txt(img, c, 1290, 820, 'c', 0, 470)
    F.poser_txt(img, titre('en cours !', 70, bord=(15, 20, 110)), 1708, 843, 'c', 0, 340)
    yield f, img
    # 03 : « Monte ton VS Lv. et gagne des objets ! », objets à gagner, VS, renvoi au site
    f = C + '03.png'; a = lire_in(f)
    mk = F.masque_gris(a, [(265, 85, 1445, 130)], smax=70, dil=25)
    mk |= F.masque_gris(a, [(765, 610, 390, 75), (500, 705, 955, 85), (620, 815, 305, 65), (1000, 815, 345, 65)], smax=60, clair=120, ferme=11, dil=31)
    for x, y, w, h in [(670, 460, 375, 135), (1245, 460, 420, 130), (195, 850, 335, 105), (1445, 800, 345, 105)]:
        # étiquettes colorées : lettres (couleur, liseré blanc, bord sombre) refermées en un seul bloc, puis dilatées pour la lueur
        t = F.masque_gris(a, [(x, y, w, h)], smax=70, clair=170, sombre=60, ferme=3, dil=1)[y:y + h, x:x + w]
        t = cv2.morphologyEx(t, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8)); mk[y:y + h, x:x + w] |= cv2.dilate(t, np.ones((13, 13), np.uint8))
    mk |= F.masque_gris(a, [(1455, 960, 305, 78)], smax=60, dil=7)
    al = a[..., 3].copy(); F.lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a)
    F.poser_txt(img, titre('Monte ton VS Lv. et gagne des objets !', 84), 985, 152, 'c', 0, 1420)
    VERT = [(0, (120, 200, 90)), (0.5, (45, 130, 50)), (1, (20, 85, 35))]
    ROSE_ = [(0, (255, 140, 200)), (0.5, (225, 60, 150)), (1, (160, 20, 100))]
    VIOL = [(0, (210, 150, 255)), (0.5, (150, 70, 220)), (1, (95, 30, 160))]
    def objet(txt, t, deg):   # couleur, épais liseré blanc, fin bord sombre, penché (relevé sur アクリルスタンド)
        c = F.texte_couches(txt, 'gothique', t, [((15, 30, 20), max(4, t // 6)), ((255, 255, 255), max(3, t // 8))], deg, 0.22)
        return F.ombre(c, 2, 3, 2, (0, 10, 10), 0.5)
    for (x, y), l1, l2, deg in (((858, 508), 'Figurine acrylique', '(Youmu Konpaku)', VERT), ((1455, 508), 'Sticker vinyle', '(Youmu Konpaku)', VERT),
                                ((362, 885), 'Sticker vinyle', '(Yuyuko Saigyouji)', ROSE_), ((1617, 835), 'Sticker vinyle', '(Yukari Yakumo)', VIOL)):
        F.poser_txt(img, objet(l1, 46, deg), x, y, 'c', 0, 330); F.poser_txt(img, objet(l2, 36, deg), x, y + 50, 'c', 0, 300)
    F.poser_txt(img, vs('VS Expédition Gunma', 58), 960, 648, 'c', 0, 430)
    F.poser_txt(img, titre('Les récompenses changent selon le VS !', 62, bord=(90, 0, 40), om=(80, 0, 30)), 978, 748, 'c', 0, 960)
    F.poser_txt(img, vs('VS Expédition Tochigi', 44), 772, 848, 'c', 0, 330)
    F.poser_txt(img, vs('VS Expédition Kanagawa', 44), 1172, 848, 'c', 0, 360)
    F.poser_txt(img, titre("Plus d'infos sur le web !", 20), 1460, 975, 'g', 0, 290)
    F.poser_txt(img, titre('Initial D THE ARCADE', 30), 1460, 1003, 'g', 0, 295)
    F.poser_txt(img, titre('Site officiel', 18), 1460, 1027, 'g', 0, 200)
    yield f, img
    # vignette du mode spécial : « コラボアイテムをゲット! »
    f = 'Select__Mode__BaseWindow__Texture__T_SpecilaMode_Toho03Cutin.png'; a = lire_in(f)
    mk = F.masque_gris(a, [(268, 452, 300, 48)], smax=70, dil=9)
    al = a[..., 3].copy(); F.lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a)
    F.poser_txt(img, titre('Objets collab à gagner !', 34, bord=(10, 10, 10), om=(0, 0, 0)), 418, 476, 'c', 0, 285)
    yield f, img

def divers_231():
    """(16/12, 2.31) Bandeau « Musique favorite » de la personnalisation BGM (blanc à lueur orange, sous-titre gris) et onglet
    « TEAM ROUND REWARD » (anglais des menus traduit, règle du 14/12 : noir italique sur l'onglet vert citron)."""
    f = 'Customize__BGMCustomize__Texture__T_BGMCustomize_FavouriteBase.png'; a = lire_in(f)
    x0, y0, x1, y1 = 140, 18, 425, 96; z = a[y0:y1, x0:x1, :3].astype(int)
    t = cv2.dilate((z.max(-1) > 70).astype(np.uint8), np.ones((9, 9), np.uint8)); mk = np.zeros(a.shape[:2], np.uint8); mk[y0:y1, x0:x1] = t
    al = a[..., 3].copy(); F.lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a)
    BL = [(0, (255, 255, 255)), (1, (240, 240, 240))]
    c = F.texte_couches('Musique favorite', 'gothique', 80, [], BL, 0.0); c = F.lueur(c.crop(c.getbbox()), (255, 140, 20), 6, 1.0, 1)
    G._poser(img, c, 150, 20, 425, 61, 1.0)
    b = np.array(img); o = lire_in(f); b[63:67, 140:425] = o[63:67, 140:425]; img = Image.fromarray(b)   # filet blanc sous le titre, d'origine
    g = F.texte_couches('Jouée en 1er au choix du tracé', 'gothique', 60, [], [(0, (215, 215, 215)), (1, (200, 200, 200))], 0.0)
    G._poser(img, g.crop(g.getbbox()), 150, 70, 420, 86, 1.0)
    yield f, img
    f = 'Team__TeamRankingResult__Texture__T_TeamRoundReward.png'; a = lire_in(f)
    x0, y0, x1, y1 = 255, 52, 930, 112; z = a[y0:y1, x0:x1, :3].astype(int)
    t = cv2.dilate((z.max(-1) < 90).astype(np.uint8), np.ones((5, 5), np.uint8)); mk = np.zeros(a.shape[:2], np.uint8); mk[y0:y1, x0:x1] = t
    al = a[..., 3].copy(); F.lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a)
    NO = [(0, (12, 12, 12)), (1, (12, 12, 12))]
    c = F.texte_couches("RÉCOMPENSE DE MANCHE", 'gothique', 80, [], NO, 0.22); G._poser(img, c.crop(c.getbbox()), 262, 58, 925, 106, 1.0)
    yield f, img

FAMILLES = {'divers_231': divers_231, 'tohou_231': tohou_231, 'astuces_231': astuces_231, 'reprises_231': reprises_231, 'noms_231': noms_231, 'tampons_231': tampons_231, 'porte_cles_231': porte_cles_231}
if __name__ == '__main__':
    fam = sys.argv[1]; dst = os.path.join(ICI, 'familles', fam); os.makedirs(dst, exist_ok=True)
    for f, img in FAMILLES[fam](): img.save(os.path.join(dst, f))
    F.a_valider(fam); print(fam, len(os.listdir(dst)))
