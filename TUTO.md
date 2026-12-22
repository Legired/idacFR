# Tuto : traduire Initial D THE ARCADE dans une autre langue

Ce guide explique comment refaire la traduction avec les outils du dossier [`outils/`](outils/), en français, en anglais ou dans une autre langue. Il part de ta propre copie du jeu : aucun fichier du jeu, aucune police et aucune clé ne sont fournis ici.

**Versions prises en charge :** 1.50, 1.70 et 2.10, dont les fichiers ne sont pas chiffrés. Pour les suivantes, lis [Versions 2.31 et suivantes](#versions-231-et-suivantes).

## Le principe

Le jeu tourne sous Unreal Engine 4.24. Ses fichiers sont dans un gros pak, `GameProject-WindowsNoEditor.pak`. Unreal charge aussi les paks dont le nom finit par `_99_P.pak`, et leurs fichiers passent devant ceux du jeu. On fabrique donc un petit pak qui ne contient que les textes et les images traduits. Le jeu d'origine n'est jamais modifié : pour revenir en arrière, on supprime ce pak.

Il y a quatre choses à traduire :

| Quoi | Où ça se trouve | Commande |
|---|---|---|
| Textes des menus et dialogues | `Game.locres`, tables de textes, écrans | `textes` |
| Couleurs des voitures | tables de données | `couleurs` |
| Images d'interface (titres, boutons…) | textures `IND/UI` | `images` |
| BD du mode Histoire | textures `IND/StoryDrama` | `images` |

Commence par les textes : c'est le plus rapide, et le résultat se voit tout de suite en jeu.

## 1. Installer

1. Installe [Python](https://www.python.org/downloads/) (essayé avec la 3.13), en cochant « Add Python to PATH ».
2. Télécharge ce dépôt (bouton **Code**, puis **Download ZIP**) et décompresse-le.
3. Ouvre PowerShell dans le dossier `outils` et installe les modules :

   ```powershell
   python -m pip install -r requirements.txt
   ```
4. Pour les images, télécharge `texconv.exe` sur la page officielle de [DirectXTex](https://github.com/microsoft/DirectXTex/releases) et mets-le dans le dossier `outils`.

Dans la suite, remplace ces deux chemins par les tiens :

- `D:\idac\GameProject-WindowsNoEditor.pak` : le pak du jeu, dans `WindowsNoEditor\GameProject\Content\Paks\` ;
- `D:\trad` : ton dossier de travail. Prévois plusieurs Go si tu extrais toutes les images.

## 2. Traduire les textes

```powershell
python idac_trad.py textes --pak D:\idac\GameProject-WindowsNoEditor.pak --projet D:\trad
```

La commande écrit deux fichiers dans `D:\trad` :

- `a-traduire.json` : la liste des textes japonais, chacun une seule fois. **C'est celui que tu remplis.**
- `entrees.json` : l'emplacement de chaque texte dans le jeu. N'y touche pas.

Ouvre `a-traduire.json` avec un éditeur comme VS Code ou Notepad++ et écris ta traduction dans les guillemets vides :

```json
"カードを使って遊ぶ": "Play with card",
"カードなしで遊ぶ": "Play without card",
```

Quelques règles :

- Recopie à l'identique ce qui est entre `{…}` ou `<…>` : le jeu y met un nombre, un nom ou une couleur. Si une balise manque, le texte est laissé en japonais et signalé à la construction.
- Garde les retours à la ligne `\r\n` et `\n` là où la place est comptée.
- Vise court. Le japonais tient en peu de place, et un texte trop long déborde de son cadre.
- Laisse vide ce que tu ne traduis pas : le japonais reste.
- Beaucoup de textes sont du débogage ou du mode test, invisibles pour le joueur. Sur la 1.50, il y a environ 7 170 textes au total.
- Pour traduire autrement un texte à un seul endroit, ajoute une ligne avec la clé `"namespace|clé"`, que tu trouves dans `entrees.json`.

Tu peux relancer la commande `textes` : elle garde tes traductions et ajoute seulement ce qui manque.

## 3. Traduire les couleurs des voitures

```powershell
python idac_trad.py couleurs --pak D:\idac\GameProject-WindowsNoEditor.pak --projet D:\trad
```

Remplis `couleurs.json` de la même façon. Il contient aussi d'autres textes des tables de voitures, comme les noms de constructeurs. Commence par les couleurs, et laisse vide ce dont tu n'es pas sûr.

## 4. Construire et essayer

```powershell
python idac_trad.py construire --pak D:\idac\GameProject-WindowsNoEditor.pak --projet D:\trad --texconv texconv.exe
```

```powershell
python idac_trad.py verifier --pak D:\idac\GameProject-WindowsNoEditor.pak --projet D:\trad
```

La vérification doit finir par « tout est bon ». Copie ensuite `D:\trad\traduction_99_P.pak` dans le dossier `Paks` du jeu, sous le nom `GameProject-WindowsNoEditor_99_P.pak`, et lance le jeu. S'il y a déjà un fichier de ce nom, garde-le ailleurs avant.

Essaie tôt, avec une dizaine de textes : tu sauras tout de suite si ta chaîne marche.

## 5. Traduire les images d'interface

```powershell
python idac_trad.py images --pak D:\idac\GameProject-WindowsNoEditor.pak --projet D:\trad --filtre UI/Common/MenuTitle
```

`--filtre` limite l'extraction aux chemins qui contiennent ce texte. Sans filtre, tout sort : interface et BD.

- Les originaux arrivent dans `images\originales`.
- Mets tes versions dans `images\traduites`, **avec exactement le même nom et la même taille**, en PNG avec la transparence.
- Relance `construire` : seules les images de `traduites` entrent dans le pak.

### À la main

Photoshop, GIMP ou Photopea suffisent. Pour chaque image :

1. efface le japonais et reconstruis le fond ;
2. écris ton texte avec les mêmes couleurs, contours, ombres et inclinaison ;
3. compare avec l'original, côte à côte.

La police du jeu donne le meilleur résultat. Tu peux la sortir de ta copie, pour ton usage : elle est sous licence, ne la redistribue pas.

```powershell
python idac_trad.py extraire --pak D:\idac\GameProject-WindowsNoEditor.pak --projet D:\trad --filtre .ufont
```

Les fichiers arrivent dans `D:\trad\fichiers`. Un `.ufont` est une police ordinaire : renomme-le en `.ttf` pour l'installer. La plupart des menus utilisent `SEGA_NewRodinN_v2` et `FOT-NewRodinProN-EB`.

### Avec nos scripts

Nous avons refait les images par « familles » : un style réglé une fois, puis appliqué à toutes les images du même genre. Le code est dans `outils/src/idac*/ui/familles*.py`. Les textes français y sont écrits en dur, donc il faut les remplacer par les tiens.

1. Copie les scripts dans un dossier de travail avec tes chemins :

   ```powershell
   python configurer.py --racine D:\trad-scripts --jeu D:\jeux\idac
   ```
2. Extrais toutes les images d'interface (`--filtre IND/UI/`) et mets-les dans `D:\trad-scripts\idac150\ui\in`. Nos scripts nomment les images à partir de `IND/UI/` : enlève le préfixe `IND__UI__` des noms donnés par `idac_trad.py`.
3. Mets les `.ufont` dans `D:\trad-scripts\idac150\outils-pak\ufont`.
4. Lance une famille, par exemple les titres d'écran :

   ```powershell
   python D:\trad-scripts\idac150\ui\familles.py titres_anglais
   ```

Le résultat et une planche avant/après arrivent dans `idac150\ui\familles`. Quand l'image te plaît, remets le préfixe et copie-la dans `images\traduites`.

Certaines familles effacent le texte avec LaMa et demandent donc manga-image-translator (étape 6). Les scripts `seul.py`, `stamps.py` et `stamps_ia.py` demandent aussi des fichiers qu'on fabrique soi-même : voir [`outils/README.md`](outils/README.md).

## 6. Traduire la BD

La BD passe par [manga-image-translator](https://github.com/zyddnys/manga-image-translator), qui repère les bulles, lit le japonais et efface le texte. Une carte graphique NVIDIA est vivement conseillée. Le texte affiché vient de **ta** traduction, pas d'une traduction automatique.

1. Installe manga-image-translator dans `D:\trad-scripts\manga-image-translator`, en suivant sa page. Nous utilisions la version `89d7a8e`, avec les petites corrections de `outils/manga-image-translator.patch`.
2. Extrais les pages, par exemple un chapitre :

   ```powershell
   python idac_trad.py images --pak D:\idac\GameProject-WindowsNoEditor.pak --projet D:\bd --filtre story_1/Chapter4
   ```
3. Lis les bulles. Dans PowerShell, depuis le dossier de manga-image-translator et avec son Python :

   ```powershell
   $env:PYTHONPATH='D:\trad-scripts\manga-image-translator'; $env:MIT_DICO='D:\bd\dico.json'; $env:MIT_MANQUANTS='D:\bd\manquants.txt'; $env:MIT_BULLES='1'
   ```

   ```powershell
   python D:\trad-scripts\mit-dico.py --use-gpu local -i D:\bd\images\originales -o D:\bd\reperage --config-file D:\trad-scripts\idac150\reperage.json --overwrite
   ```

   `manquants.txt` contient alors une ligne par bulle : nom de l'image, puis texte lu.
4. Crée `D:\bd\dico.json` avec ces textes et ta traduction : `{"texte lu": "ta traduction", …}`. La lecture fait des fautes : garde le texte **tel qu'il a été lu** comme clé, et regarde l'image pour traduire juste.
5. Fabrique les pages :

   ```powershell
   python D:\trad-scripts\mit-dico.py --use-gpu local -i D:\bd\images\originales -o D:\bd\rendu --config-file D:\trad-scripts\idac150\pass2.json --overwrite
   ```
6. Nettoie les traces autour des bulles. Le résultat va directement dans `traduites` :

   ```powershell
   python D:\trad-scripts\idac170\comic\post170.py D:\bd\images\originales D:\bd\rendu D:\bd\images\traduites
   ```
7. Regarde **toutes** les pages. Pour une bulle ratée, `idac150\manuel.py` l'efface et la réécrit à l'endroit que tu indiques : `python manuel.py page.png sortie.png x y "Ton texte"`.

Pour tout réunir dans un seul pak, utilise le même dossier `--projet` pour les textes, l'interface et la BD.

Sur les bulles, la police par défaut est Comic Sans MS gras, fournie avec Windows. Elle se change en haut de `bulles.py`.

## Versions 2.31 et suivantes

À partir de la 2.31, une partie des fichiers est chiffrée. `idac_trad.py` le détecte et s'arrête.

Ce dépôt ne fournit ni la clé, ni le module de lecture de ces fichiers (`pakc.py`). Merci de ne pas publier de clé dans les *issues*. Les scripts de ces versions sont là pour montrer la méthode, mais ceux qui importent `pakc` ne tournent pas tels quels.

## Nos conseils

- **Fixe ton vocabulaire d'abord** : modes, tracés, rangs, tutoiement ou vouvoiement. Changer d'avis après 800 images coûte cher.
- **Garde d'origine** les logos, les marques, le décor, la calligraphie et les onomatopées dessinées.
- **Travaille par famille** et compare toujours avec l'original.
- **D'une version à l'autre, reprends l'existant.** `index_pak.py` et les scripts `extraireNNN.py` listent les images nouvelles ou modifiées, ce qui évite de tout refaire.
- **Ne modifie pas l'exécutable.** Quelques textes y sont écrits en dur (« Initializing… », « 未所属 ») : nous les avons laissés.

## Problèmes courants

| Symptôme | Cause probable |
|---|---|
| Rien ne change en jeu | Le pak n'est pas dans `Paks`, ou son nom ne finit pas par `_99_P.pak`. |
| Un texte reste en japonais | Traduction vide, balise différente (voir le message de `construire`), ou texte qui est en fait une image. |
| `image refusée` | Texture dont le format n'est pas pris en charge (plusieurs tailles d'image dans le même fichier, par exemple). |
| `index chiffré` | Version 2.31 ou suivante, voir plus haut. |
| Le jeu plante au lancement | Pak fait pour une autre version. Enlève-le, puis reconstruis avec le pak de ta version. |
