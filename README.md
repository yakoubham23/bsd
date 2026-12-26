# CryptoBox — M2 Bioinformatique (BSD)

Binôme **bio devs** (groupe 51) : Yakoub Hamraras et Abdennour Zeghib.

Outil en ligne de commande regroupant les trois briques du module *Bio et Sécurisation des Données* :

- **Brique 1 (TP 1)** : César (chiffrement, déchiffrement, force brute), substitution monoalphabétique, transposition par colonnes.
- **Brique 2 (TP 2)** : Vigenère (chiffrement, déchiffrement, cassage par analyse fréquentielle et estimation de longueur par indice de coïncidence).
- **Brique 3 (TP 3)** : RSA jouet codé à la main (sans bibliothèque RSA ni `pow(m, e, n)`) et empreintes SHA-256 via `hashlib`.
- **Brique 4 (TP 4)** : Comparaison d'empreintes digitales (`cv2.matchTemplate`), tableau des scores et annotation de la correspondance.

## Structure du dépôt

```text
bsd/
├── cryptobox.py                # Menu interactif en terminal
├── web.py                      # Serveur web local (stdlib http.server)
├── web_ui/                     # Interface web (HTML/CSS/JS sans dépendance)
├── cryptobox/
│   ├── __init__.py
│   ├── classiques.py           # César, substitution, transposition par colonnes
│   ├── vigenere.py             # Vigenère et cassage statistique
│   ├── rsa_jouet.py            # RSA jouet (arithmétique manuelle) et factorisation
│   ├── sha256_utils.py         # Empreintes SHA-256 (texte, fichier, comparaison, force brute)
│   └── biometrie.py            # Comparaison d'empreintes digitales (TP 4)
└── tests/
    └── test_cryptobox.py       # Suite de tests unitaires (unittest)
```

## Lancer l'outil et les tests

Aucun paquet externe n'est requis (Python 3.10+ et bibliothèque standard uniquement).

Lancer l'interface web locale :

```bash
python web.py
```

Puis ouvrir `http://127.0.0.1:8051` dans un navigateur.

Lancer le menu interactif en terminal :

```bash
python cryptobox.py
```

Exécuter la suite complète de tests (exemples de cours et challenges) :

```bash
python -m unittest discover -s tests -v
```

## Fonctionnement des algorithmes

### Brique 1 — Chiffrements classiques (`cryptobox/classiques.py`)

Les entrées sont normalisées en majuscules `A–Z` (indices `0..25`). Si la chaîne contient des caractères non-lettres (espaces, accents, chiffres, ponctuation), `normaliser_majuscules` émet un `UserWarning` explicite au lieu de les ignorer silencieusement.

- **César** : `cesar_chiffrer` applique `C = (M + k) mod 26` ; `cesar_force_brute` parcourt les 25 décalages `k = 1..25`.
- **Substitution** : une clé de 26 lettres distinctes associe chaque lettre d'indice `i` à `cle[i]`. `generer_cle_substitution` mélange `A–Z` avec `random.shuffle`.
- **Transposition par colonnes** : le message est complété par des `X` pour obtenir un multiple de `len(mot_cle)`, écrit ligne par ligne, puis lu colonne par colonne dans l'ordre alphabétique des lettres du mot-clé. Le déchiffrement remplit la grille dans cet ordre et relit par lignes.

### Brique 2 — Vigenère (`cryptobox/vigenere.py`)

- **Chiffrement / déchiffrement** : seuls les caractères `A–Z` sont transformés avec le décalage de la lettre courante de la clé ; les espaces, chiffres et signes de ponctuation sont conservés sans faire avancer l'indice dans la clé.
- **Cassage** : `estimer_longueur_cle` découpe le texte en colonnes et calcule l'indice de coïncidence moyen pour chaque longueur candidate ; `casser_vigenere_longueur` ajuste chaque colonne par test du chi-carré contre les fréquences du français.

### Brique 3A — RSA jouet (`cryptobox/rsa_jouet.py`)

#### Principe théorique de RSA

RSA repose sur une paire de clés asymétriques construite à partir de deux nombres premiers `p` et `q` :

- **Clé publique `(n, e)`** : diffusée à tous pour chiffrer (`c = m^e mod n`) ou vérifier une signature.
- **Clé privée `(n, d)`** : gardée secrète par le destinataire pour déchiffrer (`m = c^d mod n`), où `e × d ≡ 1 (mod φ(n))` avec `φ(n) = (p − 1)(q − 1)`.

**Pourquoi c'est sûr (en taille réelle) :** multiplier `p × q` pour obtenir `n` est instantané, mais retrouver `p` et `q` à partir de `n` (problème de la factorisation d'un grand entier, 2048+ bits en pratique) est hors de portée des ordinateurs classiques. Sans `p` et `q`, on ne peut pas calculer `φ(n)` ni déduire `d` depuis `e`. À l'inverse, notre version « jouet » utilise de petits entiers (`n < 10 000`) et chiffre lettre par lettre sans bourrage (padding), ce qui permet de la casser immédiatement par recherche de diviseurs.

