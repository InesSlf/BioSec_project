import hashlib
from itertools import product

from classiques import ALPHABET


def sha256_texte(texte: str) -> str:
    """Empreinte d'un texte (encodé en UTF-8). Le texte vide a aussi une empreinte."""
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def sha256_octets(donnees: bytes) -> str:
    """Empreinte d'un contenu déjà lu en mémoire (utilisé par l'interface pour les fichiers déposés)."""
    return hashlib.sha256(donnees).hexdigest()


def sha256_fichier(chemin: str) -> str:
    """Empreinte d'un fichier. Lu par blocs : fonctionne même sur un gros fichier."""
    h = hashlib.sha256()
    with open(chemin, "rb") as f:           # "rb" : lecture en octets (pas de décodage du texte)
        while True:
            bloc = f.read(65536)            # 64 Ko à la fois
            if not bloc:                    # fin du fichier
                break
            h.update(bloc)                  # on ajoute ce bloc au calcul de l'empreinte
    return h.hexdigest()


def comparer_empreintes(h1: str, h2: str) -> bool:
    """Deux contenus sont identiques si et seulement si leurs empreintes sont égales."""
    return h1 == h2


def comparer_fichiers(chemin1: str, chemin2: str):
    """Compare deux fichiers : retourne (identiques, empreinte1, empreinte2).

    Si les empreintes sont différentes, l'un des deux fichiers a été modifié.
    """
    h1, h2 = sha256_fichier(chemin1), sha256_fichier(chemin2)
    return comparer_empreintes(h1, h2), h1, h2


def retrouver_mot_de_passe(empreinte: str, longueur: int = 4):
    """Essaie AAAA, AAAB... jusqu'à ZZZZ ; retourne le mot dont l'empreinte correspond, ou None.

    Attaque par force brute : on ne peut pas « inverser » SHA-256, donc on calcule
    l'empreinte de chaque mot possible (26^4 = 456 976 essais) jusqu'à tomber sur la bonne.
    """
    empreinte = empreinte.strip().lower()   # on tolère espaces et majuscules dans l'empreinte collée
    if len(empreinte) != 64 or any(c not in "0123456789abcdef" for c in empreinte):
        raise ValueError("Une empreinte SHA-256 fait 64 caractères hexadécimaux.")
    for lettres in product(ALPHABET, repeat=longueur):   # toutes les combinaisons, dans l'ordre alphabétique
        mot = "".join(lettres)
        if sha256_texte(mot) == empreinte:
            return mot
    return None                             # aucun mot de cette longueur ne correspond