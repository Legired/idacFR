"""Familles de l'extension KANDO de la 2.80 (mode spécial Hatsune Miku « Project DIVA », IND/Expansion/02_KANDO, oubliée par la
1re extraction) : originaux dans idac280/ui/in/IND__Expansion__*.png (copiés depuis idac280/exp/in, voir extraire280-exp.py).
Outils repris de la 2.71 (familles271exp : extension MF Ghost, validée le 16/12)."""
import os, sys
sys.path.insert(0, r'@RACINE@\idac271\ui')
from familles271exp import *
import familles271exp as X
ICI = os.path.dirname(os.path.abspath(__file__))
for _m in (F, G, H2, T7, X): _m.ICI = ICI
K = 'IND__Expansion__02_KANDO__UI__'
BLANC = H2._degv((0, (255, 255, 255)), (1, (240, 240, 244)))

def _logo_vs(txt, t=120):
    """« VS. 選択 » / « VS. SELECT » : lettres blanc argenté en italique, cerne noir, ombre portée."""
    c = F.texte_couches(txt, 'gothique', t, [((15, 15, 20), max(4, t // 12))], [(0, (255, 255, 255)), (0.55, (238, 240, 242)), (1, (190, 196, 200))], 0.2)
    return F.ombre(c, max(3, t // 20), max(4, t // 14), 3, (0, 0, 0), 0.8)

def kando_menus_280():
    """(16/12, 2.80) Menus du mode Project DIVA : VS. CHOIX / CHOIX DU VS, étiquettes « Les deux venus de Tokyo » et « Les assassins
    de Tokyo » des fonds, Objets collab à gagner !, Figurine acrylique / Pièces d'accessoires / Musique, panneau Aime, ▶HISTOIRE.
    Mêmes rendus que mfg_menus_271 (validé) ; termes repris des textes traduits (Les deux venus de Tokyo, Figurine acrylique)."""
    for f, txt in ((K + 'Continue__Texture__T_Expansion_DIVA_Continue_mozi.png', 'VS. CHOIX'),
                   (K + 'MapIdSelect__Texture__T_Expansion_DIVA_MenuTitle_01.png', 'CHOIX DU VS')):
        a = lire_in(f); H, W = a.shape[:2]; ys, xs = np.where(a[..., 3] > 120)
        img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); H2._poser_h(img, _logo_vs(txt), 4, ys.min(), W - 4, ys.max(), cmin=0.6); yield f, img
    # chargement : « 東京から来た二人 » blanc cerné de noir sur le blanc du fond
    for n in (1, 2, 3):
        f = K + 'Load__Texture__T_Expansion_DIVA_Load_%02d.png' % n; a = X._eff2(lire_in(f), [(1330, 632, 1562, 676)], pad=2)
        img = Image.fromarray(a)
        c = F.texte_couches('Les deux venus de Tokyo', 'gothique', 70, [((10, 10, 12), 7)], [(0, (255, 255, 255)), (1, (240, 240, 240))], 0.2)
        c = F.ombre(c, 3, 4, 2, (0, 0, 0), 0.7); H2._poser_h(img, c, 1330, 634, 1720, 674, cmin=0.8, ancre='g'); yield f, img
    # sélection : « 東京からの刺客 » sur la bande turquoise, « 東京から来た二人 » en grand
    for n in (1, 2, 3):
        f = K + 'MapIdSelect__Texture__T_Expansion_DIVA_MapID_BG_%02d.png' % n; a = X._eff2(lire_in(f), [(1620, 352, 1862, 400), (1395, 402, 1860, 484)], pad=3)
        img = Image.fromarray(a)
        c = F.texte_couches('Les assassins de Tokyo', 'gothique', 70, [((10, 10, 12), 5)], [(0, (255, 255, 255)), (1, (236, 238, 240))], 0.2)
        H2._poser_h(img, F.ombre(c, 3, 4, 2, (0, 0, 0), 0.8), 1560, 358, 1860, 396, cmin=0.7, ancre='d')
        c = F.texte_couches('Les deux venus de Tokyo', 'gothique', 120, [((10, 10, 12), 6)], [(0, (255, 255, 255)), (1, (236, 238, 240))], 0.2)
        H2._poser_h(img, F.ombre(c, 5, 7, 4, (0, 0, 0), 0.8), 1250, 408, 1860, 478, cmin=0.7, ancre='d'); yield f, img
    # vignette « コラボアイテムをゲット! »
    f = K + 'ModeSelect__Texture__T_Expansion_DIVA_ModeRewardImage.png'; a = X._eff2(lire_in(f), [(128, 312, 595, 368)], pad=3)
    img = Image.fromarray(a)
    # relevé : lettres bleu nuit (3, 1, 27), liseré jaune (251, 223, 46) -> orange (243, 182, 19), lueur orange (202, 105, 0)
    c = H2._relief('Objets collab à gagner !', 90, H2._degv((0, (14, 10, 40)), (1, (3, 1, 27))), [((251, 223, 46), 4), ((243, 182, 19), 3)], it=0.22)
    c = F.lueur(c.crop(c.getbbox()), (202, 105, 0), 7, 0.9, 1)
    H2._poser_h(img, c, 128, 314, 595, 366, cmin=0.7)
    yield f, img
    # étiquettes des récompenses
    f = K + 'ModeSelect__Texture__T_Expansion_DIVA_ModeRewardName.png'; a = X._eff2(lire_in(f), [(45, 32, 165, 58), (268, 32, 420, 58), (528, 32, 592, 58)], pad=3)
    img = Image.fromarray(a)
    for txt, (x0, x1) in (('Figurine acrylique', (36, 174)), ("Pièces d'accessoires", (258, 432)), ('Musique', (512, 610))):
        H2._poser_h(img, H2._relief(txt, 70, BLANC, [((25, 25, 30), 5)], extru=(2, 3, (0, 0, 0)), it=0.2), x0, 34, x1, 56, cmin=0.65)
    yield f, img
    # panneau Aime (mêmes phrases que la 2.71)
    f = K + 'Result__Texture__T_Expansion_DIVA_Result_Guest.png'; a = X._eff2(lire_in(f), [(366, 258, 516, 314), (160, 336, 436, 368)], pad=0, transp=True)
    img = Image.fromarray(a)
    H2._poser_h(img, H2._relief('Cette marque', 50, BLANC, [((25, 25, 30), 4)], it=0.0), 368, 266, 514, 286, cmin=0.7)
    H2._poser_h(img, H2._relief('suffit !', 50, BLANC, [((25, 25, 30), 4)], it=0.0), 368, 290, 514, 310, cmin=0.7)
    H2._poser_h(img, H2._relief('Une question ? Demande au personnel', 50, BLANC, [((25, 25, 30), 3)], it=0.0), 150, 342, 446, 364, cmin=0.7)
    yield f, img
    # bouton commun « ▶DRAMA » -> « ▶HISTOIRE » (comme MF Ghost)
    f = 'IND__Expansion__Common__UI__Texture__T_Expansion_Common_Focus_Icon_Movie.png'; a = lire_in(f)
    sel = (a[16:42, 58:152, 3] > 200) & (a[16:42, 58:152, :3].max(-1) < 110)
    coul = tuple(int(v) for v in np.median(a[16:42, 58:152][sel][:, :3], 0))
    a = X._eff2(a, [(58, 15, 152, 42)], pad=1); img = Image.fromarray(a)
    H2._poser_h(img, H2._relief('HISTOIRE', 80, H2._degv((0, coul), (1, coul)), [], it=0.0), 58, 17, 154, 40, cmin=0.6, ancre='g')
    yield f, img

def kando_astuces_280():
    """(16/12, 2.80) Affiches du mode Project DIVA : même rendu que les affiches Touhou (tohou_231, validé) et MF Ghost
    (mfg_astuces_271, validé) : titres blancs à cerne bleu-vert sombre et ombre, « VS. … » en serif ardoise à liseré blanc.
    Logo Project DIVA, titres des musiques (ロミオとシンデレラ, ネトゲ廃人シュプレヒコール, テオ), mentions légales et badges
    CLEAR / Locked de la capture d'écran gardés."""
    T = K + 'Tips__T_Expansion_Tips_DIVA_Tips_%02d.png'
    BLC = [(0, (255, 255, 255)), (1, (242, 246, 248))]
    def titre(txt, t, bord=(8, 45, 55), om=(0, 25, 30)):
        c = F.texte_couches(txt, 'gothique', t, [(bord, max(3, t // 12))], BLC, 0.14)
        return F.ombre(c, max(2, t // 16), max(3, t // 11), max(2, t // 16), om, 0.9)
    def vs(txt, t):
        c = F.texte_couches(txt, 'serif_gi', t, [((255, 255, 255), max(3, t // 16))], [(0, (70, 94, 110)), (0.45, (32, 44, 52)), (1, (0, 0, 0))], 0.0)
        return F.lueur(c, (255, 255, 255), 6, 1.0, 1)
    def P(img, c, box, ancre='c', cmin=0.72, ang=0):
        if ang: c = c.rotate(ang, Image.BICUBIC, expand=True)
        x0, y0, x1, y1 = box; H2._poser_h(img, c, x0, y0, x1, y1, cmin=cmin, ancre=ancre)
    def efface(f, gros, petits=(), ext=(10, 8, 22, 26)):
        a = lire_in(f); H, W = a.shape[:2]
        bb = [(max(0, x0 - ext[0]), max(0, y0 - ext[1]), min(W, x1 + ext[2]), min(H, y1 + ext[3])) for x0, y0, x1, y1 in gros]
        return Image.fromarray(H2._effacer(a, bb + list(petits), pad=4))
    # 01 : « EX復刻開催中！ »
    f = T % 1; img = efface(f, [(995, 762, 1790, 856)])
    # relevé : blanc pur très gras en italique, épais cerne bleu-vert (3, 57, 64), relief plus sombre en bas à droite
    c = H2._relief('Retour EX en cours !', 160, H2._degv((0, (255, 255, 255)), (1, (250, 252, 252))), [((3, 57, 64), 15)], extru=(7, 10, (1, 30, 36)), it=0.24, halo=((3, 70, 80), 6))   # bord flou bleu-vert sombre
    P(img, c, (1000, 764, 1788, 858)); yield f, img
    # 02 : « Les deux venus de Tokyo surgissent sur les cols !? », VS. Expédition Kanto Nord, VS. Arc ???
    f = T % 2; img = efface(f, [(170, 78, 1030, 190), (1050, 110, 1770, 190), (976, 220, 1790, 276), (490, 584, 1338, 698)],
                            petits=[(450, 770, 858, 878), (1036, 770, 1452, 878)])
    P(img, titre('Les deux venus de Tokyo', 130), (175, 84, 1030, 186), 'g')
    P(img, titre('surgissent sur les cols !?', 80), (1040, 120, 1770, 184), 'g')
    P(img, titre('Bats les rivaux de chaque col et monte ton VS Lv. !', 60), (930, 226, 1785, 270), 'd')
    P(img, vs('VS. Expédition Kanto Nord', 110), (495, 592, 1335, 690))
    P(img, vs('VS. Arc ???', 90), (455, 780, 855, 870)); P(img, vs('VS. Arc ???', 90), (1040, 780, 1450, 870))
    yield f, img
    # 03 : « Monte ton VS Lv. et gagne des objets ! », récompenses, « Les récompenses changent selon le VS ! », renvoi au site
    f = T % 3
    a = lire_in(f)
    # libellés des objets inclinés, posés sur la figurine : seules les lettres (blanches à cerne bleu nuit) sont effacées
    mk = np.zeros(a.shape[:2], np.uint8)
    for x0, y0, x1, y1 in ((668, 470, 1046, 596), (100, 512, 252, 580)):
        z = a[y0:y1, x0:x1, :3].astype(int); mx = z.max(-1); sat = mx - z.min(-1)
        t_ = ((sat < 60) & (mx > 190)) | ((mx < 110) & (z[..., 2] >= z[..., 0]))
        t_ = cv2.morphologyEx(t_.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); mk[y0:y1, x0:x1] = cv2.dilate(t_, np.ones((11, 11), np.uint8))
    al = a[..., 3].copy(); F.lama_ia(a, mk); a[..., 3] = al
    H, W = a.shape[:2]
    gros = [(270, 96, 1696, 204), (484, 696, 1444, 790)]
    petits = [(714, 598, 1196, 696), (1244, 460, 1672, 592), (684, 850, 910, 904), (1030, 850, 1264, 904), (314, 304, 390, 327), (398, 384, 456, 406), (471, 461, 536, 483),
              (1456, 954, 1764, 1044)]
    bb = [(max(0, x0 - 10), max(0, y0 - 8), min(W, x1 + 22), min(H, y1 + 26)) for x0, y0, x1, y1 in gros]
    img = Image.fromarray(H2._effacer(a, bb + petits, pad=3))
    P(img, titre('Monte ton VS Lv. et gagne des objets !', 120), (275, 102, 1690, 198))
    # libellés des récompenses, relevé : dégradé blanc -> turquoise pâle, épais cerne bleu nuit (14, 21, 58), relief, inclinés
    def recomp(txt, t):
        # couches relevées : blanc -> turquoise (métal coupé à mi-hauteur), cerne bleu nuit, fin liseré bleu clair, lueur cyan
        return H2._relief(txt, t, H2._degv((0, (255, 255, 255)), (0.46, (236, 252, 252)), (0.52, (150, 214, 220)), (1, (205, 246, 246))),
                          [((14, 21, 58), max(4, t // 10)), ((140, 222, 244), max(2, t // 26))],
                          extru=(max(2, t // 26), max(3, t // 18), (6, 10, 34)), it=0.22, halo=((70, 200, 245), 7))
    P(img, recomp('Musique', 90), (100, 516, 256, 578), ang=5, cmin=0.62)
    P(img, recomp('Figurine acrylique', 90), (650, 464, 1060, 546), ang=8, cmin=0.58); P(img, recomp('(Hatsune Miku)', 80), (690, 536, 1040, 602), ang=8, cmin=0.6)
    P(img, recomp('Sticker vinyle', 90), (1250, 458, 1670, 540), ang=8, cmin=0.6); P(img, recomp('(Hatsune Miku)', 80), (1290, 530, 1650, 596), ang=8, cmin=0.6)
    for (x0, y0, x1, y1) in ((316, 307, 388, 324), (400, 387, 454, 403), (473, 464, 534, 480)):
        P(img, titre('- Musique -', 30, bord=(8, 30, 45)), (x0 - 6, y0, x1 + 6, y1), cmin=0.6)
    P(img, vs('VS. Expédition Kanto Nord', 80), (727, 627, 1187, 688))
    P(img, titre('Les récompenses changent selon le VS !', 110), (487, 702, 1440, 786))
    P(img, vs('VS. Arc ???', 60), (688, 855, 906, 900)); P(img, vs('VS. Arc ???', 60), (1034, 855, 1260, 900))
    P(img, titre("Plus d'infos sur le web !", 24), (1460, 958, 1700, 982), 'g', cmin=0.6)
    P(img, titre('Initial D THE ARCADE', 34), (1460, 986, 1760, 1018), 'g', cmin=0.6)
    P(img, titre('Site officiel', 22), (1460, 1022, 1600, 1042), 'g', cmin=0.6)
    yield f, img
    # 04 : « Toi qui as joué au dernier mode spécial ! Reprends où tu en étais ! »
    f = T % 4; img = efface(f, [(78, 96, 1842, 202), (476, 270, 1450, 490), (570, 770, 1324, 876)])
    P(img, titre('Toi qui as joué au dernier mode spécial !', 120), (85, 104, 1835, 196))
    P(img, titre('Reprends où tu en étais !', 220, bord=(90, 20, 0), om=(60, 10, 0)), (480, 306, 1445, 484), ang=4)
    P(img, titre("Tu repars avec ta progression d'alors !", 70), (575, 778, 1320, 870), ang=4)
    yield f, img

FAMILLES = {'kando_menus_280': kando_menus_280, 'kando_astuces_280': kando_astuces_280}
if __name__ == '__main__':
    fam = sys.argv[1]; dst = os.path.join(ICI, 'familles', fam); os.makedirs(dst, exist_ok=True)
    for f, img in FAMILLES[fam](): img.save(os.path.join(dst, f))
    F.a_valider(fam); print(fam, len(os.listdir(dst)))
