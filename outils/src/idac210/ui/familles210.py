"""Familles d'images de la 2.10 : mêmes outils que la 1.50 et la 1.70, originaux pris dans idac210/ui/in."""
import os, sys
sys.path.insert(0, r'@RACINE@\idac150\ui'); sys.path.insert(0, r'@RACINE@\idac170\ui')
import numpy as np, cv2
from PIL import Image
import familles as F
import familles170 as G
from familles170 import *
ICI = os.path.dirname(os.path.abspath(__file__)); F.ICI = ICI; G.ICI = ICI

P = 'Common__ChatStamp__Texture__T_ChatStamp_%s.png'

def tampons_210():
    """(15/12, 2.10) Nouveaux tampons de chat en bulle blanche, texte noir : même rendu que tampons_170 (validé)."""
    B = {'0583': ["S'il pouvait", 'juste pleuvoir… !!'], '0584': ['Même les turbos,', 'je les sème !!'],
         '0585': ['Printemps,', 'la teuf'], '0586': ['Été,', 'trop cool'], '0587': ['Automne,', 'trop stylé'], '0588': ['Hiver,', 'trop dur'],
         '0589': ['Ça faisait', 'longtemps.'], '0591': ["Qu'est-ce que", 'je vous sers ?'], '0592': ['Tout en double'],
         '0593': ['Le plein de super'], '0594': ["Le plein d'ordinaire"], '0595': ['Trop insta～'], '0596': ['Hein ?'], '0597': ['Hmm～ ?'],
         '0598': ['Ça va aller ?'], '0599': ['Je vais gagner,', 'merci'], '0600': ['Rien ne vaut', 'la traction'], '0601': ['Rien ne vaut', 'la propulsion'],
         '0602': ['Rien ne vaut', 'le moteur central'], '0603': ['Rien ne vaut', 'le 4WD'], '0604': ['Rien ne vaut', 'le moteur arrière'],
         '0605': ['Erreur', 'de calcul…'], '0606': ["Qu'est-ce que", 'ça veut dire…'], '0607': ['COMBATTRE', '▷FUIR'],
         '0615': ['Tout à fait !!'], '0616': ['Admirez le pilotage', "des cols venu d'Edo !"], '0617': ['Faisons une', 'belle course.'],
         '0618': ['Ici, je suis sûr de moi,', 'je ne perdrai pas !'], '0619': ['Ma voiture,', 'elle parle'],
         '0620': ['Regarde ma voiture !', 'Trop classe, non ?'], '0621': ['Viens te battre !']}
    RECT = {'0591', '0592', '0598', '0599', '0607', '0617', '0621', '0615', '0616', '0600', '0601', '0602', '0603', '0604'}
    for n, l in sorted(B.items()):
        try:
            yield P % n, G._bulle(P % n, l if (n in RECT or len(l) == 1) else ' '.join(l), rect=n in RECT)
        except Exception as e: print('ECHEC', n, repr(e)[:120])

def reprises_210():
    """(15/12, 2.10) Images validées en 1.70 que la 2.10 a seulement redimensionnées (1920→1400, 256→180…) :
    la version française validée est réduite à la nouvelle taille. Contrôle : l'original 1.70 réduit ≈ l'original 2.10."""
    import json
    L = json.load(open(os.path.join(ICI, 'reprises-redim.json'), encoding='utf-8'))['ok']
    for png in L:
        cible = Image.open(os.path.join(ICI, 'in-nouveau', png)).size
        fr = Image.open(os.path.join(r'@RACINE@\idac170\ui\valide', png)).convert('RGBA')
        yield png, fr.resize(cible, Image.LANCZOS)

def _titre_chrome(f, txt):
    """Même rendu que titres_anglais (1.50, validé) : capitales chromées penchées, cerne gris très sombre."""
    o = F.lire_in(f); H, W = o.shape[:2]; ys, xs = np.where(o[..., 3] > 200)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); bh = y1 - y0 + 1
    def rend(t_):
        c_ = F.ombre(F.texte_couches(t_, 'gothique', 64, [((38, 38, 38), 7)], F.CHROME, 0.28), 2, 3, 3, (0, 0, 0), 0.55); return c_.crop(c_.getbbox())
    def dur(c_): return c_.getchannel('A').point(lambda v: 255 if v > 200 else 0).getbbox()
    c = rend(txt); ref = dur(rend('HIX')); bb = dur(c); k = bh / (ref[3] - ref[1])
    w = c.width * k; larg = W - x0 - 2; sx = min(1.0, larg / w)
    if sx < 0.5: k *= max(sx / 0.5, 0.75); w = c.width * k; sx = min(1.0, larg / w)
    c = c.resize((max(1, int(c.width * k * sx)), max(1, int(c.height * k))), Image.LANCZOS)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); img.alpha_composite(c, (int(x0), int(y1 + 1 - bb[3] * k)))
    return img

def titres_210():
    """(15/12, 2.10) Nouveaux titres d'écran en anglais (équipes, classes…), même rendu que titres_anglais (validé)."""
    M = 'Common__MenuTitle__T_MenuTitle_%s.png'
    T = {'ClassSelect': 'CHOIX DE LA CLASSE', 'RaceSelect': 'CHOIX DE LA COURSE', 'SticerCustomize': 'PERSO. DES STICKERS',
         'TeamCreate': "CRÉER UNE ÉQUIPE", 'TeamData': "DONNÉES D'ÉQUIPE", 'TeamID': 'REJOINDRE UNE ÉQUIPE',
         'TeamInvitation': "RECRUTEMENT D'ÉQUIPE", 'TeamManagement': "GESTION D'ÉQUIPE", 'TeamMenu': "MENU D'ÉQUIPE",
         'TeamName': "NOM D'ÉQUIPE"}
    for k, t in T.items():
        f = M % k
        if not os.path.exists(os.path.join(ICI, 'in', f)): print('absent', f); continue
        yield f, _titre_chrome(f, t)

def musique_210():
    """(15/12, 2.10) Artistes et titre de la collab CHUNITHM : noms en lettres latines, même rendu que musique_170 (validé).
    Les titres déjà en anglais et les « #46 »… restent tels quels."""
    M = 'Select__Course__MusicInfo__Texture__music_name_%s.png'; A = 'Select__Course__MusicInfo__Texture__artist_name_%s.png'
    T = {A % 'A-One_Hanatan': 'A-One   Vo: Hanatan', A % 'CrazyBeats_KatohArisa': 'Crazy Beats   Vo: Arisa Kato',
         A % 'DiGiTALWiNG_Fuuka': 'DiGiTAL WiNG   Vo: Fuuka', A % 'DiGiTALWiNG_ISA': 'DiGiTAL WiNG   Vo: Isa',
         A % 'SOUNDHOLIC_koterakanako': 'SOUND HOLIC   Vo: Kanako Kotera', A % 'Tuyu': 'TUYU   Vo: Rei',
         A % 'USAO_Mitsuyoshi': 'USAO feat. Takenobu Mitsuyoshi   Vo: Takenobu Mitsuyoshi',
         M % 'TerritoryBattle': 'Territory Battle'}
    for f, t in T.items():
        yield f, G._neon(f, t)

def _trouve(motif):
    import glob
    r = [os.path.basename(x) for x in glob.glob(os.path.join(ICI, 'in', motif))]; return r[0] if r else None

def noms_210():
    """(15/12, 2.10) Noms des nouveaux compteurs, gobelets, fonds de menu et auras : grands noms chromés et petits noms blancs
    des listes (même rendu que noms_170 / noms_oublis, validés). Mots de menu argentés (mozi, validé) et noms de classe VS
    (même rendu que menus_170, validé). Les termes sont ceux des tables de textes."""
    M = 'Select__MeterCustomize__'; B = 'Select__MenuBGCustomize__'; C = 'Select__PaperCupCustomize__'
    T = {}
    compteurs = {66: 'Steampunk', 74: 'Spécial (Chûni Penguin)', 75: 'Spécial (Shôni Penguin)', 76: 'Retrowave', 77: 'Spécial (Maô)',
                 78: 'Spécial (Hot-Version)', 79: 'Silhouette (Reimu Hakurei)', 80: 'Silhouette (Marisa Kirisame)', 81: 'Silhouette (Aya Shameimaru)'}
    for n, t in compteurs.items():
        g = _trouve('%s*meter_custmize_mozi_%d.png' % (M, n)); p_ = _trouve('%s*meter_name_text_%d.png' % (M, n))
        if g: T[g] = ('chrome', t)
        if p_: T[p_] = ('plat', t)
    for n, t in {15: 'Gunsai', 16: 'Gunsai (Hot-Version)'}.items():
        g = _trouve('%s*PanelItemName_%d.png' % (B, n)); p_ = _trouve('%s*ItemNameText_%d.png' % (B, n))
        if g: T[g] = ('chrome', t)
        if p_: T[p_] = ('plat', t)
    for n, t in {47: 'Gobelet isotherme (Hot-Version)', 48: 'Figurine acrylique (CHUNITHM NEW)', 49: 'Figurine acrylique (Chûni Penguin)'}.items():
        g = _trouve('%s*Cup_Customize_Mozi_%d.png' % (C, n)); p_ = _trouve('%s*Cup_Name_Text_%d.png' % (C, n))
        if g: T[g] = ('chrome', t)
        if p_: T[p_] = ('plat', t)
    for n, t in {17: 'Cyber', 18: 'Cyber', 19: 'Étoile filante'}.items():
        g = _trouve('Select__AuraCustomize__*aura_form_mozi_%d.png' % n)
        if g: T[g] = ('chrome', t)
    for f, (genre, txt) in sorted(T.items()):
        if genre == 'plat':
            if (lire_in(f)[..., 3] > 200).sum() < 50: print('vide :', f); continue
            yield f, F._plat_barre(f, txt); continue
        a = lire_in(f); H, W = a.shape[:2]; ys, xs = np.where(a[..., 3] > 150)
        if len(xs) < 50: print('vide :', f); continue
        yield f, F._chrome_lignes(txt, W, H, xs.min(), xs.max(), ys.min(), ys.max())
    # mots de menu argentés italiques
    for motif, txt in (('Select__Continue__*continue_mozi_09.png', 'Choix de la classe'), ('StartMenu__*mozi_team.png', 'Équipe'),
                       ('Select__ConfigPlayData__*T_Playdata_Mozi_Season3.png', 'Saison 3')):
        f = _trouve(motif)
        if f: yield f, G._mozi_trace(f, txt)
        else: print('absent', motif)
    # noms de classe du mode spécial (même rendu que les « VS Expédition … » validés)
    for n, txt in (('12', 'Classe FR'), ('13', 'Classe FF'), ('14', 'Classe 4WD'), ('15', 'Classe Open'), ('16', 'Tournoi du Maô')):
        f = _trouve('Select__Story__Special__*T_sel_VSType_mozi_%s.png' % n)
        if f: yield f, F.legende(f, txt, fort=True)
        else: print('absent VSType', n)

def equipe_210():
    """(15/12, 2.10) Mode équipe (走り屋TEAM) : textes seuls sur transparent redessinés avec le style relevé sur l'original
    (legende, comme les familles validées), puis étiquettes sur fond (effacement LaMa + texte, comme _zones de la 1.70)."""
    T = {'Team__TeamRankingResult__Texture__T_TeamRankingResult_RankKeepText.png': 'Ligue maintenue !',
         'Team__TeamRankingResult__Texture__T_TeamRankingResult_RankUpText.png': 'Montée de ligue !',
         'Team__CreateTeam__Texture__T_CreateTeam_Stamp.png': 'Équipe créée !',
         'Team__JoinTeam__Texture__T_JoinTeam_Stamp.png': 'Équipe rejointe !',
         'SpecialClear__Texture__T_SpecialClear_Round.png': 'e manche',
         'Select__Story__Special__Textures__HotVersion__T_special_mode_VSRound_text.png': 'e manche',
         'Select__CarShop__MakerInfo__Texture__maker_logo_17.png': 'Enregistré',
         'Select__Course__Texture__icon__car_logo_01_18.png': 'Enregistré',
         'Team__Common__Icon__T_TeamLeaderText.png': 'CHEF'}
    SPEC = {'Team__CreateTeam__Texture__T_CreateTeam_Stamp.png', 'Team__JoinTeam__Texture__T_JoinTeam_Stamp.png',
            'Team__TeamRankingResult__Texture__T_TeamRankingResult_RankKeepText.png', 'Team__TeamRankingResult__Texture__T_TeamRankingResult_RankUpText.png',
            'SpecialClear__Texture__T_SpecialClear_Round.png'}
    for f, txt in T.items():
        if f in SPEC: continue
        try: yield f, F.legende(f, txt)
        except Exception as e: print('ECHEC', f, repr(e)[:150])
    # tampons « チーム作成完了! / チーム加入完了! » : cadre d'origine gardé, texte rouge italique usé ; version _Eff : liseré or
    for base, txt in (('Team__CreateTeam__Texture__T_CreateTeam_Stamp', 'Équipe créée !'), ('Team__JoinTeam__Texture__T_JoinTeam_Stamp', 'Équipe rejointe !')):
        for f, img in _tampon_equipe(base, txt): yield f, img
    # textes de ligue : légende relevée + halo de couleur, comme l'original
    for f, txt, halo in (('Team__TeamRankingResult__Texture__T_TeamRankingResult_RankKeepText.png', 'Ligue maintenue !', (40, 215, 60)),
                         ('Team__TeamRankingResult__Texture__T_TeamRankingResult_RankUpText.png', 'Montée de ligue !', (240, 115, 25))):
        yield f, _halo(F.legende(f, txt), halo)
    # « 回戦 » (manche) : chrome bleu clair rayé, gros cerne noir puis blanc
    f = 'SpecialClear__Texture__T_SpecialClear_Round.png'; a = lire_in(f); H, W = a.shape[:2]
    BLEU = [(0, (225, 250, 252)), (0.45, (150, 200, 205)), (0.5, (70, 120, 130)), (1, (190, 235, 240))]
    c = texte_couches('e manche', 'gothique_b', 120, [((0, 0, 0), 12), ((255, 255, 255), 6)], BLEU, 0.0); c = c.crop(c.getbbox())
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); caser(img, c, 10, W - 10, 14, H - 14, cmin=0.6); yield f, img

