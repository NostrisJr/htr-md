# htr-md

Pipeline HTR (handwriting recognition) entièrement local, sans GPU requis.  
**Input** : photo ou scan d'une page manuscrite.  
**Output** : fichier `.md` avec syntaxe markdown étendue personnelle.

---

## Installation

### Prérequis

- Python 3.11+
- pip

### Dépendances

```bash
pip install -r requirements.txt
```

### Télécharger un modèle de base français

```bash
# Lister les modèles disponibles dans le dépôt kraken
kraken list

# Télécharger un modèle HTR français (exemple)
kraken get <model_id>
# Le modèle est enregistré dans ~/.kraken/

# Ou placer directement un .mlmodel dans models/
```

Modèles recommandés pour le français manuscrit contemporain :
- `HTR-United/cremma-medieval-largeScale` (médiéval)
- `cremma-generic` (généraliste)

Consultez [HTR-United](https://htr-united.github.io/) pour la liste complète.

---

## Workflow quotidien (photo → .md)

```
Photo/scan
    │
    ▼
python htr_md.py run --input photo.jpg --model models/mon_modele.mlmodel --output output/note.md
    │
    ▼
output/note.md  ← markdown étendu
```

### Détail

```bash
# 1. Prendre une photo de la page manuscrite
# 2. Lancer le pipeline complet
python htr_md.py run \
    --input photo.jpg \
    --model models/mon_modele.mlmodel \
    --output output/note.md

# 3. Relire et corriger output/note.md
```

---

## Entraîner son propre modèle

### 1. Segmenter une page pour l'annoter

```bash
python3.11 htr_md.py segment --input page.jpg --out-dir dataset/session1/
```

Produit `dataset/session1/line_0000.png`, `line_0001.png`, etc.

### 2. Protocole d'annotation

Pour chaque `line_NNNN.png`, créer le fichier `line_NNNN.gt.txt` :

```
line_0000.png   ← image de la ligne
line_0000.gt.txt ← transcription exacte (UTF-8, une seule ligne)
```

**Règles d'annotation :**

- Transcrire exactement ce qui est écrit, sans corriger les fautes.
- Utiliser la syntaxe étendue si elle apparaît dans l'écriture (voir ci-dessous).
- Un fichier `.gt.txt` = une ligne de texte, sans saut de ligne final.
- Encoder en UTF-8.

Exemple :

```
line_0000.gt.txt → "Il fait beau aujourd'hui,"
line_0001.gt.txt → "§§ au fond du jardin §§"
line_0002.gt.txt → "dit-il ||voix basse||."
```

### 3. Vérifier le dataset

```bash
python3.11 train/prepare_dataset.py --input nouvelle_page.jpg --out-dir dataset/
```

### 4. Lancer l'entraînement

```bash
# Entraînement depuis zéro
python3.11 htr_md.py train --data dataset/ --output models/mon_modele.mlmodel

# Fine-tuning depuis un modèle existant
python3.11 htr_md.py train \
    --data dataset/ \
    --output models/mon_modele_v2.mlmodel \
    --base-model models/mon_modele.mlmodel \
    --epochs 30
```

---

## Syntaxe markdown étendue

### Didascalie inline : `||texte||`

Annotation scénique ou remarque entre doubles barres verticales.

```
Il dit ||voix forte|| quelque chose d'inattendu.
```

Rendu en sortie : le marqueur est **préservé tel quel** dans le `.md`.

---

### Bloc poésie : `§§ ... §§`

Les retours à la ligne à l'intérieur d'un bloc `§§` sont **intentionnels et préservés**.  
Trois formes valides :

**Forme 1** — ouverture avec texte, fermeture en fin de dernier vers :
```
§§ vers un
vers deux §§
```

**Forme 2** — ouverture avec texte, fermeture sur sa propre ligne :
```
§§ vers un
vers deux
§§
```

**Forme 3** — ouverture seule, fermeture seule :
```
§§
vers un
vers deux
§§
```

---

## Commandes CLI

```bash
# Pipeline complet
python3.11 htr_md.py run --input IMAGE --model MODEL --output FICHIER.md

# Segmentation seule (pour annotation)
python3.11 htr_md.py segment --input IMAGE --out-dir DOSSIER/

# Entraînement
python3.11 htr_md.py train --data DATASET/ --output MODEL.mlmodel [--base-model BASE] [--epochs N]
```

---

## Structure du projet

```
htr-md/
  htr_md.py           ← CLI principal
  pipeline/
    preprocess.py     ← contraste, deskew, binarisation (Pillow + numpy)
    segment.py        ← segmentation de lignes (kraken blla)
    transcribe.py     ← reconnaissance HTR (kraken rpred)
    recompose.py      ← recomposition markdown étendu
    clean.py          ← typographie française
  train/
    train.py          ← wrapping de ketos train
    prepare_dataset.py ← segmentation + aide à l'annotation
  dataset/            ← paires *.png + *.gt.txt
  models/             ← modèles .mlmodel
  output/             ← fichiers .md produits
  tests/
    test_recompose.py
    test_clean.py
  requirements.txt
```

## Tests

```bash
python3.11 -m pip install pytest
pytest tests/
```