#### Implémentation manuelle (sans `pow(m, e, n)` ni bibliothèque RSA)

1. **Vérification de `e` (`verifier_e`)** : vérifie `1 < e < phi` et qu'aucun entier de `2` à `e` ne divise à la fois `e` et `phi`.
2. **Calcul de `d` (`trouver_d`)** : teste `d = 1, 2, 3...` jusqu'à obtenir `(e * d) % phi == 1`.
3. **Exponentiation modulaire (`puissance_mod`)** : initialise `r = 1` puis répète `exposant` fois `r = (r * base) % n`.
4. **Chiffrement / déchiffrement de mots** : chaque lettre (`A = 0 ... Z = 25`) est chiffrée individuellement (`n > 25`), avec avertissement si des caractères non-lettres sont ignorés.
5. **Cassage de clé publique (`factoriser_n`, `casser_rsa_mot`)** : cherche le premier diviseur `p >= 2` de `n`, déduit `q = n // p`, recalcule `phi = (p - 1) * (q - 1)` puis `d`, et déchiffre le message.

### Brique 3B — Empreintes SHA-256 (`cryptobox/sha256_utils.py`)

#### Principe théorique de SHA-256

SHA-256 est une fonction de hachage cryptographique produisant une **empreinte** de longueur fixe (256 bits, soit 64 caractères hexadécimaux) pour n'importe quelle donnée d'entrée :

- **Sens unique (résistance à la préimage)** : à partir de l'empreinte seule, il est mathématiquement infaisable de remonter au message d'origine (d'où la nécessité d'une recherche exhaustive sur un espace très restreint comme 4 lettres majuscules).
- **Effet avalanche** : modifier ne serait-ce qu'un bit (une lettre ou une virgule) du texte ou du fichier change en moyenne ~50 % des bits de l'empreinte de façon imprévisible, ce qui permet de détecter toute altération lors de la comparaison de fichiers.

#### Implémentation (bibliothèque standard `hashlib`)

- `sha256_texte` : encode le texte en UTF-8 et renvoie le condensé hexadécimal.
- `sha256_fichier` : lit le fichier par blocs de 64 Kio (`65536` octets) pour éviter de charger de gros fichiers en mémoire.
- `comparer_fichiers` : compare les empreintes de deux fichiers et indique s'ils sont identiques ou modifiés.
- `retrouver_mot_de_passe` : énumère `AAAA` à `ZZZZ` (`26^4 = 456 976` combinaisons via `itertools.product`) et compare chaque empreinte SHA-256 à la cible.

### Brique 4 — Biométrie / Empreintes digitales (`cryptobox/biometrie.py`)

Module dédié au TP 4 (nécessite `opencv-python` / `cv2`) :

- `score_avec_localisation` / `score` : redimensionne trace et empreinte à 50 %, teste les rotations de `-60°` à `+60°` (pas de `3°`), extrait le quart central de la trace et mesure `cv2.TM_CCOEFF_NORMED`.
- `comparer_dossier` : compare la trace à chaque image du dossier de suspects et trie les scores par ordre décroissant.
- `annoter_correspondance` : encadre sur l'empreinte du coupable la zone exacte reconnue par `matchTemplate`.

```bash
python -m cryptobox.biometrie --trace trace.png --dossier suspects/ --cle CLE_VIGENERE --message "TEXTE CHIFFRE" --annoter resultat.png
```

## Exemples d'exécution

Session terminal sur les exemples du TP 3 :

```text
=== CryptoBox ===
1. Brique 1 : Chiffrements classiques (César, Substitution, Transposition)
2. Brique 2 : Vigenère et cassage
3. Brique 3A : RSA jouet
4. Brique 3B : Empreintes SHA-256
0. Quitter
Choix : 3

[Brique 3A : RSA jouet]
1. Fabriquer les clés (p, q, e)
2. Chiffrer un nombre
3. Déchiffrer un nombre
4. Chiffrer un mot (A=0..Z=25)
5. Déchiffrer une suite de nombres (A=0..Z=25)
6. Casser RSA depuis clé publique (n, e)
0. Retour
Choix : 1
p : 5
q : 11
e : 3
n = 55, phi = 40, d = 27

Choix : 4
Mot (A-Z) : BSD
e : 3
n : 55
Chiffré : 1 2 27
```

Validation complète par les tests unitaires :

```text
$ python -m unittest discover -s tests -v
...
Ran 17 tests in 0.640s

OK
```

## Enquête TP 4 — L'interro a fuité (Team 51)

### Méthode, seuil et verdict

- **Seuil utilisé :** **`0,60`** (`cv2.TM_CCOEFF_NORMED` sur les rotations de `-60°` à `+60°` par pas de `3°`). Un score strictement supérieur à `0,60` indique que la trace provient bien du suspect ; en dessous, il s'agit de bruit ou d'une empreinte différente.
- **Coupable identifié :** **`PLATANE.png` (Team 8)** avec un score de **`0,6978`** à **`+39°`** (seule empreinte au-dessus du seuil `0,60`).
- **Déchiffrement Vigenère (clé `PLATANE`) :**
  `LE SUJET VOLE ETAIT UN LEURRE. COMME UN FAUX JUMEAU, IL RESSEMBLAIT A LA VERITE. LE CODE EST MANDARINE.`

