# Outils de traduction

Le mode d'emploi pas à pas est dans [`TUTO.md`](../TUTO.md). Cette page dit à quoi sert chaque fichier.

## Pour commencer

| Fichier | Rôle |
|---|---|
| `idac_trad.py` | L'outil principal : sort les textes, les couleurs et les images, fabrique le pak et le vérifie. Marche pour n'importe quelle langue. |
| `configurer.py` | Copie les scripts de `src/` dans un dossier de travail avec tes chemins. |
| `requirements.txt` | Modules Python nécessaires. |
| `manga-image-translator.patch` | Nos corrections de manga-image-translator (version `89d7a8e`), sous la même licence que lui, la GPL-3.0. À appliquer avec `git apply`. |

## `src/` : les scripts de la traduction française

Ce sont les scripts qui ont servi pour nos paks, rangés comme chez nous. Dans le dépôt, `@RACINE@` et `@JEU@` remplacent les chemins : passe par `configurer.py` avant de les lancer.

**Lecture et écriture des fichiers du jeu** (`src/idac150/outils-pak/`)

| Fichier | Rôle |
|---|---|
| `pak.py` | Lit et écrit les `.pak` (version 8) et les `.locres`. |
| `tex.py`, `textures.py` | Convertit les textures en PNG, et l'inverse avec texconv. |
| `scan.py`, `scan2.py`, `../../idac170/bctext.py` | Cherche les textes dans les écrans, les tables et le code des Blueprints. |
| `uprops.py`, `couleurs.py` | Réécrit les chaînes des tables de données ; noms de couleurs. |
| `cityhash.py` | Fonction de hachage des clés de `.locres`. |
| `regles.py`, `regles2.py`, `noms.py`, `connu.py` | Traductions automatiques des textes répétitifs, noms propres. |
| `construire*.py` | Fabrication de nos paks, version par version. |
| `cherche.py`, `srch.py`, `strs.py`, `dump.py`, `voir.py`, `v.py`, `chk.py`, `bytecode.py`, `grille.py`, `extraire2.py`, `valider.py` | Petits outils de recherche, de contrôle et de rangement. |

**Images d'interface**

| Fichier | Rôle |
|---|---|
| `uitexte.py` | Dessine un texte avec contour, lueur, dégradé et italique. |
| `idac150/ui/familles.py` | Les familles d'images de la 1.50 et toutes les fonctions de style. |
| `idac*/ui/familles*.py`, `idac321/ui/affiches321.py` | Les familles ajoutées par chaque version. |
| `idac150/ui/seul.py`, `stamps.py`, `stamps_ia.py` | Textes seuls sur fond transparent, tampons de chat. |
| `qedit.py` | Efface un texte avec Qwen-Image-Edit, par ComfyUI. |
| `idac170/ui/controle/couleurs.py` | Compare les couleurs du texte avant et après. |

**BD**

| Fichier | Rôle |
|---|---|
| `mit-dico.py` | Lance manga-image-translator avec ton dictionnaire de traduction. |
| `bulles.py` | Met le texte en page selon la forme réelle de la bulle. |
| `idac150/post.py`, `idac170/comic/post170.py` | Nettoie les pages. Le second est meilleur. |
| `idac150/manuel.py` | Refait une bulle à la main. |
| `idac150/reperage.json`, `pass1.json`, `pass2.json`, `residu.json`, `ui/efface.json` | Réglages de manga-image-translator. |

**Passage d'une version à l'autre** : `index_pak.py`, `extraireNNN.py` (images nouvelles ou modifiées), `textesNNN.py` (textes nouveaux), `reprises321.py` (images déjà traduites à reprendre).

## Ce qui n'est pas fourni

- **Les fichiers du jeu** : textes et images d'origine, polices. `idac_trad.py` les sort de ta copie.
- **Nos dictionnaires et nos traductions de dialogues**, car ils contiennent les textes japonais du jeu. Les scripts `construire*.py`, `connu.py`, `chk.py` et `textesNNN.py` les lisent : ils servent d'exemples, `idac_trad.py` les remplace.
- **La clé et le module `pakc.py`** des versions 2.31 et suivantes.
- **Les fichiers de travail** de `seul.py` et `stamps*.py`, à créer dans `idac150/ui/` : `dico.json` (`{"japonais": "traduction"}`), `zones.jsonl` (produit par `mit-dico.py` avec la variable `MIT_REGIONS`) et `exclus.txt` (débuts de noms d'images à ignorer, un par ligne, peut être vide).

## Outils tiers

Ils ne sont pas inclus : télécharge-les sur leur page officielle.

- [texconv (DirectXTex)](https://github.com/microsoft/DirectXTex/releases) : encodage des textures. Nécessaire pour les images.
- [manga-image-translator](https://github.com/zyddnys/manga-image-translator) : lecture et effacement des bulles, et LaMa pour effacer un texte sur un décor.
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI) et [ComfyUI-GGUF](https://github.com/city96/ComfyUI-GGUF) : seulement pour `qedit.py`. Modèles : [Qwen-Image-Edit-2511 GGUF](https://huggingface.co/unsloth/Qwen-Image-Edit-2511-GGUF), [Lightning 4 étapes](https://huggingface.co/lightx2v/Qwen-Image-Edit-2511-Lightning), [encodeur de texte et VAE](https://huggingface.co/Comfy-Org/Qwen-Image_ComfyUI). Les noms de fichiers attendus sont au début de `qedit.py`.
