# CRYPTA — outil de chiffrement classique

Outil Python / Streamlit regroupant sept fonctions. Les chiffrements sont codés à la main (sans bibliothèque de chiffrement) ; seul SHA-256 utilise `hashlib`, comme le permet le sujet :

- **César** : chiffrement, déchiffrement, force brute
- **Substitution** monoalphabétique
- **Transposition** par colonnes (mot-clé)
- **Challenge** : message à trois couches (César + substitution + transposition)
- **Vigenère** : chiffrement, déchiffrement et casseur automatique (TP séance 2)
- **RSA jouet** : création des clés, chiffrement, déchiffrement et casse à partir de la clé publique (TP séance 3)
- **Empreintes SHA-256** : texte, fichier, comparaison de deux fichiers et recherche d'un mot de passe de 4 lettres (TP séance 3)

## Installation
```bash
pip install -r requirements.txt
```

## Lancer l'interface
```bash
streamlit run app.py
```
L'interface a un onglet par fonction : César, Substitution, Transposition, Challenge, Vigenère, RSA, SHA-256.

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
| `rsa.py` | RSA jouet : clés, puissance modulaire, chiffrer / déchiffrer, casse par factorisation |
| `empreintes.py` | Empreintes SHA-256 (texte, fichier), comparaison, recherche de mot de passe |
| `app.py` | Interface Streamlit (un onglet par chiffre) |
| `test_classiques.py` | Tests de César, substitution, transposition, normalisation, challenge |
| `test_vigenere.py` | Tests de Vigenère et du casseur |
| `test_rsa_sha.py` | Tests de RSA et de SHA-256 |

Les algorithmes de chiffrement n'utilisent que `ord`/`chr`, des boucles et de l'arithmétique modulaire. Ils ne dépendent pas de l'interface.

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

**Longueur inconnue** : le casseur ne teste qu'une longueur à la fois. On le lance donc à la main avec L = 2, 3, 4… (jusqu'à 10) et on garde la plus petite longueur qui donne un texte lisible (par exemple L = 4 pour le texte bonus).

### RSA jouet
Aucune bibliothèque RSA et pas de `pow(m, e, n)` : tout est fait avec des boucles et des modulos (`rsa.py`).

