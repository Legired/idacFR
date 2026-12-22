"""Familles de la 3.21. Extension 05_CHANGER = collab Hot-Version 2e partie (« 峠最強伝説 魔王決定戦2nd »,
défis Tsuchiya / Orido / Taniguchi). Termes repris de la collab Hot-Version 1 (2.10, validée) : « La Légende des cols » (峠最強伝説),
« Tournoi du Maô » (魔王決定戦), « TOUGE STREET » et « GET MAOU » / « TO THE HIGHEST » gardés. Outils repris de la 3.00 (Kaiji validé 16/12)."""
import os, sys
sys.path.insert(0, r'@RACINE@\idac300\ui')
from familles300exp import *
import familles300exp as E3
import familles300 as T3
ICI = os.path.dirname(os.path.abspath(__file__))
for _m in (F, G, H2, T7, X, K8, E3, T3): _m.ICI = ICI
HV = 'IND__Expansion__05_CHANGER__UI__'; DR = 'IND__Expansion__05_CHANGER__StoryDrama__Texture__'
GEOB = 'C:/Windows/Fonts/georgiab.ttf'
sys.path.insert(0, r'@RACINE@'); from uitexte import POLICES
GOTH, GOTHB = POLICES['gothique'], POLICES['gothique_b']   # polices du jeu (menus)

def ecrire(img_a, box, txt, police=GEOI, remplir=BLANC_, traits=((0, 0, 0), 4), ombre=(3, 4, 2, (0, 0, 0), 0.8), lueur=None,
           ancre='c', cmin=0.75, ang=0, prof_de=None, esp=0.02, it=0.0):
    """Écrit txt dans box sur img_a (RGBA numpy). prof_de=(a_original, boîte) : remplissage relevé sur l'original."""
    if prof_de is not None: prof, _ = releve(prof_de[0], prof_de[1]); remplir = remplir_prof(prof)
    A = vide(img_a); g = glyphes(txt, police, 120, esp)
    if it:   # italique par cisaillement
        h_, w_ = g.shape; M = np.float32([[1, -it, it * h_], [0, 1, 0]]); g = cv2.warpAffine(g, M, (w_ + int(it * h_) + 2, h_))
    if ang: g = np.array(Image.fromarray((g * 255).astype(np.uint8)).rotate(ang, Image.BICUBIC, expand=True)).astype(np.float32) / 255
    poser(A, g, box, ancre=ancre, cmin=cmin)
    return np.array(styler(A, remplir, [traits] if traits else [], ombre=ombre, lueur=lueur, fond=img_a))

def hv2_menus_321():
    """Petits éléments de menu de la collab Hot-Version 2."""
    MI = HV + 'MapIdSelect__Textures__'
    # fenêtre de classement (comme Kaiji, validé) : ランキング情報 / 距離差 / ランキング
    f = MI + 'Ranking__T_Expansion_HV2_MapID_RankingWindow_Base.png'; a0 = lire_in(f)
    a = X._eff2(a0.copy(), [(408, 52, 684, 104), (186, 146, 266, 178), (186, 248, 312, 282)], pad=3)
    a = ecrire(a, (414, 56, 680, 100), 'Infos classement', traits=((0, 0, 0), 4), prof_de=(a0, (410, 54, 680, 102)), ancre='d', cmin=0.7)
    a = ecrire(a, (188, 148, 300, 176), 'Écart', police=GOTHB, traits=((0, 0, 0), 3), ombre=None, ancre='g', cmin=0.6)
    a = ecrire(a, (188, 250, 330, 280), 'Classement', police=GOTHB, traits=((0, 0, 0), 3), ombre=None, ancre='g', cmin=0.6)
    yield f, Image.fromarray(a)
    # vignette « コラボアイテムをゲット! » (comme KANDO / Kaiji, validés)
    f = HV + 'ModeSelect__Textures__T_Expansion_HV2_ModeRewardImage.png'; img = Image.fromarray(X._eff2(lire_in(f), [(128, 312, 596, 372)], pad=3))
    c = H2._relief('Objets collab à gagner !', 90, H2._degv((0, (14, 10, 40)), (1, (3, 1, 27))), [((251, 223, 46), 4), ((243, 182, 19), 3)], it=0.22)
    H2._poser_h(img, F.lueur(c.crop(c.getbbox()), (202, 105, 0), 7, 0.9, 1), 134, 314, 594, 366, cmin=0.7); yield f, img
    # étiquette « アバター »
    f = HV + 'ModeSelect__Textures__T_Expansion_HV2_ModeRewardName.png'; img = Image.fromarray(X._eff2(lire_in(f), [(296, 30, 376, 60)], pad=3))
    H2._poser_h(img, H2._relief('Avatar', 70, K8.BLANC, [((25, 25, 30), 5)], extru=(2, 3, (0, 0, 0)), it=0.2), 270, 34, 404, 56, cmin=0.65); yield f, img
    # pastille verte « 復刻 » -> « Retour »
    f = MI + 'T_Com_SelectPanel_Focus_Icon_hukkoku.png'; a0 = lire_in(f)
    a = eff_glyphes(a0.copy(), (30, 6, 112, 44), lambda z: z.max(-1) < 90, 5)
    yield f, Image.fromarray(ecrire(a, (32, 10, 110, 40), 'Retour', police=GOTH, remplir=lambda H, W: np.full((H, W, 3), (14, 40, 10), np.float32),
                                    traits=((190, 255, 120), 2), ombre=None, cmin=0.6, esp=0.04))
    # pastille « 高難度 » -> « Difficile »
    f = HV + 'MapPositionIdSelect__Textures__T_Expansion_HV2_MapPosition_PanelIcon.png'; a0 = lire_in(f)
    a = eff_glyphes(a0.copy(), (20, 4, 106, 40), lambda z: z.min(-1) > 170, 5)
    yield f, Image.fromarray(ecrire(a, (26, 10, 100, 34), 'Difficile', police=GOTH, traits=((60, 10, 10), 3), ombre=None, cmin=0.6))
    # bandeau « クリア条件 » -> « Objectif » (TOUGE STREET gardé)
    f = HV + 'Race__Textures__T_Race_SpecialClearTask_HV2.png'; a0 = lire_in(f)
    a = eff_glyphes(a0.copy(), (54, 0, 196, 34), lambda z: (z.min(-1) > 150) | (z.max(-1) < 70) | ((z[..., 0] > 200) & (z[..., 1] > 150) & (z[..., 2] < 120)), 5)
    yield f, Image.fromarray(ecrire(a, (58, 2, 186, 30), 'Objectif', police=GOTH, it=0.25, traits=((0, 0, 0), 3), prof_de=(a0, (58, 0, 190, 32)), ancre='g', cmin=0.7))
    # tête de course « 峠最強伝説 » -> « La Légende des cols »
    f = HV + 'Race__Textures__T_Race_HeadTheory_HV2.png'; a0 = lire_in(f)
    a = eff_glyphes(a0.copy(), (350, 8, 540, 64), lambda z: (z.max(-1) < 80) | (z.min(-1) > 120), 7)
    yield f, Image.fromarray(ecrire(a, (300, 16, 532, 58), 'La Légende des cols', police=GEOB, remplir=lambda H, W: np.full((H, W, 3), (25, 22, 18), np.float32),
                                    traits=((235, 200, 110), 1), ombre=None, lueur=((255, 225, 110), 4, 0.8), ancre='d', cmin=0.6))

