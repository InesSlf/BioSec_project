# CRYPTA — outil de chiffrement classique

Outil Python / Streamlit regroupant cinq fonctions, toutes codées à la main (sans bibliothèque de chiffrement) :

- **César** : chiffrement, déchiffrement, force brute
- **Substitution** monoalphabétique
- **Transposition** par colonnes (mot-clé)
- **Challenge** : message à trois couches (César + substitution + transposition)
- **Vigenère** : chiffrement, déchiffrement et casseur automatique (TP séance 2)

## Installation
```bash
pip install -r requirements.txt
```

## Lancer l'interface
```bash
streamlit run app.py
```
L'interface a un onglet par fonction : César, Substitution, Transposition, Challenge, Vigenère.

## Lancer les tests
```bash
pytest
```

## Structure
| Fichier | Rôle |
|---|---|
| `classiques.py` | César, substitution, normalisation, score de « français », force brute de César |
| `transposition.py` | Transposition par colonnes |
| `challenge.py` | Déchiffrement d'un message à trois couches |
| `vigenere.py` | Vigenère (chiffrer / déchiffrer) et casseur |
| `app.py` | Interface Streamlit (un onglet par chiffre) |
| `test_classiques.py` | Tests de César, substitution, transposition, normalisation, challenge |
| `test_vigenere.py` | Tests de Vigenère et du casseur |

Les algorithmes n'utilisent que `ord`/`chr`, des boucles et de l'arithmétique modulo 26. Ils ne dépendent pas de l'interface.

## Conventions

### Chiffres de la séance 1 (César, substitution, transposition)
Majuscules A-Z uniquement, sans espaces ni accents. Dans l'interface, la saisie est normalisée automatiquement (`normaliser`) : accents retirés, majuscules, tout ce qui n'est pas une lettre supprimé.

### Vigenère
- Tout en majuscules, accents retirés : `Clé à l'école` devient `CLE A L'ECOLE`.
- Espaces, chiffres et ponctuation sont recopiés tels quels.
- La clé n'avance que sur les lettres : sur un espace, une virgule ou un chiffre, aucune lettre de clé n'est consommée.

C'est pourquoi `vigenere.py` a sa propre fonction `majuscule_sans_accent`, qui garde les caractères non alphabétiques, contrairement à `normaliser`.

## Comment les algorithmes sont codés et comment ils fonctionnent

### César
`C = (M + k) mod 26` et `M = (C − k) mod 26`. Chaque lettre est convertie en rang (`position` : A = 0 … Z = 25), décalée, puis reconvertie (`lettre`, qui gère le modulo y compris pour les nombres négatifs).

### Substitution
La clé est un alphabet mélangé de 26 lettres : A devient la 1re lettre de la clé, B la 2e, etc. `valider_cle_substitution` vérifie que la clé contient 26 lettres, chacune une seule fois. Pour déchiffrer, `inverser_cle` construit la clé inverse (si A → `cle[0]`, alors la lettre `cle[0]` redonne A).

### Transposition par colonnes
On écrit le message en lignes sous le mot-clé (dernière ligne complétée par des `X`), on numérote les colonnes dans l'ordre alphabétique des lettres du mot-clé, puis on lit chaque colonne de haut en bas dans cet ordre. `ordre_colonnes` utilise un tri par insertion stable : deux lettres identiques du mot-clé gardent leur ordre de gauche à droite. Au déchiffrement, la longueur du texte doit être un multiple de la longueur du mot-clé, et les `X` de fin sont le remplissage.

### Force brute de César
`trouver_cle_cesar` teste les 25 clés et note chaque texte avec `score_francais` : la somme de `−ln(fréquence de chaque lettre en français)`, moins une prime pour chaque mot courant reconnu (`MOTS_FR`). Plus le score est bas, plus le texte ressemble à du français. Le résultat est marqué « peu sûr » si le deuxième meilleur score est trop proche du premier (message trop court).

### Challenge (trois couches)
`dechiffrer_couches` reçoit les couches dans l'ordre du chiffrement et les retire dans l'ordre inverse. La clé de César est inconnue : elle est trouvée par force brute, et les couches restant à retirer après César servent à noter chaque essai (paramètre `suite` de `trouver_cle_cesar`). Le résultat donne chaque étape intermédiaire.

### Vigenère : chiffrer et déchiffrer
Chaque lettre est décalée par la lettre de clé correspondante : `C = (M + clé) mod 26`, et `M = (C − clé) mod 26` pour déchiffrer. Un compteur `i` compte les lettres déjà traitées ; la lettre de clé utilisée est `cle[i mod len(cle)]`, et `i` n'augmente que sur une lettre. Une même fonction interne gère les deux sens (`+1` pour chiffrer, `−1` pour déchiffrer).

Exemples du sujet, vérifiés par les tests :
- clé `CLE` : `ATTAQUE A L'AUBE` → `CEXCBYG L P'CFFG`
- clé `TP` : `LA CLE, 14H` → `EP VAX, 14W`

### Vigenère : casseur (longueur L connue)
`casser_vigenere(chiffre, longueur)` fait une analyse de fréquences. Avec une clé de longueur L, chaque colonne du texte est chiffrée par un simple César, donc la lettre la plus fréquente d'une colonne correspond en français à un E.

1. Garder seulement les lettres du texte chiffré (`garder_lettres`).
2. Découper en L colonnes : lettres 1, 1+L, 1+2L… pour la colonne 1, et ainsi de suite.
3. Dans chaque colonne, trouver la lettre la plus fréquente (`lettre_la_plus_frequente` ; en cas d'égalité, la première dans l'alphabet).
4. Décalage = (cette lettre − E) mod 26 ; la lettre de clé est la lettre de ce rang.
5. Assembler les L lettres : c'est la clé. On vérifie en déchiffrant avec `vigenere_dechiffrer` : le texte doit être lisible.

**Limites** : le casseur a besoin d'un texte assez long. Sur un texte court ou avec une clé longue, une colonne contient peu de lettres et son E peut ne pas être la lettre majoritaire, ce qui donne une mauvaise lettre de clé.

**Longueur inconnue** : on essaie L = 2 à 10 et on garde la plus petite longueur qui donne un texte lisible.

## Utilisation de l'interface (onglet Vigenère)
- **Chiffrer / Déchiffrer** : saisir le message et la clé, puis « Transmettre ».
- **Casser** : coller le texte chiffré, choisir la longueur L, puis « Trouver la clé ». L'outil affiche la clé trouvée et le texte déchiffré.
## Tests
- `test_classiques.py` : exemples du sujet de la séance 1, allers-retours, validations, force brute, transposition, normalisation, challenge à trois couches.
- `test_vigenere.py` : exemples du sujet de la séance 2, accents et aller-retour, clés invalides, casseur sur plusieurs clés (`CLE`, `SECRET`, `BRUME`, `ZEBRE`, `AZ`).