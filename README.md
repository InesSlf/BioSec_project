# CRYPTA — outil de chiffrement classique

Outil Python / Streamlit regroupant huit fonctions. Les chiffrements sont codés à la main (sans bibliothèque de chiffrement) ; seul SHA-256 utilise `hashlib`, comme le permet le sujet :

- **César** : chiffrement, déchiffrement, force brute
- **Substitution** monoalphabétique
- **Transposition** par colonnes (mot-clé)
- **Challenge** : message à trois couches (César + substitution + transposition)
- **Vigenère** : chiffrement, déchiffrement et casseur automatique (TP séance 2)
- **RSA jouet** : création des clés, chiffrement, déchiffrement et casse à partir de la clé publique (TP séance 3)
- **Empreintes SHA-256** : texte, fichier, comparaison de deux fichiers et recherche d'un mot de passe de 4 lettres (TP séance 3)
- **Enquête** : retrouver à qui appartient une trace de doigt (comparaison d'images avec OpenCV), puis déchiffrer un message Vigenère avec la clé du coupable

## Installation
```bash
pip install -r requirements.txt
```

## Lancer l'interface
```bash
streamlit run app.py
```
L'interface a un onglet par fonction : César, Substitution, Transposition, Challenge, Vigenère, RSA, SHA-256, Enquête.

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
| `enquete.py` | Enquête : score de ressemblance entre une trace et des empreintes, verdict, déchiffrement |
| `app.py` | Interface Streamlit (un onglet par chiffre) |
| `test_classiques.py` | Tests de César, substitution, transposition, normalisation, challenge |
| `test_vigenere.py` | Tests de Vigenère et du casseur |
| `test_rsa_sha.py` | Tests de RSA et de SHA-256 |
| `test_enquete.py` | Tests de l'enquête (images synthétiques) |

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

**Longueur inconnue** : le casseur ne teste qu'une longueur à la fois. On le lance donc à la main avec L = 2, 3, 4… (jusqu'à 10) et on garde la plus petite longueur qui donne un texte lisible.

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

### Enquête (trace de doigt)
`enquete.py` (nécessite OpenCV, installé par `requirements.txt`).

1. **Score** (`score(trace, empreinte)`, programme donné par le sujet) : les deux images sont réduites de moitié ; la trace est tournée de −60° à +60° par pas de 3° ; à chaque angle, on prend le **centre** de la trace (le fond gris de la clé fausserait le score) et on le cherche dans l'empreinte avec `cv2.matchTemplate` (corrélation normalisée). Le score est la meilleure corrélation trouvée : proche de 1, c'est le même doigt ; proche de 0, aucun rapport.
2. **Comparaison** (`comparer`) : la trace est comparée à chaque suspect, classés du plus au moins ressemblant. Le nom d'un fichier suspect est `équipe_CLE.png` (par exemple `43_ACACIA.png`) : la clé est la dernière partie du nom (`cle_de`).
3. **Verdict** (`coupable`) : si le meilleur score dépasse le **seuil de 0,60**, c'est le coupable et sa clé est la clé de Vigenère ; sinon personne ne correspond.
4. **Déchiffrement** (`enqueter`) : le message est déchiffré avec `vigenere_dechiffrer`, puis `extraire_code` lit le code après « LE CODE EST » (on ne garde que les lettres). Si personne ne dépasse le seuil, la réponse est `INCONNU`.
5. **Tableau des scores** : `tableau_markdown` produit le tableau de tous les scores et verdicts, prêt à coller dans ce README.

En ligne de commande : `python enquete.py trace.png dossier_suspects "MESSAGE CHIFFRÉ"`.

**Limites** : le score compare des motifs de stries, il dépend de l'échelle des images (la trace et les empreintes doivent avoir des stries de même épaisseur) et il ne vaut que pour les suspects comparés. « Personne ne dépasse le seuil » prouve seulement que le coupable n'est pas parmi les empreintes testées.

## Utilisation de l'interface
- **Chiffrer / Déchiffrer** : saisir le message et la clé, puis « Transmettre ».
- **Casser** : coller le texte chiffré, choisir la longueur L, puis « Trouver la clé ». L'outil affiche la clé trouvée et le texte déchiffré.

### Onglet RSA
- **Créer les clés** : p, q, e, puis « Calculer » (affiche n, φ et d).
- **Chiffrer** : un mot, n et e ; l'outil affiche un nombre par lettre.
- **Déchiffrer** : les nombres, n et d (clé privée) ; l'outil affiche le mot.
- **Casser (clé publique)** : n, e et les nombres ; l'outil trouve p et q, calcule φ et d, puis affiche le mot.

### Onglet Enquête
- Déposer la **trace**, puis les **empreintes des suspects** (fichiers nommés `équipe_CLE.png`).
- Coller le **message chiffré**, régler le seuil (0,60 par défaut), puis « Comparer ».
- L'outil affiche le tableau des scores, le coupable et sa clé, le texte déchiffré et le code ; sinon la réponse `INCONNU`.

### Onglet SHA-256
- **Texte** : l'empreinte s'affiche dès qu'on tape.
- **Fichier** : déposer un fichier pour obtenir son empreinte.
- **Comparer deux fichiers** : déposer les deux fichiers ; l'outil indique s'ils sont identiques ou modifiés.
- **Retrouver un mot de passe** : coller l'empreinte d'un mot de 4 lettres majuscules ; l'outil teste AAAA à ZZZZ.

