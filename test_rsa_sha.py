import pytest

from rsa import (generer_cles, puissance_mod, chiffrer_nombre, dechiffrer_nombre, chiffrer_mot,
                 dechiffrer_mot, casser_rsa, trouver_facteurs, lire_nombres, verifier_e)
from empreintes import (sha256_texte, sha256_fichier, comparer_fichiers, retrouver_mot_de_passe)


# ------------------------------------------------------------------ RSA
def test_cles_exemple_du_sujet():
    # p = 5, q = 11, e = 3 -> n = 55, φ = 40, d = 27 ; puis p = 61, q = 53, e = 17 -> n = 3233, d = 2753
    assert generer_cles(5, 11, 3) == (55, 40, 27)
    n, phi, d = generer_cles(61, 53, 17)
    assert (n, d) == (3233, 2753)


def test_chiffrer_dechiffrer_nombre():
    # 9 -> 14 -> 9 avec la petite clé ; 65 -> 2790 avec la clé (3233, 17)
    assert chiffrer_nombre(9, 55, 3) == 14
    assert dechiffrer_nombre(14, 55, 27) == 9
    assert chiffrer_nombre(65, 3233, 17) == 2790


def test_chiffrer_bsd():
    # B = 1, S = 18, D = 3 : chaque lettre est chiffrée seule
    assert chiffrer_mot("BSD", 55, 3) == [1, 2, 27]


# Aller-retour : chiffrer puis déchiffrer doit redonner le mot de départ
@pytest.mark.parametrize("mot", ["BONJOUR", "ABCXYZ", "RSA"])
def test_aller_retour_mot(mot):
    n, phi, d = generer_cles(61, 53, 17)
    assert dechiffrer_mot(chiffrer_mot(mot, n, 17), n, d) == mot


def test_puissance_mod_valeurs():
    # 2^10 = 1024, donc 24 modulo 1000 ; et tout nombre puissance 0 vaut 1
    assert puissance_mod(2, 10, 1000) == 24
    assert puissance_mod(7, 0, 13) == 1


def test_erreurs_cles():
    # Chaque cas invalide doit lever une ValueError
    with pytest.raises(ValueError):
        generer_cles(4, 11, 3)        # 4 n'est pas premier
    with pytest.raises(ValueError):
        generer_cles(2, 5, 3)         # n = 10, il faut n > 25
    with pytest.raises(ValueError):
        generer_cles(5, 11, 5)        # 5 divise e et phi = 40
    with pytest.raises(ValueError):
        verifier_e(1, 40)


def test_casser_rsa():
    # On chiffre FLAG avec une clé connue, puis on le retrouve avec la clé publique seule
    # (le plus petit diviseur de 3233 est 53, donc p = 53 et q = 61)
    n, phi, d = generer_cles(61, 53, 17)
    chiffres = chiffrer_mot("FLAG", n, 17)
    p, q, phi2, d2, mot = casser_rsa(n, 17, chiffres)
    assert (p, q, phi2, d2, mot) == (53, 61, phi, d, "FLAG")
    assert trouver_facteurs(55) == (5, 11)
    with pytest.raises(ValueError):
        trouver_facteurs(13)


def test_lire_nombres():
    # Espaces ou virgules acceptés ; une lettre ou une saisie vide est refusée
    assert lire_nombres("1 2, 27") == [1, 2, 27]
    with pytest.raises(ValueError):
        lire_nombres("1 a 3")
    with pytest.raises(ValueError):
        lire_nombres("")


def test_dechiffrer_mauvaise_cle():
    # Avec une mauvaise clé on obtient des nombres hors de 0-25 : l'outil doit le signaler
    with pytest.raises(ValueError):
        dechiffrer_mot([14, 14], 55, 3)   # donne des nombres hors de 0-25


# ------------------------------------------------------------------ SHA-256
def test_sha256_exemples_du_sujet():
    # abc, le texte vide et BSD : les trois empreintes données dans le sujet
    assert sha256_texte("abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    assert sha256_texte("") == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    assert sha256_texte("BSD") == "49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93"


def test_sha256_fichier_et_comparaison(tmp_path):
    # tmp_path : dossier temporaire créé par pytest. a et b ont le même contenu, c diffère d'une lettre
    a, b, c = tmp_path / "a.txt", tmp_path / "b.txt", tmp_path / "c.txt"
    a.write_text("abc")
    b.write_text("abc")
    c.write_text("abd")
    assert sha256_fichier(str(a)) == sha256_texte("abc")
    assert comparer_fichiers(str(a), str(b))[0] is True
    assert comparer_fichiers(str(a), str(c))[0] is False


def test_retrouver_mot_de_passe():
    # Mot de 3 lettres (rapide), mot de 4 lettres, mot impossible (minuscules) et empreinte invalide
    assert retrouver_mot_de_passe(sha256_texte("BSD"), 3) == "BSD"
    assert retrouver_mot_de_passe(sha256_texte("ZZZZ")) == "ZZZZ"
    assert retrouver_mot_de_passe(sha256_texte("abcd"), 2) is None
    with pytest.raises(ValueError):
        retrouver_mot_de_passe("1234")