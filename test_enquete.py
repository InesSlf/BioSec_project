"""Tests de l'enquête (images synthétiques : on ne dépend pas des vraies empreintes). Lancer avec `pytest`."""

import numpy as np
import pytest

cv2 = pytest.importorskip("cv2")

from enquete import (score, comparer, coupable, cle_de, extraire_code, enqueter,
                     tableau_markdown, verdict, SEUIL)
from vigenere import vigenere_chiffrer


def empreinte_synthetique(graine: int, taille: int = 300):
    """Fausse empreinte : des stries noires et blanches déformées par un bruit lissé (propre à chaque graine)."""
    rng = np.random.default_rng(graine)
    y, x = np.mgrid[0:taille, 0:taille].astype(np.float32)
    bruit = cv2.GaussianBlur(rng.standard_normal((taille, taille)).astype(np.float32), (0, 0), 25)
    bruit /= np.abs(bruit).max()
    angle = rng.uniform(0, np.pi)
    phase = 2 * np.pi * (x * np.cos(angle) + y * np.sin(angle)) / 6 + 40 * bruit
    return ((np.sin(phase) > 0) * 255).astype(np.uint8)


def trace_depuis(empreinte, angle: int = 12):
    """Fausse trace : morceau tourné, flou, posé sur un fond gris (comme la trace du sujet)."""
    h, w = empreinte.shape
    M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
    tournee = cv2.warpAffine(empreinte, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
    morceau = tournee[h // 6:5 * h // 6, w // 6:5 * w // 6]
    return cv2.GaussianBlur(morceau, (0, 0), 2)


EMP = {f"{i}_{cle}": empreinte_synthetique(i) for i, cle in [(1, "ACACIA"), (2, "ANIS"), (3, "SEQUOIA")]}
TRACE = trace_depuis(EMP["2_ANIS"])


def test_score_meme_doigt_depasse_le_seuil():
    assert score(TRACE, EMP["2_ANIS"]) > SEUIL


def test_score_autre_doigt_sous_le_seuil():
    assert score(TRACE, EMP["1_ACACIA"]) < SEUIL
    assert score(TRACE, EMP["3_SEQUOIA"]) < SEUIL


def test_comparer_classe_du_plus_au_moins_ressemblant():
    resultats = comparer(TRACE, EMP)
    assert resultats[0][0] == "2_ANIS"
    assert [s for _, s in resultats] == sorted([s for _, s in resultats], reverse=True)


def test_coupable_et_seuil():
    assert coupable([("a_X", 0.9), ("b_Y", 0.2)]) == "a_X"
    assert coupable([("a_X", 0.59), ("b_Y", 0.2)]) is None
    assert coupable([]) is None
    assert verdict(0.61) == "même doigt" and verdict(0.60) == "écarté"


def test_cle_de():
    assert cle_de("43_ACACIA") == "ACACIA"
    assert cle_de("17_romarin") == "ROMARIN"


def test_extraire_code():
    assert extraire_code("BRAVO, LE CODE EST ABCDE.") == "ABCDE"
    assert extraire_code("LE CODE EST") is None
    assert extraire_code("RIEN ICI") is None


def test_enquete_complete_avec_coupable():
    clair = "VOICI LE MESSAGE. LE CODE EST ZEBRE."
    chiffre = vigenere_chiffrer(clair, "ANIS")
    resultats, nom, texte, code = enqueter(TRACE, EMP, chiffre)
    assert nom == "2_ANIS" and code == "ZEBRE" and texte == clair


def test_enquete_sans_coupable_donne_inconnu():
    autres = {k: v for k, v in EMP.items() if k != "2_ANIS"}
    resultats, nom, texte, code = enqueter(TRACE, autres, "ABC")
    assert (nom, texte, code) == (None, None, "INCONNU")


def test_tableau_markdown():
    t = tableau_markdown([("43_ACACIA", 0.65), ("52_ANIS", 0.12)])
    assert "| 43_ACACIA | ACACIA | 0.650 | même doigt |" in t
    assert "| 52_ANIS | ANIS | 0.120 | écarté |" in t