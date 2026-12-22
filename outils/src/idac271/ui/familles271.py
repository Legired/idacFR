"""Familles d'images de la 2.71 : mêmes outils que la 1.50, la 1.70, la 2.10 et la 2.31, originaux pris dans idac271/ui/in."""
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

def _bulle2(f, l, **k):
    """_bulle (validée), puis le trait noir du contour de la bulle est remis d'origine là où le blanchiment l'a touché."""
    img = G._bulle(f, l, **k); a = np.array(img); o = lire_in(f)
    op = o[..., 3] > 200; sombre = op & (o[..., :3].max(-1) < 110)
    dehors = cv2.dilate((~op).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    lab, n = ndi.label(sombre); bord = np.unique(lab[dehors & sombre]); bord = bord[bord > 0]
    trait = np.isin(lab, bord); trait = cv2.dilate(trait.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & op & (o[..., :3].max(-1) < 200)
    a[trait] = o[trait]; return Image.fromarray(a)

# bulles manga blanches (texte noir) : traduction ; RECT = bulle rectangulaire ; PIQUE = bulle à pointes (marge plus grande)
BULLES = {
    '0691': ['Je vous', 'défie !'], '0692': ['Toutes', 'mes', 'excuses.'], '0693': ['En garde,', 'à la loyale…'],
    '0694': ['Une rayure,', "c'est la honte", 'du pilote'], '0695': ['Du tofu', 'frit !!'], '0696': ["J'y tiens !!"],
    '0697': ['Ne vous', 'en faites', 'pas !'], '0698': ['Tu fais', 'quoi ?'], '0699': ['Ça', 'brûle !'],
    '0701': ["Y'a que", 'moi'], '0702': ['Malheur'], '0703': ['Je suis', 'le plus', 'fort !'], '0704': ['Je suis', 'le plus', 'nul !'],
    '0750': ['Tu ferais', 'mieux de', 'refuser', 'ce défi'], '0751': ['Un pro', 'qui débarque,', "c'est pas", 'juste…'],
    '0752': ['Je vais', 'te prendre', 'en chasse !!'], '0753': ["T'arrives pas", 'à redevenir', 'un gamin', 'ou quoi…'],
    '0754': ["Si tu", "m'échappes,", 'chapeau'], '0755': ["J'ai", 'perdu…'], '0756': ['Reste', 'comme tu es,', "c'est bien…"],
    '0757': ['Pas la peine', "d'en faire", 'tout un plat'], '0759': ['Là-bas,', "c'est", 'le quotidien !!'],
    '0760': ["T'es de", 'quel', 'bahut !?'], '0761': ['Baston', 'bienvenue'], '0763': ['Je viens', 'prendre', 'le sommet'],
    '0764': ["L'honneur", "de l'équipe", 'est en jeu'], '0765': ['Ma main', 'me', 'démange… !'], '0767': ['Éloigne-toi', 'de moi !!'],
    '0769': ['Disparais dans', 'les flammes', 'des ténèbres !'], '0770': ['À vrai', 'dire…'], '0771': ['Tranquille'],
    '0772': ['Ça me', 'rappelle', 'des', 'souvenirs'], '0773': ['Envie de', 'sushis'], '0774': ['Mdrrr'], '0775': ['Tadaa'],
    '0776': ['Les virages', 'sans contre-', 'braquage,', "c'était", 'ma vie'], '0777': ['Je rigole,', 'je rigole'],
    '0778': ["Ce n'est", 'que le', 'début'], '0779': ["J'ai pas", 'assez roulé !']}
RECT = {'0699', '0774'}
PIQUE = {'0695', '0696', '0760', '0761', '0765', '0767', '0769'}

def _bulle_floue(f, lignes, ero=14, marge=0.0):
    """Bulle au bord noir flou : comme _bulle, mais l'intérieur est rétréci davantage pour ne pas blanchir le dégradé du bord,
    et le texte occupe toute la zone claire."""
    a = lire_in(f); z = a[..., :3].astype(int); op = a[..., 3] > 200
    blanc = op & (z.min(-1) > 200)
    ferme = cv2.morphologyEx(blanc.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8)).astype(bool) & op
    lab, n = ndi.label(ferme); t = ndi.sum(ferme, lab, range(1, n + 1)); grand = ndi.binary_fill_holes(lab == (1 + int(np.argmax(t))))
    inter = ndi.binary_erosion(grand, iterations=ero)
    txt = cv2.dilate((inter & ~blanc).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & inter
    a[txt, :3] = 255
    ys, xs = np.where(inter); cx, cy = xs.mean(), ys.mean(); ax, ay = (xs.max() - xs.min()) / 2, (ys.max() - ys.min()) / 2
    img = Image.fromarray(a); best = None
    for wf in (0.55, 0.62, 0.707, 0.78, 0.84, 0.9):
        hf = (1 - wf * wf) ** 0.5; bw, bh = 2 * ax * wf * (1 - marge), 2 * ay * hf * (1 - marge)
        b = G._bloc(lignes); k = min(bw / b.width, bh / b.height)
        if best is None or k > best[0]: best = (k, b, bw, bh)
    k, b, bw, bh = best
    G._poser(img, b, int(cx - bw / 2), int(cy - bh / 2), int(cx + bw / 2), int(cy + bh / 2), 1.6)
    return img

FLOUES = {'0753', '0755', '0759', '0764', '0776', '0779'}

def tampons_bulles_271():
    """(16/12, 2.71) Tampons de chat en bulles manga blanches : rendu des tampons 1.70/2.10/2.31 (_bulle, contour restauré)."""
    for n, l in sorted(BULLES.items()):
        if n in FLOUES: yield P % n, _bulle_floue(P % n, l); continue
        try: yield P % n, _bulle2(P % n, l, rect=n in RECT, marge=0.22 if n in PIQUE else 0.06)
        except Exception as e: print('ECHEC', n, repr(e)[:150])

def noms_271():
    """(16/12, 2.71) Noms d'articles chromés (compteurs, gobelets, fonds de menu, auras : comme noms_210 / noms_231),
    « Saison 4 » (argent italique, comme Saison 3), réglage « NA Haute mécanique », chapitre 13 (comme le chapitre 12 de la 2.31),
    nom du tracé Manazuru (comme Yabitsu). Les 3 noms MF Ghost déjà traduits en 2.10 deviennent « manga »."""
    M = 'Select__MeterCustomize__Select__Texture__meter_custmize_mozi_%d.png'; C = 'Select__PaperCupCustomize__Select__Texture__T_Cup_Customize_Mozi_%d.png'
    Q = 'Select__MenuBGCustomize__Texture__ItemParts__T_MenuCustom_PanelItemName_%02d.png'; A = 'Select__AuraCustomize__Select__AuraForm__Texture__aura_form_mozi_%d.png'
    Q5 = ['Ichika', 'Nino', 'Miku', 'Yotsuba', 'Itsuki']
    T = {M % 55: 'Spécial (MF Ghost, manga)', M % 105: 'Spécial (MF Ghost, anime)', M % 90: "Finalement… ça m'énerve",
         M % 91: 'Stay ! Stay !', M % 92: 'Street', M % 103: 'Rétro Yankee', M % 104: 'Œil maléfique',
         C % 42: 'Animation (« Ben voilà ! »)', C % 43: 'Animation (Jambes croisées de naissance)',
         C % 56: 'Mug isotherme (MF Ghost, manga)', C % 57: 'Mug isotherme (MFG Angels, manga)',
         Q % 17: 'Manazuru', Q % 18: 'Manazuru (MF Ghost, anime)',
         A % 21: 'Phénix', A % 22: 'Épée', A % 23: 'Pop Team Epic', A % 24: 'Ombrelle japonaise',
         'Select__Tuning__Select__Texture__tuning_parts_mozi_102.png': 'NA Haute mécanique'}
    for i, q in enumerate(Q5):
        T[M % (93 + i)] = 'Spécial (%s)' % q; T[M % ((98 + i) if i < 2 else (98 + i))] = 'Chibi (%s)' % q; T[C % (37 + i)] = 'Figurine acrylique (%s)' % q
    for f, txt in T.items():
        a = lire_in(f); H, W = a.shape[:2]; ys, xs = np.where(a[..., 3] > 150)
        yield f, F._chrome_lignes(txt, W, H, xs.min(), xs.max(), ys.min(), ys.max())
    f = Q % 7; a = lire_in(f); H, W = a.shape[:2]; x0, x1, y0, y1 = F.boite_alpha(a)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); F.caser(img, F.chrome_parts([('Parking du Daikanzan', 1.0), ('(MF Ghost, manga)', 0.7)], F.CHROME, 64), 4, W - 4, y0, y1 + 2, cmin=0.5); yield f, img
    f = 'Select__ConfigPlayData__PlayData__Texture__Select__T_Playdata_Mozi_Season4.png'; yield f, G._mozi_trace(f, 'Saison 4')
    R = 'Select__Course__Texture__moji__touge_course_focus_%d.png'; yield R % 23, G._mozi_trace(R % 23, 'Manazuru')
    f = 'Select__Tuning__TuningStyle__Texture__TuningStyleName__tuning_style_text32.png'; yield f, G._blanc_pur(f, 'NA Haute mécanique', 'gothique', cmin=0.5)
    f = 'Select__Story__select__Texture__sel_chapter_mozi_13.png'; a = lire_in(f); H, W = a.shape[:2]
    ys, xs = np.where(a[..., 3] > 150); img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    F.caser(img, F.chrome_parts([('Chapitre 13', 0.55), ("L'expert", 1.0)]), xs.min(), W - 6, ys.min(), ys.max(), centre=False, cmin=0.75); yield f, img
    I = 'Select__Story__StorySelInfo__Texture__T_SelStory_'
    yield I + 'InfoChapter13.png', G._blanc_pur(I + 'InfoChapter13.png', 'Chapitre 13')
    yield I + 'InfoChapterSub13.png', G._blanc_pur(I + 'InfoChapterSub13.png', "L'expert", 'gothique', cmin=0.5)
    f = 'StoryClear__Texture__ChapterTitle__T_StoryClear_ChapterTitle13.png'; txt = "L'expert"
    yield f, F.titre_style(f, txt, lambda t, x=txt: F.argent(x, 'gothique', t, 0.0, fort=True), marge=30, cond=0.7)

def _bloc_mode(f, blocs, seuil_sat=70, seuil_bl=170, dil=17):
    """Texte posé sur une bande sombre transparente (écran de mode, récompenses) : on efface les lettres, leur cerne et leur lueur
    (pixels colorés ou clairs, dilatés) par LaMa en gardant l'alpha, puis chaque bloc français est posé dans sa boîte
    (boîte = None : celle du texte d'origine)."""
    a = lire_in(f); z = a[..., :3].astype(int); sat = z.max(-1) - z.min(-1)
    m = (a[..., 3] > 120) & ((sat > seuil_sat) | (z.min(-1) > seuil_bl))
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    ys, xs = np.where(m); bb = (xs.min(), ys.min(), xs.max(), ys.max())
    m |= ((a[..., 3] > 15) & (sat > 45)).astype(np.uint8)   # lueur colorée, même peu opaque
    mk = cv2.dilate(m, np.ones((dil, dil), np.uint8)); al = a[..., 3].copy(); F.lama_ia(a, mk)
    # l'alpha aussi a la forme des lettres : on le reconstruit de la même façon (LaMa sur l'alpha en niveaux de gris)
    g = np.repeat(al[..., None], 3, -1).astype(np.uint8); F.lama_ia(g, mk); a[..., 3] = np.where(mk > 0, g[..., 0], al)
    img = Image.fromarray(a)
    for boite, rendu in blocs:
        x0, y0, x1, y1 = boite or bb; H2._poser_h(img, rendu, x0, y0, x1, y1, cmin=0.7)
    return img

def _dg(c1, c2, c3=None):
    return [(0, c1), (0.5, c2), (1, c3 or c2)] if c3 else [(0, c1), (1, c2)]

def mode_271():
    """(16/12, 2.71) Écran de choix du mode : accroches des modes (italique en dégradé, cerne sombre, liseré blanc, lueur de la couleur
    du mode, comme les affiches validées), bouton et bandeau « Duel en ligne », Quick Play / Custom Play."""
    B = 'Select__Mode__BaseWindow__Texture__Text__T_%s_mode_back_text.png'
    D = {'instore': ([['Affronte les rivaux de ta salle !', 'Pour jouer entre amis, choisis ce mode !']], _dg((255, 255, 220), (255, 225, 60), (250, 150, 10)), (60, 25, 0), (255, 200, 40)),
         'online': ([['Après le tuning de ta voiture,', 'défie les rivaux du monde entier !']], _dg((255, 240, 235), (255, 90, 70), (200, 10, 10)), (60, 0, 0), (230, 30, 20)),
         'story': ([["Affronte les héros d'Initial D !", 'Commence par ici !']], _dg((235, 250, 255), (110, 190, 255), (30, 90, 230)), (5, 15, 60), (40, 120, 255)),
         'theory': ([['Affronte des IA qui imitent les rivaux du monde !', "Idéal pour t'entraîner au duel !"]], _dg((250, 235, 255), (190, 110, 255), (110, 30, 220)), (25, 0, 60), (150, 60, 255)),
         'timetrial': ([['Choisis ton tracé et roule !', "Idéal pour t'entraîner sur un tracé !"]], _dg((240, 255, 230), (130, 240, 80), (40, 170, 20)), (5, 40, 0), (60, 220, 40))}
    for n, (ls, deg, cont, halo) in D.items():
        f = B % n; yield f, _bloc_mode(f, [(None, H2._txt(ls[0], 90, deg, cont=cont, ext=(255, 255, 255), it=0.18, halo=halo, police='gothique_b'))])
    f = B % 'bunta'; a = lire_in(f)
    t1 = H2._txt(['Défi Bunta !!'], 110, _dg((255, 255, 255), (255, 120, 100), (210, 20, 10)), cont=(40, 0, 0), ext=(255, 255, 255), it=0.18)
    t2 = H2._txt(['Défie le pilote légendaire Bunta Fujiwara !', "Sauras-tu l'emporter… !?"], 60, _dg((255, 255, 255), (225, 235, 255)), cont=(10, 20, 60), ext=None, it=0.15)
    yield f, _bloc_mode(f, [((576, 13, 1038, 94), t1), ((600, 98, 1015, 165), t2)])

def _etiquettes(f, items, seuil=170, dil=7, it=0.2, deg=None, cont=(15, 15, 15), cmin=0.7):
    """Libellés blancs italiques sur barre sombre : lettres claires de chaque boîte effacées (LaMa), français posé dans la boîte de pose."""
    a = lire_in(f); al = a[..., 3].copy(); mk = np.zeros(a.shape[:2], np.uint8); z = a[..., :3].astype(int)
    for (x0, y0, x1, y1), _p, _t in items:
        t = ((z[y0:y1, x0:x1].min(-1) > seuil) & (al[y0:y1, x0:x1] > 100)).astype(np.uint8)
        mk[y0:y1, x0:x1] = cv2.dilate(t, np.ones((dil, dil), np.uint8))
    F.lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a)
    for _e, (x0, y0, x1, y1), txt in items:
        b = H2._txt(txt if isinstance(txt, list) else [txt], 70, deg or [(0, (255, 255, 255)), (1, (236, 236, 236))], cont=cont, ext=None, it=it)
        H2._poser_h(img, b, x0, y0, x1, y1, cmin=cmin, ancre='g')
    return img

