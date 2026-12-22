# Nettoie les images rendues : traces claires laissées par l'effacement -> blanc dans les bulles, et remet la transparence d'origine.
import sys, os, numpy as np, cv2
from PIL import Image
src, out, dst = sys.argv[1:4]
os.makedirs(dst, exist_ok=True)
for f in sorted(os.listdir(out)):
    a = np.array(Image.open(os.path.join(src, f)).convert('RGBA'))
    r = np.array(Image.open(os.path.join(out, f)).convert('RGBA').resize((a.shape[1], a.shape[0])))
    go = a[..., :3].min(-1); gr = r[..., :3].min(-1)
    # zones blanches de l'original (bulles), trous du texte bouchés
    W = ((go >= 235) & (a[..., 3] > 0)).astype(np.uint8)
    B = cv2.morphologyEx(W, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    B = cv2.erode(B, np.ones((5, 5), np.uint8)).astype(bool)
    rgb = r[..., :3]
    change = np.abs(r[..., :3].astype(int) - a[..., :3].astype(int)).max(-1) > 6
    if not change.any():
        Image.fromarray(a).save(os.path.join(dst, f)); continue  # rien n'a été traduit : on garde l'original tel quel
    # couleur du papier de la bulle (blanc ou crème), prise sur l'original
    papier = np.median(a[..., :3][(go >= 235) & (a[..., 3] > 0)], 0) if ((go >= 235) & (a[..., 3] > 0)).any() else np.array([255, 255, 255])
    zone = cv2.dilate(change.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    rgb[B & (gr >= 150)] = papier.astype(np.uint8)
    rgb[change & (gr >= 215)] = papier.astype(np.uint8)
    r[..., :3] = rgb; r[..., 3] = a[..., 3]
    Image.fromarray(r).save(os.path.join(dst, f))
print('ok', len(os.listdir(dst)))
