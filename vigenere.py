
from classiques import ACCENTS, SANS_ACCENT, LIGATURES, est_majuscule, position, lettre


# ------------------------------------------------------------ préparation
def majuscule_sans_accent(texte: str) -> str:
    """Majuscules + accents retirés, mais on GARDE espaces, chiffres et ponctuation."""
    resultat = ""
    for c in texte:
        remplacement = None
        for i in range(len(ACCENTS)):
            if ACCENTS[i] == c:
                remplacement = SANS_ACCENT[i]
        for source, cible in LIGATURES:
            if c == source:
                remplacement = cible
        if remplacement is not None:
            resultat += remplacement
        elif "a" <= c <= "z":
            resultat += chr(ord(c) - 32)
        else:
            resultat += c
    return resultat


def valider_cle_vigenere(cle: str) -> str:
    cle = majuscule_sans_accent(cle)
    if len(cle) == 0:
        raise ValueError("La clé est vide.")
    for c in cle:
        if not est_majuscule(c):
            raise ValueError(f"Clé invalide : {c!r} n'est pas une lettre.")
    return cle


# ------------------------------------------------------- chiffrer / déchiffrer
def _appliquer(texte: str, cle: str, sens: int) -> str:
    """sens = +1 pour chiffrer, -1 pour déchiffrer."""
    cle = valider_cle_vigenere(cle)
    texte = majuscule_sans_accent(texte)
    resultat, i = "", 0          # i = nombre de lettres déjà traitées
    for c in texte:
        if est_majuscule(c):
            decalage = position(cle[i % len(cle)])
            resultat += lettre(position(c) + sens * decalage)
            i += 1               # la clé n'avance que sur une lettre
        else:
            resultat += c
    return resultat


def vigenere_chiffrer(texte: str, cle: str) -> str:
    return _appliquer(texte, cle, +1)


def vigenere_dechiffrer(texte: str, cle: str) -> str:
    return _appliquer(texte, cle, -1)


# ------------------------------------------------------------------ casseur
def garder_lettres(texte: str) -> str:
    texte = majuscule_sans_accent(texte)
    resultat = ""
    for c in texte:
        if est_majuscule(c):
            resultat += c
    return resultat


def lettre_la_plus_frequente(colonne: str) -> str:
    compteurs = [0] * 26
    for c in colonne:
        compteurs[position(c)] += 1
    meilleur = 0
    for i in range(1, 26):
        if compteurs[i] > compteurs[meilleur]:   # en cas d'égalité : la 1re dans l'alphabet
            meilleur = i
    return lettre(meilleur)


def casser_vigenere(chiffre: str, longueur: int) -> str:
    """Retrouve la clé de longueur `longueur` par analyse de fréquences (colonne = un César)."""
    if longueur < 1:
        raise ValueError("La longueur de la clé doit être au moins 1.")
    lettres = garder_lettres(chiffre)
    if len(lettres) < longueur:
        raise ValueError("Texte trop court pour cette longueur de clé.")
    cle = ""
    for j in range(longueur):
        colonne = ""
        for i in range(j, len(lettres), longueur):    # lettres j, j+L, j+2L...
            colonne += lettres[i]
        frequente = lettre_la_plus_frequente(colonne)  # = un E chiffré
        decalage = (position(frequente) - position("E")) % 26
        cle += lettre(decalage)
    return cle