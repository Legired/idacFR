"""Familles d'images de la 2.80 : mêmes outils que les versions précédentes, originaux pris dans idac280/ui/in."""
import os, sys, json
sys.path.insert(0, r'@RACINE@\idac150\ui'); sys.path.insert(0, r'@RACINE@\idac170\ui'); sys.path.insert(0, r'@RACINE@\idac210\ui')
sys.path.insert(0, r'@RACINE@\idac271\ui')
import numpy as np, cv2
from PIL import Image
import familles as F
import familles170 as G
import familles210 as H2
import familles271 as T7
from familles170 import *
ICI = os.path.dirname(os.path.abspath(__file__))
for _m in (F, G, H2, T7): _m.ICI = ICI
P = 'Common__ChatStamp__Texture__T_ChatStamp_%s.png'

# Tampons de la collab Miku : texte foncé (couleur de chaque série) à liseré blanc, sur le panneau coloré ; personnages gardés.
MIKU = {'0807': ["C'est parfait ♪"], '0808': ['Encore un', 'petit effort !'], '0809': ['Faisons vibrer', 'notre avenir'],
        '0810': ['Bravo, bravo,', 'clap clap !'], '0811': ['Courage !'], '0812': ["J'ai pris froid hier,", "je n'ai plus de voix"],
        '0813': ['Tu es incroyable !'], '0814': ["On s'y met", 'ensemble ?'], '0815': ['Juste tourner,', "c'était amusant"]}
COUL = {'0807': (0, 44, 48), '0808': (0, 44, 48), '0809': (0, 44, 48), '0810': (50, 37, 0), '0811': (50, 37, 0), '0812': (50, 37, 0),
        '0813': (60, 0, 40), '0814': (60, 0, 40), '0815': (60, 0, 40)}   # relevé sur les lettres d'origine

# fins de phrase posées sur le personnage (pièces reliées à ses contours) : zone effacée d'office
FORCE = {'0808': ((330, 222, 445, 288),), '0809': ((215, 192, 300, 298),), '0814': ((335, 222, 480, 288),), '0815': ((295, 222, 480, 288),)}

def tampons_miku_280():
    """(16/12, 2.80) Tampons de chat de la collab Hatsune Miku (Miku, Rin et Len, Luka)."""
    vieux = G._bloc
    for n, l in MIKU.items():
        c = COUL[n]
        G._bloc = lambda li, deg=None, cont=None, taille=80, interligne=1.12, c=c: vieux(li, [(0, c), (1, c)], cont, taille, interligne)
        try: yield P % n, T7._tampon_auto(P % n, l, crit='noir', box=(20, 150, 505, 380), lim=160, dil=5, style='noirblanc', halo=17, halo_seuil=200, kmax=0.6,
                                          force=FORCE.get(n, ()))
        except Exception as e: print('ECHEC', n, repr(e)[:150])
        finally: G._bloc = vieux

def noms_280():
    """(16/12, 2.80) Noms d'articles chromés (auras, gobelets, fonds de menu, compteur : comme noms_271) et menu Défi Bunta (legende, comme 1.50)."""
    M = 'Select__MeterCustomize__Select__Texture__meter_custmize_mozi_%d.png'; C = 'Select__PaperCupCustomize__Select__Texture__T_Cup_Customize_Mozi_%d.png'
    Q = 'Select__MenuBGCustomize__Texture__ItemParts__T_MenuCustom_PanelItemName_%02d.png'; A = 'Select__AuraCustomize__Select__AuraForm__Texture__aura_form_mozi_%d.png'
    T = {A % 25: 'Hatsune Miku', A % 26: 'Kagamine Rin & Len', A % 27: 'Megurine Luka',
         C % 34: 'Hologramme (Hatsune Miku)', C % 35: 'Hologramme (Kagamine Rin & Len)', C % 36: 'Hologramme (Megurine Luka)',
         Q % 19: 'Parking souterrain', Q % 20: 'Daikoku PA (nuit)', M % 106: 'Infinity (souvenir du tournoi 2nd)'}
    for f, txt in T.items():
        a = lire_in(f); H, W = a.shape[:2]; ys, xs = np.where(a[..., 3] > 150)
        yield f, F._chrome_lignes(txt, W, H, xs.min(), xs.max(), ys.min(), ys.max())
    f = 'Select__Story__Bunta__Textures__T_Bunta_Select_mozi00.png'; yield f, F.legende(f, 'Défi Bunta', fort=True)
    B = 'Select__Story__Bunta__Textures__mozi__T_Bunta_Select_mozi%s.png'
    for n, txt in (('03', 'Irohazaka / Descente'), ('04', 'Akina (neige) / Descente'), ('05', 'Myogi / Descente'), ('06', 'Momiji Line / Descente'),
                   ('07', 'Happogahara / Aller'), ('08', 'Usui / Sens gauche'), ('09', 'Sadamine / Descente'), ('10', 'Tsukuba / Aller'),
                   ('11', 'Tsuchisaka / Aller'), ('12', 'Yabitsu / Descente')):
        yield B % n, F.legende(B % n, txt, fort=True)

FAMILLES = {'tampons_miku_280': tampons_miku_280, 'noms_280': noms_280}
if __name__ == '__main__':
    fam = sys.argv[1]; dst = os.path.join(ICI, 'familles', fam); os.makedirs(dst, exist_ok=True)
    for f, img in FAMILLES[fam](): img.save(os.path.join(dst, f))
    F.a_valider(fam); print(fam, len(os.listdir(dst)))