def _uni(c): return [(0, c), (1, c)]

def _fond_sombre(f, box, bloc):
    """Efface le texte d'une étiquette à fond sombre : chaque ligne de la boîte prend la médiane de ses pixels sombres, puis le bloc est posé."""
    a = lire_in(f).copy(); x0, y0, x1, y1 = box
    for y in range(y0, y1):
        r = a[y, x0:x1]; d = r[r[:, :3].max(-1) < 70]
        if len(d): a[y, x0:x1, :3] = np.median(d[:, :3], 0).astype(np.uint8)
    img = Image.fromarray(a); G._poser(img, bloc, x0, y0, x1, y1, 3.0); return img

def _gras(lignes, coul, it=0.2):
    """Bloc de lignes en gras italique, couleur unie et fin cerne noir (étiquettes de ligue)."""
    cs = [texte_couches(l, 'gothique', 90, [((0, 0, 0), 3)], _uni(coul), it) for l in lignes]; cs = [c.crop(c.getbbox()) for c in cs]
    pas = int(max(c.height for c in cs) * 1.02); bw = max(c.width for c in cs)
    b = Image.new('RGBA', (bw, pas * (len(cs) - 1) + cs[-1].height), (0, 0, 0, 0))
    for j, c in enumerate(cs): b.alpha_composite(c, (bw - c.width if len(cs) > 1 else 0, j * pas))
    return b

def equipe_210_etiquettes():
    """(15/12, 2.10) Étiquettes du mode équipe posées sur un fond : texte effacé (LaMa ou aplat), français à la même place,
    même couleur que l'original (mesurée). Les petits katakana des fonds de ligue (lecture de Open/Basic…) sont seulement effacés."""
    clair = lambda z: z.max(-1) > 110
    sombre = lambda z: z.max(-1) < 95
    R = 'Result__Texture__Team__T_Result_TeamLeagueRank_Label0%d.png'
    for n, txt, coul in ((1, 'Montée possible !!', (255, 125, 0)), (2, 'Descente en vue !!', (35, 150, 255))):
        f = R % n; yield f, _fond_sombre(f, (62, 5, 248, 43), _gras([txt], coul))
    K = 'Team__TeamRankingResult__Texture__T_TeamRankingResult_Rank%s.png'
    for n, l, coul in (('Keep', ['Ligue', 'maintenue !'], (20, 235, 90)), ('Up', ['Montée', 'de ligue !'], (255, 125, 0)),
                       ('Down', ['Descente', 'de ligue'], (35, 150, 255))):
        f = K % n; yield f, _fond_sombre(f, (44, 4, 108, 44), _gras(l, coul))
    # bandeaux défilants « 所属中 » / « 参戦！ » : fond noir uni, texte plein puis texte au trait
    for f, txt in (('Team__TeamRankingResult__Texture__T_TeamLeagueScroll.png', 'Membre'), ('Team__TeamRankingResult__Texture__T_TeamLeagueScroll02.png', 'En lice !')):
        a = lire_in(f); a[11:100, :, :3] = 0; a[11:100, :, 3] = 255; img = Image.fromarray(a)
        JV = (200, 255, 0)
        plein = texte_couches(txt, 'gothique_b', 120, [], _uni(JV), 0.18); plein = plein.crop(plein.getbbox())
        trait = texte_couches(txt, 'gothique_b', 120, [(JV, 5)], _uni((0, 0, 0)), 0.18); trait = trait.crop(trait.getbbox())
        caser(img, plein, 28, 262, 16, 95, cmin=0.6); caser(img, trait, 290, 530, 16, 95, cmin=0.6); yield f, img
    f = 'Team__TeamRankingResult__Texture__T_TeamRankingResult_Hukidashi.png'
    yield f, G._zones(f, [(17, 39, 240, 73, G._bloc(['Objectif'], _uni((15, 15, 15)), None, 80))], cond=sombre)
    # bouton « チームに加入しない » (actif : texte sombre à halo jaune ; inactif : gris)
    for f, coul, halo in (('Team__RecruitTeam__Texture__T_RecruitTeam_Base_Cancel_Active.png', (52, 52, 52), (255, 205, 70)),
                          ('Team__RecruitTeam__Texture__T_RecruitTeam_Base_Cancel_InActive.png', None, None)):
        a = lire_in(f); zone = a[262:322, 15:460]
        if coul is None:
            m = zone[..., 3] > 200; coul = tuple(int(v) for v in np.median(zone[m][:, :3], 0)) if m.any() else (160, 160, 160)
        for y_ in range(250, 336): a[y_, 15:460] = np.median(np.concatenate([a[y_, 3:14], a[y_, 461:470]]), 0).astype(np.uint8); img = Image.fromarray(a)
        c = texte_couches("Ne pas rejoindre d'équipe", 'gothique_b', 90, [(coul, 2)], _uni(coul), 0.0); c = c.crop(c.getbbox())
        if halo: c = _halo(c, halo, r=3, force=0.75)
        caser(img, c, 22, 452, 266, 318, cmin=0.6); yield f, img
    # fonds de ligue : on efface seulement les petits katakana du haut
    import glob
    for p in sorted(glob.glob(os.path.join(ICI, 'in', '*LeagueBase_0[0-6].png'))):
        f = os.path.basename(p); a = lire_in(f); H, W = a.shape[:2]; al = a[..., 3].copy()
        y1 = max(12, int(H * 0.075)); x0 = int(W * 0.25); z = a[1:y1, x0:W - 2, :3].astype(int); lum = z.mean(-1)
        med = np.median(lum, axis=1, keepdims=True); t = (np.abs(lum - med) > 22).astype(np.uint8)
        mk = np.zeros(a.shape[:2], np.uint8); mk[1:y1, x0:W - 2] = cv2.dilate(t, np.ones((5, 5), np.uint8))
        if mk.sum() < 10: continue
        lama_ia(a, mk); a[..., 3] = al; yield f, Image.fromarray(a)

def _zone_texte(a, cond, boite):
    """Masque des pixels de texte (cond) dans la boîte, refermé et dilaté ; boîte englobante du masque."""
    x0, y0, x1, y1 = boite; z = a[y0:y1, x0:x1].astype(int); t = cond(z).astype(np.uint8)
    t = cv2.dilate(cv2.morphologyEx(t, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), np.ones((7, 7), np.uint8))
    mk = np.zeros(a.shape[:2], np.uint8); mk[y0:y1, x0:x1] = t; ys, xs = np.where(mk > 0)
    return mk, (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None

def tampons_210b():
    """(15/12, 2.10) Tampons restants : bannières jaunes de la collab CHUNITHM (texte marine cerné de blanc), bulle rose scintillante,
    cartes rouges à texte blanc, bulles arc-en-ciel et bulles à plumes (texte noir). Texte d'origine effacé par LaMa ;
    le petit logo « チュウニズムニュー » des bannières et le tampon-logo 0614 restent tels quels."""
    P = 'Common__ChatStamp__Texture__T_ChatStamp_%s.png'
    MARINE = [(0, (35, 55, 140)), (1, (20, 30, 95))]
    C = {'0573': ["Tu vois, c'est facile～"], '0579': ["J'ai commencé", 'CHUNITHM.'], '0580': ['Ne fuis pas CHUNITHM !'],
         '0581': ['Je vais jouer à CHUNITHM'], '0582': ['Je serai toujours', 'au-dessus de vous']}
    for n, l in C.items():
        f = P % n; a = lire_in(f); H, W = a.shape[:2]; al = a[..., 3].copy()
        # texte marine (bleu sombre) ou blanc de cerne, dans la bande centrale de la bannière (hors petit logo du bas)
        mk, bb = _zone_texte(a, lambda z: ((z[..., 2] > z[..., 0] + 25) & (z[..., :3].max(-1) < 170)) & (z[..., 3] > 200),
                             (int(W * 0.12), int(H * 0.30), int(W * 0.9), int(H * 0.58)))
        if bb is None: print('rien', n); continue
        x0, y0, x1, y1 = bb; mk[max(0, y0 - 8):y1 + 9, max(0, x0 - 8):x1 + 9] = 1   # tout le pavé (lettres + cerne blanc)
        lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a)
        b = G._contour(l, MARINE, (255, 255, 255), 9)
        G._poser(img, b, x0 - 2, y0 - 2, x1 + 2, y1 + 2, 1.0); yield f, img
    # bulles à fond blanc et texte noir (arc-en-ciel 0610/0611, plumes 0612/0613) : _bulle, validée
    B = {'0610': ['Hé,', 'quoi ?'], '0611': ['Bon, ça va,', 'je vais', 'te ménager'], '0612': ['Je suis', 'juste venue', 'faire un', 'reportage'],
         '0613': ['Je suis', 'en vacances', 'et en', 'reportage']}
    for n, l in B.items():
        try: yield P % n, G._bulle(P % n, l)
        except Exception as e: print('ECHEC', n, repr(e)[:120])
    # 0590 : bulle claire scintillante, texte rose vertical
    f = P % '0590'; a = lire_in(f); H, W = a.shape[:2]; al = a[..., 3].copy()
    mk, bb = _zone_texte(a, lambda z: (z[..., 0] - z[..., 1] > 12) & (z[..., 3] > 120), (int(W * 0.3), int(H * 0.1), int(W * 0.7), int(H * 0.9))); mk = cv2.dilate(mk, np.ones((15, 15), np.uint8))
    lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a); ROSE = [(0, (250, 120, 180)), (1, (225, 70, 150))]
    x0, y0, x1, y1 = bb; G._poser(img, G._contour(['Mes', 'hommages'], ROSE, (255, 255, 255), 8), x0 - 30, y0, x1 + 30, y1, 1.4); yield f, img
    # 0608 / 0609 : cartes rouges, texte blanc vertical
    for n, l in (('0608', ['Je suis', 'occupée,', 'moi !']), ('0609', ['Pas trop', 'de coups', 'tordus,', 'hein'])):
        f = P % n; a = lire_in(f); H, W = a.shape[:2]; al = a[..., 3].copy()
        mk, bb = _zone_texte(a, lambda z: ((z[..., :3].min(-1) > 200) | (z[..., :3].max(-1) < 70)) & (z[..., 3] > 200), (int(W * 0.35), int(H * 0.12), int(W * 0.75), int(H * 0.88)))
        if bb is None: print('rien', n); continue
        lama_ia(a, mk); a[..., 3] = al; img = Image.fromarray(a); x0, y0, x1, y1 = bb
        G._poser(img, G._contour(l, BLANC, (120, 10, 15), 7), x0 - 6, y0, x1 + 6, y1, 1.6); yield f, img

