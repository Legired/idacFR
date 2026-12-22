"""Familles d'images de la 3.00 : mêmes outils que les versions précédentes, originaux pris dans idac300/ui/in."""
import os, sys, json, shutil
sys.path.insert(0, r'@RACINE@\idac150\ui'); sys.path.insert(0, r'@RACINE@\idac170\ui'); sys.path.insert(0, r'@RACINE@\idac210\ui')
sys.path.insert(0, r'@RACINE@\idac271\ui'); sys.path.insert(0, r'@RACINE@\idac231\ui')
import numpy as np, cv2
from PIL import Image
import scipy.ndimage as ndi
import familles as F
import familles170 as G
import familles210 as H2
import familles271 as T7
from familles170 import *
ICI = os.path.dirname(os.path.abspath(__file__))
for _m in (F, G, H2, T7): _m.ICI = ICI
P = 'Common__ChatStamp__Texture__T_ChatStamp_%s.png'

def noms_300():
    """(16/12, 3.00) Noms d'articles chromés (aura Kaiji, compteurs Touhou et Kaiji : comme noms_280), tracé Usui (neige) et « Saison 5 »
    (argent italique, comme noms_271)."""
    M = 'Select__MeterCustomize__Select__Texture__meter_custmize_mozi_%d.png'; A = 'Select__AuraCustomize__Select__AuraForm__Texture__aura_form_mozi_%d.png'
    T = {A % 28: 'Kaiji', M % 107: 'Silhouette (Sakuya Izayoi)', M % 108: 'Silhouette (Remilia Scarlet)', M % 109: 'Silhouette (Flandre Scarlet)',
         M % 110: 'Spécial (Kaiji)', M % 111: 'Spécial (Teiai)', M % 112: 'Spécial (le Marais)'}
    for f, txt in T.items():
        a = lire_in(f); H, W = a.shape[:2]; ys, xs = np.where(a[..., 3] > 150)
        yield f, F._chrome_lignes(txt, W, H, xs.min(), xs.max(), ys.min(), ys.max())
    f = 'Select__ConfigPlayData__PlayData__Texture__Select__T_Playdata_Mozi_Season5.png'; yield f, G._mozi_trace(f, 'Saison 5')
    f = 'Select__Course__Texture__moji__touge_course_focus_24.png'; yield f, G._mozi_trace(f, 'Usui (neige)')

def astuces_300():
    """(16/12, 3.00) Astuce de chargement du tracé Usui (neige), même famille que tips_parcours (validée) et astuces_231."""
    f = 'Load__Texture__TheoryTips__T_Load_Theory_Tips_Course_UsuiSnow.png'; l = os.path.join(ICI, 'lama', f)
    os.makedirs(os.path.join(ICI, 'lama'), exist_ok=True)
    if not os.path.exists(l): Image.fromarray(H2._effacer(lire_in(f), [(440, 420, 1274, 616), (590, 12, 1276, 118), (90, 636, 1190, 708)], pad=6)).save(l)
    yield from G._reprendre('tips_parcours', [("    D = {'Akagi': (", """    D = {'UsuiSnow': (['Virages atypiques en série :'], TEC, 'Ça glisse : freine plus tôt que par beau temps !')}
    _ = {'Akagi': (""")])()

def porte_cles_300():
    """(16/12, 3.00) Porte-clés du tracé Usui (neige) : plaques bois, rouge, noire (porte_cles_traces, validé). Sega a nommé ces fichiers
    T_keycheinicon_* (minuscules) : copiés le temps du calcul sous le nom attendu ; la plaque en bois 222 passe par le numéro libre 217."""
    K = 'Common__KeyChainIcon__Texture__T_KeyCheinIcon_%s.png'; k = 'Common__KeyChainIcon__Texture__T_keycheinicon_%s.png'
    # (Windows ignore la casse : T_KeyCheinIcon_247 ouvre déjà T_keycheinicon_247)
    copies = {'217': '222', '247': '247', '272': '272'}
    shutil.copy(os.path.join(ICI, 'in', k % '222'), os.path.join(ICI, 'in', K % '217'))
    try:
        for f, img in F.porte_cles_traces({217: 'Usui (neige)', 247: 'Usui (neige)', 272: 'Usui (neige)'}):
            n = f.split('_')[-1][:-4]; yield k % copies[n], img
    finally: os.remove(os.path.join(ICI, 'in', K % '217'))