def hv2_bd_321():
    """Titres incrustés du drame Hot-Version 2 (mêmes rendus que bd_hv_210, validée) : défis des trois pilotes et « Tournoi du Maô 2nd »
    (+ son masque). « GET MAOU », « TO THE HIGHEST » et le grand 峠 en contour sont gardés comme en 2.10."""
    from PIL import ImageFilter
    def pose(f, c, marge=8, serre=0.74):
        W_, H_ = Image.open(os.path.join(ICI, 'in', f)).size; img = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); c = c.crop(c.getbbox())
        c = c.resize((int(c.width * serre), c.height), Image.LANCZOS)   # lettres serrées : texte plus long que le japonais, même hauteur visée
        k = min((W_ - 2 * marge) / c.width, (H_ - 2 * marge) / c.height); c = c.resize((max(1, int(c.width * k)), max(1, int(c.height * k))), Image.LANCZOS)
        img.alpha_composite(c, ((W_ - c.width) // 2, (H_ - c.height) // 2)); return img
    def titre(txt, deg, cerne, halo):
        return F.lueur(texte_couches(txt, 'serif_gi', 200, [(cerne, 10)], deg, 0.08), halo, 12, 1.4, 2)
    CHROME = [(0, (255, 255, 255)), (0.48, (200, 200, 205)), (0.52, (110, 110, 115)), (1, (235, 235, 240))]
    for n, txt, deg, cerne, halo in (
            ('HV_Cut06_06', 'Défie Manabu Orido', [(0, (255, 255, 255)), (0.45, (250, 150, 150)), (0.55, (215, 20, 25)), (1, (150, 0, 10))], (20, 0, 0), (230, 20, 20)),
            ('HV_Cut06_07', 'Défie Nobuteru Taniguchi', CHROME, (15, 15, 15), (235, 235, 235)),
            ('HV_Cut06_08', 'Défie Keiichi Tsuchiya', [(0, (240, 255, 240)), (0.45, (120, 220, 120)), (0.55, (20, 140, 40)), (1, (5, 80, 20))], (0, 30, 5), (40, 220, 60))):
        f = DR + 'T_Drama_%s.png' % n; yield f, pose(f, titre(txt, deg, cerne, halo))
    f = DR + 'T_Drama_HV_Cut06_09.png'; img = pose(f, titre('Tournoi du Maô 2nd', CHROME, (20, 20, 20), (230, 30, 30))); yield f, img
    al = img.split()[3]; m = Image.new('L', img.size, 0); m.paste(255, mask=al.point(lambda v: 255 if v > 120 else 0))
    m = m.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(5))
    yield DR + 'T_Drama_Cut06_09_Mask.png', Image.merge('RGBA', (m, m, m, Image.new('L', img.size, 255)))

OR_HV = H2._degv((0, (255, 240, 190)), (0.45, (228, 180, 90)), (0.55, (190, 125, 40)), (1, (240, 200, 110)))
CHROME_HV = H2._degv((0, (255, 255, 255)), (0.48, (205, 205, 210)), (0.52, (110, 110, 118)), (1, (235, 235, 240)))
DEFIS = {'Orido': (H2._degv((0, (255, 255, 255)), (0.45, (250, 150, 150)), (0.55, (215, 20, 25)), (1, (150, 0, 10))), (20, 0, 0), (230, 20, 20)),
         'Tsuchiya': (H2._degv((0, (240, 255, 240)), (0.45, (120, 220, 120)), (0.55, (20, 140, 40)), (1, (5, 80, 20))), (0, 30, 5), (40, 220, 60)),
         'Taniguchi': (CHROME_HV, (15, 15, 15), (235, 235, 235)), 'Maô': (CHROME_HV, (15, 15, 15), (230, 30, 30))}

def _or(txt, t=110):
    """« La Légende des cols » doré cerné de blanc, ombre sombre (comme le 峠 / 最強伝説 doré des logos)."""
    return H2._relief(txt, t, OR_HV, [((255, 255, 255), 6), ((25, 15, 5), 4)], extru=(4, 6, (0, 0, 0)), it=0.12, police='serif_gi')

def _defi(txt, cle, t=110):
    deg, cerne, halo = DEFIS[cle]
    c = H2._relief(txt, t, deg, [(cerne, 7)], extru=(3, 5, (0, 0, 0)), it=0.12, police='serif_gi'); return F.lueur(c.crop(c.getbbox()), halo, 9, 1.3, 2)

def _noir_jaune(txt, t=160):
    return F.lueur(texte_couches(txt, 'serif_g', t, [], [(0, (25, 25, 25)), (1, (10, 10, 10))], 0.0), (255, 240, 60), 12, 1.5, 3)

def LETTRE_LOGO(z):
    r, g, b = z[..., 0], z[..., 1], z[..., 2]
    return (((r > 130) & (r - b > 55) & (g > 80)) | (z.min(-1) > 205) | (z.max(-1) < 50) | ((g > r + 35) & (g > 110)) | ((r > 150) & (g < 90) & (b < 90)))

def hv2_logos_321():
    """Logos « 峠最強伝説 » de la collab Hot-Version 2 -> « La Légende des cols » (comme la BD Hot-Version 1 de la 2.10, validée) ;
    « TOUGE STREET » et le grand 峠 en filigrane des vignettes rouge / jaune (décor) gardés."""
    MI = HV + 'MapIdSelect__Textures__'
    # logos des écrans de choix : doré + sous-titre du défi
    for n, eff, l1, l2, cle in (
            ('01', [(660, 350, 1320, 605)], [((680, 372, 1250, 452), 'La Légende des cols')], ((720, 458, 1305, 585), 'Tournoi du Maô 2nd'), 'Maô'),
            ('02', [(1175, 295, 1885, 572)], [((1185, 345, 1720, 440), 'La Légende des cols')], ((1205, 448, 1875, 560), 'Défie Keiichi Tsuchiya'), 'Tsuchiya'),
            ('03', [(945, 150, 1305, 420), (705, 418, 1240, 548)], [((960, 190, 1295, 290), 'La Légende'), ((975, 300, 1295, 405), 'des cols')], ((722, 430, 1232, 525), 'Défie Manabu Orido'), 'Orido'),
            ('04', [(1175, 290, 1885, 572)], [((1185, 340, 1720, 435), 'La Légende des cols')], ((1205, 445, 1875, 560), 'Défie Nobuteru Taniguchi'), 'Taniguchi')):
        f = MI + 'T_Expansion_HV2_MapID_Logo_%s.png' % n; a = lire_in(f)
        for b in eff: a = eff_glyphes(a, b, LETTRE_LOGO, 11)   # lettres seules : la combinaison du pilote dessous est repeinte, pas effacée
        img = Image.fromarray(a)
        for (x0, y0, x1, y1), t in l1: H2._poser_h(img, _or(t), x0, y0, x1, y1, cmin=0.7)
        (x0, y0, x1, y1), t = l2; H2._poser_h(img, _defi(t, cle), x0, y0, x1, y1, cmin=0.7)
        yield f, img
    # écrans de chargement : 峠 + 最強伝説 noirs à lueur jaune -> « La Légende des cols », TOUGE STREET gardé
    for n in ('01', '02', '03', '04'):
        f = HV + 'Load__Textures__T_Expansion_HV2_Load_%s.png' % n; a0 = lire_in(f); a = a0.copy()
        # 峠 (noir à lueur jaune) collé au T de TOUGE : on n'efface que ses traits, puis on recolle le T d'origine (orange + halo blanc)
        trait = lambda z: (z.max(-1) < 75) | ((z[..., 0] - z[..., 2] > 28) & (z[..., 1] > z[..., 0] * 0.72))   # traits noirs + toute la lueur jaune
        for b_ in ((186, 638, 376, 832), (362, 640, 720, 728)): a = eff_glyphes(a, b_, trait, 9)
        z = a0[..., :3].astype(int); T = np.zeros(a.shape[:2], bool); T[726:835, 362:430] = True
        T &= ((z[..., 0] > 190) & (z[..., 1] < 190) & (z[..., 2] < 90)) | (z.min(-1) > 185)
        T = cv2.dilate(T.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; a[T] = a0[T]
        z2 = a[..., :3].astype(int); orn = (z2[..., 0] > 190) & (z2[..., 1] < 190) & (z2[..., 2] < 90); orn[726:] = False; orn[:, :362] = False   # orange étalé au-dessus du T
        if orn.any(): a = eff_glyphes(a, (362, 680, 440, 728), lambda zz: orn[680:728, 362:440] if False else ((zz[..., 0] > 190) & (zz[..., 1] < 190) & (zz[..., 2] < 90)), 5)
        img = Image.fromarray(a)
        H2._poser_h(img, _noir_jaune('La Légende des cols'), 205, 650, 715, 724, cmin=0.75); yield f, img
    # vignettes de choix du VS : petit 峠最強伝説 blanc
    BLC = H2._degv((0, (255, 255, 255)), (1, (225, 225, 228)))
    for i in range(1, 9):
        f = MI + 'T_Expansion_mode_VSType_Select_BG%02d.png' % i; img = Image.fromarray(X._eff2(lire_in(f), [(68, 4, 222, 60)], pad=3))
        for (y0, y1), t in (((8, 32), 'La Légende'), ((32, 56), 'des cols')):
            H2._poser_h(img, H2._relief(t, 70, BLC, [((15, 15, 15), 5)], extru=(2, 3, (0, 0, 0)), it=0.1, police='serif_gi'), 74, y0, 222, y1, cmin=0.7)
        yield f, img
    # bandeau du classement « 魔王をかけた頂上決戦開幕! », argenté penché
    f = MI + 'T_special_mode_VSType_BG_HV2Ranking.png'; a = eff_glyphes(lire_in(f), (660, 50, 1500, 215), lambda z: (z.min(-1) > 165) | (z.max(-1) < 45), 9)
    img = Image.fromarray(a); c = H2._relief('La finale pour le titre de Maô commence !', 90, CHROME_HV, [((20, 20, 25), 6)], extru=(3, 5, (0, 0, 0)), it=0.2, police='serif_gi')
    c = c.crop(c.getbbox()).rotate(5, Image.BICUBIC, expand=True); H2._poser_h(img, c, 670, 55, 1495, 205, cmin=0.75); yield f, img

def _ver_trad(f):
    """Version la plus récente dont ui/valide contient f (avec son original ui/in)."""
    for v in ('idac300', 'idac280', 'idac271', 'idac231', 'idac210', 'idac170', 'idac150'):
        if os.path.exists('@RACINE@/%s/ui/valide/%s' % (v, f)) and os.path.exists('@RACINE@/%s/ui/in/%s' % (v, f)): return v

def reprises_321():
    """(17/12, 3.21) Images déjà traduites que Sega a seulement retouchées :
    - noms de compteurs meter_custmize_mozi_* : une rangée transparente ajoutée en bas (99 -> 100, 80 -> 100) : traduction validée complétée de même ;
    - écran titre et affiche Saison 5 n° 1 : seule la voiture a changé : nouvel original + différence (traduction validée - ancien original)."""
    import json
    d = json.load(open(os.path.join(ICI, '..', 'modifies-decalage.json')))
    for f, (sc, dy, dx) in sorted(d.items()):
        if sc >= 60 or 'meter_custmize_mozi' not in f: continue
        v = _ver_trad(f); t = Image.open('@RACINE@/%s/ui/valide/%s' % (v, f)).convert('RGBA'); n = lire_in(f)
        assert t.width == n.shape[1] and not n[t.height:, :, 3].any(), f
        img = Image.new('RGBA', (n.shape[1], n.shape[0]), (0, 0, 0, 0)); img.paste(t, (0, 0)); yield f, img
    for f in ('Boot__Title__Texture__T_Title_TitleBack.png', 'Tips__Texture__T_Tips_NewSeason_01.png'):
        if not os.path.exists(os.path.join(ICI, 'in', f)): f = [x for x in os.listdir(os.path.join(ICI, 'in')) if x.endswith(f.rsplit('__', 1)[1])][0]
        v = _ver_trad(f); o = np.array(Image.open('@RACINE@/%s/ui/in/%s' % (v, f)).convert('RGBA')).astype(int)
        t = np.array(Image.open('@RACINE@/%s/ui/valide/%s' % (v, f)).convert('RGBA')).astype(int); n = lire_in(f).astype(int)
        trad = cv2.dilate((np.abs(t - o).max(-1) > 6).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        chg = np.abs(n - o).max(-1) > 24
        print(f.rsplit('__', 1)[1], 'recouvrement trad/changement', int((trad & chg).sum()))
        yield f, Image.fromarray(np.where(trad[..., None], t, n).astype(np.uint8))

def noms_321():
    """(17/12, 3.21) Noms d'articles chromés (compteurs, auras, gobelets : comme noms_280/300), tracé Akina (pluie), Défi Bunta (legende)
    et chapitre 14 « 無我 » = « Le non-moi » (même terme que les textes) ; Chapitre 10-13 refaits : Sega a élargi ces images (182 -> 184)."""
    M = 'Select__MeterCustomize__Select__Texture__meter_custmize_mozi_%d.png'; C = 'Select__PaperCupCustomize__Select__Texture__T_Cup_Customize_Mozi_%d.png'
    A = 'Select__AuraCustomize__Select__AuraForm__Texture__aura_form_mozi_%d.png'
    T = {M % 113: 'Spécial (Derakkuma)', M % 114: 'Spécial (maimai DX)', M % 115: 'Spécial (Kazuma Kiryu)', M % 116: 'Spécial (Goro Majima)',
         M % 117: "Infinity (30 ans d'Initial D)", M % 118: 'DAC (carton)', M % 119: 'Double Ace Cross (souvenir du tournoi 3rd)',
         M % 121: 'Spécial (Project ONSOKU)',
         A % 29: 'Derakkuma', A % 30: 'Kazuma Kiryu', A % 31: 'Goro Majima', A % 32: 'Ange déchu', A % 33: 'Le Maô des cols',
         'Select__MenuBGCustomize__Texture__ItemParts__T_MenuCustom_PanelItemName_19.png': 'Parking souterrain',
         'Select__MenuBGCustomize__Texture__ItemParts__T_MenuCustom_PanelItemName_20.png': 'Daikoku PA (nuit)',
         C % 31: 'Figurine acrylique (Project ONSOKU)', C % 32: 'Borne (maimai DX)', C % 33: 'Figurine acrylique (Chibi Milk)'}
    for f, txt in T.items():
        a = lire_in(f); H, W = a.shape[:2]; ys, xs = np.where(a[..., 3] > 150)
        yield f, F._chrome_lignes(txt, W, H, xs.min(), xs.max(), ys.min(), ys.max())
    f = 'Select__Course__Texture__moji__touge_course_focus_25.png'; yield f, G._mozi_trace(f, 'Akina (pluie)')
    B = 'Select__Story__Bunta__Textures__mozi__T_Bunta_Select_mozi%s.png'
    for n, txt in (('13', 'Hakone / Descente'), ('14', 'Nagao / Descente'), ('15', 'Nanamagari / Descente')): yield B % n, F.legende(B % n, txt, fort=True)
    f = 'Select__Story__select__Texture__sel_chapter_mozi_14.png'; a = lire_in(f); H, W = a.shape[:2]
    ys, xs = np.where(a[..., 3] > 150); img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    F.caser(img, F.chrome_parts([('Chapitre 14', 0.55), ('Le non-moi', 1.0)]), xs.min(), W - 6, ys.min(), ys.max(), centre=False, cmin=0.75); yield f, img
    I = 'Select__Story__StorySelInfo__Texture__T_SelStory_'
    for k in range(10, 15): yield I + 'InfoChapter%d.png' % k, G._blanc_pur(I + 'InfoChapter%d.png' % k, 'Chapitre %d' % k)
    yield I + 'InfoChapterSub14.png', G._blanc_pur(I + 'InfoChapterSub14.png', 'Le non-moi', 'gothique', cmin=0.5)
    f = 'StoryClear__Texture__ChapterTitle__T_StoryClear_ChapterTitle14.png'; txt = 'Le non-moi'
    yield f, F.titre_style(f, txt, lambda t, x=txt: F.argent(x, 'gothique', t, 0.0, fort=True), marge=30, cond=0.7)

def porte_cles_321():
    """(17/12, 3.21) Porte-clés : plaques de tracés (bois / rouge / noire : porte_cles_traces, validé) refaites sur les nouveaux originaux
    (Sega a recoupé 218-221 en 180 × 180 et redessiné 247/272), bulles de manga (porte_cles_bulles, validé), cases de manga à colonnes
    (comme porte_cles_manga2). Porte-clés de voitures (734-736) gardés comme les 700-733 des versions précédentes."""
    import shutil
    K = 'Common__KeyChainIcon__Texture__T_KeyCheinIcon_%s.png'; k = 'Common__KeyChainIcon__Texture__T_keycheinicon_%s.png'
    BOIS = {'218': 'Tsukuba (neige)', '219': 'Tsuchisaka (neige)', '220': 'Yabitsu', '221': 'Manazuru', '222': 'Usui (neige)', '223': 'Akina (pluie)'}
    # porte_cles_traces choisit la plaque d'après le numéro (<220 bois) : chaque plaque en bois passe par le numéro 217 (absent de la 3.21)
    tmp = os.path.join(ICI, 'in', K % '217'); assert not os.path.exists(tmp)
    try:
        for n, nom in BOIS.items():
            shutil.copy(os.path.join(ICI, 'in', K % n), tmp)
            if '(' in nom:   # 筑波(雪) etc. : parenthèses gravées profondes, d'abord effacées sur la plaque (comme 218/219 en 2.31)
                a = lire_in(K % '217'); lum = a[..., :3].astype(int).mean(-1)
                dk = ((lum < 72) & (a[..., 3] > 200)).astype(np.uint8); dk[:40] = 0
                dk = cv2.morphologyEx(dk, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
                nb, lab, st, _ = cv2.connectedComponentsWithStats(dk); i = 1 + np.argmax(st[1:, 4])
                cnt, _ = cv2.findContours((lab == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                (cx, cy), (w, h), ang = cv2.minAreaRect(cnt[0]); m = np.zeros(a.shape[:2], np.uint8)
                cv2.fillPoly(m, [cv2.boxPoints(((cx, cy), (w - 10, h - 10), ang)).astype(np.int32)], 1)
                med = cv2.medianBlur(np.ascontiguousarray(a[..., :3]), 31).astype(int).mean(-1)
                mk = cv2.dilate((((lum - med) > 10) & m.astype(bool)).astype(np.uint8), np.ones((5, 5), np.uint8)) & m
                al = a[..., 3].copy(); F.lama_ia(a, mk); a[..., 3] = al; Image.fromarray(a).save(tmp)
            for f, img in F.porte_cles_traces({217: nom}): yield K % n, img
    finally: os.remove(tmp)
    for f, img in F.porte_cles_traces({247: 'Usui (neige)', 248: 'Akina (pluie)', 272: 'Usui (neige)', 273: 'Akina (pluie)'}):
        n = f.split('_')[-1][:-4]; yield (k % n if n in ('247', '272') else f), img
    yield from G._reprendre('porte_cles_bulles', [(
        "D = {'302': ['Allez, allez !!', 'Attaque', 'à fond !!'], '303': [\"C'est la R\", 'invaincue !!'],",
        "D = {'342': ['Moi,', 'je le sais'], '343': [\"Ce qu'il faut,\", \"c'est le\", 'cœur zéro…!!'], '344': ['Enfin', 'notre tour', 'de jouer…'],"
        " '345': ['Bon', 'sang…!!'], '346': ['Cette fois,', \"j'ai joué\", 'pour de vrai…']}\n    _ = {")])()
    # cases de manga : colonnes blanches cernées de couleur, de part et d'autre du visage
    D = {'1018': ((200, 20, 30), [((88, 55, 26, 75), ['Si tu me suis', 'de force,']), ((36, 76, 16, 56), ['tant pis pour toi !!'])]),
         '1019': ((25, 45, 150), [((90, 55, 24, 48), ['400 ch…']), ((36, 61, 16, 73), ['Montée à fond !!'])])}
    BLc = [(0, (255, 255, 255)), (1, (245, 245, 245))]
    for n, (cont, blocs) in D.items():
        f = K % n; a = lire_in(f); al = a[..., 3].copy(); mk = np.zeros(a.shape[:2], np.uint8)
        for (x, y, w, h), _ in blocs:
            z = a[y:y + h, x:x + w, :3].astype(int); sat = z.max(-1) - z.min(-1)
            col = (z[..., 0] - z[..., 2] > 90) if cont[0] > cont[2] else (z[..., 2] - z[..., 0] > 70)
            t = ((z.min(-1) > 170) & (sat < 70)) | col
            mk[y:y + h, x:x + w] = cv2.dilate(t.astype(np.uint8), np.ones((3, 3), np.uint8))
        F.lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a)
        for (x, y, w, h), lignes in blocs:
            kk_ = len(lignes); cw = w / kk_
            cs = [F.texte_couches(l, 'gothique', 40, [(cont, 6)], BLc, 0.15) for l in lignes]
            kk = min(min((h - 2) / c.width for c in cs), (cw - 1) / max(c.height for c in cs))
            for i, c in enumerate(cs):
                c = c.resize((max(1, int(c.width * kk)), max(1, int(c.height * kk))), Image.LANCZOS).rotate(-90, Image.BICUBIC, expand=True)
                cx = x + w - cw * (i + 0.5); img.alpha_composite(c, (int(cx - c.width / 2), y + 1))
        yield f, img

CS = 'Common__ChatStamp__Texture__T_ChatStamp_%s.png'
BULLES = {   # bulles blanches de répliques (Initial D) : écrites en colonne comme les tampons Kaiji (validés en 3.00)
 '0891': ['Moi…', 'ça me fait un peu', 'peur, là… !!'], '0892': ['Grosse', 'responsabilité…'], '0893': ["Ce qu'il faut,", "c'est le", 'cœur zéro… !!'],
 '0894': ["Même l'esprit de", 'combat est inutile', 'à la conduite zéro'], '0895': ['Du moment', 'que je gagne,', 'ça va, non ?'],
 '0896': ["C'est une", '4WD… !?'], '0897': ['Bon', 'sang… !!'], '0898': ['Eh ben…', "t'es pas", 'sympa, toi…'],
 '0899': ['Tu es un pilote', 'au-delà de ce', "que j'imaginais…"], '0900': ["Jusqu'où ira", 'cette chance', 'insolente… !?']}

def tampons_bulles_321():
    """(17/12, 3.21) Tampons « bulle blanche » (répliques d'Initial D, dont Ryuji Ikeda et Hiroya Okuyama) : lettres sombres cernées
    de blanc trouvées automatiquement (T3._lettres), blanchies, réplique française en noir écrite en colonne, 1re ligne à droite,
    sur l'emprise des lettres d'origine (comme tampons_kaiji_300, validé). 0897 : cri au pinceau dans l'éclat blanc."""
    for n, l in BULLES.items():
        a = lire_in(CS % n); al = a[..., 3].copy(); H, W = a.shape[:2]; z = a[..., :3].astype(int)
        if n == '0897':   # éclat hérissé : le cri occupe le centre
            dans = np.zeros((H, W), np.uint8); cv2.ellipse(dans, (235, 215), (110, 160), 0, 0, 360, 1, -1); dans[325:380, 280:325] = 1; dans = dans.astype(bool); zone = (150, 80, 325, 370)
        else:             # intérieur de la bulle = ce qu'on n'atteint pas depuis le bord sans traverser le cerne noir
            barr = ((z.max(-1) < 110) & (al > 150)).astype(np.uint8); ff = (1 - barr).astype(np.uint8)
            cv2.floodFill(ff, np.zeros((H + 2, W + 2), np.uint8), (0, H - 1), 2)
            d_ = ((ff == 1) & (al > 200)).astype(np.uint8); nb, lab, st, _ = cv2.connectedComponentsWithStats(d_)
            R = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8); cnt, _ = cv2.findContours(R, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            R = np.zeros_like(R); cv2.drawContours(R, cnt, -1, 1, -1); dans = cv2.erode(R, np.ones((7, 7), np.uint8)).astype(bool)
            zone = (172, 78, 322, 438)
        t = (z.max(-1) < 200) & dans
        mk = cv2.dilate(t.astype(np.uint8), np.ones((5, 5), np.uint8)) & dans.astype(np.uint8)
        if n == '0897': a[mk > 0, :3] = 255   # centre de l'éclat blanc pur (l'inpaint y tirait le gris des pointes)
        if n == '0897':   # bouts de lettres débordant sur les pointes : traits épais (les pointes sont fines), refaits par LaMa
            ep = cv2.morphologyEx(((z.max(-1) < 90) & (al > 150)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
            ep[:, :] &= ~dans.astype(np.uint8) & 1; ep[:40] = 0; ep[440:] = 0
            if ep.any(): F.lama_ia(a, cv2.dilate(ep, np.ones((9, 9), np.uint8))); a[..., 3] = al
        else: a[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3]), mk, 7, cv2.INPAINT_TELEA)
        a[..., 3] = al
        img = Image.fromarray(a); b = G._bloc(l).rotate(-90, Image.BICUBIC, expand=True)
        G._poser(img, b, *zone, 6.0); yield CS % n, img

YAK_STYLE = {   # remplissage, liserés, couleur repère des lettres d'origine
 'rouge': (H2._degv((0, (255, 70, 50)), (1, (150, 0, 0))), [((255, 255, 255), 5), ((25, 0, 0), 5)],
           lambda z: (z[..., 0] > 85) & (z[..., 0] > z[..., 1] + 45) & (z[..., 0] > z[..., 2] + 35)),
 'violet': (H2._degv((0, (185, 150, 255)), (1, (85, 30, 185))), [((255, 255, 255), 5), ((15, 5, 45), 5)],
            lambda z: (z[..., 2] > 80) & (z[..., 2] > z[..., 1] + 35) & (z[..., 0] < z[..., 2] + 20)),
 'blanc': (H2._degv((0, (255, 255, 255)), (1, (235, 235, 235))), [((0, 0, 0), 6)], lambda z: z.min(-1) > 200),
 'carton': (H2._degv((0, (255, 255, 255)), (1, (245, 245, 240))), [((255, 255, 255), 3), ((95, 60, 35), 2)], lambda z: z.min(-1) > 200),
 'neon': (H2._degv((0, (255, 255, 255)), (1, (255, 225, 250))), [((235, 70, 210), 3)],
          lambda z: (z.min(-1) > 205) | ((z[..., 0] > 200) & (z[..., 2] > 170) & (z[..., 1] < 190))),
 'jaune': (H2._degv((0, (255, 245, 60)), (1, (250, 215, 0))), [((20, 20, 0), 2)], lambda z: (z[..., 0] > 190) & (z[..., 1] > 170) & (z[..., 2] < 100))}
YAK_POLICE = {'blanc': ('gothique', 0.0), 'carton': ('C:/Windows/Fonts/Inkfree.ttf', 0.0), 'neon': ('gothique', 0.0), 'jaune': ('gothique', 0.12)}
# n : [(boîte, lignes, style, sens ('v' en colonne, 1re ligne à droite ; 'h' à plat), dilatation autour des lettres)]
YAK = {   # 5e élément facultatif : 'tout' = boîte entière effacée (fond de fumée ou de ciel, pas de dessin à garder)
 '0861': [((390, 12, 482, 385), ['Pas de quartier'], 'rouge', 'v'), ((38, 12, 188, 480), ['Venez, si vous', 'voulez mourir !!'], 'rouge', 'v')],
 '0862': [((342, 32, 498, 428), ['Je suis le 4e chef', 'du clan Tojo,'], 'rouge', 'v'), ((78, 82, 198, 480), ['Kazuma Kiryu !!'], 'rouge', 'v')],
 '0863': [((365, 48, 478, 395), ['Pas de chance'], 'rouge', 'v'), ((240, 132, 345, 438), ['pour vous !'], 'rouge', 'v')],
 '0864': [((36, 52, 220, 358), ['Quoi', '?'], 'rouge', 'h')],
 '0865': [((5, 12, 498, 128), ['Justement, je voulais', 'en frapper une'], 'rouge', 'h', 'tout'),
          ((12, 315, 498, 478), ['Une balle', 'bien vicieuse !'], 'rouge', 'h')],
 '0866': [((322, 22, 448, 508), ['La ferme !'], 'rouge', 'v')],
 '0867': [((45, 132, 485, 186), ['Clan Tojo, famille Dojima – sous-chef adjoint'], 'rouge', 'h', 'tout'), ((45, 188, 485, 322), ['Kazuma Kiryu'], 'rouge', 'h', 'tout')],
 '0868': [((12, 322, 508, 488), ['Sérieux, et même', '« ultra-sérieux » !'], 'violet', 'h')],
 '0869': [((282, 12, 488, 358), ['Décidément,', "t'es balèze,"], 'violet', 'v'), ((42, 92, 148, 428), ['toi !!'], 'violet', 'v')],
 '0870': [((292, 18, 488, 478), ["J'aime juste", 'les gens francs'], 'violet', 'v')],
 '0871': [((302, 18, 498, 468), ['Trop tendre ~', 'Kiryu-chan'], 'violet', 'v'), ((32, 132, 148, 498), ['Bien trop mou !'], 'violet', 'v')],
 '0873': [((382, 22, 488, 338), ['On rigole', 'là, non !'], 'violet', 'v'), ((62, 22, 238, 498), ['Rigole,', 'crétin !!'], 'violet', 'v')],
 '0874': [((10, 128, 502, 184), ['Clan Tojo, famille Shimano – chef de la famille Majima'], 'rouge', 'h', 'tout'), ((12, 186, 500, 326), ['Goro Majima'], 'rouge', 'h', 'tout')],
 '0859': [((15, 290, 512, 490), ['Ambivalente,', 'voilà ce que je suis'], 'blanc', 'h')],
 '0860': [((15, 290, 512, 490), ['Mes émotions', 'éclatent en roses'], 'blanc', 'h')]}

def _yak_bloc(lignes, style, sens, t=90):
    remp, traits, _ = YAK_STYLE[style]
    pol, it = YAK_POLICE.get(style, ('serif_gi', 0.12))
    ex = None if style in ('carton', 'neon', 'jaune') else (3, 4, (0, 0, 0))
    cs = [H2._relief(l, t, remp, traits, extru=ex, it=it, police=pol) for l in lignes]
    if style == 'neon': cs = [F.lueur(c.crop(c.getbbox()), (230, 50, 200), 7, 1.2, 1) for c in cs]
    cs = [c.crop(c.getbbox()) for c in cs]
    if sens == 'v':
        cs = [c.rotate(-90, Image.BICUBIC, expand=True) for c in cs]; g = 4
        W_ = sum(c.width for c in cs) + g * (len(cs) - 1); H_ = max(c.height for c in cs); b = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); x = W_
        for c in cs: x -= c.width; b.alpha_composite(c, (x, 0)); x -= g
    else:
        g = 2; W_ = max(c.width for c in cs); H_ = sum(c.height for c in cs) + g * (len(cs) - 1); b = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); y = 0
        for c in cs: b.alpha_composite(c, ((W_ - c.width) // 2, y)); y += c.height + g
    return b

def tampons_yakuza_321():
    """(17/12, 3.21) Tampons Yakuza Kiwami (Kiryu en rouge, Majima en violet) et Project ONSOKU (blanc sur bandes noires) :
    lettres d'origine repérées par leur couleur, dilatées pour prendre liseré blanc et ombre (les vestes blanches des photos restent),
    effacées par LaMa ; réplique française dans le même style (dégradé, liseré blanc, ombre), en colonne là où l'original l'est.
    Calligraphies du décor (rouleau du 0862) et rire « ヒ〜ッヒッヒッヒ ! » (0872, onomatopée) gardés."""
    for n, blocs in YAK.items():
        a = lire_in(CS % n); al = a[..., 3].copy(); mk = np.zeros(a.shape[:2], np.uint8)
        for (x0, y0, x1, y1), _l, style, _s, *mode in blocs:
            if mode: mk[y0:y1, x0:x1] = 1; continue
            # lettres repérées sur toute l'image (elles débordent des boîtes) ; on garde les pièces qui touchent la boîte
            z = a[..., :3].astype(int); c = YAK_STYLE[style][2](z) & (al > 100)
            c = cv2.morphologyEx(c.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
            if style != 'blanc':   # lettres en dégradé (bas sombre) : forme entière = masque couleur refermé et rempli
                c = cv2.morphologyEx(c, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)); c = ndi.binary_fill_holes(c).astype(np.uint8)
            nb, lab = cv2.connectedComponents(c); ids = np.unique(lab[y0:y1, x0:x1]); ids = ids[ids > 0]
            let = np.isin(lab, ids).astype(np.uint8)
            if style != 'blanc':   # liseré blanc des points et virgules un peu à l'écart des lettres
                let |= ((z.min(-1) > 190) & (cv2.dilate(let, np.ones((25, 25), np.uint8)) > 0)).astype(np.uint8)
            mk |= cv2.dilate(let, np.ones((13, 13), np.uint8))
        g = np.repeat(al[..., None], 3, -1).astype(np.uint8); F.lama_ia(a, mk); F.lama_ia(g, mk); a[..., 3] = np.where(mk > 0, g[..., 0], al)
        if n not in ('0867', '0874', '0859', '0860'):   # photo encadrée : sous le masque, alpha net (ombres du texte hors cadre ôtées)
            a[..., 3] = np.where(mk > 0, np.where(a[..., 3] > 200, 255, 0), a[..., 3]).astype(np.uint8)
            op = (a[..., 3] > 200).astype(np.uint8); nb, lab, st, _ = cv2.connectedComponentsWithStats(op)
            cadre = cv2.dilate((lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8), np.ones((7, 7), np.uint8))
            a[cadre == 0, 3] = 0   # hors du cadre : ombres et ponctuation du texte d'origine
        img = Image.fromarray(a)
        for (x0, y0, x1, y1), l, style, sens, *_m in blocs:
            b = _yak_bloc(l, style, sens)
            if n == '0866': b = F.lueur(b, (255, 40, 20), 10, 1.6, 2)
            G._poser(img, b, x0, y0, x1, y1, 3.0)
        yield CS % n, img

ECLATS = {   # éclats blancs à phrases « chuuni » (le rire 0880 « フーハハハ!! » est gardé, onomatopée)
 '0875': ['Ku ku ku…', 'Toi que les ténèbres', 'ont teinté…'], '0876': ['Il est des vérités', 'que seuls voient ceux qui', 'ont renoncé à la lumière…'],
 '0877': ['Dos à la lumière,', "je fais de l'ombre", 'mon amie…'], '0878': ["J'ai choisi l'étoile", 'qui brille au cœur', 'des ténèbres…'],
 '0879': ["Plutôt l'amère vérité", "de l'enfer que les doux", 'mensonges du ciel…'], '0881': ['Bien…', 'savourons donc le', 'divertissement final'],
 '0882': ["C'est parce que je suis", 'tombée que je vois', 'ce monde-là…']}

def tampons_eclats_321():
    """(17/12, 3.21) Éclats blancs hérissés à phrase noire au centre : lettres sombres de l'ellipse centrale effacées (inpaint, le centre
    est un dégradé doux), phrase française noire en gothique du jeu sur deux lignes."""
    for n, l in ECLATS.items():
        a = lire_in(CS % n); al = a[..., 3].copy(); z = a[..., :3].astype(int)
        el = np.zeros(al.shape, np.uint8); cv2.ellipse(el, (256, 255), (185, 78), 0, 0, 360, 1, -1)
        sombre = ((z.max(-1) < 170) & (al > 100)).astype(np.uint8); nb, lab = cv2.connectedComponents(sombre)
        dehors = np.unique(lab[(el == 0) & (sombre > 0)])   # pièces reliées aux pointes de l'éclat
        t = (np.isin(lab, np.setdiff1d(np.arange(1, nb), dehors))).astype(np.uint8)
        mk = cv2.dilate(t, np.ones((5, 5), np.uint8)) & el & (1 - np.isin(lab, dehors).astype(np.uint8))
        a[mk > 0, :3] = 255; a[..., 3] = al
        img = Image.fromarray(a); NOIR_ = [(0, (15, 15, 15)), (1, (15, 15, 15))]
        cs = [F.texte_couches(x, 'gothique', 60, [], NOIR_, 0.0) for x in l]; cs = [c.crop(c.getbbox()) for c in cs]
        W_ = max(c.width for c in cs); pas = max(c.height for c in cs) + 8; b = Image.new('RGBA', (W_, pas * len(cs)), (0, 0, 0, 0))
        for j, c in enumerate(cs): b.alpha_composite(c, ((W_ - c.width) // 2, j * pas + (pas - c.height) // 2))
        G._poser(img, b, 112, 190, 400, 322, 1.5); yield CS % n, img

CHUNI = {'0883': ['Le trac, ça fait', 'grandir'], '0884': ['Il est temps', "d'aller au sommet"], '0885': ['Un jeu de rythme', "qui fend l'espace"],
         '0886': ['Tu continues ?'], '0887': ['Je prends un nouveau', 'départ chaque jour'], '0888': ['Arc-en-ciel', 'depuis ma naissance'],
         '0889': ['Je vais tout', 'casser, hein'], '0890': ['Pour CHUNITHM,', 'je ferais tout']}

def tampons_chuni_321():
    """(17/12, 3.21) Bandeaux jaunes « チュウニズムニュース!! » (collab CHUNITHM, petit titre de la rubrique gardé) : même cadre, phrase
    différente : fond sous le texte repris des autres tampons du groupe (T3._fond_commun, comme tampons_toho_300), phrase française
    bleu nuit à liseré blanc et ombre, en gothique du jeu."""
    A = {n: lire_in(CS % n) for n in CHUNI}; U = np.zeros(A['0883'].shape[:2], bool)
    for n in A:   # texte = pixels qui diffèrent de tous les autres tampons du groupe
        t = np.ones_like(U)
        for m in A:
            if m != n: t &= np.abs(A[n].astype(int) - A[m].astype(int)).max(-1) > 20
        U |= t
    U = ndi.binary_fill_holes(cv2.morphologyEx(U.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))).astype(np.uint8)
    U = cv2.dilate(U, np.ones((7, 7), np.uint8)); bx = np.zeros_like(U); bx[192:306, 62:456] = 1
    z0 = A['0883'][..., :3].astype(int); vert = (z0[..., 1] > z0[..., 0] + 40) & (z0[..., 1] > z0[..., 2] + 20); vert[:, :380] = False
    bx[cv2.dilate(vert.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = 0   # losange vert gardé
    U &= bx; propre = A['0883'].copy(); al = propre[..., 3].copy(); F.lama_ia(propre, U); propre[..., 3] = al
    R = {n: (np.where(U[..., None] > 0, propre, A[n]), U) for n in A}
    NUIT = H2._degv((0, (25, 40, 105)), (1, (10, 20, 70)))
    for n, l in CHUNI.items():
        a, m = R[n]; img = Image.fromarray(a)
        cs = [H2._relief(x, 90, NUIT, [((255, 255, 255), 7)], extru=(3, 4, (15, 15, 50)), it=0.0, police='gothique') for x in l]
        cs = [c.crop(c.getbbox()) for c in cs]; W_ = max(c.width for c in cs); pas = max(c.height for c in cs) - 4
        b = Image.new('RGBA', (W_, pas * len(cs) + 8), (0, 0, 0, 0))
        for j, c in enumerate(cs): b.alpha_composite(c, ((W_ - c.width) // 2, j * pas))
        G._poser(img, b, 78, 198, 430, 304, 2.0); yield CS % n, img

TEINTE = {'bleu': lambda z: (z[..., 2] > z[..., 0] + 60) & (z[..., 2] > 150), 'vert': lambda z: (z[..., 1] > z[..., 0] + 40) & (z[..., 1] > z[..., 2] + 40),
          'orange': lambda z: (z[..., 0] > 200) & (z[..., 1] > 110) & (z[..., 2] < 110), 'rouge': lambda z: (z[..., 0] > 190) & (z[..., 1] < 130) & (z[..., 2] < 150)}
MAIMAI = {   # n : (tampon jumeau, boîte, lignes, remplissage haut, bas, contour, teinte du texte d'origine)
 '0851': ('0852', (8, 245, 504, 475), ['Trop bien !', 'On joue', 'à maimai !'], (130, 205, 255), (30, 120, 230), (20, 70, 170), 'bleu'),
 '0854': ('0853', (12, 248, 500, 448), ['Mon rythme', "n'est pas nul !"], (160, 245, 90), (40, 175, 30), (20, 120, 20), 'vert'),
 '0855': ('0856', (6, 284, 506, 392), ["Let's Gyudon Death !!"], (255, 225, 60), (255, 140, 0), (190, 80, 0), 'orange'),
 '0856': ('0855', (8, 225, 504, 492), ['Bienvenue', 'chez Ojama Gyudon', 'de Shama !'], (255, 225, 60), (255, 140, 0), (190, 80, 0), 'orange'),
 '0857': ('0858', (15, 25, 500, 235), ['Jeux de rythme :', 'numéro un !'], (255, 125, 145), (230, 30, 60), (170, 10, 40), 'rouge'),
 '0858': ('0857', (25, 8, 495, 250), ['Novice ou vétéran,', "on s'en fiche !"], (255, 125, 145), (230, 30, 60), (170, 10, 40), 'rouge')}

def tampons_maimai_321():
    """(17/12, 3.21) Tampons maimai DX (Derakkuma, Shama & Milk…) : chaque tampon a un jumeau au même dessin ; la forme du texte =
    pixels qui diffèrent du jumeau (refermés, remplis), effacée par LaMa ; phrase française dans le style pop d'origine : remplissage
    dégradé, épais liseré blanc, contour de la couleur, relief. « welcome to maimai!! » (anglais) et « らいらら〜いむ! » (cri) gardés."""
    for n, (j, (x0, y0, x1, y1), l, h, b_, c, te) in MAIMAI.items():
        a = lire_in(CS % n); o = lire_in(CS % j); al = a[..., 3].copy()
        d = np.abs(a.astype(int) - o.astype(int)).max(-1) > 25
        if te != 'rouge': d |= TEINTE[te](a[..., :3].astype(int))   # rouge : l'arc-en-ciel derrière a la même teinte
        d = d.astype(np.uint8); bx = np.zeros_like(d); bx[y0:y1, x0:x1] = 1; d &= bx
        if te != 'rouge': d = ndi.binary_fill_holes(cv2.morphologyEx(d, cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8))).astype(np.uint8)
        mk = cv2.dilate(d, np.ones((21, 21) if te != 'rouge' else (9, 9), np.uint8)) & bx
        g = np.repeat(al[..., None], 3, -1).astype(np.uint8); F.lama_ia(a, mk); F.lama_ia(g, mk); a[..., 3] = np.where(mk > 0, g[..., 0], al)
        img = Image.fromarray(a); rem = H2._degv((0, h), (1, b_))
        cs = [H2._relief(x, 70, rem, [((255, 255, 255), 5), (c, 5)], extru=(4, 6, tuple(int(v * 0.6) for v in c)), it=0.0, police='gothique') for x in l]
        cs = [cc.crop(cc.getbbox()) for cc in cs]; W_ = max(cc.width for cc in cs); pas = max(cc.height for cc in cs) - 8
        blk = Image.new('RGBA', (W_, pas * len(cs) + 10), (0, 0, 0, 0))
        for k, cc in enumerate(cs): blk.alpha_composite(cc, ((W_ - cc.width) // 2, k * pas))
        G._poser(img, blk, x0, y0, x1, y1, 2.0); yield CS % n, img

MIKU = {'0921': (['Salut !'], (240, 40, 160)), '0922': (['Viens !'], (160, 80, 200)), '0923': (['Ouais !'], (240, 0, 80)),
        '0924': (['Tout triste…'], (0, 80, 200)), '0925': (['À plus !'], (240, 0, 40)), '0926': (['Génial !'], (240, 0, 40))}

def tampons_miku_321():
    """(17/12, 3.21) Tampons Hatsune Miku (Project ONSOKU) : mot écrit en colonne à droite, lettres de couleur à épais liseré blanc et
    halo de la couleur. Lettres repérées par leur couleur (pièces de la moitié droite), refermées et remplies, effacées avec liseré et
    halo par LaMa ; mot français en colonne (lu de haut en bas), même style, posé sur l'emprise d'origine. Miku et le décor gardés."""
    for n, (l, col) in MIKU.items():
        a = lire_in(CS % n); al = a[..., 3].copy(); z = a[..., :3].astype(int)
        c = (np.abs(z - np.array(col)).max(-1) < 60) & (al > 150)
        c = cv2.morphologyEx(c.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        nb, lab, st, cen = cv2.connectedComponentsWithStats(c)
        garde = [k for k in range(1, nb) if cen[k][0] > 320 and st[k, 4] > 60]
        t = np.isin(lab, garde).astype(np.uint8); t = ndi.binary_fill_holes(cv2.morphologyEx(t, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))).astype(np.uint8)
        ys, xs = np.where(t); pose = (xs.min() - 6, ys.min() - 6, xs.max() + 6, ys.max() + 6)
        mk = cv2.dilate(t, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
        g = np.repeat(al[..., None], 3, -1).astype(np.uint8); F.lama_ia(a, mk); F.lama_ia(g, mk); a[..., 3] = np.where(mk > 0, g[..., 0], al)
        img = Image.fromarray(a); clair = tuple(min(255, v + 70) for v in col)
        b = H2._relief(l[0], 90, H2._degv((0, clair), (1, col)), [((255, 255, 255), 8), (col, 3)], extru=None, it=0.0, police='gothique')
        b = F.lueur(b.crop(b.getbbox()), col, 6, 0.8, 1).rotate(-90, Image.BICUBIC, expand=True)
        G._poser(img, b, *pose, 3.0); yield CS % n, img

DIVERS = {   # HTGP (néon blanc-rose, invitation jaune) et pancartes en carton (écriture blanche) ; logos HTGP et « 3rd » gardés
 '0901': [((50, 182, 476, 296), ['Contre-la-montre :', 'n°1 national (selon moi)'], 'carton', 'h')],
 '0902': [((50, 182, 476, 296), ['Combat en ligne :', 'n°1 national (selon moi)'], 'carton', 'h')],
 '0903': [((210, 38, 272, 456), ['Invaincu en salle'], 'carton', 'v'), ((168, 328, 216, 432), ['(selon moi)'], 'carton', 'v')],
 '0904': [((125, 185, 375, 318), ['DAC', 'je débute !'], 'carton', 'h')],
 '0927': [((218, 140, 292, 402), ['Mets-y ton âme !'], 'neon', 'v')],
 '0928': [((78, 220, 447, 292), ['Tu nous rejoins ?'], 'neon', 'h')],
 '0929': [((108, 200, 387, 308), ["Invitation d'équipe", 'reçue !'], 'jaune', 'h')],
 '0930': [((98, 210, 414, 302), ["L'équipe, c'est", 'la famille'], 'neon', 'h')]}

def tampons_divers_321():
    """(17/12, 3.21) Tampons HTGP (Hot-Version Team Grand Prix 2) et pancartes « FRAGILE » du tournoi 3rd : lettres repérées par leur
    couleur dans la boîte (pièces entières), effacées par LaMa avec leur liseré ; français dans le même style (néon blanc à halo rose,
    jaune sur panneau noir, écriture à la main blanche). Logos gardés."""
    for n, blocs in DIVERS.items():
        a = lire_in(CS % n); al = a[..., 3].copy(); mk = np.zeros(a.shape[:2], np.uint8); z = a[..., :3].astype(int)
        for (x0, y0, x1, y1), _l, style, _s in blocs:
            c = (YAK_STYLE[style][2](z) & (al > 100)).astype(np.uint8); bx = np.zeros_like(c); bx[y0:y1, x0:x1] = 1
            mk |= cv2.dilate(c & bx, np.ones((17, 17) if style == 'neon' else (9, 9), np.uint8)) & cv2.dilate(bx, np.ones((15, 15), np.uint8))
        g = np.repeat(al[..., None], 3, -1).astype(np.uint8); F.lama_ia(a, mk); F.lama_ia(g, mk); a[..., 3] = np.where(mk > 0, g[..., 0], al)
        img = Image.fromarray(a)
        for (x0, y0, x1, y1), l, style, sens in blocs: G._poser(img, _yak_bloc(l, style, sens), x0, y0, x1, y1, 3.0)
        yield CS % n, img

IMPACT = 'C:/Windows/Fonts/impact.ttf'
def _teinte(h0, h1, smin=110):
    """Pixels de teinte comprise entre h0 et h1 (degrés, 0-360 ; h0 > h1 = passage par 0), assez saturés, toute luminosité."""
    def f(z):
        hsv = cv2.cvtColor(np.clip(z, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV); h = hsv[..., 0].astype(int) * 2
        ok = (h >= h0) & (h <= h1) if h0 <= h1 else (h >= h0) | (h <= h1)
        return ok & (hsv[..., 1] > smin) & (hsv[..., 2] > 60)
    return f
CUISINE = {   # n : (teinte des lettres d'origine, remplissage haut, bas, liseré sombre, [(boîte, mot)])
 '0905': (_teinte(345, 12, 150), (255, 80, 60), (160, 0, 0), (60, 0, 0), [((30, 40, 300, 192), 'UTSUNOMIYA'), ((190, 275, 492, 486), 'GYOZA')]),
 '0906': (_teinte(300, 345, 90), (255, 170, 225), (230, 40, 140), (110, 0, 60), [((50, 40, 372, 180), 'ODAWARA'), ((45, 322, 472, 470), 'KAMABOKO')]),
 '0907': (_teinte(0, 35, 150), (255, 180, 50), (225, 45, 0), (90, 10, 0), [((32, 38, 248, 198), 'OSAKA'), ((80, 290, 506, 458), 'TAKOYAKI')]),
 '0908': (_teinte(45, 90, 120), (235, 255, 70), (140, 200, 0), (40, 70, 0), [((28, 36, 244, 186), 'HAKATA'), ((140, 300, 508, 486), 'MENTAIKO')]),
 '0909': (_teinte(5, 45, 150), (255, 210, 70), (230, 60, 0), (90, 15, 0), [((48, 30, 272, 172), 'SENDAI'), ((100, 322, 508, 520), 'GYUTAN')]),
 '0910': (lambda z: _teinte(240, 335, 45)(z) | _teinte(35, 70, 120)(z) | ((z.max(-1) < 70) & (z[..., 2] > z[..., 1] + 15)), (225, 150, 255), (120, 30, 190), (50, 0, 80), [((8, 24, 306, 168), 'NAGOYA'), ((136, 262, 518, 512), 'TOAST OGURA')])}

def tampons_cuisine_321():
    """(17/12, 3.21) Tampons « spécialités » japonais (villes du Japon) : écrits en lettres latines dans le style des tampons
    internationaux de la même série, déjà en anglais chez Sega (« MALAYSIA / NASI GORENG ») : capitales grasses penchées, dégradé
    de la couleur d'origine, liserés blanc et sombre. Lettres d'origine repérées par leur couleur dans chaque boîte, effacées par LaMa."""
    for n, (cond, h, b_, sombre, blocs) in CUISINE.items():
        a = lire_in(CS % n); al = a[..., 3].copy(); z = a[..., :3].astype(int); mk = np.zeros(al.shape, np.uint8)
        for (x0, y0, x1, y1), _m in blocs:
            c = np.zeros(al.shape, np.uint8); c[y0:y1, x0:x1] = cond(z[y0:y1, x0:x1]) & (al[y0:y1, x0:x1] > 100)
            c = cv2.morphologyEx(c, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
            c = cv2.morphologyEx(c, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
            mk |= cv2.dilate(c, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)))
        g = np.repeat(al[..., None], 3, -1).astype(np.uint8); F.lama_ia(a, mk); F.lama_ia(g, mk); a[..., 3] = np.where(mk > 0, g[..., 0], al)
        img = Image.fromarray(a)
        for (x0, y0, x1, y1), mot in blocs:
            t = H2._relief(mot, 100, H2._degv((0, h), (1, b_)), [((255, 255, 255), 5), (sombre, 4)], extru=(3, 4, (0, 0, 0)), it=0.18, police=IMPACT)
            t = t.crop(t.getbbox()).rotate(4, Image.BICUBIC, expand=True); G._poser(img, t, x0, y0, x1, y1, 3.0)
        yield CS % n, img

DSM = 'Common__DriverSupportMission__'
MSTYLE = {   # remplissage, liserés, relief, italique, police
 'titre': (H2._degv((0, (255, 255, 255)), (1, (225, 225, 230))), [((0, 0, 0), 7)], (3, 4, (0, 0, 0)), 0.15, 'gothique'),
 'bleu': (H2._degv((0, (120, 200, 255)), (1, (20, 100, 235))), [((255, 255, 255), 5), ((10, 30, 90), 2)], None, 0.12, 'gothique'),
 'carte': (H2._degv((0, (255, 255, 255)), (1, (235, 235, 235))), [((0, 0, 0), 4)], None, 0.18, 'gothique'),
 'note': (H2._degv((0, (255, 255, 255)), (1, (245, 245, 245))), [((40, 20, 10), 3)], None, 0.0, 'gothique'),
 'orange': (H2._degv((0, (255, 255, 255)), (1, (255, 240, 220))), [((210, 60, 0), 5)], None, 0.12, 'gothique'),
 'badge': (H2._degv((0, (20, 20, 20)), (1, (20, 20, 20))), [], None, 0.0, 'gothique')}

def _mbloc(lignes, style, t=90):
    remp, traits, ex, it, pol = MSTYLE[style]
    cs = [H2._relief(l, t, remp, traits, extru=ex, it=it, police=pol) for l in lignes]; cs = [c.crop(c.getbbox()) for c in cs]
    W_ = max(c.width for c in cs); pas = max(c.height for c in cs) - 4; b = Image.new('RGBA', (W_, pas * len(cs) + 6), (0, 0, 0, 0))
    for k, c in enumerate(cs): b.alpha_composite(c, (0, k * pas))   # aligné à gauche comme les titres d'origine
    return b

def _mission(f, blocs):
    """blocs : (boîte effacée, lignes, style[, boîte de pose]) ; effacement LaMa des boîtes (couleur et alpha), texte posé à gauche."""
    a = lire_in(f); H, W = a.shape[:2]; z = a[..., :3].astype(int); blanc = (z.min(-1) > 205) & (a[..., 3] > 150); o = a.copy()
    blocs = [(bl[0], bl[1], 'titre', 14) + tuple(bl[3:]) if bl[2] == 'titre+' else bl for bl in blocs]   # titre+ : marge d'effacement élargie
    blocs = [bl if bl[2] != 'titre' or len(bl) < 4 or not isinstance(bl[3], int) else (bl[0], bl[1], 'titre') + tuple(bl[4:]) + (('m', bl[3]),) for bl in blocs]
    cases = []
    for bl in blocs:   # titres : boîte recalée sur les lettres blanches proches (peu vers le bas : vignettes en dessous)
        x0, y0, x1, y1 = bl[0]
        if bl[2] == 'carte': cases.append(bl[0]); continue
        X0, Y0, X1, Y1 = max(0, x0 - 16), max(0, y0 - 16), min(W, x1 + 4), min(H, y1 + 10)
        m = blanc[Y0:Y1, X0:X1]; ys = np.where(m.sum(1) >= 4)[0]; xs = np.where(m.sum(0) >= 4)[0]
        e_ = 9 + (bl[-1][1] if isinstance(bl[-1], tuple) and bl[-1][:1] == ('m',) else 0)
        if bl[2] == 'badge': cases.append(bl[0]); continue
        if len(ys) and len(xs): cases.append((max(0, X0 + xs.min() - e_), max(0, Y0 + ys.min() - e_), min(W, X0 + xs.max() + e_ + 1), min(H, Y0 + ys.max() + e_ + 1)))
        else: cases.append(bl[0])
    blocs = [bl[:-1] if isinstance(bl[-1], tuple) and bl[-1][:1] == ('m',) else bl for bl in blocs]
    mk = np.zeros((H, W), np.uint8)   # lettres seules (blanches + cerne sombre, fermées et remplies) dans chaque boîte, pas le rectangle
    for c, bl in zip(cases, blocs):
        if bl[2] in ('carte', 'badge'): continue
        x0, y0, x1, y1 = c; zz = a[y0:y1, x0:x1].astype(int); bl_ = (zz[..., :3].min(-1) > 200) & (zz[..., 3] > 120)
        if bl[2] == 'note': m = cv2.dilate(bl_.astype(np.uint8), np.ones((5, 5), np.uint8))
        else:
            sombre = (zz[..., :3].max(-1) < 70) & (zz[..., 3] > 120) if bl[2] != 'bleu' else (zz[..., 2] - zz[..., 0] > 60)
            m = cv2.morphologyEx((bl_ | sombre).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
            n_, lab = cv2.connectedComponents(m); garde = set(np.unique(lab[bl_])) - {0}
            m = np.isin(lab, list(garde)).astype(np.uint8)
            ff = np.pad(m, 1).copy(); cv2.floodFill(ff, None, (0, 0), 2); m = (ff[1:-1, 1:-1] != 2).astype(np.uint8)
            m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45)) if bl[2] == 'titre' else np.ones((13, 13), np.uint8))
        mk[y0:y1, x0:x1] |= m
    a = _lama_masque(a, mk)
    for c, bl in zip(cases, blocs):   # badges de couleur pleine (高速 / テクニカル) : badge rendu tel quel, lettres noires bouchées par la couleur
        if bl[2] != 'badge': continue
        x0, y0, x1, y1 = c; zz = o[y0:y1, x0:x1, :3].astype(int)
        cm = ((zz.max(-1) - zz.min(-1)) > 120) & (zz.max(-1) > 180)
        n_, lab, st_, _ = cv2.connectedComponentsWithStats(cm.astype(np.uint8)); r = (lab == 1 + np.argmax(st_[1:, 4])).astype(np.uint8)
        ff = np.pad(r, 1).copy(); cv2.floodFill(ff, None, (0, 0), 2); r = cv2.dilate((ff[1:-1, 1:-1] != 2).astype(np.uint8), np.ones((5, 5), np.uint8))
        sub = a[y0:y1, x0:x1]; sub[r > 0] = o[y0:y1, x0:x1][r > 0]
        px0, py0, px1, py1 = bl[3]; g = np.zeros_like(r); g[max(0, py0 - y0 - 3):py1 - y0 + 3, :] = 1
        plein = cv2.erode((ff[1:-1, 1:-1] != 2).astype(np.uint8), np.ones((7, 7), np.uint8))   # intérieur du badge, sans le bord arrondi
        coul = np.median(zz[cm & (lab == 1 + np.argmax(st_[1:, 4]))], 0)
        sub[(plein > 0) & (g > 0), :3] = coul.astype(np.uint8)
    for c, bl in zip(cases, blocs):   # étiquettes de vignette : seules les lettres (blanches cernées de noir), la bande reste
        if bl[2] == 'carte': a = eff_glyphes(a, c, lambda zz: (zz.min(-1) > 185) | (zz.max(-1) < 55), 5)
    img = Image.fromarray(a)
    for bl, case in zip(blocs, cases):
        (x0, y0, x1, y1), l, st = case, bl[1], bl[2]
        if len(bl) > 3: x0, y0, x1, y1 = bl[3]
        b = _mbloc(l, st); k = min((x1 - x0) / b.width, (y1 - y0) / b.height, 1.5)
        if st == 'titre':   # halo noir diffus des titres d'origine (cache aussi le fond retouché)
            g_ = F.lueur(b, (0, 0, 0), 9, 1.4, 4); x0 -= int((g_.width - b.width) * k / 2); b = g_
        b = b.resize((max(1, int(b.width * k)), max(1, int(b.height * k))), Image.LANCZOS)
        img.alpha_composite(b, ((x0 + x1 - b.width) // 2 if st == 'badge' else x0, (y0 + y1 - b.height) // 2))
    return img

CHAP = {1: 'La veille', 2: 'Défi', 3: 'Choc'}

def missions_cibles_321():
    """(17/12, 3.21) Missions de soutien aux pilotes (走り屋応援ミッション), panneaux d'objectif : titre blanc à contour noir, sous-titre
    bleu, étiquettes des vignettes de menu ; textes effacés par boîtes (LaMa), français dans le même style. « Single Time Trial »,
    « Online PvP », « FULL TUNE CAR TICKET », « THEORY », « ONLINE » gardés (déjà en anglais)."""
    T = DSM + 'Target__T_DriverSupportMission_Target_%02d.png'
    T = [x for x in os.listdir(os.path.join(ICI, 'in')) if 'DriverSupportMission_Target_01' in x][0].replace('01.png', '%02d.png')
    for k in (1, 2, 3):
        yield T % k, _mission(T % k, [((108, 18, 722, 82), ['« Chapitre %d : %s » : finis l\'épisode 5 !' % (k, CHAP[k])], 'titre'),
                                      ((86, 138, 418, 208), ['Chaque histoire finie rend', 'ta voiture plus rapide !'], 'bleu'),
                                      ((424, 172, 636, 226), ['Chapitre %d  %s' % (k, CHAP[k])], 'carte', (440, 196, 628, 226))])
    yield T % 4, _mission(T % 4, [((108, 12, 622, 128), ['Roule sur 3 tracés en', 'contre-la-montre !'], 'titre'),
                                  ((390, 166, 610, 226), ['Contre-la-montre'], 'carte', (404, 186, 596, 222))])
    yield T % 5, _mission(T % 5, [((110, 12, 478, 72), ['Joue un combat'], 'titre'), ((110, 72, 428, 132), ['en ligne !'], 'titre', (112, 80, 420, 120)),
                                  ((410, 172, 642, 224), ['Combat en ligne'], 'carte', (424, 176, 630, 220))])
    yield T % 6, _mission(T % 6, [((118, 12, 724, 64), ["Utilise un ticket d'achat FULL Tune !"], 'titre'),
                                  ((200, 64, 718, 90), ['※ Validé d\'office si tes 3 emplacements de voiture sont déjà en FULL Tune'], 'note'),
                                  ((282, 212, 596, 252), ['Réunis Vitesse et Technique !'], 'orange'),
                                  ((410, 84, 480, 132), ['Vitesse'], 'badge', (424, 95, 466, 110)), ((604, 84, 676, 132), ['Technique'], 'badge', (617, 96, 658, 108))])
    yield T % 7, _mission(T % 7, [((108, 15, 632, 78), ['En combat à 4 de la Théorie,'], 'titre'),
                                  ((100, 78, 398, 196), ['finis', '« 2e ou mieux »', '5 fois !'], 'titre', (100, 68, 400, 208)),
                                  ((404, 134, 524, 165), ['Théorie'], 'carte', (414, 138, 512, 162)), ((500, 187, 630, 227), ['Combat à 4'], 'carte', (516, 192, 620, 222))])
    yield T % 8, _mission(T % 8, [((118, 12, 532, 128), ['En combat en ligne,', 'atteins Rouge ★ !'], 'titre+'),
                                  ((182, 176, 304, 218), ['Combat en ligne'], 'carte', (190, 182, 298, 212))])

_BL = lambda z: z.min(-1) > 200
_JA = lambda z: (z[..., 0] > 190) & (z[..., 1] > 140) & (z[..., 2] < 130)
STY2 = {   # remplissage, liserés, relief, italique, police, lettres d'origine, dilatation de l'effacement
 'pastille': (H2._degv((0, (255, 255, 255)), (0.45, (255, 255, 235)), (1, (255, 225, 40))), [], None, 0.08, 'gothique', lambda z: _BL(z) | _JA(z), 5),
 'or': (H2._degv((0, (255, 250, 140)), (0.5, (255, 215, 20)), (1, (235, 150, 0))), [((0, 0, 0), 6)], (2, 3, (0, 0, 0)), 0.15, 'gothique', _JA, 9),
 'bande': (H2._degv((0, (255, 240, 120)), (1, (255, 190, 20))), [((40, 15, 0), 3)], None, 0.15, 'gothique', _JA, 5),
 'carte': (H2._degv((0, (255, 255, 255)), (1, (235, 235, 235))), [((0, 0, 0), 4)], None, 0.18, 'gothique', lambda z: (z.min(-1) > 185) | (z.max(-1) < 55), 5),
 'fleche': (H2._degv((0, (255, 255, 255)), (1, (250, 245, 235))), [((95, 40, 0), 9)], (4, 5, (50, 20, 0)), 0.15, 'gothique',
            lambda z: (z.min(-1) > 215) | ((z.max(-1) < 130) & (z[..., 0] >= z[..., 2])), 7),
 'bulle': (H2._degv((0, (20, 20, 20)), (1, (20, 20, 20))), [], None, 0.0, 'gothique', lambda z: z.max(-1) < 90, 3)}

def _glyphes(f, blocs, a=None):
    """blocs : (boîte approchée, lignes, style[, 'g' aligné à gauche]) ; lettres d'origine = pixels de la couleur du style dans la boîte,
    effacées (LaMa) ; le texte français est posé sur leur emprise réelle (pas sur la boîte approchée)."""
    a = lire_in(f) if a is None else a; poses = []
    for bl in blocs:
        (x0, y0, x1, y1), _l, st = bl[:3]; cond, dil = STY2[st][5], STY2[st][6]
        if st == 'fleche':   # liseré brun épais : LaMa sur le rectangle des lettres blanches (+ marge du liseré)
            ys, xs = np.where((a[y0:y1, x0:x1, :3].min(-1) > 215) & (a[y0:y1, x0:x1, 3] > 120))
            r = (x0 + xs.min() - 8, y0 + ys.min() - 8, x0 + xs.max() + 9, y0 + ys.max() + 9)
            a = X._eff2(a, [r], pad=0); poses.append((r[0] + 6, r[1] + 6, r[2] - 6, r[3] - 6)); continue
        if len(bl) > 3 and isinstance(bl[3], tuple):
            a = eff_glyphes(a, (x0, y0, x1, y1), lambda zz, c=cond: c(zz), dil); poses.append(bl[3]); continue
        z = a[y0:y1, x0:x1, :3].astype(int); m = cond(z) & (a[y0:y1, x0:x1, 3] > 120)
        m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        ys, xs = np.where(m); poses.append((x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1) if len(xs) else bl[0])
        a = eff_glyphes(a, (x0, y0, x1, y1), lambda zz, c=cond: c(zz), dil)
    img = Image.fromarray(a)
    for bl, (px0, py0, px1, py1) in zip(blocs, poses):
        l, st = bl[1], bl[2]; remp, traits, ex, it, pol = STY2[st][:5]
        cs = [H2._relief(x, 90, remp, traits, extru=ex, it=it, police=pol) for x in l]; cs = [c.crop(c.getbbox()) for c in cs]
        W_ = max(c.width for c in cs); pas = max(c.height for c in cs) - 4; b = Image.new('RGBA', (W_, pas * len(cs) + 6), (0, 0, 0, 0))
        g_ = len(bl) > 3 and not (len(bl) > 4 and bl[4] == 'c')   # aligné à gauche (pose imposée ou 'g'), 'c' : centré
        for k, c in enumerate(cs): b.alpha_composite(c, (0 if g_ else (W_ - c.width) // 2, k * pas))
        mg = 0 if (g_ and isinstance(bl[3], tuple)) else 4; k_ = min((px1 - px0 + 2 * mg) / b.width, (py1 - py0 + 2 * mg) / b.height, 2.0)
        b = b.resize((max(1, int(b.width * k_)), max(1, int(b.height * k_))), Image.LANCZOS)
        x = px0 - mg if g_ else (px0 + px1 - b.width) // 2
        img.alpha_composite(b, (x, (py0 + py1 - b.height) // 2))
    return img

def missions_recompenses_321():
    """(17/12, 3.21) Missions de soutien : fiches de récompense (grandes et petites) et bandeaux « mission suivante » : en-tête blanc sur
    pastille noire, quantité dorée (« 枚 » -> unité), nom doré entre « », phrase jaune sur bande sombre, flèche blanche à liseré brun,
    étiquettes des vignettes de menu. Lettres effacées une à une (la pastille, la bande, la vignette restent). Mots du jeu : Jetons avatar,
    Jetons déco, Porte-clés, Tampon de chat, Compteur, Couleur spéciale, Perso. voiture / Perso. pilote (validés en versions précédentes)."""
    def trouve(m): return [x for x in os.listdir(os.path.join(ICI, 'in')) if x.endswith(m)][0]
    EQ = "À équiper via la personnalisation !"
    H_ = (238, 34, 388, 72); B_ = (60, 278, 440, 314); BC = (60, 278, 300, 314); C_ = (314, 274, 436, 304)
    R = {
     'Reward_01.png': [(H_, ['Jetons avatar'], 'pastille'), ((350, 92, 412, 148), ['jetons'], 'or', (354, 104, 470, 144)),
                       (B_, ['Tente le gacha à la boutique avatar !'], 'bande')],
     'Reward_02.png': [(H_, ['Jetons déco'], 'pastille'), ((350, 92, 412, 148), ['jetons'], 'or', (354, 104, 470, 144)),
                       (B_, ['Personnalise ta voiture à la boutique déco !'], 'bande')],
     'Reward_03.png': [(H_, ['Porte-clés'], 'pastille'), ((198, 134, 458, 192), ['« Momiji (jaune) »'], 'or'),
                       (BC, [EQ], 'bande'), (C_, ['Perso. voiture'], 'carte')],
     'Reward_04.png': [((208, 34, 416, 90), ['Fragments de ticket', "d'achat FULL Tune"], 'pastille'),
                       ((333, 108, 394, 166), ['fragments'], 'or', (338, 118, 470, 162)),
                       (B_, ['10 fragments = une voiture en FULL Tune !'], 'bande')],
     'Reward_06.png': [(H_, ['Tampon de chat'], 'pastille'), ((158, 122, 292, 158), ['Je vous sème !'], 'bulle'),
                       ((188, 178, 422, 228), ['« Je vous sème ! »'], 'or'), (BC, [EQ], 'bande'), (C_, ['Perso. pilote'], 'carte')],
     'Reward_07.png': [(H_, ['Compteur'], 'pastille'), ((232, 92, 458, 142), ['« DAC (orange) »'], 'or'),
                       (BC, [EQ], 'bande'), (C_, ['Perso. voiture'], 'carte')],
     'Reward_08.png': [(H_, ['Couleur spéciale'], 'pastille'), ((248, 88, 480, 136), ['SP Sakura débloqué !'], 'or'),
                       (B_, ['Une déco encore plus unique !'], 'bande')]}
    for m, bl in R.items():
        f = trouve('DriverSupportMission_' + m); yield f, _glyphes(f, bl)

def missions_suite_321():
    """(17/12, 3.21) Missions de soutien : petites fiches de récompense (en-tête, quantité, nom) et bandeaux « mission suivante »
    (phrase blanche à liseré brun sur la flèche jaune, étiquettes des vignettes de menu ; « Avatar Shop », « Car Accessory »… gardés)."""
    def trouve(m): return [x for x in os.listdir(os.path.join(ICI, 'in')) if x.endswith(m)][0]
    EQ = "À équiper via la personnalisation !"
    H_ = (95, 80, 300, 110); HP = (110, 86, 250, 104); HP3 = (130, 86, 290, 104)   # pastilles : celles de 03-08 sont décalées à droite
    S = {
     'Reward_Small_01.png': [(H_, ['Jetons avatar'], 'pastille', HP, 'c'), ((234, 128, 292, 182), ['jetons'], 'or', (238, 140, 335, 176))],
     'Reward_Small_02.png': [(H_, ['Jetons déco'], 'pastille', HP, 'c'), ((234, 128, 292, 182), ['jetons'], 'or', (238, 140, 335, 176))],
     'Reward_Small_03.png': [(H_, ['Porte-clés'], 'pastille', HP3, 'c'), ((102, 122, 318, 168), ['« Momiji (jaune) »'], 'or')],
     'Reward_Small_04.png': [((98, 70, 282, 123), ['Fragments de ticket', "d'achat FULL Tune"], 'pastille', (112, 76, 268, 118), 'c'),
                             ((232, 140, 290, 194), ['fragments'], 'or', (236, 150, 345, 188))],
     'Reward_Small_06.png': [(H_, ['Tampon de chat'], 'pastille', HP3, 'c'), ((42, 126, 138, 154), ['Je vous sème !'], 'bulle'),
                             ((145, 125, 328, 171), ['« Je vous sème ! »'], 'or')],
     'Reward_Small_07.png': [(H_, ['Compteur'], 'pastille', HP3, 'c'), ((142, 125, 328, 173), ['« DAC (orange) »'], 'or')],
     'Reward_Small_08.png': [(H_, ['Couleur spéciale'], 'pastille', HP3, 'c'), ((115, 127, 330, 178), ['SP Sakura débloqué !'], 'or')]}
    for m, bl in S.items():
        f = trouve('DriverSupportMission_' + m); yield f, _glyphes(f, bl)
    F_ = lambda x0: (x0, 98, 672, 196); PV = ((694, 76, 802, 104), ['Perso. voiture'], 'carte'); PP = ((694, 76, 802, 104), ['Perso. pilote'], 'carte')
    N = {
     'Result_Next_01.png': [(F_(174), ['Tente le gacha à la boutique avatar !'], 'fleche'), ((772, 120, 893, 181), ['Avatar'], 'carte')],
     'Result_Next_02.png': [(F_(180), ['Personnalise ta voiture', 'à la boutique déco !'], 'fleche'), ((748, 136, 922, 181), ['Déco'], 'carte')],
     'Result_Next_03.png': [(F_(229), [EQ], 'fleche'), PV, ((793, 130, 972, 184), ['Porte-clés'], 'carte')],
     'Result_Next_04.png': [(F_(210), ['10 fragments =', 'une voiture en FULL Tune !'], 'fleche')],
     'Result_Next_06.png': [(F_(228), [EQ], 'fleche'), PP, ((801, 142, 970, 183), ['Tampon de chat'], 'carte')],
     'Result_Next_07.png': [(F_(230), [EQ], 'fleche'), PV, ((828, 130, 938, 183), ['Compteur'], 'carte')],
     'Result_Next_08.png': [(F_(239), ['Une déco encore plus unique !'], 'fleche'), ((890, 159, 987, 188), ['Déco'], 'carte')]}
    for m, bl in N.items():
        f = trouve('DriverSupportMission_' + m); yield f, _glyphes(f, bl)

def _lama_masque(a, mk):
    """LaMa sur un masque libre, couleurs et alpha."""
    al = a[..., 3].copy(); F.lama_ia(a, mk)
    g = np.repeat(al[..., None], 3, -1).astype(np.uint8); F.lama_ia(g, mk); a[..., 3] = np.where(mk > 0, g[..., 0], al); return a

def _masque_cerne(a, zone, noir=70, ferme=15, dil=9):
    """Lettres cernées de noir : cerne (pixels sombres opaques) fermé et rempli, dans la zone."""
    x0, y0, x1, y1 = zone; z = a[y0:y1, x0:x1].astype(int)
    m = ((z[..., :3].max(-1) < noir) & (z[..., 3] > 200)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((ferme, ferme), np.uint8))
    ff = np.pad(m, 1).copy(); cv2.floodFill(ff, None, (0, 0), 2); m = ((ff[1:-1, 1:-1] != 2)).astype(np.uint8)
    m = cv2.dilate(m, np.ones((dil, dil), np.uint8)); mk = np.zeros(a.shape[:2], np.uint8); mk[y0:y1, x0:x1] = m; return mk

def missions_titres_321():
    """(17/12, 3.21) Missions de soutien : grand titre « Missions de SOUTIEN » (blanc-gris cerné de noir, « SOUTIEN » doré cerné de rose
    comme 応援, traînées gardées), « Mission réussie : » de la fenêtre de récompense, « Récompense », « Progrès » de la jauge,
    sous-texte de fin (jaune lueur orange, puis rouge liseré jaune). MISSION CLEAR / COMPLETE restent en anglais."""
    def trouve(m): return [x for x in os.listdir(os.path.join(ICI, 'in')) if x.endswith(m)][0]
    BL = H2._degv((0, (255, 255, 255)), (0.55, (225, 225, 215)), (1, (150, 150, 140)))
    OR = H2._degv((0, (255, 255, 235)), (0.45, (255, 230, 90)), (1, (245, 140, 20)))
    # grand titre
    f = trouve('DriverSupportMission_Title_01.png'); a = lire_in(f); H, W = a.shape[:2]
    a = _lama_masque(a, _masque_cerne(a, (0, 0, W, H))); img = Image.fromarray(a)
    c1 = H2._relief('Missions de', 160, BL, [((0, 0, 0), 9)], extru=(6, 7, (0, 0, 0)), it=0.2)
    c2 = H2._relief('SOUTIEN', 210, OR, [((235, 30, 120), 6), ((0, 0, 0), 7)], extru=(6, 7, (0, 0, 0)), it=0.2)
    b = Image.new('RGBA', (c1.width + c2.width + 12, max(c1.height, c2.height)), (0, 0, 0, 0))
    b.alpha_composite(c1, (0, (b.height - c1.height) // 2 + 6)); b.alpha_composite(c2, (c1.width + 12, 0))
    G._poser(img, b, 140, 2, 1300, 210, 1.0); yield f, img
    # fenêtre de récompense
    f = trouve('DriverSupportMission_Reward_Window.png'); a = lire_in(f); H, W = a.shape[:2]
    a = _lama_masque(a, _masque_cerne(a, (180, 0, 600, 72), noir=60)); img = Image.fromarray(a)
    c = H2._relief('Mission réussie :', 90, OR, [((0, 0, 0), 6)], extru=(3, 4, (0, 0, 0)), it=0.2); G._poser(img, c, 200, 6, 580, 66, 1.0)
    yield f, img
    # « クリア報酬 » (texte seul)
    f = trouve('DriverSupportMission_Reward_Small_Title.png'); W, H = Image.open(os.path.join(ICI, 'in', f)).size
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); c = H2._relief('Récompense', 90, OR, [((0, 0, 0), 6)], extru=(3, 4, (0, 0, 0)), it=0.2)
    G._poser(img, c, 4, 2, W - 4, H - 2, 1.0); yield f, img
    # jauge « 進捗 »
    f = trouve('DriverSupportMission_Target_GaugeBase.png'); a = lire_in(f)
    a = eff_glyphes(a, (30, 0, 130, 52), lambda zz: zz.min(-1) > 170, 5); img = Image.fromarray(a)
    c = H2._relief('Progrès', 90, H2._degv((0, (255, 255, 255)), (1, (225, 225, 225))), [((0, 0, 0), 6)], extru=(2, 3, (0, 0, 0)), it=0.15)
    G._poser(img, c, 34, 4, 150, 46, 1.0); yield f, img
    # sous-texte de fin (texte seul, lueur orange)
    f = trouve('DriverSupportMission_Result_02COMPLETE_SubText.png'); W, H = Image.open(os.path.join(ICI, 'in', f)).size
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c = H2._relief("Mission terminée, bravo ! Arrivé jusqu'ici, tu es un vrai pilote de rue !", 70,
                   H2._degv((0, (255, 250, 120)), (1, (255, 170, 20))), [((90, 15, 0), 4)], it=0.12, halo=((255, 110, 0), 6))
    G._poser(img, c, 16, 14, W - 16, 66, 1.0)
    c = H2._relief('Vise encore plus haut !', 110, H2._degv((0, (255, 80, 110)), (1, (200, 0, 40))),
                   [((255, 235, 60), 5), ((120, 20, 0), 2)], it=0.15, halo=((255, 120, 0), 8))
    G._poser(img, c, 150, 66, W - 150, H - 8, 1.0); yield f, img

def astuces_321():
    """(17/12, 3.21) Astuce de chargement du tracé Akina (pluie), même famille que tips_parcours (validée), astuces_231 et astuces_300."""
    f = 'Load__Texture__TheoryTips__T_Load_Theory_Tips_Course_AkinaRain.png'; l = os.path.join(ICI, 'lama', f)
    os.makedirs(os.path.join(ICI, 'lama'), exist_ok=True)
    if not os.path.exists(l): Image.fromarray(H2._effacer(lire_in(f), [(480, 372, 1274, 616), (590, 12, 1276, 118), (90, 636, 1190, 708)], pad=6)).save(l)
    yield from G._reprendre('tips_parcours', [("    D = {'Akagi': (", """    D = {'AkinaRain': (['Épingles', 'et lignes droites :'], RAP, "Le contrôle de l'assiette en virage est crucial !")}
    _ = {'Akagi': (""")])()

def _effet_cyan(img, dil=3, r=5):
    """Calque d'effet des bulles d'aura : silhouette blanche du texte (légèrement épaissie) et lueur cyan."""
    W, H = img.size; al = np.array(img.getchannel('A'))
    al = cv2.dilate((al > 40).astype(np.uint8) * 255, np.ones((2 * dil + 1, 2 * dil + 1), np.uint8))
    g = np.zeros((H, W, 4), np.uint8); g[..., :3] = 255; g[..., 3] = al
    e = F.lueur(Image.fromarray(g), (0, 200, 255), r, 1.6, 1); p_ = (e.width - W) // 2
    return e.crop((p_, p_, p_ + W, p_ + H))

def petites_321():
    """(17/12, 3.21) Bulles d'aura du classement (« Vert clair ★1 atteint : » blanc cerné de bleu, « Aura débloquée ! » doré cerné de noir,
    avec leurs calques d'effet refaits : silhouette blanche + lueur cyan) et « Gagne le combat : promotion possible !! » des résultats."""
    R = 'Matching__Texture__RankList__T_Match_RankList_AuraBalloon_Text_%s.png'
    W, H = Image.open(os.path.join(ICI, 'in', R % '01')).size
    blk = [H2._relief(l, 70, H2._degv((0, (255, 255, 255)), (1, (240, 240, 245))), [((0, 55, 255), 11)], it=0.0) for l in ['Vert clair ★1', 'atteint :']]
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); G._poser(img, H2._bloc(blk), 8, 8, W - 8, H - 8, 1.0)
    yield R % '01', img; yield R % '01_Effect', _effet_cyan(img)
    W, H = Image.open(os.path.join(ICI, 'in', R % '02')).size
    OR = H2._degv((0, (190, 130, 0)), (0.48, (255, 215, 30)), (0.52, (255, 250, 170)), (1, (255, 230, 40)))
    c1 = H2._relief('Aura', 66, OR, [((0, 0, 0), 7)], it=0.25); c2 = H2._relief('débloquée !', 52, OR, [((0, 0, 0), 7)], it=0.25)
    b = Image.new('RGBA', (max(c1.width, c2.width + 12), c1.height + c2.height - 14), (0, 0, 0, 0))
    b.alpha_composite(c1, (0, 0)); b.alpha_composite(c2, (b.width - c2.width, c1.height - 14))
    b = b.rotate(4, Image.BICUBIC, expand=True)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); G._poser(img, b, 6, 6, W - 6, H - 6, 1.0)
    yield R % '02', img; yield R % '02_Effect', _effet_cyan(img)
    f = 'Result__Texture__online__T_Rslt_PromotionChance_Text_01.png'; W, H = Image.open(os.path.join(ICI, 'in', f)).size
    blk = [H2._relief(l, 40, H2._degv((0, (255, 245, 90)), (1, (255, 120, 10))), [((120, 25, 0), 4)], it=0.0,
                      halo=((255, 200, 0), 3)) for l in ['Gagne le combat :', 'promotion possible !!']]
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); G._poser(img, H2._bloc(blk), 6, 8, W - 6, H - 8, 1.0); yield f, img

FAMILLES = {'petites_321': petites_321, 'astuces_321': astuces_321, 'missions_titres_321': missions_titres_321, 'missions_suite_321': missions_suite_321, 'missions_recompenses_321': missions_recompenses_321, 'missions_cibles_321': missions_cibles_321, 'tampons_cuisine_321': tampons_cuisine_321, 'tampons_divers_321': tampons_divers_321, 'tampons_miku_321': tampons_miku_321, 'tampons_maimai_321': tampons_maimai_321, 'tampons_chuni_321': tampons_chuni_321, 'tampons_eclats_321': tampons_eclats_321, 'tampons_yakuza_321': tampons_yakuza_321, 'tampons_bulles_321': tampons_bulles_321, 'porte_cles_321': porte_cles_321, 'noms_321': noms_321, 'reprises_321': reprises_321, 'hv2_logos_321': hv2_logos_321, 'hv2_menus_321': hv2_menus_321, 'hv2_bd_321': hv2_bd_321}

if __name__ == '__main__':
    import shutil
    fam = sys.argv[1]; out = os.path.join(ICI, 'familles', fam)
    if os.path.isdir(out): shutil.rmtree(out)
    os.makedirs(out); n = 0
    for f, img in FAMILLES[fam]():
        img.save(os.path.join(out, f)); n += 1
    F.a_valider(fam); print(fam, n)