def astuces_210():
    """(15/12, 2.10) Astuces de tracé du mode Théorie : Gunsai et Nanamagari (nouveaux), Sadamine (refait en 2.10 : devenu technique),
    et l'astuce « voitures techniques » modifiée. Mêmes familles validées de la 1.50 (tips_parcours, tips_voitures), comme astuces_170."""
    tp = G._reprendre('tips_parcours', [("    D = {'Akagi': (", """    D = {'Gunsai': (['Lignes droites', 'et longs virages :'], RAP, 'Garde une trajectoire large pour conserver ta vitesse !'),
         'Nanamagari': (['Lignes droites et épingles :'], TEC, 'Le moment du freinage dans les épingles est crucial !'),
         'Sadamine': (['Virages en S et lignes droites :'], TEC, 'Attention aux passages où la route se rétrécit !')}
    _ = {'Akagi': (""")])()
    # début de la phrase japonaise (直 / S字コ) resté dans le cercle de la carte : tips_parcours l'y remet en le prenant pour le tracé.
    # On efface les traits épais (lettres) de cette boîte ; le tracé, fin, disparaît à l'ouverture morphologique et reste.
    BOITE = {'Nanamagari': (330, 420, 470, 535), 'Sadamine': (180, 470, 380, 570)}
    for f, img in tp:
        nom = f.split('Course_')[-1][:-4]
        if nom in BOITE:
            x0, y0, x1, y1 = BOITE[nom]; a = np.array(img); al = a[..., 3].copy()
            # tracé = plus grosse pièce jaune/magenta saturée de toute la carte ; le reste de vif dans la boîte = lettres
            hs = cv2.cvtColor(np.ascontiguousarray(a[..., :3]), cv2.COLOR_RGB2HSV); neon = ((hs[..., 1] > 120) & (hs[..., 2] > 120)).astype(np.uint8)
            n_, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(neon, np.ones((3, 3), np.uint8)), 8)
            gros = 1 + int(np.argmax(st[1:, 4])); trace = (lab == gros) & (neon > 0)
            # la pièce du tracé ne doit pas inclure les lettres collées : on retire ses parties épaisses dans la boîte
            tb = trace[y0:y1, x0:x1].astype(np.uint8); tb &= ~cv2.dilate(cv2.morphologyEx(tb, cv2.MORPH_OPEN, np.ones((6, 6), np.uint8)), np.ones((5, 5), np.uint8)).astype(bool)
            bloc = a[y0:y1, x0:x1, :3]; vif = (neon[y0:y1, x0:x1] > 0) | (bloc.min(-1) > 170)
            m = cv2.dilate((vif & ~tb.astype(bool)).astype(np.uint8), np.ones((17, 17), np.uint8)).astype(bool)
            yy, xx = np.mgrid[y0:y1, x0:x1]; m &= (xx - 268) ** 2 + (yy - 380) ** 2 < 198 ** 2   # dans le cercle seulement
            if nom == 'Nanamagari': m[430 - y0:495 - y0, 410 - x0:470 - x0] = True   # reste du « 直 » collé au bord du cercle
            m &= (xx - 268) ** 2 + (yy - 380) ** 2 < 198 ** 2
            src = np.array(Image.open('in/' + f).convert('RGBA'))[y0:y1, x0:x1, :3].astype(int)
            m &= np.abs(a[y0:y1, x0:x1, :3].astype(int) - src).max(-1) < 14   # jamais le texte français posé : seulement ce qui vient de l'original
            garde = cv2.dilate(tb, np.ones((5, 5), np.uint8)).astype(bool) & ~m; orig = a[y0:y1, x0:x1, :3].copy()
            mk = np.zeros(a.shape[:2], np.uint8); mk[y0:y1, x0:x1] = m; lama_ia(a, mk)   # fond photo assombri : LaMa, puis le tracé d'origine par-dessus
            b2 = a[y0:y1, x0:x1, :3]; hb = cv2.cvtColor(np.ascontiguousarray(b2), cv2.COLOR_RGB2HSV)
            reste = (m & (hb[..., 1] > 110) & (hb[..., 2] > 110)).astype(np.uint8)   # LaMa prolonge parfois le jaune voisin
            if reste.any(): b2[:] = cv2.inpaint(np.ascontiguousarray(b2), cv2.dilate(reste, np.ones((7, 7), np.uint8)) & m.astype(np.uint8), 7, cv2.INPAINT_TELEA)
            b2[garde] = orig[garde]; a[y0:y1, x0:x1, :3] = b2; a[..., 3] = al
            if nom == 'Nanamagari':   # le jaune du « 直 » touche l'anneau du cercle : inpainting classique sur tout le jaune de ce coin
                X0, Y0, X1, Y1 = 395, 420, 470, 484; z = np.ascontiguousarray(a[Y0:Y1, X0:X1, :3]); hz = cv2.cvtColor(z, cv2.COLOR_RGB2HSV)
                j = cv2.dilate(((hz[..., 1] > 80) & (hz[..., 2] > 90)).astype(np.uint8), np.ones((5, 5), np.uint8))
                a[Y0:Y1, X0:X1, :3] = cv2.inpaint(z, j, 9, cv2.INPAINT_TELEA)
                # l'anneau et le fond hors du cercle dans ce coin : repris de la base nettoyée (anneau redessiné), avant le « L »
                base = np.array(Image.open('lama/' + f).convert('RGB')); yy2, xx2 = np.mgrid[:a.shape[0], :a.shape[1]]
                hors = ((xx2 - 268.6) ** 2 + (yy2 - 375.5) ** 2 >= 199 ** 2) & (xx2 >= 395) & (xx2 < 474) & (yy2 >= 420) & (yy2 < 510)
                a[..., :3][hors] = base[hors]
            if nom == 'Sadamine':   # deux restes du « S字 » à gauche et sous le V : fond sombre uni, inpainting classique sur ces deux petites zones
                mk2 = np.zeros(a.shape[:2], np.uint8); mk2[480:553, 278:312] = 1; mk2[507:518, 333:343] = 1
                a[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3]), mk2, 6, cv2.INPAINT_TELEA)
            img = Image.fromarray(a)
        yield f, img
    tv = G._reprendre('tips_voitures', [("    for n, mot, deg, fort in [('CarLayout_Speed', 'rapides', ROSE, 'Vitesse de pointe en ligne droite'),\n"
                                         "                              ('CarLayout_Technical',", "    for n, mot, deg, fort in [('CarLayout_Technical',")])()
    f, img = next(tv); yield f, img   # seule l'astuce « voitures techniques » existe en 2.10

def _effacer(a, boites, pad=6):
    """Efface entièrement chaque boîte (lettres, contours, ombres) par LaMa ; les boîtes sont (x0, y0, x1, y1) ou des polygones."""
    al = a[..., 3].copy(); mk = np.zeros(a.shape[:2], np.uint8)
    for b in boites:
        if len(b) == 4 and not hasattr(b[0], '__len__'):
            x0, y0, x1, y1 = b; mk[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad] = 1
        else: cv2.fillPoly(mk, [np.array(b, np.int32)], 1); mk = cv2.dilate(mk, np.ones((2 * pad + 1, 2 * pad + 1), np.uint8))
    lama_ia(a, mk); a[..., 3] = al; return a

def _masque_contour(a, box, seuil=212, ombre=(9, 11), dil=4):
    """Masque serré d'un lettrage cerné de blanc : le contour blanc, l'intérieur qu'il enferme (lettre par lettre), une petite marge
    et l'ombre portée. Les dessins et les éléments graphiques autour ne sont pas pris."""
    x0, y0, x1, y1 = box; z = a[y0:y1, x0:x1, :3].astype(int)
    bl = (z.min(-1) > seuil).astype(np.uint8); bl = cv2.morphologyEx(bl, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    pl = bl.copy(); h, w = pl.shape; ff = np.zeros((h + 2, w + 2), np.uint8); inv = (1 - pl).astype(np.uint8)
    # trous = zones non blanches que le bord de la boîte n'atteint pas
    n_, lab = cv2.connectedComponents(inv, connectivity=4); bord = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    trous = ~np.isin(lab, list(bord)) & (inv > 0); m = ((pl > 0) | trous).astype(np.uint8)
    m = cv2.dilate(m, np.ones((2 * dil + 1, 2 * dil + 1), np.uint8)); out = m.copy()
    for k in range(1, max(ombre) + 1):
        dx, dy = round(ombre[0] * k / max(ombre)), round(ombre[1] * k / max(ombre))
        out[dy:, dx:] |= m[:h - dy, :w - dx]
    M = np.zeros(a.shape[:2], np.uint8); M[y0:y1, x0:x1] = out; return M

def _masque_coeur(a, box, cond, dil=12, ombre=(12, 14), ymin=None, sauf=(), proteger=None):
    """Masque serré : le remplissage coloré des lettres (cond sur les pixels RGB), élargi de dil pour prendre contours blanc et
    noir, plus l'ombre portée. Seuls les pixels proches des lettres sont pris : dessins et décor autour restent."""
    x0, y0, x1, y1 = box; z = a[y0:y1, x0:x1, :3].astype(int); m = cond(z).astype(np.uint8)
    if ymin is not None: m[:max(0, ymin - y0)] = 0
    for sx0, sy0, sx1, sy1 in sauf: m[max(0, sy0 - y0):max(0, sy1 - y0), max(0, sx0 - x0):max(0, sx1 - x0)] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * dil + 1, 2 * dil + 1))); h, w = m.shape; out = m.copy()
    for k in range(1, max(abs(ombre[0]), ombre[1]) + 1):
        dx, dy = round(ombre[0] * k / max(abs(ombre[0]), ombre[1])), round(ombre[1] * k / max(abs(ombre[0]), ombre[1]))
        if dx >= 0: out[dy:, dx:] |= m[:h - dy, :w - dx]
        else: out[dy:, :w + dx] |= m[:h - dy, -dx:]
    if proteger is not None: out = m | (out & ~proteger(z).astype(np.uint8))   # l'ombre ne mange pas le dessin protégé
    M = np.zeros(a.shape[:2], np.uint8); M[y0:y1, x0:x1] = out; return M

def ORANGE_(z): return (z[..., 0] > 195) & (z[..., 0] - z[..., 1] > 45) & (z[..., 2] < 100)
def BLANC_P(z): return z.min(-1) > 200
def GRIS_CLAIR(z): return (z.min(-1) > 170) & (z.max(-1) - z.min(-1) < 45)
def VERT_J(z): return (z[..., 1] > 170) & (z[..., 1] - z[..., 2] > 90) & (z[..., 0] < z[..., 1] + 15)
def ORANGE_J(z): return ORANGE_(z) | ((z[..., 0] > 220) & (z[..., 1] > 160) & (z[..., 2] < 70))
def VERT_P(z): return ((z[..., 1] > z[..., 0] + 25) & (z[..., 1] > 80)) | ((z.max(-1) < 60) & (z[..., 1] >= z[..., 0]))
def OR_P(z): return (z[..., 0] > 140) & (z[..., 1] > 85) & (z[..., 2] < 130) & (z[..., 0] > z[..., 2] + 60)
def ROSE_(z): return (z[..., 0] > 190) & (z[..., 2] > 140) & (z[..., 1] < 150)
def OR_P2(z): return (z[..., 0] > 95) & (z[..., 1] > 55) & (z[..., 2] < 110) & (z[..., 0] > z[..., 2] + 45) & (z[..., 0] >= z[..., 1])
def ROUGE_O(z): return (z[..., 0] > 195) & (z[..., 0] - z[..., 1] > 95) & (z[..., 2] < 100)