def nouvelan_300():
    """(16/12, 3.00) Tampons Nouvel An 2025 validés en 2.71 : Sega a seulement coupé les 7 dernières rangées (512 × 519 -> 512 × 512,
    pixels identiques) ; la version française validée est coupée de même."""
    for n in T7.NOUVELAN:
        f = P % n; o = lire_in(f); v = Image.open('@RACINE@/idac271/ui/valide/' + f).convert('RGBA')
        assert v.size == (512, 519) and o.shape[:2] == (512, 512), f
        yield f, v.crop((0, 0, 512, 512))

def saison5_300():
    """(16/12, 3.00) Saison 5 : écran titre et affiche NewSeason 01 (nouvelle accroche 誰にも負けないような… en mincho blanc italique,
    grand titre jaune -> orange à liseré blanc), NewSeason 02 (bandeaux devenus bleus, nouvelles phrases), NewSeason 03 (même texte
    qu'en 2.71 sur un fond retouché : code de saison4_271 refait sur le nouvel original). Logos, voitures, onomatopées gardés."""
    T = 'Common__Tips__Texture__T_Tips_%s.png'
    BLANC = [(0, (255, 255, 255)), (1, (255, 255, 255))]
    def acc(l, t):   # relevé : blanc pur, empattements gras penchés, sans cerne, légère ombre sombre (Matisse n'a que des lettres latines à chasse fixe : Georgia gras italique)
        c = F.texte_couches(l, 'serif_gi', t, [], BLANC, 0.05); return F.ombre(c, 2, 3, 3, (0, 0, 0), 0.55)
    ACC = [('Un pilote que personne ne bat…', 'g'), ('Je veux devenir celui', 'g'), ('qui se tient au sommet', 'd')]
    # écran titre (1920 × 1080)
    f = 'Boot__Title__Texture__T_Title_TitleBack.png'
    a = H2._effacer(lire_in(f), [(75, 45, 640, 115), (115, 118, 830, 205), (405, 198, 860, 285)], pad=8); img = Image.fromarray(a)
    for (l, an), (x0, y0, x1, y1, t) in zip(ACC, [(80, 52, 640, 108, 90), (120, 125, 830, 200, 120), (300, 205, 855, 280, 120)]):
        H2._poser_h(img, acc(l, t), x0, y0, x1, y1, cmin=0.85, ancre=an)
    yield f, img
    # NewSeason 01 : même accroche, en 1280 × 720, et grand titre
    f = T % 'NewSeason_01'
    a = H2._effacer(lire_in(f), [(50, 33, 410, 74), (72, 76, 535, 130), (272, 120, 580, 188), (25, 545, 965, 712)], pad=8); img = Image.fromarray(a)
    for (l, an), (x0, y0, x1, y1, t) in zip(ACC, [(55, 38, 405, 70, 90), (78, 82, 530, 126, 120), (200, 132, 560, 180, 120)]):
        H2._poser_h(img, acc(l, t), x0, y0, x1, y1, cmin=0.85, ancre=an)
    JAUNE = H2._degv((0, (255, 250, 90)), (0.5, (255, 228, 0)), (1, (245, 190, 0)))
    ORANGE = H2._degv((0, (255, 190, 60)), (0.5, (250, 120, 25)), (1, (225, 50, 20)))
    def titre(txt, remp): return H2._relief(txt, 170, remp, [((255, 255, 255), 11), ((205, 60, 15), 4)], extru=(5, 7, (185, 45, 10)), it=0.22, grain=0.12)
    t1, t2 = titre('La saison 5', JAUNE), titre('commence !', ORANGE); t1 = t1.crop(t1.getbbox()); t2 = t2.crop(t2.getbbox())
    b = Image.new('RGBA', (t1.width + t2.width + 45, max(t1.height, t2.height)), (0, 0, 0, 0)); b.alpha_composite(t1, (0, b.height - t1.height)); b.alpha_composite(t2, (t1.width + 45, b.height - t2.height))
    b = F.lueur(b, (255, 150, 30), 10, 1.2, 2)
    H2._poser_h(img, b, 30, 552, 955, 705, cmin=0.62); yield f, img
    # NewSeason 02 : bandeaux blanc -> bleu lavande, cerne marine, relief bleu ; légendes blanches (lueur orange)
    f = T % 'NewSeason_02'
    a = H2._effacer(lire_in(f), [(28, 40, 590, 112), (140, 108, 580, 172), (735, 46, 1050, 100), (752, 96, 1260, 177),
                                 [(28, 515), (600, 450), (648, 455), (648, 548), (140, 615), (28, 578)], [(925, 395), (1250, 355), (1262, 418), (940, 448)],
                                 (686, 586, 1214, 670)], pad=7)
    img = Image.fromarray(a)
    BLEU = H2._degv((0, (255, 255, 255)), (0.55, (228, 234, 255)), (1, (175, 190, 252)))
    def bande(txt, t=90): return H2._relief(txt, t, BLEU, [((20, 25, 90), 8)], extru=(6, 8, (40, 70, 210)), it=0.2)
    H2._poser_h(img, bande('Des duels plus brûlants'), 32, 48, 584, 106)
    H2._poser_h(img, bande('Voitures réajustées !'), 150, 114, 572, 166)
    H2._poser_h(img, bande('Le contre-la-montre'), 742, 54, 1044, 94, ancre='g')
    H2._poser_h(img, bande('entre dans une nouvelle saison !'), 762, 102, 1254, 170)
    BLANC_ = H2._degv((0, (255, 255, 255)), (1, (240, 240, 240)))
    def accroche(lignes, tailles, halo, ang, decal, ombre=(20, 30, 70)):
        cs = [H2._relief(l, t, BLANC_, [((25, 20, 40), 6)], extru=(5, 6, ombre), it=0.18) for l, t in zip(lignes, tailles)]
        W_ = max(c.width + d for c, d in zip(cs, decal)); H_ = sum(int(c.height * 0.88) for c in cs) + 20
        b = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); y = 0
        for c, d in zip(cs, decal): b.alpha_composite(c, (d, y)); y += int(c.height * 0.88)
        if halo: b = F.lueur(b, halo, 10, 1.2, 2)
        return b.rotate(ang, Image.BICUBIC, expand=True)
    H2._poser_h(img, accroche(['Pousse ta voiture à fond', 'et arrache la victoire !'], (70, 100), (255, 150, 30), 8, (0, 90), (60, 15, 0)), 32, 452, 645, 612, cmin=0.8)
    H2._poser_h(img, accroche(['Signe ton meilleur temps', 'sur une nouvelle scène !'], (70, 70), None, 8, (0, 50)), 928, 356, 1258, 446, cmin=0.8)
    H2._poser_h(img, accroche(['Les records de la saison 4', 'restent dans tes données !'], (70, 70), (255, 90, 20), 0, (0, 70), (60, 15, 0)), 690, 590, 1208, 666, cmin=0.8)
    yield f, img
    # NewSeason 03 : texte identique à la 2.71 (fond retouché) -> même code, mêmes boîtes
    import inspect, textwrap
    src = textwrap.dedent(inspect.getsource(T7.saison4_271)).split('\n')
    i = next(k for k, l in enumerate(src) if "f = T % 'NewSeason_03'" in l); j = next(k for k in range(i, len(src)) if src[k].strip() == 'yield f, img')
    corps = '\n'.join(src[i:j + 1])
    # 3.00 : le pied « 詳細情報は公式サイトをチェック! » est passé en bleu (dégradé relevé sur l'original, liseré blanc, contour bleu nuit)
    r0 = "ROUGE_ = H2._degv((0, (255, 200, 190)), (0.5, (245, 70, 60)), (1, (170, 10, 20)))"
    r1 = "ROUGE_ = H2._degv((0, (165, 170, 252)), (0.3, (80, 86, 247)), (0.6, (64, 70, 206)), (1, (21, 25, 87)))"
    assert r0 in corps and '((60, 5, 10), 5)], it=0.22, extru=(4, 5, (40, 0, 5)))' in corps
    corps = corps.replace(r0, r1).replace('((60, 5, 10), 5)], it=0.22, extru=(4, 5, (40, 0, 5)))', '((8, 8, 44), 5)], it=0.22, extru=(4, 5, (5, 5, 35)))')
    ns = dict(T7.__dict__); exec('def _ns3(T, BLANC_):\n' + textwrap.indent(corps, '    ') + '\n', ns)
    yield from ns['_ns3'](T, BLANC_)