### Piège rencontré : le faux jumeau

Le piège rencontré dans cette enquête est celui du **faux jumeau** :
- Dans notre propre carnet figurait `BASILIC.png` (**Team 18**), qui présente visuellement la même architecture générale en boucle/arche et une cicatrice blanche proche du cœur que `PLATANE.png` (**Team 8**).
- À l'œil nu ou sans comparaison multi-angles par corrélation normalisée, la ressemblance peut induire en erreur. Toutefois, le programme de score mesure une différence nette : **`0,3513`** pour `BASILIC.png` (bien sous le seuil `0,60`, car l'espacement des crêtes, les minuties et la position de la cicatrice supérieure divergent) contre **`0,6978`** pour `PLATANE.png`.
- Le texte déchiffré lui-même confirme la présence de ce piège (*« COMME UN FAUX JUMEAU, IL RESSEMBLAIT A LA VERITE »*).

### Empreinte du coupable annotée (zone reconnue)

Le cadre rouge localise sur `PLATANE.png` (Team 8) la région centrale de la trace USB `vmidjdtc.png` recalée à `+39°` (`score = 0,6978`) :

![Empreinte annotée du coupable (Team 8 - PLATANE)](docs/platane_annote.png)

### Tableau complet des 49 scores (Dossier police TP 4)

| Fichier | Score | Angle | Verdict |
| :--- | ---: | ---: | :--- |
| `PLATANE.png` | 0.6978 | +39° | Coupable (> seuil 0.60) |
| `BASILIC.png` | 0.3513 | +33° | Écarté |
| `MUSCADE.png` | 0.3264 | +39° | Écarté |
| `OLIVIER.png` | 0.3112 | +42° | Écarté |
| `ACACIA.png` | 0.3112 | +39° | Écarté |
| `ORANGER.png` | 0.3059 | +45° | Écarté |
| `PEUPLIER.png` | 0.3007 | +12° | Écarté |
| `CERISIER.png` | 0.2999 | +30° | Écarté |
| `MIMOSA.png` | 0.2950 | +45° | Écarté |
| `TAMARIN.png` | 0.2911 | +45° | Écarté |
| `TILLEUL.png` | 0.2862 | +51° | Écarté |
| `CANNELLE.png` | 0.2858 | +36° | Écarté |
| `ANIS.png` | 0.2851 | +45° | Écarté |
| `ERABLE.png` | 0.2821 | -9° | Écarté |
| `MENTHE.png` | 0.2807 | +39° | Écarté |
| `TULIPE.png` | 0.2793 | +21° | Écarté |
| `PIMENT.png` | 0.2770 | +60° | Écarté |
| `GINGEMBRE.png` | 0.2732 | +33° | Écarté |
| `MELEZE.png` | 0.2710 | +42° | Écarté |
| `NOISETTE.png` | 0.2706 | +27° | Écarté |
| `BAMBOU.png` | 0.2671 | +30° | Écarté |
| `PIVOINE.png` | 0.2656 | +51° | Écarté |
| `VANILLE.png` | 0.2652 | +27° | Écarté |
| `ORCHIDEE.png` | 0.2643 | +54° | Écarté |
| `MYRTILLE.png` | 0.2626 | +42° | Écarté |
| `NOYER.png` | 0.2615 | +9° | Écarté |
| `FIGUIER.png` | 0.2590 | -6° | Écarté |
| `COTON.png` | 0.2566 | +54° | Écarté |
| `SEQUOIA.png` | 0.2525 | +12° | Écarté |
| `CORIANDRE.png` | 0.2519 | +9° | Écarté |
| `CUMIN.png` | 0.2513 | +18° | Écarté |
| `ROMARIN.png` | 0.2505 | +33° | Écarté |
| `LILAS.png` | 0.2498 | +6° | Écarté |
| `EBENE.png` | 0.2473 | -15° | Écarté |
| `SAPIN.png` | 0.2453 | +18° | Écarté |
| `CYPRES.png` | 0.2429 | -12° | Écarté |
| `AMANDE.png` | 0.2391 | -12° | Écarté |
| `POIVRIER.png` | 0.2383 | +9° | Écarté |
| `FRAMBOISE.png` | 0.2377 | +21° | Écarté |
| `CHENE.png` | 0.2351 | -30° | Écarté |
| `SAFRAN.png` | 0.2346 | -27° | Écarté |
| `BOULEAU.png` | 0.2337 | +9° | Écarté |
| `LAVANDE.png` | 0.2336 | +33° | Écarté |
| `FUSAIN.png` | 0.2334 | +39° | Écarté |
| `GLYCINE.png` | 0.2285 | +3° | Écarté |
| `PECHER.png` | 0.2209 | +0° | Écarté |
| `HETRE.png` | 0.2180 | -33° | Écarté |
| `CITRON.png` | 0.2171 | +21° | Écarté |
| `JASMIN.png` | 0.2088 | -9° | Écarté |
