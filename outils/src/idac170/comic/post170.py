# Nettoyage 1.70 : comme post.py de la 1.50, mais le blanchiment des traces ne touche que les bulles réellement modifiées
# (composantes blanches de l'original qui contiennent un vrai changement), jamais les visages ou les trames.
import sys, os, numpy as np, cv2
from PIL import Image
src, out, dst = sys.argv[1:4]
os.makedirs(dst, exist_ok=True)
for f in sorted(os.listdir(out)):
    a = np.array(Image.open(os.path.join(src, f)).convert('RGBA'))
    r = np.array(Image.open(os.path.join(out, f)).convert('RGBA').resize((a.shape[1], a.shape[0])))
    go = a[..., :3].min(-1); gr = r[..., :3].min(-1)
    W = ((go >= 235) & (a[..., 3] > 0)).astype(np.uint8)
    B = cv2.morphologyEx(W, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    B = cv2.erode(B, np.ones((5, 5), np.uint8))
    d = np.abs(r[..., :3].astype(int) - a[..., :3].astype(int)).max(-1)
    if not (d > 6).any():
        Image.fromarray(a).save(os.path.join(dst, f)); continue
    vrai = d > 60
    n, lab = cv2.connectedComponents(B)
    garde = np.unique(lab[vrai & (B > 0)]); garde = garde[garde > 0]
    Bm = np.isin(lab, garde)
    papier = np.median(a[..., :3][(go >= 235) & (a[..., 3] > 0)], 0) if ((go >= 235) & (a[..., 3] > 0)).any() else np.array([255, 255, 255])
    rgb = r[..., :3]
    pres = cv2.dilate(vrai.astype(np.uint8), np.ones((31, 31), np.uint8)).astype(bool)   # près d'un vrai changement (texte effacé ou posé)
    Bm &= pres
    rgb[Bm & (gr >= 150)] = papier.astype(np.uint8)
    # hors des bulles modifiées : on rend l'original (le rendu n'y a rien à faire)
    hors = ~cv2.dilate(Bm.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    rgb[hors] = a[..., :3][hors]
    r[..., :3] = rgb; r[..., 3] = a[..., 3]
    Image.fromarray(r).save(os.path.join(dst, f))
print('ok', len(os.listdir(dst)))