**Fabriquer les clés** (`generer_cles(p, q, e)`, qui retourne `(n, phi, d)`) :
1. `p` et `q` doivent être premiers et différents (`est_premier`, essai des diviseurs jusqu'à la racine).
2. `n = p × q` (il faut `n > 25`, pour qu'une lettre A = 0 … Z = 25 tienne dans un nombre modulo n) et `φ = (p − 1) × (q − 1)`.
3. `verifier_e` : aucun nombre de 2 à e ne doit diviser à la fois e et φ (sinon e n'a pas d'inverse modulo φ).
4. `trouver_d` : on essaie d = 1, 2, 3… jusqu'à `(e × d) mod φ = 1`.

**Puissance modulaire** : `puissance_mod(m, e, n)` part de `r = 1`, puis répète e fois `r = (r × m) mod n`.

**Chiffrer / déchiffrer** : `c = m^e mod n` et `m = c^d mod n`. Pour un mot, chaque lettre est chiffrée seule (`chiffrer_mot`) : un mot de 8 lettres donne 8 nombres. `dechiffrer_mot` refait le chemin inverse et refuse un nombre hors de 0-25 (signe d'une mauvaise clé).

**Casser RSA** (`casser_rsa(n, e, chiffres)`, clé publique seulement) : `trouver_facteurs` essaie les diviseurs 2, 3, 4… de n jusqu'à trouver p, puis `q = n / p`. On en déduit φ, puis d, puis on déchiffre. Cela marche parce que n est petit ; avec un vrai RSA (n de plusieurs centaines de chiffres), cette factorisation est impossible, et c'est ce qui fait la sécurité de RSA.

Exemples du sujet, vérifiés par les tests : `p = 5, q = 11, e = 3` donne `n = 55`, `φ = 40`, `d = 27` ; chiffrer `BSD` donne `1 2 27` ; `p = 61, q = 53, e = 17` donne `n = 3233`, `d = 2753`.

**Limite** : `puissance_mod` répète e fois la multiplication, comme le demande le sujet. C'est lent si l'exposant est très grand, mais suffisant pour le RSA jouet.

### Empreintes SHA-256
`empreintes.py` utilise `hashlib` (autorisé pour cette partie).
- `sha256_texte` : empreinte d'un texte encodé en UTF-8 (le texte vide a aussi une empreinte).
- `sha256_fichier` : lit le fichier par blocs de 64 Ko, donc fonctionne aussi sur un gros fichier.
- `comparer_fichiers` : compare les deux empreintes ; si elles sont différentes, le fichier a été modifié.
- `retrouver_mot_de_passe` : essaie `AAAA`, `AAAB`… jusqu'à `ZZZZ` (26⁴ = 456 976 mots) et garde celui dont l'empreinte est identique à celle donnée. Cela marche parce que le mot de passe est court : une empreinte ne se « déchiffre » pas, on ne peut que tester des candidats.

Exemples du sujet, vérifiés par les tests : `abc`, le texte vide et `BSD`.

## Utilisation de l'interface
- **Chiffrer / Déchiffrer** : saisir le message et la clé, puis « Transmettre ».
- **Casser** : coller le texte chiffré, choisir la longueur L, puis « Trouver la clé ». L'outil affiche la clé trouvée et le texte déchiffré.

### Onglet RSA
- **Créer les clés** : p, q, e, puis « Calculer » (affiche n, φ et d).
- **Chiffrer** : un mot, n et e ; l'outil affiche un nombre par lettre.
- **Déchiffrer** : les nombres, n et d (clé privée) ; l'outil affiche le mot.
- **Casser (clé publique)** : n, e et les nombres ; l'outil trouve p et q, calcule φ et d, puis affiche le mot.

### Onglet SHA-256
- **Texte** : l'empreinte s'affiche dès qu'on tape.
- **Fichier** : déposer un fichier pour obtenir son empreinte.
- **Comparer deux fichiers** : déposer les deux fichiers ; l'outil indique s'ils sont identiques ou modifiés.
- **Retrouver un mot de passe** : coller l'empreinte d'un mot de 4 lettres majuscules ; l'outil teste AAAA à ZZZZ.


## Résultats du challenge
Obtenus avec l'onglet Vigenère :
- **Flag Vigenère** : `MBHDTCDN` déchiffré avec la clé `XVLPIN` donne `PGWOLPGS`.
- **Flag casseur** : texte de clé de longueur 5, le casseur trouve la clé `LXZHQ`.
- **Bonus (longueur inconnue)** : L = 2 et L = 3 donnent un texte illisible, L = 4 donne du français lisible : la clé est `ENJG`.

## Résultats du challenge (TP 3 · groupe 17)
Obtenus avec les onglets RSA et SHA-256 :
- **Flag RSA** : clé privée `n = 17363`, `d = 14647`. Chaque nombre est déchiffré par `m = c^d mod n`, ce qui donne `CHFTUGMN`.
- **Flag casse RSA** : clé publique `n = 26827`, `e = 13`. L'outil trouve `p = 139` et `q = 193`, puis `φ = 26496` et `d = 12229`, ce qui donne `SDLLHDNE`.
- **Bonus (mot de passe)** : l'outil teste de `AAAA` à `ZZZZ` et retrouve `WLFK`.

## Tests
- `test_classiques.py` : exemples du sujet de la séance 1, allers-retours, validations, force brute, transposition, normalisation, challenge à trois couches.
- `test_rsa_sha.py` : exemples du sujet de la séance 3 (clés, chiffrement de `9`, `65` et `BSD`, empreintes de `abc`, du texte vide et de `BSD`), allers-retours, erreurs de clés, casse RSA, comparaison de fichiers, recherche de mot de passe.
- `test_vigenere.py` : exemples du sujet de la séance 2, accents et aller-retour, clés invalides, casseur sur plusieurs clés (`CLE`, `SECRET`, `BRUME`, `ZEBRE`, `AZ`).

## Captures d'écran

### César
![César](captures/cesar.png)

### Transposition
![Transposition](captures/transposition.png)

### RSA
![RSA : casse à partir de la clé publique](captures/rsa.png)

### SHA-256
![SHA-256 : recherche d'un mot de passe](captures/sha.png)