def recompenses_271():
    """(16/12, 2.71) Récompenses de chaque mode (écran de choix du mode) : libellés blancs italiques sur barre sombre, icônes gardées."""
    R = 'Select__Mode__Reward__Texture__T_Select_RewardName_%s.png'
    D = {'Bunta': [((185, 28, 456, 80), (190, 33, 500, 77), 'Fragment de ticket Full Tune')],
         'Instore': [((95, 35, 285, 82), (97, 40, 300, 78), 'Couleur DX')],
         'Online': [((130, 28, 235, 84), (135, 38, 290, 80), 'Aura')],
         'Special': [((45, 24, 162, 67), (40, 30, 225, 63), 'Figurine acrylique'), ((231, 24, 439, 67), (236, 30, 470, 63), 'Vinyle & néons')],
         'Story': [((95, 30, 290, 84), (97, 38, 330, 78), 'Points de tuning'), ((460, 30, 585, 82), (462, 38, 600, 78), 'Compteur')],
         'Theory': [((95, 28, 305, 90), (97, 40, 320, 78), 'Néons'), ((435, 32, 627, 82), (437, 40, 640, 78), 'Jeton de déco')],
         'Trial': [((95, 32, 216, 86), (100, 40, 290, 80), 'Cash')]}
    for n, items in D.items(): yield R % n, _etiquettes(R % n, items)

def _placer(W, H, c, box):
    """Image W×H transparente avec le calque c mis à l'échelle (même facteur garanti si même c et même box) dans box."""
    x0, y0, x1, y1 = box; k = min((x1 - x0) / c.width, (y1 - y0) / c.height)
    c = c.resize((max(1, int(c.width * k)), max(1, int(c.height * k))), Image.LANCZOS)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); img.alpha_composite(c, (int((x0 + x1 - c.width) / 2), int((y0 + y1 - c.height) / 2))); return img

def equipe_271():
    """(16/12, 2.71) Ligue d'équipe : titres des bonus de match (calque plein « Lower » et calque néon « Upper » superposés en jeu :
    même texte, même place), logos HTGP (Vainqueur / 2e place / Participant, lauriers gardés), « Récompense phare »."""
    B = 'Matching__Texture__TeamLeagueBonus__T_Match_TeamLeagueBonus_BonusTitle_%s_%02d.png'
    import glob
    def nom(motif): return os.path.basename(glob.glob(os.path.join(ICI, 'in', motif))[0])
    T = {1: ('Match ligue sup. !', [(0, (255, 250, 200)), (0.5, (250, 205, 60)), (1, (170, 110, 10))], (255, 210, 60)),
         2: ('Match même ligue !', [(0, (235, 255, 215)), (0.5, (120, 220, 60)), (1, (30, 120, 20))], (120, 255, 80)),
         3: ('Match équipe forte !', [(0, (255, 235, 230)), (0.5, (240, 60, 50)), (1, (130, 0, 0))], (255, 60, 60)),
         4: ('Match au sommet !', [(0, (250, 230, 255)), (0.5, (190, 80, 230)), (1, (90, 10, 140))], (240, 90, 255))}
    for n, (txt, deg, neon) in T.items():
        fl, fu = nom('*BonusTitle_Lower_%02d.png' % n), nom('*BonusTitle_Upper_%02d.png' % n)
        H_, W_ = lire_in(fl).shape[:2]
        base = texte_couches(txt, 'gothique_b', 160, [], [(0, (255, 255, 255)), (1, (255, 255, 255))], 0.22); base = base.crop(base.getbbox())
        pad = 16; b = Image.new('RGBA', (base.width + 2 * pad, base.height + 2 * pad), (0, 0, 0, 0)); b.alpha_composite(base, (pad, pad))
        m = np.array(b)[..., 3]
        # plein : dégradé vertical + cerne sombre
        plein = texte_couches(txt, 'gothique_b', 160, [((25, 10, 0), 9)], deg, 0.22); plein = plein.crop(plein.getbbox())
        box = (14, 14, W_ - 14, H_ - 20)
        yield fl, _placer(W_, H_, F.ombre(plein, 4, 5, 3, (0, 0, 0), 0.6), box)
        # néon : contour des lettres seulement, avec lueur
        ed = cv2.dilate(m, np.ones((7, 7), np.uint8)) > 100; ec = cv2.erode(m, np.ones((5, 5), np.uint8)) > 100
        tr_ = np.zeros(m.shape + (4,), np.uint8); tr_[ed & ~ec] = (*neon, 255); tr_[ed & ~ec, :3] = np.minimum(255, np.array(neon) + 90)
        neo = F.lueur(Image.fromarray(tr_), neon, 7, 1.3, 2)
        # même échelle que le plein : on recadre le néon sur la boîte du texte nu, élargie de la même marge que le cerne
        yield fu, _placer(W_, H_, neo, (box[0] + 2, box[1] + 2, box[2] - 2, box[3] - 2))
    # logos HTGP : lauriers gardés, mot central refait (dégradé or / argent / rose comme l'original)
    OR = [(0, (255, 245, 190)), (0.5, (230, 180, 60)), (1, (150, 95, 20))]; AR = [(0, (255, 255, 255)), (0.5, (200, 200, 205)), (1, (120, 120, 130))]
    RO = [(0, (255, 210, 245)), (0.5, (240, 90, 200)), (1, (160, 30, 130))]
    for motifs, (txt, deg) in ((('*HTGP_ChampLogo_01.png', '*260901_Flame.png'), ('Vainqueur', OR)), (('*HTGP_ChampLogo_02.png', '*260902_Flame.png'), ('2e place', AR)),
                               (('*HTGP_ChampLogo_03.png', '*260903_Flame.png'), ('Participant', RO))):
        for motif in motifs:
            f = nom(motif); a = lire_in(f); H_, W_ = a.shape[:2]; ys, xs = np.where(a[..., 3] > 40)
            x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); w = x1 - x0
            lau = {'01': 0.16, '02': 0.115}.get(next((k for k in ('01', '02') if k in motif or ('2609' + k) in motif), ''), 0.0)   # « 出場 » n'a pas de lauriers
            cx0, cx1 = int(x0 + w * lau), int(x1 - w * lau)
            a[y0:y1 + 1, cx0:cx1 + 1, 3] = 0; img = Image.fromarray(a)
            c = texte_couches(txt, 'gothique_b', 80, [((40, 20, 0), 5)], deg, 0.2); c = F.ombre(c.crop(c.getbbox()), 2, 2, 1, (0, 0, 0), 0.6)
            H2._poser_h(img, c, cx0 + 2, y0, cx1 - 2, y1, cmin=0.6); yield f, img
    f = nom('*N_Item_BaseTitle_Mini.png'); a = lire_in(f); H_, W_ = a.shape[:2]
    c = texte_couches('Récompense phare', 'gothique_b', 70, [((255, 255, 255), 5), ((120, 20, 0), 3)], [(0, (255, 230, 90)), (1, (240, 90, 10))], 0.2)
    yield f, _placer(W_, H_, c.crop(c.getbbox()), (2, 4, W_ - 2, H_ - 4))