## Tests
- `test_classiques.py` : exemples du sujet de la séance 1, allers-retours, validations, force brute, transposition, normalisation, challenge à trois couches.
- `test_enquete.py` : score élevé pour le même doigt et bas pour un autre (images synthétiques), classement, seuil, clé du suspect, extraction du code, enquête complète avec coupable, cas `INCONNU`, tableau Markdown.
- `test_rsa_sha.py` : exemples du sujet de la séance 3 (clés, chiffrement de `9`, `65` et `BSD`, empreintes de `abc`, du texte vide et de `BSD`), allers-retours, erreurs de clés, casse RSA, comparaison de fichiers, recherche de mot de passe.
- `test_vigenere.py` : exemples du sujet de la séance 2, accents et aller-retour, clés invalides, casseur sur plusieurs clés (`CLE`, `SECRET`, `BRUME`, `ZEBRE`, `AZ`).

## Enquête : résultats

**Seuil utilisé : 0,60** (valeur du sujet). Si le meilleur score dépasse 0,60, c'est le coupable et sa clé déchiffre le message ; sinon personne n'a ce doigt.

La trace a été comparée à **49 empreintes** (le carnet de la team 17 et celles des autres teams) avec le programme de score du sujet, intégré dans `enquete.py`.

| Suspect | Clé | Score | Verdict (seuil 0,60) |
|---|---|---|---|
| ANIS | ANIS | 0.417 | écarté |
| BASILIC | BASILIC | 0.414 | écarté |
| TAMARIN | TAMARIN | 0.367 | écarté |
| FUSAIN | FUSAIN | 0.360 | écarté |
| ORCHIDEE | ORCHIDEE | 0.352 | écarté |
| HETRE | HETRE | 0.349 | écarté |
| ERABLE | ERABLE | 0.346 | écarté |
| FIGUIER | FIGUIER | 0.345 | écarté |
| AMANDE | AMANDE | 0.344 | écarté |
| CERISIER | CERISIER | 0.343 | écarté |
| PIVOINE | PIVOINE | 0.337 | écarté |
| MUSCADE | MUSCADE | 0.332 | écarté |
| ROMARIN | ROMARIN | 0.324 | écarté |
| CITRON | CITRON | 0.314 | écarté |
| BAMBOU | BAMBOU | 0.309 | écarté |
| MENTHE | MENTHE | 0.307 | écarté |
| GINGEMBRE | GINGEMBRE | 0.302 | écarté |
| BOULEAU | BOULEAU | 0.301 | écarté |
| PLATANE | PLATANE | 0.300 | écarté |
| SAPIN | SAPIN | 0.300 | écarté |
| MELEZE | MELEZE | 0.298 | écarté |
| SEQUOIA | SEQUOIA | 0.295 | écarté |
| ACACIA | ACACIA | 0.290 | écarté |
| CHENE | CHENE | 0.285 | écarté |
| PIMENT | PIMENT | 0.283 | écarté |
| EBENE | EBENE | 0.279 | écarté |
| COTON | COTON | 0.278 | écarté |
| POIVRIER | POIVRIER | 0.272 | écarté |
| FRAMBOISE | FRAMBOISE | 0.264 | écarté |
| GLYCINE | GLYCINE | 0.264 | écarté |
| CUMIN | CUMIN | 0.264 | écarté |
| JASMIN | JASMIN | 0.262 | écarté |
| LAVANDE | LAVANDE | 0.256 | écarté |
| PEUPLIER | PEUPLIER | 0.254 | écarté |
| CORIANDRE | CORIANDRE | 0.254 | écarté |
| SAFRAN | SAFRAN | 0.250 | écarté |
| MIMOSA | MIMOSA | 0.242 | écarté |
| PECHER | PECHER | 0.242 | écarté |
| NOYER | NOYER | 0.240 | écarté |
| VANILLE | VANILLE | 0.239 | écarté |
| CANNELLE | CANNELLE | 0.239 | écarté |
| ORANGER | ORANGER | 0.238 | écarté |
| OLIVIER | OLIVIER | 0.234 | écarté |
| CYPRES | CYPRES | 0.227 | écarté |
| TULIPE | TULIPE | 0.227 | écarté |
| MYRTILLE | MYRTILLE | 0.226 | écarté |
| NOISETTE | NOISETTE | 0.222 | écarté |
| LILAS | LILAS | 0.220 | écarté |
| TILLEUL | TILLEUL | 0.213 | écarté |

**Résultat** : le meilleur score est 0,417 (ANIS), suivi de BASILIC (0,414). La moyenne est 0,288. Aucun suspect ne dépasse 0,60, donc **personne n'a ce doigt** et la réponse à « Enquête ; Le code » est **INCONNU** : il n'y a rien à déchiffrer.

### Le piège rencontré : le faux doigt
La trace n'appartient à personne de la promo. Le meilleur score (0,417) reste très loin du seuil, et les scores forment une pente régulière, sans suspect qui se détache : ANIS et BASILIC sont presque à égalité, et un vrai coupable se serait nettement détaché avec un score supérieur à 0,60. Nous avons gardé le seuil à 0,60 au lieu de l'abaisser pour désigner ANIS : sa clé aurait donné un texte illisible et nous aurions accusé un innocent.

## Captures d'écran

### César
![César](captures/cesar.png)

### Transposition
![Transposition](captures/transposition.png)

### RSA
![RSA : casse à partir de la clé publique](captures/rsa.png)

### SHA-256
![SHA-256 : recherche d'un mot de passe](captures/sha.png)

### Enquête
 
![Capture 1](captures/enquete.png)
 
![Capture 2](captures/enquete1.png)
 
![Capture 3](captures/enquete2.png)
