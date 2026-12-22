"""Affiches de la collab Hot-Version 2 (T_Expansion_Tips_HV2_Tips_01 à 05), sur le modèle des affiches Hot-Version 1 de la 2.10
(hotversion_210, validées) : mêmes formulations (« Le tournoi », « remporte-le et », « gagne des objets ! », « Épreuve de classement »,
« Tournoi du Maô », « La Légende des cols »), mêmes rendus. Gardés : logos Hot Version et du jeu, « Vol. 86 », « Info. 0x »,
mentions légales, adresse web, CLEAR / Locked, captures et vignettes d'objets."""
from familles321 import *
from familles321 import _or

T = HV + 'Tips__Textures__T_Expansion_Tips_HV2_Tips_%s.png'
BL = H2._degv((0, (255, 255, 255)), (1, (235, 235, 235)))
JA = H2._degv((0, (255, 255, 130)), (1, (255, 236, 0)))
OR = H2._degv((0, (255, 240, 110)), (0.5, (255, 165, 20)), (1, (235, 75, 10)))
RO = H2._degv((0, (255, 130, 90)), (0.5, (240, 40, 30)), (1, (195, 10, 20)))
RO_P = H2._degv((0, (245, 60, 50)), (0.55, (215, 20, 30)), (1, (150, 5, 15)))
OR_M = H2._degv((0, (255, 242, 195)), (0.5, (228, 178, 82)), (1, (155, 100, 28)))
NOIR = H2._degv((0, (40, 40, 40)), (1, (8, 8, 8)))

def L(txts, t, remp, traits, extru=(4, 6, (0, 0, 0)), it=0.15, police='gothique', ang=0, halo=None, inter=0.92):
    b = H2._bloc([H2._relief(x, t, remp, traits, extru=extru, it=it, police=police) for x in (txts if isinstance(txts, list) else [txts])], inter)
    if halo: b = F.lueur(b, halo[0], halo[1], halo[2] if len(halo) > 2 else 1.3, 2)
    return b.rotate(ang, Image.BICUBIC, expand=True) if ang else b
def blanc(t, ang=0, police='gothique', t_=70): return L(t, t_, BL, [((10, 10, 10), 6)], extru=(3, 4, (0, 0, 0)), it=0.1, ang=ang, police=police)

# conditions « lettre » (couleurs des lettrages, de leurs cernes et de leurs ombres)
def c_blanc_noir(z): return (z.min(-1) > 195) | (z.max(-1) < 55)
def c_jaune(z): return (z[..., 0] > 190) & (z[..., 1] > 170) & (z[..., 2] < 130)
def c_orange(z): return (z[..., 0] > 190) & (z[..., 0] - z[..., 1] > 40) & (z[..., 2] < 110)
def c_rouge(z): return (z[..., 0] > 160) & (z[..., 1] < 100) & (z[..., 2] < 110)
def c_or(z): return (z[..., 0] > 120) & (z[..., 0] - z[..., 2] > 50) & (z[..., 1] > 70)
def ou(*cs): return lambda z: np.logical_or.reduce([c(z) for c in cs])

def logo_hv(sh):
    """Affiche 1 : le logo Hot Version touche « 第2弾開催中! » ; tout ce qui est au-dessus de la ligne (830, 425) -> (1800, 300) est le logo."""
    Y, Xg = np.mgrid[:sh[0], :sh[1]]; return (Y < 425 - (Xg - 830) * 125 / 970) & (Xg >= 500) & (Y >= 100)

PIL = ((1402, 20, 1648, 50), ou(c_jaune, lambda z: z.max(-1) < 70))
def pastille(img):   # « ホットバージョン ×DAC » -> « Hot Version ×DAC » (comme la 2.10)
    H2._poser_h(img, L('Hot Version ×DAC', 40, JA, [((20, 20, 20), 3)], extru=None, it=0.0), 1412, 22, 1640, 48, cmin=0.8)

def affiche(n, effacer, blocs, dil=11, garder=None):
    a0 = lire_in(T % n); a = a0.copy()
    for box, cond, *d in [PIL] + effacer:
        if cond == 'cv':   # petite plaque : diffusion classique (LaMa y redessine de faux caractères)
            x0, y0, x1, y1 = box; mk = np.zeros(a.shape[:2], np.uint8); mk[y0:y1, x0:x1] = 1
            a[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3]), mk, 9, cv2.INPAINT_TELEA)
        else: a = eff_glyphes(a, box, cond, d[0] if d else dil)
    if garder is not None: g = garder(a.shape[:2]); a[g] = a0[g]   # éléments graphiques de l'original remis tels quels
    img = Image.fromarray(a); pastille(img)
    for box, bloc, *cm in blocs: H2._poser_h(img, bloc, *box, cmin=cm[0] if cm else 0.7)
    return T % n, img