def _fusion(f, ancien_orig, ancien_fr, seuil=40, dil=9, zone=(0, 0, 1, 1)):
    """Image déjà validée en 2.10 dont Sega a retouché une partie sans texte (portrait…) : on part de la version française validée
    et on y recopie, depuis le nouvel original, les pixels qui ont changé entre l'ancien et le nouvel original."""
    n = lire_in(f); o = np.array(Image.open(ancien_orig).convert('RGBA').resize(n.shape[1::-1], Image.LANCZOS))
    v = np.array(Image.open(ancien_fr).convert('RGBA').resize(n.shape[1::-1], Image.LANCZOS))
    d = (np.abs(n.astype(int) - o.astype(int)).max(-1) > seuil).astype(np.uint8)
    h_, w_ = d.shape; z = np.zeros_like(d); z[int(zone[1] * h_):int(zone[3] * h_), int(zone[0] * w_):int(zone[2] * w_)] = 1; d *= z   # zone du portrait seulement
    d = cv2.morphologyEx(d, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); d = cv2.dilate(d, np.ones((dil, dil), np.uint8)) > 0
    k = cv2.GaussianBlur(d.astype(np.float32), (0, 0), 5)[..., None]   # bords fondus, pas de couture
    v = (v * (1 - k) + n * k).round().astype(np.uint8); return Image.fromarray(v), d

def reprises_271():
    """(16/12, 2.71) Images traduites et validées en 2.10, retouchées par Sega en 2.71 sans changer le texte : la version française
    validée reçoit les pixels modifiés du nouvel original (portraits de Bunta). Bouton « 強敵 » (était « 格上 ») : même tampon."""
    import glob
    V = '@RACINE@/idac210/ui/valide'
    def orig(f): return sorted(p for p in glob.glob('@RACINE@/idac*/ui/in/' + f) if 'idac271' not in p and 'idac231' not in p)[-1]
    for f, zone in (('Common__Tips__Texture__T_Tips_BuntaChallenge_Tips_01.png', (0, 0, 0.36, 1)), ('Common__Tips__Texture__T_Tips_BuntaChallenge_Tips_02.png', (0, 0.15, 1, 0.85)),
                    ('Select__Mode__BaseWindow__Texture__T_StoryMode_BuntaCutin.png', (0.3, 0, 1, 0.5))):
        img, d = _fusion(f, orig(f), os.path.join(V, f), seuil=12 if 'Cutin' in f else 40, zone=zone); print(f[-40:], 'pixels repris', int(d.sum())); yield f, img
    f = 'Common__ComParts__Texture__T_Theory_SelectRival_Forcus_Player_Icon_Stronger.png'; yield f, F.tampon_cadre(f, ['Coriace'])