def online_300():
    """(16/12, 3.00) Affiches « Online Tips » (montée de rang en ligne, manches, auras) : grands titres en dégradé jaune -> orange
    penchés, légendes blanches penchées à ombre sombre, bandeau rouge à texte jaune, bulle blanche. Personnages, badges ONLINE,
    WIN / LOSE / VS et chiffres gardés. Vocabulaire du jeu : ラウンド = manche, 昇格 = montée, クリアグリーン = Vert clair."""
    O = 'Common__Tips__Texture__OnlineTips__T_OnlineTips_%s.png'
    JO = H2._deg2d((255, 240, 20), (245, 90, 15))
    BL = [(0, (255, 255, 255)), (1, (246, 246, 246))]
    def titre(txt, t=150): return F.ombre(H2._relief(txt, t, JO, [], it=0.22), 4, 5, 4, (40, 10, 0), 0.6)
    def blanc(txt, t=60, it=0.18): return F.ombre(F.texte_couches(txt, 'gothique', t, [], BL, it), 2, 3, 3, (0, 0, 0), 0.8)
    def poser(img, b, box, cmin=0.58, ancre='c'): H2._poser_h(img, b, *box, cmin=cmin, ancre=ancre)
    # 01 : montée de rang
    f = O % '01'; img = T7._noir_blanc(f, [((1005, 618, 1222, 668), ['Bravo !'])])
    a = H2._effacer(np.array(img), [(200, 40, 1070, 152), (225, 162, 1055, 218), (540, 545, 740, 578)], pad=6); img = Image.fromarray(a)
    poser(img, titre('Bravo pour ta montée !'), (205, 45, 1065, 150))
    poser(img, blanc('Encore plus de façons de jouer à DAC !', 70), (230, 165, 1050, 215))
    c = F.texte_couches('Vert clair', 'gothique', 50, [((15, 15, 15), 5)], BL, 0.0); poser(img, c, (545, 548, 735, 575))
    yield f, img
    # 02 : manches
    f = O % '02'
    a = H2._effacer(lire_in(f), [(270, 35, 1005, 155), (75, 210, 475, 280), (75, 287, 695, 323), (122, 362, 674, 403), (75, 490, 695, 565), (75, 567, 520, 608),
                                 (790, 555, 915, 574), (1095, 555, 1220, 574)], pad=5)
    img = Image.fromarray(a)
    poser(img, titre('Manches débloquées !'), (275, 40, 1000, 150))
    poser(img, blanc("C'est quoi, une manche ?", 110), (80, 213, 720, 277), ancre='g')
    poser(img, blanc('Gagne des points de manche selon tes résultats en duel !', 50), (80, 290, 690, 320), ancre='g')
    JA = [(0, (255, 250, 150)), (1, (255, 215, 30))]
    c = F.texte_couches('Relève le défi du classement aux points cumulés !', 'gothique', 50, [((20, 5, 0), 5)], JA, 0.18); poser(img, c, (125, 365, 670, 400), ancre='g')
    poser(img, blanc('De nouveaux tracés apparaissent !?', 110), (80, 494, 735, 562), ancre='g')
    poser(img, blanc('Les tracés changent à chaque manche !', 50), (80, 570, 515, 605), ancre='g')
    for box, coul in (((795, 557, 910, 572), [(0, (255, 255, 255)), (1, (255, 255, 255))]), ((1100, 557, 1215, 572), [(0, (255, 255, 255)), (1, (255, 255, 255))])):
        c = F.texte_couches('Points de manche', 'gothique', 40, [((10, 10, 10), 4)], coul, 0.0); poser(img, c, box)
    yield f, img
    # 03 : auras
    f = O % '03'
    a = H2._effacer(lire_in(f), [(480, 24, 800, 76), (345, 76, 930, 190), (125, 236, 335, 265), (55, 264, 380, 309), (1005, 234, 1150, 265), (905, 264, 1220, 309),
                                 (65, 438, 255, 472), (65, 612, 255, 647), (65, 657, 375, 683)], pad=5)
    img = Image.fromarray(a)
    poser(img, blanc('Cadeau de montée de rang !', 80, 0.15), (430, 26, 850, 74))
    poser(img, titre('Aura obtenue', 170), (350, 80, 925, 185))
    poser(img, blanc('Plein de motifs !', 50), (120, 237, 340, 264))
    poser(img, blanc('En récompense de manche !', 70), (55, 266, 380, 307))
    poser(img, blanc('En montant de rang,', 40), (1000, 240, 1155, 262))
    poser(img, blanc("la couleur d'aura change !", 70), (910, 268, 1215, 305))
    poser(img, blanc('Aura « Éclair »', 50), (70, 440, 250, 470), ancre='g')
    poser(img, blanc('Aura « Phénix »', 50), (70, 615, 250, 645), ancre='g')
    poser(img, blanc('※ Peut ne pas apparaître en récompense de manche', 30, 0.0), (70, 660, 370, 680), ancre='g')
    yield f, img

