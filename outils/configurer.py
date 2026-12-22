"""Copie les scripts de src/ dans un dossier de travail en remplaçant les chemins.
  python configurer.py --racine D:/trad --jeu E:/jeux/idac
@RACINE@ devient --racine (dossier de travail), @JEU@ devient --jeu (dossier qui contient 1.50/, 1.70/…).
Un fichier déjà présent dans la racine n'est jamais écrasé, sauf avec --ecraser."""
import argparse, os
q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
q.add_argument('--racine', required=True); q.add_argument('--jeu', required=True); q.add_argument('--ecraser', action='store_true')
a = q.parse_args(); R, J = (os.path.abspath(x).replace('\\', '/') for x in (a.racine, a.jeu))
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'); n = 0
for d, dossiers, fs in os.walk(S):
    dossiers[:] = [x for x in dossiers if x != '__pycache__']
    for f in fs:
        c = os.path.join(R, os.path.relpath(os.path.join(d, f), S))
        if os.path.exists(c) and not a.ecraser: print('déjà là, laissé :', c); continue
        os.makedirs(os.path.dirname(c), exist_ok=True)
        t = open(os.path.join(d, f), encoding='utf-8', newline='').read().replace('@RACINE@', R).replace('@JEU@', J)
        open(c, 'w', encoding='utf-8', newline='').write(t); n += 1
print(n, 'fichiers copiés dans', R)