def saison4_271():
    """(16/12, 2.71) Saison 4 : affiches NewSeason 01 à 03, écran titre (nouvelle accroche 仲間と共にさらなる激闘へ), bannière AllClear
    (nouveau fond jaune-vert, 1920 × 224). Logos, titre du jeu, captures et illustrations gardés ; code de la 2.10 repris, boîtes refaites."""
    T = 'Common__Tips__Texture__T_Tips_%s.png'
    BL = [(0, (255, 255, 255)), (1, (232, 236, 242))]
    def acc(l, t, halo=(20, 70, 160)): return H2._txt([l], t, BL, cont=(10, 25, 60), ext=None, it=0.0, halo=halo, police='mincho')
    # NewSeason 01 : accroche en mincho blanc à lueur bleue (2 lignes décalées) + grand titre cyan -> blanc -> rouge, trait blanc épais, bord marine
    f = T % 'NewSeason_01'; a = H2._effacer(lire_in(f), [(45, 430, 340, 495), (195, 487, 585, 550), (30, 552, 955, 712)], pad=8); img = Image.fromarray(a)
    H2._poser_h(img, acc('Avec ton équipe,', 80), 50, 435, 460, 492, cmin=0.85, ancre='g')
    H2._poser_h(img, acc('vers des duels plus féroces', 80), 200, 490, 700, 548, cmin=0.85, ancre='g')
    titre = H2._relief('La saison 4 commence !', 170, H2._deg2d((40, 200, 255), (240, 40, 40), (255, 255, 255)), [((255, 255, 255), 10), ((15, 25, 70), 5)],
                       extru=(6, 8, (10, 20, 60)), it=0.25, grain=0.12, halo=((60, 170, 255), 10))
    H2._poser_h(img, titre.rotate(3, Image.BICUBIC, expand=True), 40, 555, 950, 705, cmin=0.75); yield f, img
    # écran titre : même accroche, en 1920 × 1080
    f = 'Boot__Title__Texture__T_Title_TitleBack.png'; a = H2._effacer(lire_in(f), [(65, 605, 505, 705), (295, 690, 875, 795)], pad=8); img = Image.fromarray(a)
    H2._poser_h(img, acc('Avec ton équipe,', 110), 75, 612, 690, 698, cmin=0.85, ancre='g')
    H2._poser_h(img, acc('vers des duels plus féroces', 110), 300, 697, 1050, 785, cmin=0.85, ancre='g'); yield f, img
    # NewSeason 02 : bandeaux blanc rosé, cerne brun, relief rouge ; légendes blanches (ombre bleue / lueur orange)
    f = T % 'NewSeason_02'
    a = H2._effacer(lire_in(f), [(28, 46, 585, 114), (145, 110, 575, 170), (735, 50, 1045, 98), (755, 96, 1258, 175),
                                 [(28, 505), (600, 448), (608, 552), (140, 612), (28, 565)], [(925, 395), (1250, 355), (1262, 418), (940, 448)],
                                 (688, 588, 1212, 668)], pad=7)
    img = Image.fromarray(a)
    ROSE = H2._degv((0, (255, 255, 255)), (0.6, (255, 240, 245)), (1, (255, 200, 215)))
    def bande(txt, t=90): return H2._relief(txt, t, ROSE, [((60, 10, 10), 7)], extru=(4, 6, (200, 20, 30)), it=0.2)
    H2._poser_h(img, bande('Un pilotage encore plus poussé'), 32, 52, 580, 108)
    H2._poser_h(img, bande('Voitures réajustées !'), 150, 114, 570, 166)
    H2._poser_h(img, bande('Le contre-la-montre'), 742, 54, 1040, 94, ancre='g')
    H2._poser_h(img, bande('entre dans une nouvelle saison !'), 762, 102, 1252, 170)
    BLANC_ = H2._degv((0, (255, 255, 255)), (1, (240, 240, 240)))
    def accroche(lignes, tailles, halo, ang, decal, ombre=(20, 30, 70)):
        cs = [H2._relief(l, t, BLANC_, [((25, 20, 40), 6)], extru=(5, 6, ombre), it=0.18) for l, t in zip(lignes, tailles)]
        W_ = max(c.width + d for c, d in zip(cs, decal)); H_ = sum(int(c.height * 0.88) for c in cs) + 20
        b = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); y = 0
        for c, d in zip(cs, decal): b.alpha_composite(c, (d, y)); y += int(c.height * 0.88)
        if halo: b = F.lueur(b, halo, 10, 1.2, 2)
        return b.rotate(ang, Image.BICUBIC, expand=True)
    H2._poser_h(img, accroche(['Pousse ta voiture à fond', 'et dévale les cols !'], (70, 100), None, 6, (0, 90)), 32, 450, 605, 610, cmin=0.8)
    H2._poser_h(img, accroche(['Signe ton meilleur temps', 'sur une nouvelle scène !'], (70, 70), None, 8, (0, 50)), 928, 356, 1258, 446, cmin=0.8)
    H2._poser_h(img, accroche(['Les records de la saison 3', 'restent dans tes données !'], (70, 70), (255, 90, 20), 0, (0, 70), (60, 15, 0)), 690, 590, 1208, 666, cmin=0.8)
    yield f, img
    # NewSeason 03 : même mise en page qu'en 2.10 ; pied rouge sur bandeau bleu
    f = T % 'NewSeason_03'
    a = H2._effacer(lire_in(f), [(452, 82, 955, 172), (452, 198, 833, 240), (232, 236, 1048, 318), (95, 500, 404, 572), (444, 482, 840, 582),
                                 (932, 502, 1168, 572), (100, 612, 815, 694)], pad=8)
    img = Image.fromarray(a); NOIRP = H2._degv((0, (35, 35, 35)), (1, (20, 20, 20)))
    def lignes(ls, t, remp, traits, it=0.0, halo=None, extru=None, inter=0.95):
        cs = [H2._relief(l, t, remp, traits, extru=extru, it=it) for l in ls]; W_ = max(c.width for c in cs)
        b = Image.new('RGBA', (W_, sum(int(c.height * inter) for c in cs) + 10), (0, 0, 0, 0)); y = 0
        for c in cs: b.alpha_composite(c, ((W_ - c.width) // 2, y)); y += int(c.height * inter)
        return F.lueur(b, halo, 8, 1.3, 2) if halo else b
    H2._poser_h(img, lignes(['Que deviennent mes données', 'au changement de saison… ?'], 60, NOIRP, [], inter=1.15), 470, 88, 945, 168, cmin=0.8)
    H2._poser_h(img, lignes(['Même quand la saison change,'], 60, BLANC_, [((40, 10, 0), 5)], it=0.15), 460, 202, 826, 236)
    H2._poser_h(img, lignes(['tes données sont conservées !'], 100, BLANC_, [((25, 10, 5), 8)], it=0.22, extru=(5, 6, (30, 5, 0))), 238, 238, 1044, 316)
    for (x0, y0, x1, y1), ls in [((100, 504, 400, 568), ['Tuning et déco', 'conservés !']),
                                 ((448, 486, 836, 578), ['Continue à progresser depuis', 'ton grade et tes rangs', 'de la saison passée !']),
                                 ((936, 506, 1164, 568), ['Nom de pilote', 'modifiable à nouveau !'])]:
        H2._poser_h(img, lignes(ls, 60, BLANC_, [((40, 15, 0), 5)], halo=(240, 120, 20)), x0, y0, x1, y1, cmin=0.75)
    ROUGE_ = H2._degv((0, (255, 200, 190)), (0.5, (245, 70, 60)), (1, (170, 10, 20)))
    H2._poser_h(img, lignes(['Détails sur le site officiel !'], 100, ROUGE_, [((255, 255, 255), 5), ((60, 5, 10), 5)], it=0.22, extru=(4, 5, (40, 0, 5))), 105, 616, 812, 692)
    yield f, img
    # AllClear : fond refait par LaMa, même lettrage qu'en 1.50
    f = 'Result__Texture__TrialEvent__T_ResultTrialEvent_AllClear.png'
    a = lire_in(f); al = a[..., 3].copy()
    # dégradé jaune -> vert : chaque rangée refaite entre ses deux bords pris hors texte, puis LaMa sur un masque serré n'aurait que du brun autour
    x0, x1 = 690, 1235
    for y in range(a.shape[0]):
        g_ = a[y, x0 - 6:x0, :3].astype(float).mean(0); d_ = a[y, x1:x1 + 6, :3].astype(float).mean(0); t_ = np.linspace(0, 1, x1 - x0)[:, None]
        a[y, x0:x1, :3] = (g_ * (1 - t_) + d_ * t_).astype(np.uint8)
    a[..., 3] = al; img = Image.fromarray(a)
    c1 = F.texte_couches('Mission contre-la-montre', 'gothique', 40, [((20, 20, 20), 3)], [(0, (255, 255, 255)), (1, (235, 235, 235))], 0.25)
    c1 = F.ombre(c1, 3, 3, 2, (0, 0, 0), 0.6)
    c2 = F.degrade_diag('Terminée !!', 'gothique', 92, (71, 37, 11), 6, 0.25,
                        [(0, (255, 210, 70)), (0.3, (253, 195, 55)), (0.6, (245, 150, 28)), (0.8, (225, 95, 25)), (1, (175, 30, 30))])
    c2 = F.ombre(c2, 6, 7, 5, (60, 60, 60), 0.45)
    F.poser(img, c1, (560, 12, 1360, 62), 'centre'); F.poser(img, c2, (560, 70, 1360, 212), 'centre'); yield f, img

def parcours_271():
    """(16/12, 2.71) Astuces de chargement des deux nouveaux parcours (même code validé qu'en 1.50 : tips_parcours) :
    Manazuru (Coute103) et Tsubaki Line."""
    T = 'Load__Texture__TheoryTips__T_Load_Theory_Tips_Course_'
    B = {'Coute103': [(395, 300, 1274, 616)], 'Tsubaki': [(378, 382, 1274, 616)]}
    os.makedirs(os.path.join(ICI, 'lama'), exist_ok=True)
    for nom, bx in B.items():
        f = T + nom + '.png'; l = os.path.join(ICI, 'lama', f)
        if not os.path.exists(l):
            Image.fromarray(H2._effacer(lire_in(f), bx + [(590, 12, 1276, 118), (90, 636, 1190, 708)], pad=6)).save(l)
    F.D271 = {'Coute103': (['Paysages et largeur', 'de route changeants :'], 'Parcours rapide', 'Utilise toute la largeur de la route pour garder ta vitesse !'),
              'Tsubaki': (['Virages sans visibilité en série :'], 'Parcours rapide', 'Le bon moment pour tourner le volant est crucial !')}
    yield from G._reprendre('tips_parcours', [('    for nom, (lignes, fin, pied) in D.items():', '    D = D271\n    for nom, (lignes, fin, pied) in D.items():')])()

def aime_271():
    """(16/12, 2.71) Astuces « carte Aime » (invité qui continue) : titre blanc géant cerné noir à relief, slogans, libellés,
    encadré du distributeur de cartes. La carte, les voitures, les personnages et les logos sont gardés."""
    T = 'Select__Continue__Guest__T_GuestContinue_Tips_%s.png'
    BLANC_ = H2._degv((0, (255, 255, 255)), (1, (238, 238, 242)))
    def gros(txt, t=150, ang=0, ext=(6, 8)):
        c = H2._relief(txt, t, BLANC_, [((10, 10, 15), max(5, t // 11))], extru=(ext[0], ext[1], (0, 0, 0)), it=0.22)
        return c.rotate(ang, Image.BICUBIC, expand=True) if ang else c
    def petit(txt, t=60, cont=(10, 10, 15)):
        return H2._relief(txt, t, BLANC_, [(cont, max(3, t // 14))], extru=(2, 3, (0, 0, 0)), it=0.2)
    NO = H2._degv((0, (30, 25, 20)), (1, (30, 25, 20)))
    COMMUN = [(345, 22, 1252, 200), (116, 230, 294, 274), (876, 524, 1222, 553), (1114, 654, 1218, 669)]
    PROPRE = {'01': [(40, 585, 800, 680)], '02': [(48, 560, 805, 632), (48, 636, 378, 670)], '03': [(85, 415, 545, 468), (235, 468, 365, 494), (755, 415, 1155, 468), (840, 468, 1055, 494), (40, 585, 790, 682)],
              '04': [(48, 588, 765, 664)], '05': [(55, 520, 345, 670), (365, 505, 705, 680)]}
    for n, bx in PROPRE.items():
        f = T % n; a = lire_in(f)
        # bulle crème « このマークがあればOK! » : aplat de la couleur de la bulle, pas de LaMa (fond uni)
        z = a[612:648, 995:1058, :3].reshape(-1, 3).astype(int); creme = np.median(z[z.min(-1) > 200], 0).astype(np.uint8)
        a[614:646, 997:1056, :3] = creme
        a = H2._effacer(a, COMMUN + bx, pad=6); img = Image.fromarray(a)
        H2._poser_h(img, gros('En jouant avec…!?', 150, 3), 350, 38, 1230, 200, cmin=0.8)
        H2._poser_h(img, petit('Carte Aime', 60), 120, 236, 290, 268, cmin=0.8)
        H2._poser_h(img, petit('En vente au distributeur de cartes', 60), 880, 527, 1218, 551, cmin=0.75)
        H2._poser_h(img, H2._relief('Cette marque', 40, NO, [], it=0.0), 999, 617, 1054, 629, cmin=0.6)
        H2._poser_h(img, H2._relief('suffit !', 40, NO, [], it=0.0), 999, 631, 1054, 643, cmin=0.6)
        H2._poser_h(img, H2._relief('Une question ? Demande au personnel', 40, BLANC_, [((0, 0, 0), 3)], it=0.1), 1100, 655, 1222, 668, cmin=0.6, ancre='d')
        if n == '01': H2._poser_h(img, gros('Rends ta voiture plus rapide !', 110, 0, (4, 6)), 45, 590, 790, 676, cmin=0.75, ancre='g')
        if n == '02':
            H2._poser_h(img, gros('Équipe toutes sortes de pièces !', 110, 0, (4, 6)), 50, 565, 800, 628, cmin=0.75, ancre='g')
            H2._poser_h(img, petit('Personnalise-la à ton goût !', 60), 50, 640, 420, 668, cmin=0.75, ancre='g')
        if n == '03':
            H2._poser_h(img, gros('Mode duel en ligne', 90, 0, (3, 4)), 70, 420, 560, 465, cmin=0.8)
            H2._poser_h(img, petit('Le monde entier en rival', 50), 200, 470, 400, 492, cmin=0.8)
            H2._poser_h(img, gros('Mode Théorie de la vitesse', 90, 0, (3, 4)), 715, 420, 1195, 465, cmin=0.75)
            H2._poser_h(img, petit("Duels contre l'IA à ta façon", 50), 820, 470, 1075, 492, cmin=0.8)
            H2._poser_h(img, gros('Encore plus de modes débloqués !', 110, 0, (4, 6)), 45, 590, 790, 678, cmin=0.75, ancre='g')
        if n == '04': H2._poser_h(img, gros('Encore plus de parcours débloqués !', 110, 0, (4, 6)), 50, 592, 790, 662, cmin=0.75, ancre='g')
        if n == '05':
            H2._poser_h(img, gros('1re partie', 80, 0, (3, 4)), 60, 525, 340, 572, cmin=0.8)
            H2._poser_h(img, gros('+', 60, 0, (2, 3)), 180, 572, 225, 598, cmin=0.8)
            H2._poser_h(img, gros('une voiture', 80, 0, (3, 4)), 55, 600, 345, 664, cmin=0.8)
            H2._poser_h(img, gros('GRATUIT', 200, 0, (7, 9)), 360, 530, 850, 670, cmin=0.75, ancre='g')
        yield f, img

def _effacer_a(a, boites, pad=6):
    """Comme H2._effacer, mais l'alpha est aussi reconstruit (LaMa en niveaux de gris) quand la boîte touche du transparent."""
    al = a[..., 3].copy(); mk = np.zeros(a.shape[:2], np.uint8)
    for x0, y0, x1, y1 in boites: mk[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad] = 1
    F.lama_ia(a, mk)
    if (al[mk > 0] < 250).any():
        g = np.repeat(al[..., None], 3, -1).astype(np.uint8); F.lama_ia(g, mk); a[..., 3] = np.where(mk > 0, g[..., 0], al)
    else: a[..., 3] = al
    return a

def online_271():
    """(16/12, 2.71) Déblocage du duel en ligne (bouton, bandeau, affiche d'astuce), images de récompenses des modes,
    Quick Play / Custom Play. Captures d'écran du jeu, personnages, icônes et « Online PvP / Quick Play / Reward » gardés."""
    O = 'Select__Mode__OnlineRelease__Texture__%s.png'; R = 'Select__Mode__Reward__Texture__T_Select_RewardImage_%s.png'
    OR = H2._degv((0, (255, 255, 240)), (0.45, (255, 235, 110)), (1, (250, 150, 20)))
    BL = H2._degv((0, (255, 255, 255)), (1, (236, 236, 240)))
    ARGT = H2._degv((0, (255, 255, 255)), (0.5, (225, 228, 235)), (0.55, (185, 190, 200)), (1, (245, 245, 250)))
    def rel(txt, t, remp, cont=(10, 10, 10), ep=None, extru=None, it=0.22, halo=None):
        c = H2._relief(txt, t, remp, [(cont, ep or max(3, t // 12))], extru=extru, it=it)
        return F.lueur(c, halo, max(4, t // 12), 1.2, 2) if halo else c
    # bouton « オンラインバトル »
    f = O % 'T_OnlineRelease_Button_Add'; a = _effacer_a(lire_in(f), [(62, 192, 548, 292)]); img = Image.fromarray(a)
    H2._poser_h(img, rel('Duel en ligne', 130, ARGT, (15, 15, 20), extru=(4, 5, (0, 0, 0))), 68, 198, 540, 288, cmin=0.8); yield f, img
    # bandeau « オンラインバトル 解放 »
    f = O % 'T_OnlineRelease_Text'; a = _effacer_a(lire_in(f), [(262, 790, 1662, 982)], pad=8); img = Image.fromarray(a)
    H2._poser_h(img, rel('Duel en ligne débloqué', 150, OR, (10, 5, 0), ep=12, halo=(255, 200, 40)), 275, 818, 1655, 978, cmin=0.8); yield f, img
    # affiche « オンラインバトル解放！ »
    f = O % 'T_Select_OnlineRelease_Tips'
    B = [((590, 250, 1330, 315), 'Duel en ligne débloqué !', 'titre'), ((830, 325, 1100, 345), 'Joue et gagne de super récompenses !', 'blanc'),
         ((495, 372, 700, 400), 'Récompenses de parties', 'onglet'), ((885, 372, 1050, 400), "Couleur d'aura", 'onglet'), ((1225, 372, 1435, 400), "Points d'équipe aussi", 'vert'),
         ((570, 414, 632, 433), 'Exemples', 'jaune'), ((930, 414, 992, 433), 'Exemples', 'jaune'), ((1268, 414, 1382, 436), "s'accumulent vite !", 'blanc'),
         ((438, 527, 512, 546), "Forme d'aura", 'blanc'), ((533, 527, 644, 546), 'Tampon de chat', 'blanc'), ((648, 530, 762, 544), 'Porte-clés', 'blanc'),
         ((1255, 541, 1395, 572), 'Fragment de ticket Full Tune', 'blanc'),
         ((443, 571, 747, 596), 'Récompenses qui changent à chaque manche !', 'blanc'), ((828, 571, 1092, 596), 'Débloquées selon ton rang de mode !', 'blanc'),
         ((1193, 571, 1452, 596), "Jusqu'à 10 par manche !", 'blanc'), ((650, 742, 1275, 812), 'Affronte les pilotes du monde !', 'monde'), ((858, 818, 1072, 847), 'Joue tout de suite !', 'orange')]
    a = _effacer_a(lire_in(f), [(575, 236, 1347, 324)], pad=8); a = _effacer_a(a, [b for b, _, _ in B[1:]], pad=3); img = Image.fromarray(a)
    VERT = H2._degv((0, (230, 255, 200)), (1, (90, 230, 30))); JA = H2._degv((0, (255, 250, 200)), (1, (250, 200, 30)))
    CY = H2._degv((0, (255, 255, 255)), (0.5, (210, 245, 255)), (1, (120, 220, 255))); ORG = H2._degv((0, (255, 220, 90)), (1, (245, 120, 10)))
    for (x0, y0, x1, y1), txt, st in B:
        c = {'titre': lambda: rel(txt, 120, OR, (10, 5, 0), ep=10, halo=(255, 190, 40)), 'blanc': lambda: rel(txt, 50, BL, (10, 10, 10), it=0.1),
             'onglet': lambda: rel(txt, 60, BL, (20, 10, 5), it=0.1), 'vert': lambda: rel(txt, 60, VERT, (10, 30, 0), it=0.1),
             'jaune': lambda: rel(txt, 50, JA, (40, 20, 0), it=0.1), 'monde': lambda: rel(txt, 120, CY, (5, 15, 30), ep=10, extru=(3, 4, (0, 0, 0))),
             'orange': lambda: rel(txt, 60, ORG, (30, 10, 0), it=0.15)}[st]()
        H2._poser_h(img, c, x0, y0, x1, y1, cmin=0.7)
    yield f, img
    # images de récompenses des modes
    f = R % 'Title'; a = lire_in(f); a[:72, :, 3] = 0; a[72:77, :272, 3] = 0; a[72:77, 378:, 3] = 0; img = Image.fromarray(a)   # calque transparent : on retire le titre, on garde « Reward » et le trait
    H2._poser_h(img, rel('Récompenses', 100, OR, (10, 5, 0), ep=8, halo=(255, 200, 40)), 190, 10, 474, 70, cmin=0.8); yield f, img
    f = R % 'Special'; yield f, _bloc_mode(f, [((130, 312, 595, 362), rel('Obtiens des objets collab !', 80, ORG, (20, 5, 0), ep=7, halo=(255, 140, 20)))])
    f = R % 'Story'; a = _effacer_a(lire_in(f), [(115, 302, 445, 372)], pad=4); img = Image.fromarray(a)
    H2._poser_h(img, rel('Avec le tuning,', 60, BL, (5, 20, 60), it=0.15), 128, 304, 330, 328, cmin=0.75, ancre='g')
    H2._poser_h(img, rel('ta voiture va plus vite !', 90, BL, (5, 20, 60), ep=7), 120, 328, 445, 368, cmin=0.75, ancre='g'); yield f, img
    f = R % 'Trial'; a = _effacer_a(lire_in(f), [(366, 294, 486, 325), (362, 324, 640, 362)], pad=4); img = Image.fromarray(a)
    H2._poser_h(img, rel('Économise des', 60, JA, (10, 5, 0), halo=(255, 140, 20)), 368, 296, 560, 324, cmin=0.75, ancre='g')
    H2._poser_h(img, rel('et achète des voitures !', 80, JA, (10, 5, 0), halo=(255, 140, 20)), 364, 326, 640, 360, cmin=0.75, ancre='g'); yield f, img
    # Quick Play / Custom Play
    Q = 'Select__QuickPlay__Texture__T_Sel_QuickPlay_Base_%s.png'
    NO = H2._degv((0, (20, 20, 20)), (1, (20, 20, 20))); GR = H2._degv((0, (240, 240, 240)), (1, (205, 205, 210)))
    for n, (l1, l2, box, cont, bar, bbox, remp, bcont) in {'00': ('Partie', 'express', (172, 86, 495, 246), (10, 25, 70), 'Pour rouler tout de suite', (128, 316, 402, 347), NO, None),
                                                          '01': ('Partie', 'complète', (40, 86, 335, 246), (70, 5, 5), 'Pour régler chaque détail', (98, 316, 432, 350), GR, (10, 10, 10))}.items():
        f = Q % n; a = _effacer_a(lire_in(f), [box, bbox], pad=4); img = Image.fromarray(a)
        x0, y0, x1, y1 = box
        H2._poser_h(img, rel(l1, 150, ARGT, cont, ep=12, extru=(4, 5, (0, 0, 0))), x0, y0, x1, y0 + 78, cmin=0.8)
        H2._poser_h(img, rel(l2, 150, ARGT, cont, ep=12, extru=(4, 5, (0, 0, 0))), x0, y0 + 80, x1, y1, cmin=0.8)
        H2._poser_h(img, H2._relief(bar, 60, remp, [(bcont, 3)] if bcont else [], it=0.15), bbox[0] + 4, bbox[1] + 4, bbox[2] - 4, bbox[3] - 4, cmin=0.7); yield f, img

def tampons_redim_271():
    """(16/12, 2.71) Tampons de chat validés en 2.10 que Sega a seulement recadrés en 512 × 512 : version validée remise à la nouvelle taille."""
    for n in ('0433', '0435', '0436', '0438', '0441', '0443', '0444', '0448', '0450'):
        f = 'Common__ChatStamp__Texture__T_ChatStamp_%s.png' % n
        yield f, Image.open('@RACINE@/idac210/ui/valide/' + f).convert('RGBA').resize(lire_in(f).shape[1::-1], Image.LANCZOS)

def porte_cles_271():
    """(16/12, 2.71) Porte-clés : plaques du tracé Manazuru (bois, rouge, noire : même rendu que porte_cles_traces, validé), bulles de manga
    (porte_cles_bulles, validé), cases de manga à texte vertical (comme porte_cles_manga2 / 1.70)."""
    import shutil
    K = 'Common__KeyChainIcon__Texture__T_KeyCheinIcon_%s.png'
    # porte_cles_traces choisit la plaque d'après le numéro (<220 bois) : la plaque en bois 221 passe par le numéro libre 217
    shutil.copy(os.path.join(ICI, 'in', K % '221'), os.path.join(ICI, 'in', K % '217'))
    try:
        for f, img in F.porte_cles_traces({217: 'Manazuru', 246: 'Manazuru', 271: 'Manazuru'}):
            yield (K % '221' if f == K % '217' else f), img
    finally:
        os.remove(os.path.join(ICI, 'in', K % '217'))
    yield from G._reprendre('porte_cles_bulles', [(
        "D = {'302': ['Allez, allez !!', 'Attaque', 'à fond !!'], '303': [\"C'est la R\", 'invaincue !!'],",
        "D = {'337': ['Comme un', 'poisson', \"dans l'eau…\"], '338': ['Sans vitesse,', 'pas de', 'survie'], '339': ['Viens donc !!', \"D'où tu\", 'veux !!'],"
        " '340': ['Je me suis', 'bien fait', 'avoir'], '341': ['Zuu']}\n    _ = {")])()
    BR = (110, 45, 15)
    yield K % '1016', G._colonnes(K % '1016', [(133, 80, 30, 82, 'Allez, montre-moi !!', 'plein'), (72, 80, 19, 84, 'Technique surhumaine', 'gros'), (55, 80, 17, 108, 'et vitesse pure !!', 'gros')])
    yield K % '1017', G._colonnes(K % '1017', [(135, 80, 28, 74, 'Moi, je fais', 'plein'), (53, 80, 24, 108, 'juste ma course !!', 'gros')], cont=BR)

def _tampon_auto(f, lignes, crit='noir', box=None, excl=(), lim=440, dil=3, pose=None, style='noir', taille=80, kmax=1.6, aplat=None, halo=0, halo_seuil=200, force=(), rangees=False):
    """Tampon dont le texte est fait de petites pièces sombres (crit 'noir') ou blanches cernées de noir ('blancnoir') : on ne garde
    que les pièces entièrement dans `box`, hors des rectangles `excl`, et plus petites que `lim` (les cernes, cheveux, vestes et bords
    de bulle qui sortent de la boîte sont ainsi épargnés). LaMa (ou aplat de couleur) dessous, puis le français centré dans `pose`
    (par défaut : la boîte des pièces effacées, élargie)."""
    a = lire_in(f); H, W = a.shape[:2]; z = a[..., :3].astype(int); op = a[..., 3] > 150
    x0, y0, x1, y1 = box or (0, 0, W, H)
    m = ((z.max(-1) < 90) if crit == 'noir' else ((z.min(-1) > 185) | (z.max(-1) < 60))) & op
    lab, n = ndi.label(m); sl = ndi.find_objects(lab); garde = np.zeros(n + 1, bool)
    for i, s_ in enumerate(sl):
        if s_ is None: continue
        ya, yb, xa, xb = s_[0].start, s_[0].stop, s_[1].start, s_[1].stop
        if xa < x0 or ya < y0 or xb > x1 or yb > y1 or xb - xa > lim or yb - ya > lim: continue
        if any(xa < ex1 and xb > ex0 and ya < ey1 and yb > ey0 for ex0, ey0, ex1, ey1 in excl): continue
        garde[i + 1] = True
    t = garde[lab]; ys, xs = np.where(t)
    if not len(xs): raise ValueError('aucun texte trouvé ' + f)
    bb = (xs.min(), ys.min(), xs.max(), ys.max())
    if halo:   # cerne blanc épais du lettrage : les pixels clairs collés au texte partent aussi
        pres = cv2.dilate(t.astype(np.uint8), np.ones((halo, halo), np.uint8)).astype(bool)
        t = t | (pres & (z.min(-1) > halo_seuil) & op)
    for fx0, fy0, fx1, fy1 in force: t[fy0:fy1, fx0:fx1] = True
    for ex0, ey0, ex1, ey1 in excl: t[ey0:ey1, ex0:ex1] = False
    if rangees:   # jamais près du gros cerne noir de la bulle (sinon les rangées tirent du noir)
        dk = (z.max(-1) < 70) & op; lb, nb = ndi.label(dk); tl = ndi.sum(dk, lb, range(1, nb + 1))
        gros = np.isin(lb, 1 + np.where(tl > 3000)[0]); t &= ~cv2.dilate(gros.astype(np.uint8), np.ones((25, 25), np.uint8)).astype(bool)
    # sous le transparent, la couleur est noire : on y recopie la couleur opaque la plus proche, sinon LaMa tire du noir dans la carte
    _, (iy, ix) = ndi.distance_transform_edt(~op, return_indices=True); a[..., :3] = a[iy, ix, :3]
    mk = cv2.dilate(t.astype(np.uint8), np.ones((dil, dil), np.uint8)); al = a[..., 3].copy()
    if aplat is not None: a[mk > 0, :3] = aplat
    elif rangees:   # fond en dégradé (bulles « 2nd ») : chaque rangée refaite entre les deux bords du trou, puis un léger LaMa pour le grain
        for y in range(a.shape[0]):
            r = mk[y] > 0
            if not r.any(): continue
            xs_ = np.where(r)[0]; d = np.split(xs_, np.where(np.diff(xs_) > 1)[0] + 1)
            for run in d:
                g_, h_ = max(0, run[0] - 2), min(a.shape[1] - 1, run[-1] + 2); tt = np.linspace(0, 1, len(run))[:, None]
                a[y, run, :3] = (a[y, g_, :3] * (1 - tt) + a[y, h_, :3] * tt).astype(np.uint8)
    else: F.lama_ia(a, mk)
    a[..., 3] = al
    if (al[mk > 0] < 150).any():   # le cerne blanc dépassait du tampon : l'alpha est refait de même (LaMa en niveaux de gris)
        g = np.repeat(al[..., None], 3, -1).astype(np.uint8); F.lama_ia(g, mk); a[..., 3] = np.where(mk > 0, g[..., 0], al)
    img = Image.fromarray(a)
    if style == 'noir': b = G._bloc(lignes, taille=taille)
    elif style == 'noirblanc': b = G._bloc(lignes, cont=(255, 255, 255), taille=taille)
    else: b = H2._txt(lignes, taille, [(0, (255, 255, 255)), (1, (240, 240, 245))], cont=(0, 0, 0), ext=None, it=0.0)
    px0, py0, px1, py1 = pose or (bb[0] - 6, bb[1] - 6, bb[2] + 6, bb[3] + 6)
    G._poser(img, b, px0, py0, px1, py1, kmax); return img

GOTO = {'0710': (["L'échec de l'une,", 'on le partage en cinq'], 'b'), '0719': (['Mes sentiments', 'ne changeront jamais'], 'b'),
        '0728': (['Tu vas', 'assumer, hein'], 'b'), '0736': (["J'ai l'impression que", 'tout sera récompensé'], 'b'), '0746': (['Miam miam'], 'b'),
        '0715': (['Je', 'compte', 'sur toi'], 'v'), '0724': (['En amour,', 'il faut', 'attaquer !'], 'v'), '0733': (['Coupable.', 'Seppuku.'], 'v'),
        '0740': (["J'ai déjà", 'eu ce que', 'je voulais'], 'v'), '0747': (['À nous', 'cinq, on', 'partage', 'tout'], 'v')}
NOUVELAN = {'0780': ['Bonne', 'année !'], '0781': ['Encore', 'avec toi', 'en 2025 !'], '0782': ["Né l'année", 'du Serpent'],
            '0783': ['Hein ?', 'Déjà', 'un an !?'], '0784': ['Qui sait', 'ce qui', 'nous', 'attend'], '0785': ['Un duel', 'bien', 'lourd !']}
SECOND = {'0799': ["Je t'adore à fond !"], '0800': ['Avec toi,', 'mon cœur', "s'emballe…"], '0801': ["Je t'aime", 'trop !'],
          '0802': ['Ne regarde que moi,', "d'accord ?"], '0803': ['Tu veux sortir', 'avec moi ?'], '0804': ["Je t'aime", 'trop trop', 'trop'],
          '0805': ["Je t'aime,", 'quoi'], '0806': ["Je t'aime"]}

def tampons2_271():
    """(16/12, 2.71) Tampons de chat : collab Quintuplées (bandeaux et cartes), Nouvel An 2025, « 2nd » (bulles dégradées),
    bulles blanches restantes. Personnages, logos, badge « 賀正 2025 » et émojis de couleur gardés."""
    for n, (l, t) in GOTO.items():
        f = P % n
        try:
            if t == 'b': yield f, _tampon_auto(f, l, box=(126, 150, 480, 320), pose=(150, 182, 472, 312), dil=7)
            else: yield f, _tampon_auto(f, l, box=(150, 0, 508, 470), lim=300, dil=7, style='noirblanc', halo=31)
        except Exception as e: print('ECHEC', n, repr(e)[:150])
    for n, l in NOUVELAN.items():
        f = P % n
        try: yield f, _tampon_auto(f, l, box=(160, 70, 400, 420), lim=300, pose=(165, 95, 370, 405), dil=7, style='noirblanc', kmax=2.2, halo=31)
        except Exception as e: print('ECHEC', n, repr(e)[:150])
    for n, l in SECOND.items():
        f = P % n
        try: yield f, _tampon_auto(f, l, crit='blancnoir', excl=((330, 330, 512, 512),), lim=440, style='blanc', dil=9, kmax=2.2, halo=31 if n in ('0800', '0801', '0804', '0805') else 21, halo_seuil=130 if n in ('0800', '0801', '0804', '0805') else 150, rangees=n in ('0800', '0801', '0804', '0805'),
                                   force=((372, 222, 462, 284),) if n == '0802' else ())
        except Exception as e: print('ECHEC', n, repr(e)[:150])
    for n, l in {'0705': ["Nan, j'rigole !"], '0706': ['Je vais te montrer', 'ma technique !'], '0707': ["T'es fort ici, peut-être !?", "Faut que je m'y mette !"],
                 '0708': ['Quand on te salue, on répond :', "c'est la base !"], '0709': ['Tsubaki : top !'], '0758': ['Zuu']}.items():
        try:
            if n not in ('0706', '0707', '0708'): img = _bulle2(P % n, l, rect=n != '0758', marge=0.06)
            else:   # émojis de couleur (jaune, bleu…) gardés : repris de l'original et rangés au bout droit de la bulle, le français à leur gauche
                o = lire_in(P % n); z = o[..., :3].astype(int); sat = z.max(-1) - z.min(-1)
                rouge = (z[..., 0] > 170) & (z[..., 1] < 110) & (z[..., 2] < 110)   # « ⁉ » rouge = texte
                em = (sat > 70) & ~rouge & (o[..., 3] > 150); lab_, k_ = ndi.label(cv2.dilate(em.astype(np.uint8), np.ones((7, 7), np.uint8)))
                emo = []; tout = np.zeros(em.shape, bool)
                for i_, sl in enumerate(ndi.find_objects(lab_)):
                    pc = lab_ == i_ + 1
                    if pc.sum() <= 60: continue
                    tout |= pc
                    if (rouge & pc).sum() > 0.25 * (em & pc).sum(): continue
                    ys, xs = sl; c_ = o[ys, xs].copy(); c_[..., 3] = np.where(pc[ys, xs], c_[..., 3], 0); emo.append(((ys.start // 40, xs.start), Image.fromarray(c_)))
                op_ = o[..., 3] > 200; bl = op_ & (z.min(-1) > 200); lb, nb = ndi.label(bl); t_ = ndi.sum(bl, lb, range(1, nb + 1))
                ys, xs = np.where(lb == 1 + int(np.argmax(t_))); bx0, by0, bx1, by1 = xs.min() + 14, ys.min() + 10, xs.max() - 14, ys.max() - 10
                ew = max(e.width for _, e in emo) + 6
                img = _bulle2(P % n, l, rect=True, zone=(bx0, by0, bx1 - ew - 8, by1))
                b_ = np.array(img); zz = b_[..., :3].astype(int); reste = (zz.max(-1) - zz.min(-1) > 25) | ((zz.min(-1) > 140) & (zz.min(-1) < 250))
                b_[(cv2.dilate(tout.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & op_ & reste, :3] = 255; img = Image.fromarray(b_)   # plus de reste à l'ancienne place
                tot = sum(e.height + 4 for _, e in emo); y_ = (by0 + by1 - tot) // 2
                for _, e in sorted(emo, key=lambda q: q[0]): img.alpha_composite(e, (bx1 - ew + (ew - e.width) // 2, y_)); y_ += e.height + 4
            yield P % n, img
        except Exception as e: print('ECHEC', n, repr(e)[:150])

MFG = {   # n : couleur du cerne, lignes de chaque colonne (de droite à gauche), zone permise (facultative)
    '0786': ((30, 70, 210), [['Génial,', "c'est", 'trop', 'cool']]),
    '0787': ((200, 30, 10), [['Un', 'million', 'de volts…'], ['Quelle décharge', '!!']]),
    '0788': ((20, 140, 30), [['Wouah…'], ["J'en ai", 'la chair', 'de', 'poule…']]),
    '0789': ((200, 20, 20), [["L'âme", 'du', 'Japon'], ['Mon-', 'trons-', 'la !']]),
    '0790': ((230, 110, 10), [["J'ai", 'pas', 'envie,', 'mais…'], ['Faut', 'y aller', '!!']]),
    '0791': ((30, 130, 40), [['Pour-', 'quoi je', 'me sens', 'si', 'minable…'], ['Je me', 'de-', 'mande…']]),
    '0792': ((230, 40, 150), [['Quel', 'beau', 'gosse', '!']], (318, 0, 512, 490)),
    '0793': ((130, 40, 200), [['Quelle', 'plaie'], ['Rapport', 'grip /', 'poids', '…!!']]),
    '0794': ((200, 30, 20), [['Il est temps', 'de disparaître'], ['de ma vue…!!']], (340, 0, 512, 470), (0, 0, 130, 500)),
    '0795': ((40, 50, 210), [["Ça s'est", 'plutôt', 'retourné'], ['contre', 'moi…']]),
    '0796': ((220, 20, 70), [['Ils', 'sont'], ['les', 'plus', 'forts']]),
    '0797': ((20, 20, 20), [['Fonce', 'donc', '!!']]),
    '0798': ((140, 40, 210), [['Sacré', 'dingue', '…!!']])}

def mfghost_271():
    """(16/12, 2.71) Tampons MF Ghost (portraits sur losange rouge, répliques en colonnes colorées à épais liseré blanc) : chaque colonne
    est trouvée par son liseré blanc (pièce blanche fermée, trous remplis, + cerne de couleur), effacée par LaMa ; le français en lignes
    courtes est posé dans la même colonne, même couleur de cerne, liseré blanc. Portraits et logo « MFゴースト » gardés."""
    for n, (coul, cols, *zones) in MFG.items():
        f = P % n; a = lire_in(f); al = a[..., 3].copy()
        w = ((a[..., :3].min(-1) > 225) & (al > 200)).astype(np.uint8)
        c = cv2.morphologyEx(w, cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))
        zp = np.zeros_like(c)
        for x0, y0, x1, y1 in (zones or [(0, 0, 512, 512)]): zp[y0:y1, x0:x1] = 1
        c &= zp; lab, k = ndi.label(c); pieces = []; logos = []
        for i_, sl in enumerate(ndi.find_objects(lab)):
            if sl is None: continue
            ys, xs = sl; ar = (lab[sl] == i_ + 1).sum()
            logo = ys.start > 320 and ys.stop - ys.start < 150 and xs.stop - xs.start > 100
            if logo: logos.append((xs.start, ys.start, xs.stop, ys.stop)); continue
            if ar < 5000: continue   # petits bouts
            pieces.append((xs.start, ys.start, xs.stop, ys.stop, i_ + 1))
        pieces.sort(key=lambda p_: -p_[2])   # de droite à gauche
        mk = np.zeros_like(c)
        for *_b, i_ in pieces: mk |= ndi.binary_fill_holes(lab == i_).astype(np.uint8)
        # petits morceaux (points de suspension, « !! ») collés sous ou sur une colonne gardée
        for i_, sl in enumerate(ndi.find_objects(lab)):
            if sl is None or any(i_ + 1 == p_[4] for p_ in pieces): continue
            ys, xs = sl
            if (lab[sl] == i_ + 1).sum() < 200 or any(xs.start < l_[2] + 10 and xs.stop > l_[0] - 10 and ys.start < l_[3] and ys.stop > l_[1] - 10 for l_ in logos): continue
            if any(xs.start < p_[2] and xs.stop > p_[0] and ys.start < p_[3] + 50 and ys.stop > p_[1] - 50 for p_ in pieces):
                mk |= ndi.binary_fill_holes(lab == i_ + 1).astype(np.uint8)
        # cerne de couleur autour du liseré blanc (et ses éclats) : pixels proches de la couleur du cerne, près des colonnes
        z = a[..., :3].astype(int); proche = np.abs(z - np.array(coul)).max(-1) < 80
        mk |= (proche & cv2.dilate(mk, np.ones((31, 31), np.uint8)).astype(bool)).astype(np.uint8)
        mk = cv2.dilate(mk, np.ones((9, 9), np.uint8)); F.lama_ia(a, mk)
        if (al[mk > 0] < 150).any():
            g = np.repeat(al[..., None], 3, -1).astype(np.uint8); F.lama_ia(g, mk); a[..., 3] = np.where(mk > 0, g[..., 0], al)
        else: a[..., 3] = al
        img = Image.fromarray(a); clair = tuple(int(255 - (255 - c_) * 0.25) for c_ in coul)
        if len(pieces) != len(cols): print('colonnes', n, len(pieces), 'au lieu de', len(cols))
        for (x0, y0, x1, y1, _i), lignes in zip(pieces, cols):
            if not lignes: continue
            if (y1 - y0) > 2.6 * (x1 - x0):   # colonne haute et étroite : le français est écrit en colonne (tourné), comme les cases de manga
                bl = H2._txt([' '.join(lignes).replace('- ', '')], 90, [(0, (255, 255, 255)), (1, clair)], cont=coul, ext=(255, 255, 255), it=0.0)
                bl = bl.rotate(-90, Image.BICUBIC, expand=True)
            else: bl = H2._txt(lignes, 90, [(0, (255, 255, 255)), (1, clair)], cont=coul, ext=(255, 255, 255), it=0.0)
            G._poser(img, bl, x0 - 4, y0, x1 + 4, y1, 3.0)
        yield f, img

OMIKUJI = {'0683': ('Grande chance', ["J'ai bu", "de l'eau,", "c'était bon"]), '0684': ('Grande chance', ['Tu seras', 'réincarné', 'dans un', 'autre monde']),
           '0685': ('Chance moyenne', ['Les chats,', "c'est", 'mignon']), '0686': ('Chance', ['Objet', 'porte-', 'bonheur :', 'Blu-ray', 'Pop Team', 'Epic']),
           '0687': ('Malchance', ['Ton chien', "s'enfuit"]), '0688': ('Grande malchance', ['Tu te', 'coupes les', 'ongles', 'trop court']),
           '0689': ("Mandat d'arrêt", None), '0690': ('Passe ton tour', None)}  # 0689/0690 : coupés en 2 lignes

def _omikuji(f, gros, petit, ang=19):
    """Papier d'omikuji tenu par Popuko : lettres noires du papier effacées (pièces sombres entièrement dans le papier), puis la
    fortune en grand (pinceau) et la phrase en dessous, inclinées comme le papier."""
    a = lire_in(f); z = a[..., :3].astype(int); op = a[..., 3] > 150
    # intérieur du papier : la plus grande pièce blanche, trous (lettres) remplis, rentrée de 4 px (le liseré rouge reste)
    bl = (z.min(-1) > 225) & op; lab, n = ndi.label(bl); tailles = ndi.sum(bl, lab, range(1, n + 1))
    pap = (lab == 1 + int(np.argmax(tailles))).astype(np.uint8); cnt, _ = cv2.findContours(pap, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    hull = cv2.convexHull(np.vstack(cnt)); pap = np.zeros_like(pap); cv2.fillPoly(pap, [hull], 1)   # papier = enveloppe convexe (lettres collées au bord comprises)
    pap = ndi.binary_erosion(pap, iterations=5)
    t = pap & (z.min(-1) < 200) & ~((z[..., 0] > 150) & (z[..., 0] - z[..., 1] > 60))   # tout ce qui n'est ni blanc ni rouge
    mk = cv2.dilate(t.astype(np.uint8), np.ones((3, 3), np.uint8)) & pap.astype(np.uint8)
    o = a.copy(); a[mk > 0, :3] = 255
    rouge = (z[..., 0] > 140) & (z[..., 0] - z[..., 1] > 35); a[rouge] = o[rouge]   # liseré et trait rouges remis
    img = Image.fromarray(a)   # papier blanc uni : aplat blanc (le trait rouge n'est pas touché, il est rouge)
    NO = [(0, (20, 20, 20)), (1, (20, 20, 20))]
    def bloc(lignes, t, police):
        cs = [F.texte_couches(l, police, t, [], NO, 0.0) for l in lignes]; cs = [c.crop(c.getbbox()) for c in cs]
        W_ = max(c.width for c in cs); H_ = sum(int(c.height * 1.25) for c in cs)
        b = Image.new('RGBA', (W_ + 8, H_ + 8), (0, 0, 0, 0)); y = 4
        for c in cs: b.alpha_composite(c, ((W_ + 8 - c.width) // 2, y)); y += int(c.height * 1.25)
        return b.rotate(ang, Image.BICUBIC, expand=True)
    if petit:
        G._poser(img, bloc(gros.split(' ') if ' ' in gros else [gros], 120, 'mincho'), 78, 92, 232, 190, 3.0)
        G._poser(img, bloc(petit, 70, 'gothique'), 118, 200, 258, 385, 3.0)
    else:
        G._poser(img, bloc(gros.split(' ', 1) if len(gros) > 9 else [gros], 120, 'mincho'), 95, 130, 255, 385, 3.0)
    return img

def pte_271():
    """(16/12, 2.71) Tampons Pop Team Epic : omikuji (papier tenu par Popuko)."""
    for n, (g, p_) in OMIKUJI.items():
        try: yield P % n, _omikuji(P % n, g, p_)
        except Exception as e: print('ECHEC', n, repr(e)[:150])

PTE_OVALES = {'0673': ["C'est", 'moi !'], '0674': ['Plus jamais', 'je joue à ce', 'jeu de m*rde'], '0675': ["T'es un anti,", 'toi, hein ?'],
              '0676': ['Réglons ça', 'calmement…', 'par la', 'violence'], '0677': ['Allez,', 'allez,', "t'es fâché ?"], '0678': ['Je suis', 'pas', 'fâchée !'],
              '0679': ['Ça peut pas', 'arriver, ça'], '0680': ["Bah si, c'est", 'arrivé !!'], '0681': ['Allô,', 'la police ?'], '0682': ['Eisaaa~', 'Haramasukoi~']}

def pte_ovales_271():
    """(16/12, 2.71) Tampons Pop Team Epic en bulle ovale à pois : lettres (noires ou de couleur) effacées, en épargnant Popuko et Pipimi
    (toute petite pièce dont le centre tombe dans la boîte d'un personnage est gardée), français noir cerné de blanc dans la bulle."""
    for n, l in PTE_OVALES.items():
        f = P % n; a = lire_in(f); z = a[..., :3].astype(int); op = a[..., 3] > 150; sat = z.max(-1) - z.min(-1)
        m = ((z.max(-1) < 90) | (sat > 120)) & op
        lab, k = ndi.label(m); sl = ndi.find_objects(lab); pts = []
        for i_, s_ in enumerate(sl):
            ys_, xs_ = s_; w_, h_ = xs_.stop - xs_.start, ys_.stop - ys_.start; ar = int((lab[s_] == i_ + 1).sum())
            if w_ < 120 and h_ < 120 and ar >= 120 and ys_.start < 445: pts.append((i_ + 1, (xs_.start + xs_.stop) / 2, (ys_.start + ys_.stop) / 2, xs_.start, ys_.start, xs_.stop, ys_.stop))
        # colonnes de texte vertical : au moins 3 pièces empilées à la même abscisse (les yeux, eux, vont par deux à la même hauteur)
        # pièces collées à de la peau (yeux, bouche, mains) : jamais du texte
        r_, g_, b_ = z[..., 0], z[..., 1], z[..., 2]; peau = (r_ > 215) & (g_ > 180) & (b_ > 140) & (r_ - b_ > 20) & (r_ - b_ < 100) & (g_ - b_ > 15)
        pts = [q for q in pts if z[lab == q[0]].max(-1).mean() > 100 or peau[max(0, q[4] - 3):q[6] + 3, max(0, q[3] - 3):q[5] + 3][cv2.dilate((lab[max(0, q[4] - 3):q[6] + 3, max(0, q[3] - 3):q[5] + 3] == q[0]).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0].sum() < 8]
        garde = np.zeros(k + 1, bool); cols_ = []
        for i_, cx, cy, *bb in pts:
            voisins = [q for q in pts if abs(q[1] - cx) < 22 and abs(q[2] - cy) < 150]
            if len(voisins) >= 3: garde[i_] = True; cols_.append(bb)
        # petits signes (points, accents) dans les colonnes trouvées
        if cols_:
            zc = np.zeros(m.shape, bool)
            for x0, y0, x1, y1 in cols_: zc[max(0, y0 - 20):y1 + 20, x0 - 4:x1 + 4] = True
            for i_, s_ in enumerate(sl):
                ys_, xs_ = s_
                if zc[ys_.start:ys_.stop, xs_.start:xs_.stop].all(): garde[i_ + 1] = True
        t = garde[lab]; ys, xs = np.where(t)
        if not len(xs): print('ECHEC', n, 'aucune colonne'); continue
        # liseré blanc puis cerne noir autour de la colonne : tout ce qui n'est pas le fond à pois (clair ET peu coloré) près des lettres
        pres = cv2.dilate(t.astype(np.uint8), np.ones((25, 25), np.uint8)).astype(bool)
        fond = (z.min(-1) > 150) & (sat < 90) & ~((z.min(-1) > 235))
        t = t | (pres & op & ((z.max(-1) < 110) | (z.min(-1) > 235) | (sat > 120)))
        mk = cv2.dilate(t.astype(np.uint8), np.ones((5, 5), np.uint8)); al = a[..., 3].copy(); F.lama_ia(a, mk); a[..., 3] = al
        img = Image.fromarray(a)
        # écrit en colonne (tourné), comme la réplique d'origine et les tampons MF Ghost : 1 ligne, 2 si la colonne est large
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); mots = ' '.join(l).split(' ')
        if x1 - x0 > 85 and len(mots) > 2:
            k_ = max(range(1, len(mots)), key=lambda j_: -abs(len(' '.join(mots[:j_])) - len(' '.join(mots[j_:])))); lignes = [' '.join(mots[:k_]), ' '.join(mots[k_:])]
        else: lignes = [' '.join(mots)]
        bl = G._bloc(lignes, cont=(255, 255, 255)).rotate(-90, Image.BICUBIC, expand=True)
        G._poser(img, bl, x0 - 6, y0, x1 + 6, y1, 3.0)
        yield f, img

def _noir_blanc(f, items, crit='noir', remplir=(255, 255, 255), style='noir'):
    """Bulles ou taches unies : lettres (pièces sombres, ou claires si crit='blanc') entièrement dans chaque boîte remplacées par
    la couleur du fond, puis le français centré dans la boîte."""
    a = lire_in(f); z = a[..., :3].astype(int); op = a[..., 3] > 150
    m = ((z.max(-1) < 90) if crit == 'noir' else (z.min(-1) > 150)) & op; lab, n = ndi.label(m)
    for (x0, y0, x1, y1), _l in items:
        for i, sl in enumerate(ndi.find_objects(lab)):
            ys, xs = sl
            if xs.start >= x0 and ys.start >= y0 and xs.stop <= x1 and ys.stop <= y1:
                pc = cv2.dilate((lab == i + 1).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; a[pc & op, :3] = remplir
    img = Image.fromarray(a)
    for (x0, y0, x1, y1), l in items:
        b = G._bloc(l) if style == 'noir' else H2._txt(l, 80, [(0, (255, 255, 255)), (1, (240, 240, 240))], cont=(0, 0, 0), ext=None, it=0.0)
        G._poser(img, b, x0 + 4, y0 + 4, x1 - 4, y1 - 4, 2.5)
    return img

def pte_divers_271():
    """(16/12, 2.71) Derniers tampons : Pop Team Epic à cadres variés (0667–0672), éclaboussures (0700 doré sur rouge,
    0762/0768 blanc sur noir), double bulle 0766. Personnages et décors gardés ; texte vertical d'origine écrit tourné."""
    yield P % '0766', _noir_blanc(P % '0766', [((18, 140, 348, 202), ["Ceux qui n'ont pas", "l'œil maléfique…"]), ((168, 262, 472, 338), ['ne peuvent pas', 'comprendre'])])
    yield P % '0762', _noir_blanc(P % '0762', [((56, 196, 474, 324), ['Loin devant !'])], crit='blanc', remplir=(0, 0, 0), style='blanc')
    yield P % '0768', _noir_blanc(P % '0768', [((118, 204, 402, 326), ["L'heure de briser", 'le sceau est venue'])], crit='blanc', remplir=(0, 0, 0), style='blanc')
    OR = H2._degv((0, (255, 250, 210)), (0.5, (240, 200, 90)), (1, (170, 110, 30)))
    f = P % '0700'; a = _effacer_a(lire_in(f), [(66, 182, 456, 334)], pad=4); img = Image.fromarray(a)
    G._poser(img, H2._relief('Brûlant !', 140, OR, [((60, 20, 0), 10)], extru=(4, 6, (30, 5, 0)), it=0.15), 70, 190, 452, 328, 3.0); yield f, img
    def txt(l, coul, deg=None, ang=0):
        b = H2._txt(l, 90, deg or [(0, (255, 255, 255)), (1, (240, 240, 245))], cont=coul, ext=(255, 255, 255), it=0.15)
        return b.rotate(ang, Image.BICUBIC, expand=True) if ang else b
    ROUGE = [(0, (255, 120, 110)), (1, (210, 20, 20))]; BLEU = [(0, (120, 190, 255)), (1, (20, 80, 210))]
    T = {'0667': ((318, 145, 468, 295), txt(["C'est", 'moi !'], (60, 0, 0), ROUGE)),
         '0668': ((20, 172, 362, 328), txt(['Plus jamais je joue', 'à ce jeu de m*rde'], (150, 10, 10), None, 6)),
         '0669': ((212, 142, 452, 352), txt(["T'es un anti,", 'toi, hein ?'], (20, 70, 200))),
         '0670': ((172, 148, 332, 452), txt(['Calmement…', 'par la violence'], (20, 10, 10), None, -90)),
         '0671': ((205, 120, 460, 300), txt(['Allez, allez,', "t'es fâché ?"], (60, 0, 0), ROUGE, -18)),
         '0672': ((148, 168, 462, 312), txt(['Je suis pas', 'fâchée !'], (10, 40, 120), BLEU))}
    for n, (bx, b) in T.items():
        f = P % n; a = _effacer_a(lire_in(f), [(200, 118, 462, 235), (290, 235, 462, 305)] if n == '0671' else [bx], pad=2); img = Image.fromarray(a)
        G._poser(img, b, *bx, 3.0); yield f, img


def cutin_toho_271():
    """(16/12, 2.71) Vignette « Objets collab à gagner ! » du mode spécial Touhou : Sega a refait la voiture en 2.71,
    même rendu que tohou_231 (validé) posé sur le nouvel original."""
    f = 'Select__Mode__BaseWindow__Texture__T_SpecilaMode_Toho03Cutin.png'; a = lire_in(f)
    mk = F.masque_gris(a, [(268, 452, 300, 48)], smax=70, dil=9)
    al = a[..., 3].copy(); F.lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a)
    BLC = [(0, (255, 255, 255)), (1, (244, 240, 248))]
    c = F.texte_couches('Objets collab à gagner !', 'gothique', 34, [((10, 10, 10), 2)], BLC, 0.12); c = F.ombre(c, 2, 3, 2, (0, 0, 0), 0.9)
    F.poser_txt(img, c, 418, 476, 'c', 0, 285)
    yield f, img

FAMILLES = {'cutin_toho_271': cutin_toho_271, 'pte_divers_271': pte_divers_271, 'pte_ovales_271': pte_ovales_271, 'pte_271': pte_271, 'mfghost_271': mfghost_271, 'tampons2_271': tampons2_271, 'porte_cles_271': porte_cles_271, 'tampons_redim_271': tampons_redim_271, 'online_271': online_271, 'aime_271': aime_271, 'parcours_271': parcours_271, 'saison4_271': saison4_271, 'reprises_271': reprises_271, 'equipe_271': equipe_271, 'recompenses_271': recompenses_271, 'mode_271': mode_271, 'tampons_bulles_271': tampons_bulles_271, 'noms_271': noms_271}
if __name__ == '__main__':
    fam = sys.argv[1]; dst = os.path.join(ICI, 'familles', fam); os.makedirs(dst, exist_ok=True)
    for f, img in FAMILLES[fam](): img.save(os.path.join(dst, f))
    F.a_valider(fam); print(fam, len(os.listdir(dst)))