def _fond_commun(noms, seuil=20, dil=11):
    """Tampons d'un même cadre (même dessin, texte différent) : pour chacun, le texte = pixels qui diffèrent de TOUS les autres
    tampons du groupe (dilatés) ; le fond propre est repris, pixel par pixel, d'un tampon où il n'est pas caché ; ce que tous
    cachent est comblé par LaMa (alpha compris). Rend {n: (image nettoyée, masque du texte)}."""
    A = {n: lire_in(P % n) for n in noms}; M = {}
    for n in noms:
        t = np.ones(A[n].shape[:2], bool)
        for m in noms:
            if m != n: t &= np.abs(A[n].astype(int) - A[m].astype(int)).max(-1) > seuil
        t = cv2.morphologyEx(t.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        M[n] = cv2.dilate(t, np.ones((dil, dil), np.uint8)) > 0
    # les répliques se chevauchent beaucoup (même bandeau) : là où les trois tampons ont du texte de même couleur, l'écart ne le
    # voit pas. On cache donc, dans chaque tampon, toute la zone de texte du groupe (réunion fermée et remplie), refaite une fois.
    U = np.zeros_like(M[noms[0]])
    for n in noms: U |= M[n]
    U = ndi.binary_fill_holes(cv2.morphologyEx(U.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8))).astype(bool)
    U = cv2.dilate(U.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    for n in noms: M[n] = U
    propre = A[noms[0]].copy(); reste = U.copy()
    if reste.any():
        # silhouette du dessin (le texte déborde du cadre) : pièces opaques hors texte, fermées et remplies ; sous le texte caché
        # partout, alpha 255 dans la silhouette, 0 dehors (pas de LaMa sur l'alpha : il laissait des pavés)
        op = ((propre[..., 3] > 200) & ~reste).astype(np.uint8)
        cnt, _ = cv2.findContours(cv2.morphologyEx(op, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        sil = np.zeros_like(op); cv2.fillPoly(sil, [cv2.convexHull(np.vstack(cnt))], 1); sil = sil.astype(bool)   # cadre à peu près rond : enveloppe convexe
        _, (iy, ix) = ndi.distance_transform_edt(~(op > 0), return_indices=True); propre[..., :3] = np.where(reste[..., None], propre[iy, ix, :3], propre[..., :3])
        al = propre[..., 3].copy(); F.lama_ia(propre, reste.astype(np.uint8)); propre[..., 3] = np.where(reste, np.where(sil, 255, 0), al)
    out = {}
    for n in noms:
        a = A[n].copy(); a[M[n]] = propre[M[n]]; out[n] = (a, M[n])
    return out

TOHO = {   # n : lignes ; groupes (Sakuya, Remilia, Flandre) : dégradé du lettrage, lueur, boîte
    '0816': ['Ah…', "Le ménage n'avance pas !"], '0817': ['Pour si peu,', 'tu fais le malin ?'], '0818': ['Tu rentres bientôt ?', "J'ai du travail, moi."],
    '0819': ['Décidément, les humains', 'ne servent à rien.'], '0820': ['Tu crois vraiment', 'à ces naïvetés ?'], '0821': ['Que voulais-tu', 'donc dire ?'],
    '0822': ['Tu', "m'as appelée ?"], '0823': ['Tu veux bien', 'jouer avec moi ?'], '0824': ['Jouons', 'au danmaku.']}
TOHO_G = [(('0816', '0817', '0818'), [(0, (120, 235, 150)), (1, (25, 150, 85))], (5, 90, 55), (18, 262, 500, 445)),
          (('0819', '0820', '0821'), [(0, (215, 185, 255)), (1, (140, 70, 225))], (110, 0, 120), (22, 262, 500, 445)),
          (('0822', '0823', '0824'), [(0, (255, 200, 60)), (1, (240, 100, 15))], (150, 10, 20), (22, 280, 480, 440))]

def tampons_toho_300():
    """(16/12, 3.00) Tampons de chat de la collab Touhou 2 (retour EX) : Sakuya (vert), Remilia (violet), Flandre (orange).
    Fond sous le texte repris des deux autres tampons du même cadre (comme tampons_231), puis réplique française penchée comme
    l'originale : dégradé de la série, épais liseré blanc, lueur de la couleur sombre relevée sur l'original. Personnages gardés."""
    for noms, deg, lueur, (x0, y0, x1, y1) in TOHO_G:
        R = _fond_commun(list(noms))
        for n in noms:
            a, m = R[n]; img = Image.fromarray(a)
            b = G._contour(TOHO[n], deg, (255, 255, 255), 11, 80); b = F.lueur(b, lueur, 10, 1.6, 2)
            G._poser(img, b.rotate(6, Image.BICUBIC, expand=True), x0, y0, x1, y1, 2.2)
            yield P % n, img

# Tampons Kaiji : (boîte de la colonne, lignes, mode, sens). Mode 'b' = dans une bulle blanche (lettres blanchies),
# 'a' = sur le dessin à liseré blanc (LaMa). Sens 'v' = écrit en colonne (tourné, 1re ligne à droite), 'h' = à plat.
KAIJI = {
 '0826': [((338, 48, 404, 207), ['Quelle', 'aubaine… !'], 'b', 'v'), ((128, 70, 194, 387), ['Quelle chance', 'inouïe… !'], 'b', 'v')],
 '0827': [((122, 98, 214, 407), ["On s'arrête sur", 'un match nul… ?'], 'b', 'v')],
 '0828': [((102, 93, 192, 317), ["C'est criminel", '… !'], 'b', 'v')],
 '0829': [((353, 103, 404, 332), ['Je vais mourir… !'], 'b', 'v'), ((58, 108, 139, 337), ['Je vais y rester', '… !'], 'b', 'v')],
 '0831': [((172, 92, 342, 412), ["L'avenir est", 'entre nos mains'], 'a', 'v')],
 '0832': [((46, 60, 170, 430), ['Gratitude absolue', '… !'], 'a', 'v'), ((366, 168, 407, 322), ['Merci… !'], 'b', 'v')],
 '0833': [((286, 88, 420, 237), ['Ta façon', 'de libérer', 'tes désirs'], 'b', 'v'), ((88, 93, 137, 252), ['est nulle…'], 'b', 'v')],
 '0834': [((383, 108, 454, 317), ['Ça ne compte', 'pas… !'], 'b', 'v'), ((98, 133, 160, 307), ['Ce duel… !'], 'b', 'v')],
 '0836': [((46, 133, 142, 307), ["L'argent", 'pèse plus', 'que la vie… !'], 'b', 'v')],
 '0837': [((108, 148, 192, 332), ['Un minable', 'sans intérêt… !'], 'b', 'v')],
 '0839': [((323, 48, 410, 267), ['Le perdant est', 'désigné… !'], 'b', 'v')],
 '0840': [((330, 100, 450, 245), ['Et', 'pourtant…'], 'b', 'h'), ((50, 103, 142, 302), ["Ce n'est pas", 'un rêve… !'], 'b', 'v')],
 '0841': [((303, 108, 367, 237), ['La réalité… !'], 'b', 'v'), ((58, 123, 127, 252), ["C'est ça,", 'la réalité… !'], 'b', 'v')],
 '0843': [((400, 153, 454, 347), ['Sanction… !'], 'b', 'v')],
 '0844': [((70, 50, 210, 285), ['Toi, gagner,', "c'est bien", 'la moindre', 'des choses… !'], 'b', 'h')],
 '0846': [((393, 103, 450, 332), ['Glacée'], 'a', 'v'), ((56, 98, 157, 422), ['comme il faut', '… !'], 'a', 'v')],
 '0848': [((350, 83, 450, 257), ['1050 ans', 'au sous-sol… !'], 'b', 'v'), ((70, 300, 160, 420), ['Hein… !'], 'b', 'v')]}

KAIJI_RESTES = {'0844': [('blanc', (85, 68, 190, 95))], '0832': [('lama', (38, 42, 100, 128))]}

def _lettres(a, lim=90):
    """Lettres de manga : pièces sombres de taille de lettre dont le pourtour (anneau de 3 à 9 px) est blanc à plus de 80 %."""
    z = a[..., :3].astype(int); op = a[..., 3] > 150
    sombre = (z.max(-1) < 130) & op; blanc = (z.min(-1) > 205) & op
    lab, k = ndi.label(sombre); t = np.zeros(sombre.shape, bool)
    for i, s_ in enumerate(ndi.find_objects(lab)):
        ys, xs = s_; h, w = ys.stop - ys.start, xs.stop - xs.start
        if h > lim or w > lim or (h < 3 and w < 3): continue
        y0, y1, x0, x1 = max(0, ys.start - 6), ys.stop + 6, max(0, xs.start - 6), xs.stop + 6
        c = lab[y0:y1, x0:x1] == i + 1
        ring = cv2.dilate(c.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool) & ~cv2.dilate(c.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        if ring.sum() and blanc[y0:y1, x0:x1][ring].mean() > 0.8: t[y0:y1, x0:x1] |= c
    return t

def tampons_kaiji_300():
    """(16/12, 3.00) Tampons de chat de la collab Kaiji (cases de manga noir et blanc) : lettres trouvées automatiquement (pièces
    sombres cernées de blanc) dans la zone de chaque réplique ; blanchies dans les bulles, effacées par LaMa avec leur liseré blanc
    sur le dessin ; français en lettres noires (liseré blanc hors bulle) posé sur l'emprise des lettres d'origine, écrit en colonne
    comme les cases de manga (tampons MF Ghost, 2.71). Onomatopées « ざわ… » (0825), « ぐにゃあ » (0838), « ジャ » (0847) gardées."""
    for n, items in KAIJI.items():
        a = lire_in(P % n); z = a[..., :3].astype(int); op = a[..., 3] > 150; L = _lettres(a); poses = []
        for (x0, y0, x1, y1), _l, mode, sens in items:
            bx = np.zeros_like(L); bx[max(0, y0 - 12):y1 + 12, max(0, x0 - 12):x1 + 12] = True; t = L & bx
            ys, xs = np.where(t); m_ = 4 if sens == 'v' else 14; poses.append((xs.min() - m_, ys.min() - m_, xs.max() + m_, ys.max() + m_))
            if mode == 'b':
                mk = cv2.dilate(t.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & (z.min(-1) > 120 if False else True)
                a[mk & op, :3] = 255
            else:
                pres = cv2.dilate(t.astype(np.uint8), np.ones((27, 27), np.uint8)).astype(bool)
                t = t | (pres & (z.min(-1) > 150) & op)
                mk = cv2.dilate(t.astype(np.uint8), np.ones((5, 5), np.uint8)); al = a[..., 3].copy()
                g = np.repeat(al[..., None], 3, -1).astype(np.uint8); F.lama_ia(a, mk); F.lama_ia(g, mk); a[..., 3] = np.where(mk > 0, g[..., 0], al)
        for quoi, (x0, y0, x1, y1) in KAIJI_RESTES.get(n, ()):   # bouts de lettres touchant le bord (non trouvés) : retouche locale
            if quoi == 'blanc': zz = a[y0:y1, x0:x1]; zz[(zz[..., :3].max(-1) < 200) & (zz[..., 3] > 150), :3] = 255
            else:
                mk = np.zeros(a.shape[:2], np.uint8); mk[y0:y1, x0:x1] = 1; al = a[..., 3].copy(); g = np.repeat(al[..., None], 3, -1).astype(np.uint8)
                F.lama_ia(a, mk); F.lama_ia(g, mk); a[..., 3] = np.where(mk > 0, g[..., 0], al)
        img = Image.fromarray(a)
        for ((x0, y0, x1, y1), l, mode, sens), (px0, py0, px1, py1) in zip(items, poses):
            b = G._bloc(l, cont=(255, 255, 255)) if mode == 'a' else G._bloc(l)
            if sens == 'v': b = b.rotate(-90, Image.BICUBIC, expand=True)
            G._poser(img, b, px0, py0, px1, py1, 3.0)
        yield P % n, img

FAMILLES = {'tampons_kaiji_300': tampons_kaiji_300, 'tampons_toho_300': tampons_toho_300, 'online_300': online_300, 'saison5_300': saison5_300, 'noms_300': noms_300, 'astuces_300': astuces_300, 'porte_cles_300': porte_cles_300, 'nouvelan_300': nouvelan_300}
if __name__ == '__main__':
    fam = sys.argv[1]; dst = os.path.join(ICI, 'familles', fam); os.makedirs(dst, exist_ok=True)
    for f, img in FAMILLES[fam](): img.save(os.path.join(dst, f))
    F.a_valider(fam); print(fam, len(os.listdir(dst)))
