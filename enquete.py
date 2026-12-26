"""Enquête « L'interro a fuité » : retrouver le coupable par son empreinte, puis déchiffrer.

Étapes :
  1. comparer la trace avec chaque suspect (fonction score, donnée par le sujet) ;
  2. si le meilleur score dépasse SEUIL (0,60), c'est le coupable : sa clé est la clé de Vigenère ;
  3. déchiffrer le message avec cette clé et lire le code après « LE CODE EST » ;
  4. si personne ne dépasse le seuil, la réponse est INCONNU.

Convention de nommage des fichiers de suspects : `<team>_<CLE>.png`, par exemple `43_ACACIA.png`
(la clé du suspect est la dernière partie du nom, après le dernier « _ »).

Usage en ligne de commande :
    python enquete.py trace.png dossier_suspects "DPDMT BOWSO ..."
"""

import os
import sys

import cv2
import numpy as np

from vigenere import vigenere_dechiffrer, garder_lettres

SEUIL = 0.60                       # au-dessus de ce score, c'est le même doigt
EXTENSIONS = (".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff")


# ------------------------------------------------------------ chargement
def charger_gris(chemin: str):
    """Charge une image en niveaux de gris (cv2.imread(fichier, 0), comme le demande le sujet)."""
    image = cv2.imread(chemin, 0)
    if image is None:
        raise ValueError(f"Impossible de lire l'image : {chemin}")
    return image


def charger_octets(donnees: bytes, nom: str = "image"):
    """Même chose à partir d'octets déjà lus (fichier déposé dans l'interface)."""
    image = cv2.imdecode(np.frombuffer(donnees, np.uint8), 0)
    if image is None:
        raise ValueError(f"Impossible de lire l'image : {nom}")
    return image


def charger_dossier(dossier: str) -> dict:
    """Charge toutes les images d'un dossier : {nom_sans_extension: image}."""
    suspects = {}
    for fichier in sorted(os.listdir(dossier)):
        nom, extension = os.path.splitext(fichier)
        if extension.lower() in EXTENSIONS:
            suspects[nom] = charger_gris(os.path.join(dossier, fichier))
    if not suspects:
        raise ValueError(f"Aucune image trouvée dans {dossier}")
    return suspects


# ------------------------------------------------------------ le score
def score(trace, empreinte) -> float:
    """Score de ressemblance entre la trace et une empreinte (programme donné par le sujet).

    On réduit les deux images de moitié, puis on tourne la trace de -60° à +60° (par pas de 3°).
    À chaque angle, on prend le CENTRE de la trace (le fond gris fausserait le score) et on le
    cherche dans l'empreinte avec matchTemplate. Le score est la meilleure corrélation trouvée
    (de -1 à 1) : proche de 1 = même doigt, proche de 0 = aucun rapport.
    """
    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    e = cv2.resize(empreinte, None, fx=0.5, fy=0.5)
    h, w = t.shape
    meilleur = -1
    for angle in range(-60, 61, 3):
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
        r = cv2.warpAffine(t, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
        centre = r[h // 4:3 * h // 4, w // 4:3 * w // 4]
        res = cv2.matchTemplate(e, centre, cv2.TM_CCOEFF_NORMED)
        meilleur = max(meilleur, res.max())
    return float(meilleur)


def comparer(trace, suspects: dict) -> list:
    """Compare la trace à chaque suspect. Retourne [(nom, score), ...] du plus au moins ressemblant."""
    resultats = [(nom, score(trace, image)) for nom, image in suspects.items()]
    resultats.sort(key=lambda r: r[1], reverse=True)
    return resultats


# ------------------------------------------------------------ le verdict
def cle_de(nom: str) -> str:
    """'43_ACACIA' -> 'ACACIA' (la clé est la dernière partie du nom)."""
    return nom.split("_")[-1].upper()


def coupable(resultats: list, seuil: float = SEUIL):
    """Nom du coupable (meilleur score) s'il dépasse le seuil, sinon None."""
    if resultats and resultats[0][1] > seuil:
        return resultats[0][0]
    return None


def verdict(score_suspect: float, seuil: float = SEUIL) -> str:
    return "même doigt" if score_suspect > seuil else "écarté"


def extraire_code(texte_clair: str):
    """Retrouve le code après « LE CODE EST » (on ne garde que les lettres, comme le sujet)."""
    lettres = garder_lettres(texte_clair)
    debut = lettres.find("LECODEEST")
    if debut == -1:
        return None
    code = lettres[debut + len("LECODEEST"):]
    return code if code else None


def enqueter(trace, suspects: dict, message: str, seuil: float = SEUIL):
    """Enquête complète. Retourne (resultats, nom_coupable, texte_clair, code)."""
    resultats = comparer(trace, suspects)
    nom = coupable(resultats, seuil)
    if nom is None:
        return resultats, None, None, "INCONNU"
    clair = vigenere_dechiffrer(message, cle_de(nom))
    return resultats, nom, clair, extraire_code(clair)


def tableau_markdown(resultats: list, seuil: float = SEUIL) -> str:
    """Tableau prêt à coller dans le README : tous les scores et le verdict."""
    lignes = [f"| Suspect | Clé | Score | Verdict (seuil {seuil:.2f}) |", "|---|---|---|---|"]
    for nom, s in resultats:
        lignes.append(f"| {nom} | {cle_de(nom)} | {s:.3f} | {verdict(s, seuil)} |")
    return "\n".join(lignes)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    trace_img = charger_gris(sys.argv[1])
    message_chiffre = sys.argv[3] if len(sys.argv) > 3 else ""
    res, nom_c, clair_c, code_c = enqueter(trace_img, charger_dossier(sys.argv[2]), message_chiffre)
    print(tableau_markdown(res))
    print()
    print("Coupable :", nom_c or "personne (score ≤ seuil)")
    if clair_c:
        print("Texte déchiffré :", clair_c)
    print("Réponse :", code_c)