def _poser_h(img, bloc, x0, y0, x1, y1, cmin=0.62, ancre='c'):
    """Pose le bloc à la hauteur de la boîte, en le condensant horizontalement (jusqu'à cmin) avant de le réduire."""
    bloc = bloc.crop(bloc.getbbox()); W, H = x1 - x0, y1 - y0
    k = H / bloc.height; w = bloc.width * k; sx = min(1.0, W / w)
    if sx < cmin: k *= sx / cmin; w = bloc.width * k; sx = min(1.0, W / w)
    b = bloc.resize((max(1, int(bloc.width * k * sx)), max(1, int(bloc.height * k))), Image.LANCZOS)
    xx = x0 + (W - b.width) // 2 if ancre == 'c' else (x0 if ancre == 'g' else x1 - b.width)
    img.alpha_composite(b, (int(xx), int(y0 + (H - b.height) // 2)))

def _style(txt, t, deg, couches, it=0.18, police='gothique', ombre_=(4, 5, 4, 0.6), halo=None, ang=0, sx=1.0):
    """Une ligne : couches de contours (du plus large au plus fin), dégradé, halo, ombre portée, inclinaison."""
    c = texte_couches(txt, police, t, couches, deg, it); c = c.crop(c.getbbox())
    if sx != 1.0: c = c.resize((int(c.width * sx), c.height), Image.LANCZOS)
    if halo: c = F.lueur(c, halo[0], halo[1], halo[2] if len(halo) > 2 else 1.3, 2)
    if ombre_: c = F.ombre(c, ombre_[0], ombre_[1], ombre_[2], (0, 0, 0), ombre_[3])
    return c.rotate(ang, Image.BICUBIC, expand=True) if ang else c

def _relief(txt, t, remplir, traits, extru=None, it=0.2, police='gothique', grain=0.0, halo=None):
    """Lettrage d'affiche : remplissage libre (fonction (h, w) -> RGB), traits empilés [(couleur, épaisseur)] du plus près
    au plus loin, extrusion (dx, dy, couleur) façon relief, grain facultatif, halo (couleur, rayon)."""
    g = texte_couches(txt, police, t, [], [(0, (255, 255, 255)), (1, (255, 255, 255))], it); g = g.crop(g.getbbox())
    P = sum(w for _, w in traits) + (max(abs(extru[0]), abs(extru[1])) if extru else 0) + 6
    A = np.zeros((g.height + 2 * P, g.width + 2 * P), np.float32); A[P:P + g.height, P:P + g.width] = np.array(g)[..., 3] / 255.0
    H, W = A.shape; out = np.zeros((H, W, 4), np.float32)
    def disque(r): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    couches = []; r = 0
    for col, w in traits: r += w; couches.append((col, cv2.dilate(A, disque(r))))
    def poser(col_img, al):
        a0 = out[..., 3:4]; al = al[..., None]
        out[..., :3] = col_img * al + out[..., :3] * (1 - al); out[..., 3:4] = al + a0 * (1 - al)
    if extru:
        dx, dy, col = extru; base = couches[-1][1] if couches else A
        n = max(abs(dx), abs(dy))
        for k in range(n, 0, -1):
            M = np.float32([[1, 0, dx * k / n], [0, 1, dy * k / n]]); poser(np.full((H, W, 3), col, np.float32), cv2.warpAffine(base, M, (W, H)))
    for col, m in reversed(couches): poser(np.full((H, W, 3), col, np.float32), m)
    rgb = remplir(H, W).astype(np.float32)
    if grain: rgb = np.clip(rgb * (1 - grain * np.random.default_rng(3).random((H, W, 1))), 0, 255)
    poser(rgb, A)
    out[..., 3] *= 255; img = Image.fromarray(out.clip(0, 255).astype(np.uint8)); img = img.crop(img.getbbox())
    if halo: img = F.lueur(img, halo[0], halo[1], 1.3, 2)
    return img

def _deg2d(haut_g, bas_d, milieu=None):
    """Remplissage en dégradé diagonal (haut-gauche -> bas-droite), avec une couleur médiane facultative."""
    def f(H, W):
        yy, xx = np.mgrid[:H, :W]; t = (xx / max(1, W) * 0.65 + yy / max(1, H) * 0.35)[..., None]
        a, b = np.array(haut_g, np.float32), np.array(bas_d, np.float32)
        if milieu is None: return a * (1 - t) + b * t
        m = np.array(milieu, np.float32); return np.where(t < 0.5, a * (1 - 2 * t) + m * 2 * t, m * (2 - 2 * t) + b * (2 * t - 1))
    return f

def _degv(*arrets):
    """Remplissage en dégradé vertical : arrêts (position, couleur)."""
    def f(H, W):
        y = np.linspace(0, 1, H)[:, None]; ps = [p for p, _ in arrets]; out = np.zeros((H, W, 3), np.float32)
        for c in range(3): out[..., c] = np.interp(y, ps, [col[c] for _, col in arrets])
        return out
    return f

def _txt(lignes, t, deg, cont=(80, 5, 0), ext=(255, 255, 255), it=0.18, inter=1.0, ang=0, halo=None, align='c', police='gothique'):
    """Bloc de lignes : dégradé vertical, cerne sombre puis liseré clair (style des affiches), halo et rotation facultatifs."""
    cs = []
    for l in lignes:
        tt = t[1] if isinstance(t, tuple) and l is lignes[-1] and len(t) > 1 else (t[0] if isinstance(t, tuple) else t)
        couches = ([(ext, max(3, tt // 9))] if ext else []) + [(cont, max(2, tt // 13))]
        c = texte_couches(l, police, tt, couches, deg, it); cs.append(c.crop(c.getbbox()))
    pas = int(max(c.height for c in cs) * inter); bw = max(c.width for c in cs)
    b = Image.new('RGBA', (bw + 20, pas * (len(cs) - 1) + cs[-1].height + 20), (0, 0, 0, 0))
    for j, c in enumerate(cs):
        x = (bw - c.width) // 2 if align == 'c' else (0 if align == 'g' else bw - c.width)
        b.alpha_composite(c, (10 + x, 10 + j * pas))
    if halo: b = F.lueur(b, halo, 8, 1.3, 2)
    b = F.ombre(b, 3, 4, 3, (0, 0, 0), 0.6)
    return b.rotate(ang, Image.BICUBIC, expand=True) if ang else b

def affiches_210():
    """(15/12, 2.10) Affiches d'astuces de la saison 3 : NewSeason 01 à 03 (refaites en rouge pour la 2.10) et défi Bunta 2
    (même affiche qu'en 1.50, à peine décalée : code validé de tips_bunta_saison). Logos, titre du jeu et captures d'écran gardés."""
    T = 'Common__Tips__Texture__T_Tips_%s.png'
    BL = [(0, (255, 255, 255)), (1, (232, 232, 236))]
    OR = [(0, (255, 255, 235)), (0.45, (255, 220, 90)), (1, (245, 120, 10))]
    ROUGE = [(0, (255, 250, 245)), (0.5, (255, 120, 90)), (1, (215, 20, 10))]
    # défi Bunta 2 : LaMa des boîtes de tips_bunta_saison, puis son code
    f = T % 'BuntaChallenge_Tips_02'
    if not os.path.exists(os.path.join(ICI, 'lama', f)):
        a = lire_in(f); mk = np.zeros(a.shape[:2], np.uint8); mk[59:139, 137:1153] = 1; lama_ia(a, mk); Image.fromarray(a).save(os.path.join(ICI, 'lama', f))
    tb = G._reprendre('tips_bunta_saison', [("'BuntaChallenge_Tips_01.png'", "'BuntaChallenge_Tips_02.png'"), ("'BuntaChallenge_Tips_03.png'", "'BuntaChallenge_Tips_02.png'"),
                                            ("    # nouvelle saison 2", "    return\n    # nouvelle saison 2")])()
    yield list(tb)[1]   # 2e passage = le vrai bloc « défi Bunta 2 » (les deux autres tournent sur la même image, écartés)
    # NewSeason 01 : grand titre (rouge -> orange en diagonale, grain, épais trait blanc, bord rouge sombre, relief), accroche verticale
    f = T % 'NewSeason_01'; a = _effacer(lire_in(f), [(205, 525, 1240, 708), (15, 10, 165, 545)], pad=8); img = Image.fromarray(a)
    titre = _relief('La saison 3 commence !', 170, _deg2d((235, 25, 15), (255, 200, 40), (245, 90, 20)), [((255, 255, 255), 9), ((110, 10, 5), 5)],
                    extru=(7, 9, (70, 5, 0)), it=0.25, grain=0.18, halo=((255, 120, 20), 10))
    titre = titre.rotate(4, Image.BICUBIC, expand=True); _poser_h(img, titre, 215, 535, 1235, 705, cmin=0.75)
    acc = _txt(["L'esprit d'équipe", 'vers une nouvelle scène'], 44, BL, cont=(120, 0, 0), ext=None, it=0.1, ang=-90, halo=(200, 20, 10))
    _poser_h(img, acc, 20, 15, 160, 540, cmin=0.9); yield f, img
    # NewSeason 02 : bandeaux (dégradé or, trait brun, liseré orange), accroches blanches en relief sur les photos
    f = T % 'NewSeason_02'
    a = _effacer(lire_in(f), [(30, 42, 578, 104), (66, 108, 572, 168), (738, 46, 1050, 96), (756, 96, 1255, 172),
                              [(150, 470), (455, 425), (565, 500), (555, 590), (195, 600)], [(930, 395), (1225, 335), (1262, 400), (1260, 440), (975, 458)],
                              (688, 588, 1210, 668)], pad=7)
    img = Image.fromarray(a)
    OR2 = _degv((0, (255, 255, 230)), (0.45, (255, 225, 80)), (1, (250, 130, 10)))
    PALE = _degv((0, (255, 255, 255)), (0.6, (255, 250, 220)), (1, (255, 225, 140)))
    def bande(txt, remp, t=90): return _relief(txt, t, remp, [((50, 15, 5), 8), ((255, 165, 30), 6)], extru=(3, 4, (40, 10, 0)), it=0.2)
    _poser_h(img, bande('Des duels encore plus intenses', OR2), 35, 46, 575, 102)
    _poser_h(img, bande('Système de duel réajusté !', PALE), 70, 112, 570, 166)
    _poser_h(img, bande('Le contre-la-montre', PALE), 742, 50, 1045, 92, ancre='g')
    _poser_h(img, bande('entre dans une nouvelle saison !', OR2), 760, 102, 1252, 170)
    BLANC_ = _degv((0, (255, 255, 255)), (1, (240, 240, 240)))
    def accroche(lignes, tailles, halo, ang, decal):
        cs = [_relief(l, t, BLANC_, [((30, 10, 5), 6)], extru=(6, 7, (20, 5, 0)), it=0.18) for l, t in zip(lignes, tailles)]
        W_ = max(c.width + d for c, d in zip(cs, decal)); H_ = sum(int(c.height * 0.88) for c in cs) + 20
        b = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); y = 0
        for c, d in zip(cs, decal): b.alpha_composite(c, (d, y)); y += int(c.height * 0.88)
        if halo: b = F.lueur(b, halo, 10, 1.2, 2)
        return b.rotate(ang, Image.BICUBIC, expand=True)
    _poser_h(img, accroche(['Découvre des duels', 'encore plus aboutis !'], (70, 100), (255, 110, 20), 8, (0, 40)), 152, 428, 562, 596, cmin=0.8)
    _poser_h(img, accroche(['Signe ton meilleur temps', 'sur une nouvelle scène !'], (70, 70), (255, 90, 20), 10, (0, 50)), 928, 332, 1265, 462, cmin=0.8)
    _poser_h(img, accroche(['Les records de la saison 2', 'restent dans tes données !'], (70, 70), (30, 210, 100), 0, (0, 70)), 690, 588, 1208, 668, cmin=0.8)
    yield f, img    # NewSeason 03 : tout effacé (lettres, contours, lueurs), puis bulle noire, titre blanc en relief, légendes, pied bleu
    f = T % 'NewSeason_03'
    a = _effacer(lire_in(f), [(452, 82, 955, 172), (452, 198, 833, 240), (232, 236, 1048, 318), (108, 500, 404, 572), (444, 482, 840, 582),
                              (932, 502, 1168, 572), (100, 612, 815, 694)], pad=8)
    img = Image.fromarray(a); BLANC_ = _degv((0, (255, 255, 255)), (1, (238, 238, 238)))
    NOIRP = _degv((0, (35, 35, 35)), (1, (20, 20, 20)))
    def lignes(ls, t, remp, traits, it=0.0, halo=None, extru=None, inter=0.95):
        cs = [_relief(l, t, remp, traits, extru=extru, it=it) for l in ls]; W_ = max(c.width for c in cs)
        b = Image.new('RGBA', (W_, sum(int(c.height * inter) for c in cs) + 10), (0, 0, 0, 0)); y = 0
        for c in cs: b.alpha_composite(c, ((W_ - c.width) // 2, y)); y += int(c.height * inter)
        return F.lueur(b, halo, 8, 1.3, 2) if halo else b
    _poser_h(img, lignes(['Que deviennent mes données', 'au changement de saison… ?'], 60, NOIRP, [], inter=1.15), 470, 88, 945, 168, cmin=0.8)
    _poser_h(img, lignes(['Même quand la saison change,'], 60, BLANC_, [((40, 10, 0), 5)], it=0.15), 460, 202, 826, 236)
    _poser_h(img, lignes(['tes données sont conservées !'], 100, BLANC_, [((25, 10, 5), 8)], it=0.22, extru=(5, 6, (30, 5, 0)), halo=(255, 130, 20)), 238, 238, 1044, 316)
    for (x0, y0, x1, y1), ls in [((112, 504, 400, 568), ['Tuning et déco', 'conservés !']),
                                 ((448, 486, 836, 578), ['Continue à progresser depuis', 'ton grade et tes rangs', 'de la saison passée !']),
                                 ((936, 506, 1164, 568), ['Nom de pilote', 'modifiable à nouveau !'])]:
        _poser_h(img, lignes(ls, 60, BLANC_, [((40, 15, 0), 5)], halo=(240, 120, 20)), x0, y0, x1, y1, cmin=0.75)
    BLEU_ = _degv((0, (230, 245, 255)), (0.5, (120, 190, 255)), (1, (30, 90, 230)))
    _poser_h(img, lignes(['Détails sur le site officiel !'], 100, BLEU_, [((10, 20, 70), 6), ((255, 255, 255), 5)], it=0.22, extru=(4, 5, (5, 10, 40))), 105, 616, 812, 692)
    yield f, img
def _bloc(imgs, inter=0.92, align='c'):
    """Empile des lignes déjà rendues."""
    W_ = max(c.width for c in imgs); H_ = sum(int(c.height * inter) for c in imgs[:-1]) + imgs[-1].height
    b = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); y = 0
    for c in imgs:
        x = (W_ - c.width) // 2 if align == 'c' else (0 if align == 'g' else W_ - c.width); b.alpha_composite(c, (x, y)); y += int(c.height * inter)
    return b

def _ligne2(blocs, ang=0, dy=0):
    """Blocs côte à côte, alignés par le bas (comme « ランキング » + « に参加しよう！ »), puis inclinés."""
    W_ = sum(b.width for b in blocs); H_ = max(b.height for b in blocs); img = Image.new('RGBA', (W_, H_ + dy), (0, 0, 0, 0)); x = 0
    for b in blocs: img.alpha_composite(b, (x, H_ - b.height)); x += b.width - 6
    return img.rotate(ang, Image.BICUBIC, expand=True) if ang else img

def _mixte(txt, blanc, t, remp_a, remp_b, traits, extru=None, it=0.2, police='gothique'):
    """Une ligne en deux couleurs : la partie « blanc » (sous-chaîne) en remp_b, le reste en remp_a (mêmes contours)."""
    A = _relief(txt, t, remp_a, traits, extru=extru, it=it, police=police); B = _relief(txt, t, remp_b, traits, extru=extru, it=it, police=police)
    from uitexte import POLICES
    from PIL import ImageFont
    fo = ImageFont.truetype(POLICES.get(police, police), t); L = fo.getlength(txt); k0 = txt.index(blanc)
    x0 = int(A.width * fo.getlength(txt[:k0]) / L); x1 = int(A.width * fo.getlength(txt[:k0 + len(blanc)]) / L)
    A.paste(B.crop((x0, 0, x1, B.height)), (x0, 0)); return A

def equipe_affiches_210():
    """(15/12, 2.10) Affiches d'astuces des équipes (Team 01 à 04), refaites après relecture : chaque zone de texte japonais est
    entièrement effacée (lettres, contours, ombres), puis le français reprend le style de chaque bloc : titres blancs cernés de noir
    en relief, accroches jaune-orange cernées de brun, mises en avant vert citron cernées de noir, texte noir fin (NewRodin B, sans
    contour) sur les bandeaux jaunes. Les plaques « チーム頭文字DAC » et le clavier kana des captures restent tels quels."""
    T = 'Common__Tips__Texture__T_Tips_Team_%s.png'
    BLANC_ = _degv((0, (255, 255, 255)), (1, (232, 232, 232)))
    JO_ = _degv((0, (255, 248, 140)), (0.45, (255, 205, 30)), (1, (245, 105, 10)))
    LIME_ = _degv((0, (250, 255, 205)), (1, (180, 238, 20)))
    NOIR_ = _degv((0, (22, 22, 22)), (1, (22, 22, 22)))
    GRIS_ = _degv((0, (225, 225, 225)), (1, (190, 190, 190)))
    def titre(l, remp=BLANC_, t=110, it=0.2): return _bloc([_relief(x, t, remp, [((12, 12, 12), 10)], extru=(4, 6, (0, 0, 0)), it=it) for x in (l if isinstance(l, list) else [l])])
    def accent(l, remp=JO_, bord=(55, 20, 0), t=110): return _bloc([_relief(x, t, remp, [(bord, 8)], extru=(4, 6, (0, 0, 0)), it=0.22) for x in (l if isinstance(l, list) else [l])])
    def lime(l, t=110, ang=0):
        b = _bloc([_relief(x, t, LIME_, [((10, 10, 10), 9)], extru=(4, 6, (0, 0, 0)), it=0.2) for x in (l if isinstance(l, list) else [l])])
        return b.rotate(ang, Image.BICUBIC, expand=True) if ang else b
    def noir(l, ang=0):   # texte des bandeaux jaunes : noir, sans contour, graisse moyenne
        b = _bloc([_relief(x, 110, NOIR_, [], it=0.18, police='gothique_b') for x in (l if isinstance(l, list) else [l])], 0.98)
        return b.rotate(ang, Image.BICUBIC, expand=True) if ang else b
    def petit(l, remp=BLANC_): return _relief(l, 60, remp, [((10, 10, 10), 5)], it=0.08, police='gothique_b')
    def faire(f, zones):
        a = _effacer(lire_in(f), [z[0] for z in zones], pad=7); img = Image.fromarray(a)
        for z in zones:
            (x0, y0, x1, y1), bloc = (z[3] if len(z) > 3 else z[0]), z[1]; _poser_h(img, bloc, x0, y0, x1, y1, cmin=z[2] if len(z) > 2 else 0.7)
        return img
    yield T % '01', faire(T % '01', [
        ((745, 14, 1172, 86), titre('Nouveau système', t=90)), ((612, 72, 1288, 200), accent('Les équipes', t=150), 0.85),
        ((205, 292, 800, 460), lime(['Forme une équipe', "avec d'autres pilotes !"], ang=6)),
        ((1300, 180, 1848, 325), noir(['Gagne des récompenses', "en points d'équipe !"], ang=6)),
        ((140, 532, 635, 675), noir(['Personnalise', 'ton équipe !'], ang=4), 0.7, (165, 556, 610, 664)),
        ((1322, 610, 1795, 755), noir(['Affronte des équipes rivales', "en ligue d'équipe !"], ang=4))])
    yield T % '02', faire(T % '02', [
        ((410, 30, 1500, 154), titre("Les points d'équipe, c'est quoi ?")), ((620, 224, 1312, 316), accent('À gagner dans tous les modes !')),
        ((180, 423, 412, 480), petit('Duel en ligne')), ((470, 423, 645, 480), petit('Histoire')), ((712, 423, 892, 480), petit('Duel en salle')),
        ((266, 498, 472, 554), petit('Théorie de la vitesse')), ((546, 498, 778, 554), petit('Contre-la-montre')),
        ((362, 578, 525, 617), petit('Bonus quotidien', GRIS_)), ((358, 633, 545, 670), petit('Bonus hebdomadaire', GRIS_)),
        ((352, 688, 540, 727), petit('Jouer en Théorie de la vitesse', GRIS_)), ((343, 746, 560, 787), petit('Bonus victoire rival niv. 4', GRIS_)),
        ((272, 848, 368, 882), petit('Points de contribution', GRIS_)), ((266, 903, 442, 947), petit("Total des points d'équipe", GRIS_)),
        ((792, 603, 968, 657), lime('En les gagnant', t=70)),
        ((1088, 406, 1612, 480), titre("Récompenses en points d'équipe")), ((1272, 476, 1448, 530), titre('à gagner !')),
        ((1192, 696, 1518, 742), titre("Selon tes points d'équipe")), ((1102, 741, 1608, 820), titre('le classement évolue !')),
        ((1112, 846, 1222, 870), petit("Pts d'équipe")), ((1296, 846, 1404, 870), petit("Pts d'équipe")), ((1470, 846, 1582, 870), petit("Pts d'équipe")),
        ((1098, 903, 1585, 974), titre('1353e  →  155e  →  40e', _degv((0, (255, 255, 255)), (0.5, (245, 220, 170)), (1, (190, 150, 90)))))])
    yield T % '03', faire(T % '03', [
        ((450, 30, 1472, 154), titre("La ligue d'équipe, c'est quoi ?")),
        ((478, 230, 1402, 310), accent('Ton rang final de la manche décide de ta ligue !')),
        ((212, 350, 752, 444), titre(["La somme des points d'équipe", 'des membres fait le classement !'])),
        ((293, 623, 337, 647), petit('SEGA')), ((452, 625, 508, 649), petit('SEGA2')), ((622, 625, 673, 649), petit('SEGA3')),
        ((316, 763, 468, 797), petit("Points d'équipe")), ((313, 808, 447, 842), petit('Rang en ligue')),
        ((503, 796, 648, 844), titre('1000e', _degv((0, (255, 255, 255)), (0.5, (245, 220, 170)), (1, (190, 150, 90))))),
        ((300, 860, 628, 930), titre("Au-delà d'un certain rang,")), ((255, 920, 695, 1000), lime('montée de ligue !')),
        ((852, 883, 1685, 977), titre('Vise une ligue plus haute !')),
        ((858, 497, 920, 515), petit('Basic')), ((986, 475, 1046, 493), petit('Bronze')), ((1121, 450, 1180, 469), petit('Silver')),
        ((1258, 427, 1320, 447), petit('Gold')), ((1400, 405, 1470, 424), petit('Platinum')), ((1555, 379, 1625, 399), petit('Master'))])
    def bas(txt, motif): return _mixte(txt, motif, 110, LIME_, BLANC_, [((10, 10, 10), 9)], extru=(4, 6, (0, 0, 0)), it=0.2)
    yield T % '04', faire(T % '04', [
        ((420, 30, 1492, 154), titre('Comment rejoindre une équipe ?')),
        ((222, 220, 748, 330), accent('Crée une équipe !', t=140), 0.8), ((1188, 220, 1712, 330), accent('Rejoins une équipe !', t=140), 0.8),
        ((408, 525, 738, 630), titre(['En créant une équipe,', "tu deviens chef d'équipe !"])),
        ((138, 696, 388, 750), lime("Gestion d'équipe")), ((878, 636, 1042, 720), lime(['Les deux', 'sont possibles !'])),
        ((108, 890, 842, 960), bas("Donne ton « Numéro D » à d'autres pilotes !", '« Numéro D »')),
        ((1058, 890, 1822, 960), bas('Entre un « Numéro D » pour rejoindre une équipe !', '« Numéro D »')),
        ((160, 756, 208, 777), petit('Numéro D')), ((542, 795, 633, 820), petit('Afficher')), ((670, 795, 768, 820), petit('Modifier')),
        ((343, 363, 458, 380), petit("Saisis le nom de l'équipe")), ((1312, 455, 1452, 474), petit('Saisis le Numéro D')),
        ((1413, 563, 1512, 594), petit('Effacer')), ((1437, 622, 1493, 657), petit('Envoyer')), ((1413, 686, 1512, 714), petit('Retour au menu')),
        ((1643, 696, 1778, 724), petit('Choisis et valide avec START'))])
def hotversion_210():
    """(15/12, 2.10) Collab Hot Version (affiches HV 01 à 04), refaites après relecture. Termes des tables de textes : « Légende des cols »
    (峠最強伝説), « Maô » (魔王), classes FR / FF / 4WD / Open. Chaque bloc japonais est effacé en entier (lettres, contours, lueurs) ;
    le logo Hot Version, le titre du jeu, les mentions légales, « Set Me Free Babe » et les captures restent ceux de l'original."""
    T = 'Common__Tips__Texture__T_Tips_HV_%s.png'
    BL = _degv((0, (255, 255, 255)), (1, (235, 235, 235)))
    JA = _degv((0, (255, 255, 130)), (1, (255, 236, 0)))
    OR = _degv((0, (255, 240, 110)), (0.5, (255, 165, 20)), (1, (235, 75, 10)))
    RO = _degv((0, (255, 130, 90)), (0.5, (240, 40, 30)), (1, (195, 10, 20)))
    ROUGE_S = _degv((0, (230, 45, 45)), (1, (180, 15, 25)))
    OR_M = _degv((0, (255, 242, 195)), (0.5, (228, 178, 82)), (1, (155, 100, 28)))
    CHROME = _degv((0, (255, 255, 255)), (0.48, (200, 200, 205)), (0.52, (115, 115, 120)), (1, (240, 240, 245)))
    def L(txts, t, remp, traits, extru=(4, 6, (0, 0, 0)), it=0.15, police='gothique', ang=0, halo=None, inter=0.92):
        b = _bloc([_relief(x, t, remp, traits, extru=extru, it=it, police=police) for x in (txts if isinstance(txts, list) else [txts])], inter)
        if halo: b = F.lueur(b, halo[0], halo[1], 1.3, 2)
        return b.rotate(ang, Image.BICUBIC, expand=True) if ang else b
    def blanc(t, ang=0, police='gothique'): return L(t, 70, BL, [((10, 10, 10), 6)], extru=(3, 4, (0, 0, 0)), it=0.1, ang=ang, police=police)
    PIL = ((1402, 20, 1648, 50), L('Hot Version ×DAC', 40, JA, [((20, 20, 20), 3)], extru=None, it=0.0), 0.8)
    def faire(f, zones, effacer=None, glyphes=None, garder=((1390, 52, 1665, 76),), contours=(), apres=None, restaurer=(), texte_legal=None):
        a = lire_in(f); o_ = a.copy()
        if contours:   # lettrages cernés de blanc posés sur un dessin : on n'efface que les lettres
            al = a[..., 3].copy(); mk = np.zeros(a.shape[:2], np.uint8)
            for b_ in contours: mk |= _masque_coeur(a, b_[0], b_[1], **(b_[2] if len(b_) > 2 else {}))
            lama_ia(a, mk); a[..., 3] = al
            z2 = a[..., :3].astype(int); vif = ((ORANGE_(z2) | ((z2[..., 0] > 200) & (z2[..., 1] > 170) & (z2[..., 2] < 90)) | (z2.min(-1) > 215)) & (mk > 0)).astype(np.uint8)
            if vif.sum() > 30: lama_ia(a, cv2.dilate(vif, np.ones((15, 15), np.uint8)) & mk); a[..., 3] = al
            g0 = cv2.cvtColor(np.ascontiguousarray(o_[..., :3]), cv2.COLOR_RGB2GRAY).astype(int); fond = cv2.medianBlur(g0.astype(np.uint8), 61).astype(int)
            zo = o_[..., :3].astype(int); vert = (zo[..., 1] > zo[..., 0] + 25) & (zo[..., 1] > 90)
            pres = cv2.dilate(mk, np.ones((61, 61), np.uint8)) > 0
            omb = (pres & (mk == 0) & (g0 < fond - 35) & (g0 < 75) & ~vert).astype(np.uint8)
            omb = cv2.morphologyEx(omb, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
            if omb.sum() > 50: lama_ia(a, cv2.dilate(omb, np.ones((9, 9), np.uint8))); a[..., 3] = al; mk = mk | cv2.dilate(omb, np.ones((9, 9), np.uint8))
            # harmonisation : LaMa assombrit souvent la zone (il étire l'ombre des lettres) ; on ramène la luminosité locale du fond
            # repeint à celle du fond d'origine visible autour (moyennes gaussiennes larges, pixels effacés exclus de la référence)
            vis = ((mk == 0) & ~vert).astype(np.float32); m3 = (mk > 0) & ~vert
            ref = cv2.GaussianBlur(zo.astype(np.float32) * vis[..., None], (0, 0), 22) / (cv2.GaussianBlur(vis, (0, 0), 22)[..., None] + 1e-3)
            cur = cv2.GaussianBlur(a[..., :3].astype(np.float32) * m3[..., None], (0, 0), 22) / (cv2.GaussianBlur(m3.astype(np.float32), (0, 0), 22)[..., None] + 1e-3)
            gain = np.clip((ref.mean(-1) + 8) / (cur.mean(-1) + 8), 1.0, 1.35)[..., None]
            a[..., :3][m3] = np.clip(a[..., :3].astype(np.float32) * gain, 0, 255).astype(np.uint8)[m3]
        if glyphes:   # grands caractères sur photo : seulement les lettres, leurs contours et leur lueur (une boîte entière laisserait une tache)
            al = a[..., 3].copy(); z = a[..., :3].astype(int); mk = np.zeros(a.shape[:2], np.uint8)
            r, g, b_ = z[..., 0], z[..., 1], z[..., 2]
            lettre = ((r > 150) & (g < 100) & (b_ < 100)) | (z.min(-1) > 195) | ((r > 180) & (g > 130) & (b_ < 150)) | ((r > 130) & (g > 125) & (b_ < 110) & (r > b_ + 50)) | (z.max(-1) < 60)
            for x0, y0, x1, y1 in glyphes: mk[y0:y1, x0:x1] = lettre[y0:y1, x0:x1]
            mk = cv2.dilate(mk, np.ones((25, 25), np.uint8))
            for x0, y0, x1, y1 in glyphes: mk[:y0] = mk[:y0]; 
            lama_ia(a, mk); a[..., 3] = al
        a = _effacer(a, effacer if effacer is not None else [zz[0] for zz in zones], pad=7)
        if apres: apres(a, o_, None)
        for x0, y0, x1, y1 in tuple(garder) + tuple(restaurer): a[y0:y1, x0:x1] = o_[y0:y1, x0:x1]   # URL, mentions, éléments graphiques : ceux de l'original
        if texte_legal:   # mentions sous une lueur effacée : on ne reprend de l'original que les lettres blanches (et leur liseré)
            x0, y0, x1, y1 = texte_legal; zl = o_[y0:y1, x0:x1, :3].astype(int)
            lt = cv2.dilate(((zl.min(-1) > 150) & (zl.max(-1) - zl.min(-1) < 60)).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
            a[y0:y1, x0:x1][lt] = o_[y0:y1, x0:x1][lt]
        img = Image.fromarray(a)
        for zz in zones:
            if zz[1] is None: continue
            (x0, y0, x1, y1), bloc = (zz[3] if len(zz) > 3 else zz[0]), zz[1]; _poser_h(img, bloc, x0, y0, x1, y1, cmin=zz[2] if len(zz) > 2 else 0.7)
        return img
    yield T % '01', faire(T % '01', [PIL, ((316, 16, 488, 76), L(['Image 16:9', 'plus percutante'], 40, BL, [((10, 10, 10), 3)], extru=None, it=0.0), 0.8),
        ((880, 405, 1820, 640), L(['Collab', 'en cours !'], 130, JA, [((10, 10, 10), 9), ((255, 255, 255), 7)], extru=(5, 7, (0, 0, 0)), it=0.12, inter=0.9), 0.85)],
        effacer=[(1402, 20, 1648, 50), (316, 16, 488, 76), (1640, 340, 1760, 395), (1742, 322, 1802, 398), (1480, 345, 1640, 400), [(900, 428), (1050, 402), (1200, 394), (1500, 368), (1830, 348), (1830, 645), (900, 645)]])
    def classe(txt, remp): return L(txt, 100, remp, [((255, 255, 255), 6)], extru=(3, 4, (0, 0, 0)), it=0.12, police='serif_gi')
    yield T % '02', faire(T % '02', [PIL,
        ((30, 110, 745, 560), F.lueur(L(['La Légende', 'des cols'], 170, _degv((0, (245, 60, 50)), (0.55, (215, 20, 30)), (1, (150, 5, 15))), [((255, 255, 255), 11)], extru=(5, 7, (70, 0, 0)), it=0.0, police='serif_g', inter=0.95), (255, 238, 40), 18, 1.6, 3), 0.75),
        ((30, 600, 745, 940), F.lueur(L('commence !', 190, _degv((0, (40, 40, 40)), (1, (8, 8, 8))), [], extru=None, it=0.0, police='serif_g'), (255, 238, 40), 18, 1.8, 3), 0.7),
        ((760, 150, 1095, 250), classe('Classe FR', _degv((0, (40, 40, 160)), (1, (110, 60, 220))))),
        ((1180, 80, 1520, 180), classe('Classe FF', _degv((0, (70, 180, 70)), (1, (20, 110, 40))))),
        ((780, 890, 1205, 985), classe('Classe 4WD', _degv((0, (255, 125, 220)), (1, (200, 30, 150))))),
        ((1295, 800, 1740, 897), classe('Classe Open', _degv((0, (255, 160, 50)), (1, (225, 60, 20))))),
        ((1240, 432, 1470, 512), blanc('Keiichi Tsuchiya en lice !', ang=12)),
        ((855, 465, 1655, 750), L(['Sauras-tu remporter', 'ce tournoi acharné ?'], 100, OR, [((45, 12, 0), 7), ((255, 255, 255), 6)], it=0.12, ang=12, police='serif_gi'), 0.8)],
        glyphes=[(30, 12, 460, 432), (35, 418, 588, 602), (28, 588, 732, 995)], restaurer=((612, 262, 945, 470), (612, 470, 840, 515)), texte_legal=(0, 936, 770, 1000), garder=((1390, 52, 1665, 76), (0, 1000, 770, 1080)),
        effacer=[(1402, 20, 1648, 50), (760, 150, 1095, 250), (1180, 80, 1520, 180), (778, 895, 1208, 990)],
        contours=[((1243, 415, 1490, 525), VERT_J, dict(dil=5, ombre=(3, 4))), ((835, 445, 1240, 775), ORANGE_J, dict(dil=16, ombre=(36, 42), sauf=((1180, 425, 1250, 475),), proteger=VERT_P)), ((1240, 445, 1680, 775), ORANGE_J, dict(dil=10, ombre=(10, 12), proteger=VERT_P)), ((770, 880, 1215, 995), ROSE_, dict(dil=12, ombre=(7, 9))), ((1285, 790, 1750, 905), ORANGE_, dict(dil=7, ombre=(5, 7)))])
    def fond_jaune(a, o, mk):
        """Image 3 : sous « アイテムをゲット！ », un aplat jaune bordé en bas par un coup de pinceau vert sombre ; LaMa y laisse l'ombre
        portée des lettres en traînées sombres. Les pixels effacés sont repeints : jaune de l'aplat au-dessus d'un bord de pinceau
        irrégulier (ligne y ≈ 900 à x 600, 875 à x 1300, ondulée et bruitée), vert sombre du pinceau en dessous, bord adouci."""
        z = o[..., :3].astype(int); jaune = (z[..., 0] > 200) & (z[..., 1] > 200) & (z[..., 2] < 90)
        J = np.median(z[jaune & (mk == 0)], 0)
        bas = z[880:975, 1320:1440].reshape(-1, 3); V = np.median(bas[bas.max(-1) < 90], 0)
        rng = np.random.default_rng(7); xs = np.arange(440, 1312)
        bruit = np.convolve(rng.normal(0, 6, len(xs) + 20), np.ones(7) / 7, mode='same')[10:-10]
        bord = 900 - (xs - 600) * 25 / 700 + 7 * np.sin(xs / 41.0) + 4 * np.sin(xs / 13.0 + 1) + bruit
        yy = np.arange(745, 975)[:, None]; t = np.clip((yy - bord[None, :] + 1.0) / 2.0, 0, 1)[..., None]
        coul = (J * (1 - t) + V * t).astype(np.uint8); m = mk[745:975, 440:1312] > 0
        # bord gauche (x < 540) : la zone était surtout vert sombre ; on y garde le choix sombre de LaMa pour ne pas tracer un bord droit
        lm = a[745:975, 440:1312, :3].astype(int); xx = np.arange(440, 1312)[None, :]
        jl = cv2.GaussianBlur(((lm[..., 0] > 150) & (lm[..., 1] > 140)).astype(np.float32), (0, 0), 6)
        gauche = (xx < 640) & (jl < 0.5)
        coul[gauche] = V.astype(np.uint8)
        blk = a[745:975, 440:1312, :3]; blk[m] = coul[m]; a[745:975, 440:1312, :3] = blk
    def jaune_net(a, o, _):
        """Image 3 : derrière アイテムをゲット！ le décor est simple : un aplat jaune, bordé à gauche par le panneau vert sombre des avatars
        (bord vers x 632, qui glisse à x 700 en bas) et en bas par le coup de pinceau vert sombre (bord incliné, mesuré de part et d'autre
        du texte : y 955 à x 810, y 836 à x 1440). Les pixels refaits reprennent ce découpage, bords irréguliers comme un pinceau."""
        Y0, Y1, X0, X1 = 735, 990, 360, 1470
        z = o[Y0:Y1, X0:X1, :3].astype(int); r = a[Y0:Y1, X0:X1, :3].astype(np.float32)
        refait = np.abs(r.astype(int) - z).max(-1) > 20
        yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32); rng = np.random.default_rng(7)
        def bruit(n, k, amp): return (np.convolve(rng.normal(0, 1, n + 2 * k), np.ones(k) / k ** 0.5, 'same')[k:-k] * amp).astype(np.float32)
        S = 955 - 0.189 * (xx - 810) + 4 * np.sin(xx / 23) + bruit(X1 - X0, 3, 2.5)[None, :]
        Lx = np.where(yy < 845, 632, np.where(yy < 900, 632 + (yy - 845) * 68 / 55, 700)) + bruit(Y1 - Y0, 3, 3)[:, None]
        jaune = (yy < S) & (xx > Lx)
        jo = (z[..., 0] > 200) & (z[..., 1] > 200) & (z[..., 2] < 90) & ~refait; J = np.median(z[jo], 0)
        do = (z.max(-1) < 90) & (z[..., 1] > z[..., 0]) & ~refait; V = np.median(z[do], 0)
        out = np.where(jaune[..., None], J, V).astype(np.float32)
        sombre = ~jaune & (r.max(-1) < 95) & (r[..., 1] >= r[..., 0])   # garder la texture de LaMa quand elle est bien vert sombre
        out[sombre] = r[sombre]
        out[~jaune & ~sombre] += rng.normal(0, 4, (int((~jaune & ~sombre).sum()), 1)).astype(np.float32)
        out = cv2.GaussianBlur(out, (0, 0), 0.7)
        # ombre portée des lettres restée hors masque (vert noir sur l'aplat) : dans la zone jaune, sous le compteur et « Set Me Free Babe »
        reste = jaune & (yy > 775) & (xx < 1312) & ((r.max(-1) < 150) | (r[..., 2] > 110) | (r[..., 0] + r[..., 1] < 2.6 * r[..., 2] + 300))
        refait |= cv2.dilate(reste.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & jaune
        r[refait] = out[refait]; a[Y0:Y1, X0:X1, :3] = np.clip(r, 0, 255).astype(np.uint8)
    yield T % '03', faire(T % '03', [PIL,
        ((30, 25, 1195, 272), L('Le tournoi', 180, OR, [((45, 12, 0), 9), ((255, 255, 255), 7)], extru=(5, 7, (0, 0, 0)), it=0.05, police='serif_gi'), 0.8),
        ((50, 275, 525, 375), L('remporte-le et', 100, OR, [((45, 12, 0), 7), ((255, 255, 255), 6)], it=0.15)),
        ((60, 390, 265, 470), blanc('Avatar', ang=4)), ((670, 390, 870, 470), blanc('Compteur', ang=4)), ((1510, 380, 1755, 465), blanc('Gobelet', ang=4)),
        ((60, 660, 1290, 960), L('gagne des objets !', 160, RO, [((255, 255, 255), 8)], extru=(5, 7, (40, 0, 0)), it=0.15, ang=8), 0.8, (80, 700, 1130, 925)),
        ((1800, 90, 1900, 865), L('Récompenses différentes à chaque tournoi !', 70, BL, [((10, 10, 10), 6)], extru=(3, 4, (0, 0, 0)), it=0.0, ang=-90), 0.8),
        ((1620, 885, 1910, 1010), L(['Détails sur', 'le site officiel !'], 60, _degv((0, (255, 250, 200)), (1, (255, 225, 90))), [((40, 20, 0), 5)], extru=None, it=0.1))],
        effacer=[(1402, 20, 1648, 50), (30, 25, 1195, 272), (50, 275, 525, 375), (60, 390, 265, 470), (670, 390, 870, 470), (1510, 380, 1755, 465),
                 (1800, 90, 1900, 865), (1620, 885, 1910, 1010)],
        contours=[((20, 640, 1310, 938), ORANGE_, dict(dil=14, ombre=(-22, 26))), ((20, 640, 1310, 938), ORANGE_, dict(dil=14, ombre=(10, 14)))], apres=jaune_net, restaurer=((1130, 640, 1600, 752), (0, 939, 770, 1080)))
    def classement(a, o, mk):
        """Image 4 : la ligne 2 du tableau (gris bleu) était presque entièrement sous « ランキングに参加しよう！ ». Elle est refaite à partir
        de la ligne 3, de même mise en page : un rang plus bas (81 px) et décalée de 17 px à gauche, teinte ramenée à celle de la ligne 2."""
        z = o[..., :3].astype(np.float32); H, W = mk.shape
        yy, xx = np.mgrid[:H, :W]; haut = 420 - 0.035 * (xx - 1100); dans = (yy >= haut) & (yy < haut + 78) & (xx > 1095) & (xx < 1850)
        sy, sx = np.clip(yy + 81, 0, H - 1), np.clip(xx - 17, 0, W - 1)
        ok = dans & (mk > 0) & (mk[sy, sx] == 0)
        r2 = dans & (mk == 0); r3 = np.zeros_like(dans); r3[sy[dans], sx[dans]] = True; r3 &= (mk == 0)
        m2, s2 = z[r2].mean(0), z[r2].std(0) + 1; m3_, s3 = z[r3].mean(0), z[r3].std(0) + 1
        src = (z[sy[ok], sx[ok]] - m3_) / s3 * s2 + m2
        a[..., :3][ok] = np.clip(src, 0, 255).astype(np.uint8)
    def bande_or(a, o, mk):
        """Image 4 : la bande ocre derrière 魔王決定戦 (y 775 à 945, (179, 117, 36)) a été effacée avec les lettres ; on la redessine,
        prolongée jusqu'au bout de « Tournoi du Maô » (fondu de x 650 à 1120) ; au-delà de x 90 l'original n'en montre que des bouts."""
        B = np.array((179, 117, 36), np.float32); xs = np.arange(a.shape[1]); al = np.clip((1120 - xs) / 470.0, 0, 1)[None, :, None]
        yy = np.arange(a.shape[0])[:, None]; haut = 788 - 0.04 * xs[None, :]; bas = 952 - 0.05 * xs[None, :]   # bords inclinés, mesurés sur l'original
        dans = np.clip(np.minimum(yy - haut, bas - yy) + 0.5, 0, 1)[..., None] * al
        a[..., :3] = (B * dans + a[..., :3].astype(np.float32) * (1 - dans)).astype(np.uint8)
    yield T % '04', faire(T % '04', [PIL,
        ((90, 25, 965, 110), L('Le combat pour le titre de « Maô » commence', 70, BL, [((10, 10, 10), 6)], extru=(3, 4, (0, 0, 0)), it=0.05, police='serif_gi')),
        ((90, 112, 700, 282), L(['La Légende', 'des cols'], 110, OR_M, [((40, 20, 0), 6)], extru=(4, 5, (0, 0, 0)), it=0.05, police='serif_gi'), 0.8),
        ((105, 635, 1040, 720), L('Épreuve de classement', 80, BL, [((10, 10, 10), 6)], extru=(3, 4, (0, 0, 0)), it=0.1, police='serif_gi')),
        ((85, 712, 1050, 930), L('Tournoi du Maô', 170, CHROME, [((10, 10, 10), 7)], extru=(4, 6, (0, 0, 0)), it=0.05, police='serif_gi'), 0.8),
        ((1072, 380, 1885, 580), _ligne2([L('Participe', 150, RO, [((255, 255, 255), 9)], extru=(5, 7, (40, 0, 0)), it=0.15), L(' au classement !', 100, RO, [((255, 255, 255), 8)], extru=(4, 6, (40, 0, 0)), it=0.15)], ang=8), 0.85),
        ((1430, 140, 1610, 205), blanc('Spécial', ang=8)),
        ((1135, 625, 1245, 677), blanc('Aura')), ((1610, 605, 1805, 673), blanc("Fond d'avatar", ang=6)),
        ((1120, 825, 1720, 995), L(['Selon ton classement,', 'gagne des objets !'], 100, OR, [((45, 12, 0), 7), ((255, 255, 255), 6)], it=0.15, ang=8), 0.8)],
        effacer=[(1402, 20, 1648, 50), (90, 25, 965, 110), (105, 635, 1040, 720), (60, 100, 165, 255), (85, 712, 1050, 930), (1430, 140, 1610, 205), (1135, 625, 1245, 677), (1610, 605, 1805, 673)],
        contours=[((1065, 370, 1885, 585), ROUGE_O, dict(ymin=420, ombre=(14, 18))), ((1065, 370, 1885, 585), ROUGE_O, dict(ymin=420, ombre=(-12, 16))), ((1750, 360, 1890, 440), ROUGE_O), ((1105, 810, 1735, 1010), ORANGE_, dict(ombre=(14, 18))), ((1105, 810, 1735, 1010), ORANGE_, dict(ombre=(-12, 16))), ((70, 95, 700, 350), OR_P2, dict(dil=10, ombre=(7, 9)))], apres=bande_or)
def divers_210():
    """(15/12, 2.10) Divers : pastilles « Bunta niv. UP! » / « Super experts ! » et « VAINCU » (codes validés de la 1.50),
    objectif du mode spécial 04 (comme le 03 en 1.70), « Spécial » du menu des modes (la signature rouge « Special » reste),
    fonds VS 12 à 14 (mêmes textes qu'en 1.70), écran Game Over, accroche de l'écran titre, porte-clés 1113 / 1115."""
    C = 'Common__ComParts__Texture__'
    yield C + 'T_Bunta_SelectPanel_Focus_Icon_BuntaLvUP.png', F.pastille_jaune(C + 'T_Bunta_SelectPanel_Focus_Icon_BuntaLvUP.png', 'Bunta niv. UP!', (14, 10, 128, 40))
    yield C + 'T_Com_SelectPanel_Focus_Icon_ForExperts.png', F.pastille_jaune(C + 'T_Com_SelectPanel_Focus_Icon_ForExperts.png', 'Super experts !', (16, 12, 148, 40))
    f = 'BuntaClear__Textures__T_BuntaClear_Gekiha.png'; a = lire_in(f); H, W = a.shape[:2]
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); c = F.metal_brosse('VAINCU', 'serif_g', 200, cond=0.6)
    s_ = min((H - 6) / c.height, (W - 6) / c.width); c = c.resize((int(c.width * s_), int(c.height * s_)), Image.LANCZOS); F.poser_centre(img, c, W // 2, H // 2); yield f, img
    yield from G._reprendre('objectif', [("st = dict(fill=(255, 240, 150), contour=(70, 35, 0), ep=2, italique=0.28, degrade=((255, 252, 215), (225, 160, 20)))",
        "st = dict(fill=(240, 255, 248), contour=(5, 25, 20), ep=2, italique=0.28, degrade=((255, 255, 255), (200, 240, 225)))"), (
        "    for f, box, ref in [('Race__Story__Texture__T_Race_StoryClearTask.png', (58, 0, 192, 33), 205),",
        "    for f, box, ref in [('Race__Story__Texture__T_Race_SpecialClearTask04.png', (58, 0, 192, 33), 205)]:\n        pass\n    for f, box, ref in [('Race__Story__Texture__T_Race_SpecialClearTask04.png', (58, 0, 192, 33), 205)] or [")])()
    # « スペシャル » argent : seulement les lettres katakana (à gauche, au-dessus de la signature rouge)
    f = 'Select__Mode__Select__Texture__select_mode_mozi_07.png'; a = lire_in(f); H, W = a.shape[:2]; z = a[..., :3].astype(int)
    rouge = (z[..., 0] > 150) & (z[..., 0] - z[..., 1] > 70) & (a[..., 3] > 40)
    garde = cv2.dilate(rouge.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool); b = a.copy(); b[~garde] = 0
    sig = Image.fromarray(b); t = G._mozi_trace(f, 'Spécial'); img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    tb = np.array(t); tb[..., 3] = (tb[..., 3] * 1.0).astype(np.uint8); img.alpha_composite(Image.fromarray(tb)); img.alpha_composite(sig); yield f, img
    B = ((1535, 538, 310, 58), 'Les assassins de Tokyo', (1225, 612, 600, 85), 'Les deux de Tokyo')
    for n in ('12', '13', '14'):   # même image qu'en 1.70, réduite (1920 → 1400) : on réduit la version validée
        f = 'Select__Story__Special__Textures__T_Special_mode_VSType_BG_%s.png' % n; o = Image.open(os.path.join(ICI, 'in', f))
        yield f, Image.open(r'@RACINE@\idac170\ui\valide\\' + f).convert('RGBA').resize(o.size, Image.LANCZOS)
    # Game Over : anglais traduit (règle du 14/12), même blanc italique
    for n in ('T_Over_Logo', 'T_Over_LogoEff'):
        f = 'GameOver__Texture__%s.png' % n; yield f, F.legende(f, 'À la prochaine course !')
    # écran titre : accroche verticale (comme NewSeason 01), en 1920 × 1080
    f = 'Boot__Title__Texture__T_Title_TitleBack.png'
    yield f, G._zones(f, [(25, 20, 245, 815, _txt(["L'esprit d'équipe", 'vers une nouvelle scène'], 66, [(0, (255, 255, 255)), (1, (232, 232, 236))], cont=(120, 0, 0), ext=None, it=0.1, ang=-90, halo=(200, 20, 10)))],
                      cond=lambda z: (z.min(-1) > 170) | (z.max(-1) < 60))
    # porte-clés : plaque « 急ブレーキ注意 / 練習中 », boîte « 酔い止め »
    K = 'Common__KeyChainIcon__Texture__T_KeyCheinIcon_%s.png'
    NO = [(0, (25, 25, 25)), (1, (25, 25, 25))]
    # 1113 : plaque peinte à plat (LaMa y laisse un fantôme des kanji) : bandeau orange = médiane de son orange, fond = médiane des bords de chaque rangée
    f = K % '1113'; a = lire_in(f); z = a[..., :3].astype(int)
    # bandeau orange : rangées 63..79 ; plaque : 80..116 ; intérieur x 45..126. Chaque rangée est refaite en dégradé linéaire
    # entre ses deux bords (pris hors texte) : le reflet de la plaque reste, sans fantôme des kanji.
    for y in range(63, 117):
        g_ = np.median(a[y, 45:47, :3], 0); d_ = np.median(a[y, 125:127, :3], 0); t_ = np.linspace(0, 1, 127 - 45)[:, None]
        a[y, 45:127, :3] = (g_ * (1 - t_) + d_ * t_).astype(np.uint8)
    img = Image.fromarray(a)
    _poser_h(img, _txt(['Freinages brusques !'], 40, NO, cont=(255, 175, 21), ext=None, it=0.0), 48, 65, 123, 77, cmin=0.7)
    _poser_h(img, _txt(['Apprenti'], 60, NO, cont=(255, 255, 255), ext=None, it=0.0), 48, 85, 123, 112, cmin=0.75); yield f, img
    yield K % '1115', G._zones(K % '1115', [(48, 76, 136, 122, _txt(['Anti-', 'nausée'], 50, [(0, (40, 120, 200)), (1, (20, 80, 170))], cont=(255, 255, 255), ext=None, it=0.1, ang=8), 'plein')])

def equipe_menu_210():
    """(15/12, 2.10) Astuce du menu de départ (équipes) : bulles, accroche vert citron, plaque « Tokyo DAC Rengo » en lettres latines,
    grands noms de villes en contour (TOKYO / OSAKA), libellés lisibles de la capture du menu."""
    f = 'Common__Tips__Texture__Team__T_Team_Tips_StartMenu.png'
    W = [(0, (255, 255, 255)), (1, (236, 236, 236))]; NO = [(0, (25, 25, 25)), (1, (25, 25, 25))]
    LIME = [(0, (240, 255, 170)), (1, (175, 240, 20))]
    def b(l, deg=NO, cont=(255, 255, 255), t=60, **k): return _txt(l if isinstance(l, list) else [l], t, deg, cont=cont, ext=None, it=0.0, **k)
    yield f, G._zones(f, [
        (700, 305, 905, 360, b('Faisons un')), (805, 390, 950, 440, b('duel brûlant !')),
        (1015, 340, 1195, 395, b('On y va à fond !')),
        (75, 425, 405, 605, _txt(['TOKYO'], 160, [(0, (8, 30, 55)), (1, (8, 30, 55))], cont=(30, 110, 220), ext=None, it=0.1), 'plein'),
        (1475, 425, 1810, 605, _txt(['OSAKA'], 160, [(0, (55, 15, 8)), (1, (55, 15, 8))], cont=(220, 60, 40), ext=None, it=0.1), 'plein'),
        (430, 462, 752, 542, _txt(['Tokyo DAC Rengo'], 60, W, cont=(10, 30, 30), ext=None, it=0.05)),
        (415, 712, 1525, 835, _txt(['Place aux équipes !'], 120, LIME, cont=(10, 10, 10), ext=None, it=0.12), 'plein'),
        (600, 832, 1262, 872, _txt(["Un combat pour l'honneur de sa région commence…"], 40, LIME, cont=(10, 10, 10), ext=None, it=0.12)),
        (180, 912, 1165, 990, _txt(['Rejoins une équipe depuis le menu de départ !'], 70, W, cont=(10, 10, 10), ext=None, it=0.2)),
        (1160, 952, 1280, 988, b('Choix du mode', W, (10, 10, 10), 40)), (1312, 952, 1442, 988, b('Config & données', W, (10, 10, 10), 40)),
        (1512, 958, 1595, 998, b('Équipe', W, (10, 10, 10), 40))])

def config_210():
    """(15/12, 2.10) Captures des réglages 16 à 19 (infos de manche, variations de points) : libellés blancs refaits, chiffres gardés.
    Termes : « manche » (ラウンド), « rang en ligne » (オンラインランク), comme les tables de textes."""
    C = 'Config__Texture__T_Config_info_img_%s.png'
    W = [(0, (255, 255, 255)), (1, (236, 236, 236))]; GR = [(0, (200, 200, 205)), (1, (175, 175, 180))]
    def t(l, deg=W, it=0.0): return _txt([l], 40, deg, cont=(20, 10, 10), ext=None, it=it)
    yield C % '16', G._zones(C % '16', [(318, 143, 430, 167, t('Infos de manche', it=0.15)), (318, 178, 342, 201, t('c.', it=0.15), 'plein'), (318, 204, 342, 227, t('v.', it=0.15), 'plein'),
                                        (300, 265, 432, 289, t('Bonus de participation', it=0.15)), (112, 296, 268, 314, t('Tampon : « Je suis de série »'))])
    yield C % '17', G._zones(C % '17', [(318, 143, 430, 167, t('Infos de manche', it=0.15)), (318, 178, 342, 201, t('c.', it=0.15), 'plein'),
                                        (300, 265, 432, 289, t('Bonus de participation', it=0.15)), (112, 296, 268, 314, t('Tampon : « Je suis de série »'))])
    yield C % '18', G._zones(C % '18', [(128, 95, 358, 119, t("Variation d'XP du rang en ligne", GR)), (172, 181, 208, 200, t('Série')),
                                        (266, 181, 328, 200, t('Victoires réc.')), (192, 253, 298, 277, t('Infos de manche')), (338, 278, 354, 299, t('e')),
                                        (150, 321, 340, 345, t('Variation des points de manche'))])
    yield C % '19', G._zones(C % '19', [(130, 136, 358, 160, t("Variation d'XP du rang en ligne", GR)), (192, 210, 298, 232, t('Infos de manche')),
                                        (338, 235, 354, 256, t('e')), (152, 278, 338, 300, t('Variation des points de manche'))])

def bd_hv_210():
    """(15/12, 2.10) Les 15 « pages de BD » nouvelles sont les incrustations du drame Hot Version (titres sur fond transparent),
    pas des cases de manga : refaites comme des images. Termes des tables : « La Légende des cols », « Tournoi du Maô »,
    classes FR / FF / 4WD / Open. Gardés : « GET MAOU », « TO THE HIGHEST » (anglais du show), le grand 峠 en contour
    (décor de fond), l'éclat lumineux, et le masque de « GET MAOU »."""
    D = r'@RACINE@\idac210\comic\in-nouveau' + '\\'; P = 'special__HV__T_Drama_%s.png'
    def taille(n): return Image.open(D + P % n).size
    def pose(n, c, marge=8, ancre='c'):
        W_, H_ = taille(n); img = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); c = c.crop(c.getbbox())
        k = min((W_ - 2 * marge) / c.width, (H_ - 2 * marge) / c.height); c = c.resize((max(1, int(c.width * k)), max(1, int(c.height * k))), Image.LANCZOS)
        img.alpha_composite(c, ((W_ - c.width) // 2 if ancre == 'c' else marge, (H_ - c.height) // 2)); return img
    NOIR_ = [(0, (25, 25, 25)), (1, (10, 10, 10))]
    def noir_jaune(txt): return F.lueur(texte_couches(txt, 'serif_g', 200, [], NOIR_, 0.0), (255, 240, 60), 14, 1.6, 3)
    for n, txt in (('HV_Cut02_01', 'La'), ('HV_Cut03_01', 'Légende'), ('HV_Cut04_01', 'des cols')):
        yield P % n, pose(n, noir_jaune(txt))
    # logo « 峠最強伝説 TOUGE STREET » : on garde TOUGE STREET (en bas à droite), le titre japonais devient « La Légende des cols »
    n = 'HV_Cut06_00'; o = Image.open(D + P % n).convert('RGBA'); W_, H_ = o.size; a = np.array(o)
    garde = np.zeros(a.shape[:2], bool); garde[int(H_ * 0.47):, int(W_ * 0.307):] = True
    z_ = a[..., :3].astype(int); orange = garde & (z_[..., 0] > 200) & (z_[..., 1] > 60) & (z_[..., 1] < 180) & (z_[..., 2] < 80) & (a[..., 3] > 200)
    garde[:, :max(0, np.where(orange.any(0))[0].min() - 10)] = False   # tout ce qui est à gauche du T orange = reste du 峠
    garde &= ~((z_[..., 0] > 150) & (z_[..., 1] > 150) & (z_[..., 2] < 0.75 * z_[..., 1]))   # halo jaune du 峠
    a[~garde] = 0; img = Image.fromarray(a)
    t = noir_jaune('La Légende des cols'); t = t.crop(t.getbbox()); k = min((W_ * 0.97) / t.width, (H_ * 0.42) / t.height)
    t = t.resize((int(t.width * k), int(t.height * k)), Image.LANCZOS); img.alpha_composite(t, ((W_ - t.width) // 2, 0)); yield P % n, img
    def classe(txt, deg, halo):
        c = texte_couches(txt, 'serif_gi', 200, [((255, 255, 255), 14)], deg, 0.12); return F.lueur(c, halo, 12, 1.4, 2)
    for n, txt, deg, halo in (('HV_Cut06_01', 'Classe FR', [(0, (40, 40, 160)), (1, (20, 10, 90))], (80, 80, 255)),
                              ('HV_Cut06_02', 'Classe FF', [(0, (60, 190, 70)), (1, (10, 110, 30))], (40, 220, 60)),
                              ('HV_Cut06_03', 'Classe 4WD', [(0, (255, 120, 220)), (1, (210, 30, 150))], (255, 60, 180)),
                              ('HV_Cut06_04', 'Classe Open', [(0, (255, 160, 60)), (1, (225, 60, 20))], (255, 80, 30))):
        yield P % n, pose(n, classe(txt, deg, halo))
    # « 魔王決定戦 » chrome à halo rouge, et son masque (blanc flouté sur noir, comme l'original)
    CHROME = [(0, (255, 255, 255)), (0.48, (200, 200, 205)), (0.52, (110, 110, 115)), (1, (235, 235, 240))]
    n = 'HV_Cut06_05'; img = pose(n, F.lueur(texte_couches('Tournoi du Maô', 'serif_gi', 200, [((20, 20, 20), 10)], CHROME, 0.08), (230, 30, 30), 12, 1.4, 2)); yield P % n, img
    from PIL import ImageFilter
    al = img.split()[3]; m = Image.new('L', img.size, 0); m.paste(255, mask=al.point(lambda v: 255 if v > 120 else 0))
    m = m.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(5))
    yield P % 'Cut06_05_Mask', Image.merge('RGBA', (m, m, m, Image.new('L', img.size, 255)))

def _halo(img, coul, r=6, force=0.85):
    from PIL import ImageFilter
    al = img.getchannel('A'); g = al.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * force)))
    h = Image.new('RGBA', img.size, coul + (0,)); h.putalpha(g); h.alpha_composite(img); return h

def _tampon_equipe(base, txt):
    """Cadre rouge usé gardé tel quel (on vide seulement l'intérieur) ; texte rouge italique, même usure (trous) que l'original."""
    from PIL import ImageFilter
    o = lire_in(base + '.png'); H, W = o.shape[:2]; ys, xs = np.where(o[..., 3] > 128)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max(), ys.max(); e = 16   # épaisseur du cadre (mesurée ~12 px) + marge
    def vide(a):
        a = a.copy(); a[y0 + e:y1 - e + 1, x0 + e:x1 - e + 1] = 0; return a
    ROUGE = [(0, (205, 30, 30)), (1, (180, 20, 20))]
    c = texte_couches(txt, 'gothique_b', 120, [], ROUGE, 0.22); c = c.crop(c.getbbox())
    calque = Image.new('RGBA', (W, H), (0, 0, 0, 0)); caser(calque, c, x0 + e + 10, x1 - e - 10, y0 + e + 6, y1 - e - 6, cmin=0.6)
    rng = np.random.default_rng(7); bruit = Image.fromarray((rng.random((H, W)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))
    b = np.array(bruit).astype(float); seuil = np.percentile(b, 14)
    trous = (b < seuil)
    t = np.array(calque); t[..., 3] = np.where(trous, (t[..., 3] * 0.15).astype(np.uint8), t[..., 3])
    img = Image.fromarray(vide(o)); img.alpha_composite(Image.fromarray(t)); yield base + '.png', img
    fe = base + '_Eff.png'
    if os.path.exists(os.path.join(ICI, 'in', fe)):
        oe = lire_in(fe); al = Image.fromarray(np.array(calque)[..., 3])
        bord = Image.fromarray(np.clip(np.array(al.filter(ImageFilter.MaxFilter(7))).astype(int) - np.array(al.filter(ImageFilter.MinFilter(3))).astype(int), 0, 255).astype(np.uint8))
        bord = bord.filter(ImageFilter.GaussianBlur(2)).point(lambda v: min(243, int(v * 0.9)))
        lis = Image.new('RGBA', (W, H), (255, 232, 60, 0)); lis.putalpha(bord)
        ie = Image.fromarray(vide(oe)); ie.alpha_composite(lis); yield fe, ie

FAMILLES = {'tampons_210': tampons_210, 'reprises_210': reprises_210, 'titres_210': titres_210, 'musique_210': musique_210,
            'noms_210': noms_210, 'equipe_210': equipe_210, 'equipe_210_etiquettes': equipe_210_etiquettes, 'tampons_210b': tampons_210b, 'astuces_210': astuces_210, 'affiches_210': affiches_210, 'equipe_affiches_210': equipe_affiches_210, 'hotversion_210': hotversion_210, 'divers_210': divers_210, 'equipe_menu_210': equipe_menu_210, 'config_210': config_210, 'bd_hv_210': bd_hv_210}

if __name__ == '__main__':
    fam = sys.argv[1]; dst = os.path.join(ICI, 'familles', fam); os.makedirs(dst, exist_ok=True)
    for f, img in FAMILLES[fam](): img.save(os.path.join(dst, f))
    F.a_valider(fam); print(fam, len(os.listdir(dst)))