def hv2_affiches_321():
    tout = lambda z: np.ones(z.shape[:2], bool)
    yield affiche('01', [((312, 12, 492, 80), c_blanc_noir),
                         ((515, 322, 1818, 708), ou(c_jaune, c_blanc_noir, c_rouge, lambda z: (z[..., 2] > 170) & (z[..., 0] < 140) & (z[..., 1] > 140)))],
                  [((316, 16, 488, 76), L(['Image 16:9', 'plus percutante'], 40, BL, [((10, 10, 10), 3)], extru=None, it=0.0), 0.8),
                   ((530, 345, 1805, 695), L(['Collab, 2e partie', 'en cours !'], 130, JA, [((10, 10, 10), 9), ((255, 255, 255), 7)], extru=(5, 7, (0, 0, 0)), it=0.12, ang=12, inter=0.9), 0.85)],
                  garder=logo_hv)
    tout = lambda z: np.ones(z.shape[:2], bool)
    orange_l = lambda z: (z[..., 0] > 140) & (z[..., 0] - z[..., 2] > 70) & (z[..., 1] > 35)
    yield affiche('02', [((32, 42, 432, 568), tout), ((22, 450, 590, 625), tout),
                         ((28, 612, 1080, 915), tout),
                         ((945, 420, 1870, 712), ou(orange_l, c_jaune, c_blanc_noir)),
                         ((1170, 665, 1400, 750), lambda z: ((z[..., 0] > 140) & (z[..., 0] - z[..., 2] > 70) & (z[..., 1] < 175)) | (z.max(-1) < 95)),
                         ((1188, 363, 1322, 414), ou(orange_l, c_rouge, c_blanc_noir)), ((1385, 322, 1576, 384), ou(c_jaune, lambda z: (z[..., 1] > 120) & (z[..., 2] < 140) & (z[..., 1] > z[..., 2] + 40), lambda z: z.max(-1) < 55), 15),
                         ((1693, 378, 1884, 427), c_blanc_noir),
                         ((1498, 935, 1898, 1035), ou(c_rouge, c_blanc_noir))],
                  [((30, 60, 600, 610), F.lueur(L(['La Légende', 'des cols'], 170, RO_P, [((255, 255, 255), 11)], extru=(5, 7, (70, 0, 0)), it=0.0, police='serif_g', inter=0.95), (255, 238, 40), 18, 1.6, 3), 0.7),
                   ((35, 655, 1070, 905), F.lueur(L('est de retour !', 190, NOIR, [], extru=None, it=0.0, police='serif_g'), (255, 238, 40), 18, 1.8, 3), 0.7),
                   ((960, 430, 1860, 705), L(['Remporte le tournoi', 'et défie les rois des cols !'], 110, OR, [((45, 12, 0), 7), ((255, 255, 255), 6)], it=0.12, ang=12, police='serif_gi'), 0.8),
                   ((1180, 370, 1330, 408), blanc('Manabu Orido', t_=50), 0.6), ((1415, 334, 1585, 374), blanc('Keiichi Tsuchiya', t_=50), 0.6),
                   ((1690, 382, 1895, 422), blanc('Nobuteru Taniguchi', t_=50), 0.6),
                   ((1500, 940, 1895, 1030), L('La 1re partie revient !', 100, RO, [((255, 255, 255), 8)], extru=(4, 6, (40, 0, 0)), it=0.1, police='serif_g'), 0.75)])
    yield affiche('03', [((45, 48, 1162, 258), ou(c_orange, c_jaune, c_blanc_noir)), ((48, 262, 514, 362), ou(c_orange, c_jaune, c_blanc_noir)),
                         ((50, 383, 242, 444), c_blanc_noir), ((1215, 396, 1410, 464), c_blanc_noir), ((1451, 451, 1646, 520), c_blanc_noir),
                         ((72, 655, 1268, 928), ou(c_orange, c_jaune, c_blanc_noir)), ((1360, 750, 1684, 828), ou(c_or, c_jaune, lambda z: z.max(-1) < 60)),
                         ((1785, 76, 1898, 852), c_blanc_noir), ((1626, 868, 1902, 992), ou(lambda z: z.min(-1) > 190, c_jaune, lambda z: z.max(-1) < 60))],
                  [((45, 55, 1160, 252), L('Le tournoi', 180, OR, [((45, 12, 0), 9), ((255, 255, 255), 7)], extru=(5, 7, (0, 0, 0)), it=0.05, police='serif_gi'), 0.8),
                   ((52, 270, 512, 358), L('remporte-le et', 100, OR, [((45, 12, 0), 7), ((255, 255, 255), 6)], it=0.15)),
                   ((52, 388, 240, 440), blanc('Avatar', ang=4)), ((1218, 400, 1408, 460), blanc('Compteur', ang=4)), ((1455, 455, 1644, 516), blanc('Avatar', ang=4)),
                   ((75, 670, 1262, 920), L('gagne des objets !', 160, RO, [((255, 255, 255), 8)], extru=(5, 7, (40, 0, 0)), it=0.15, ang=8), 0.8),
                   ((1362, 755, 1682, 824), L('Objets de retour', 70, OR_M, [((40, 20, 0), 6)], extru=(2, 3, (0, 0, 0)), it=0.1), 0.7),
                   ((1790, 85, 1895, 845), L('Récompenses différentes à chaque tournoi !', 70, BL, [((10, 10, 10), 6)], extru=(3, 4, (0, 0, 0)), it=0.0, ang=-90), 0.8),
                   ((1630, 875, 1898, 988), L(['Détails sur', 'le site officiel !'], 60, H2._degv((0, (255, 250, 200)), (1, (255, 225, 90))), [((40, 20, 0), 5)], extru=None, it=0.1))])
    yield affiche('04', [((68, 100, 1860, 205), c_blanc_noir), ((465, 292, 1455, 492), tout),
                         ((165, 726, 241, 778), 'cv'), ((558, 686, 634, 737), 'cv'), ((1057, 639, 1144, 698), 'cv'), ((1505, 590, 1582, 642), 'cv'),
                         ((555, 765, 1335, 890), lambda z: z.min(-1) > 190)],
                  [((75, 108, 1850, 198), L('Toi qui as joué au mode spécial la dernière fois !', 90, BL, [((60, 0, 0), 6)], extru=(3, 4, (0, 0, 0)), it=0.12), 0.8),
                   ((475, 300, 1445, 485), L('Reprends où tu en étais !', 150, BL, [((10, 10, 10), 8)], extru=(5, 7, (0, 0, 0)), it=0.12, ang=4), 0.8),
                   ((158, 734, 270, 772), blanc('re manche', t_=50, ang=6), 0.6), ((552, 694, 662, 732), blanc('e manche', t_=50, ang=6), 0.6),
                   ((1052, 650, 1168, 690), blanc('e manche', t_=50, ang=6), 0.6), ((1500, 598, 1610, 634), blanc('e manche', t_=50, ang=6), 0.6),
                   ((560, 772, 1330, 885), L("Tu reprends avec ta progression d'alors !", 80, BL, [((150, 10, 10), 6)], extru=(3, 4, (60, 0, 0)), it=0.12, ang=6), 0.8)])
    yield affiche('05', [((60, 24, 940, 100), c_blanc_noir), ((78, 110, 672, 342), tout),
                         ((105, 628, 1090, 716), tout), ((15, 705, 1108, 916), tout),
                         ((1072, 378, 1872, 568), ou(c_rouge, c_orange, c_blanc_noir)),
                         ((1142, 628, 1240, 670), c_blanc_noir), ((1612, 620, 1804, 664), c_blanc_noir),
                         ((1118, 826, 1722, 988), ou(c_rouge, c_orange, c_jaune, c_blanc_noir)), ((1428, 154, 1562, 196), lambda z: z.min(-1) > 190)],
                  [((65, 32, 950, 106), L('Un nouveau « Maô » va naître ici', 70, BL, [((10, 10, 10), 6)], extru=(3, 4, (0, 0, 0)), it=0.05, police='serif_gi'), 0.8),
                   ((80, 118, 665, 338), L(['La Légende', 'des cols'], 110, OR_M, [((40, 20, 0), 6)], extru=(4, 5, (0, 0, 0)), it=0.05, police='serif_gi'), 0.8),
                   ((110, 628, 1045, 702), L('Épreuve de classement', 80, BL, [((10, 10, 10), 6)], extru=(3, 4, (0, 0, 0)), it=0.1, police='serif_gi')),
                   ((25, 708, 1100, 905), L('Tournoi du Maô 2nd', 170, CHROME_HV, [((10, 10, 10), 7)], extru=(4, 6, (0, 0, 0)), it=0.05, police='serif_gi'), 0.8),
                   ((1080, 385, 1865, 560), L('Participe au classement !', 120, RO, [((255, 255, 255), 9)], extru=(5, 7, (40, 0, 0)), it=0.15, ang=8), 0.85),
                   ((1144, 630, 1240, 668), blanc('Aura')), ((1612, 622, 1804, 662), blanc("Fond d'avatar", ang=4)),
                   ((1122, 830, 1716, 982), L(['Selon ton classement,', 'gagne des objets !'], 100, OR, [((45, 12, 0), 7), ((255, 255, 255), 6)], it=0.15, ang=8), 0.8),
                   ((1432, 158, 1558, 192), blanc('Spécial', ang=8, t_=50), 0.7)])

FAMILLES['hv2_affiches_321'] = hv2_affiches_321

if __name__ == '__main__':
    import shutil
    fam = 'hv2_affiches_321'; out = os.path.join(ICI, 'familles', fam)
    if os.path.isdir(out): shutil.rmtree(out)
    os.makedirs(out); n = 0
    for f, img in hv2_affiches_321(): img.save(os.path.join(out, f)); n += 1
    F.a_valider(fam); print(fam, n)
