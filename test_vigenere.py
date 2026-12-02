import pytest
from vigenere import (vigenere_chiffrer, vigenere_dechiffrer, casser_vigenere,
                      majuscule_sans_accent, valider_cle_vigenere)

def test_exemples_du_sujet():
    assert vigenere_chiffrer("ATTAQUE A L'AUBE", "CLE") == "CEXCBYG L P'CFFG"
    assert vigenere_chiffrer("LA CLE, 14H", "TP") == "EP VAX, 14W"

def test_accents_et_aller_retour():
    assert majuscule_sans_accent("Clé à l'école") == "CLE A L'ECOLE"
    t = "Clé à l'école, 12 fois !"
    assert vigenere_dechiffrer(vigenere_chiffrer(t, "Bac"), "BAC") == majuscule_sans_accent(t)

def test_cle_invalide():
    for cle in ["", "A B", "AB1"]:
        with pytest.raises(ValueError):
            valider_cle_vigenere(cle)

TEXTE = """Il était une fois, dans un petit village au bord de la rivière, une vieille femme
qui passait ses journées à observer les étoiles depuis le toit de sa maison. Les habitants
disaient qu'elle connaissait le secret des saisons et que ses conseils protégeaient les
récoltes. Chaque matin, les enfants venaient lui demander s'il allait pleuvoir, et elle
répondait toujours avec un sourire, en regardant le ciel comme on lit une lettre ancienne.
Un jour, un voyageur est arrivé de la grande ville avec des instruments étranges et il a
voulu mesurer le vent, la lumière et le temps. La vieille femme l'a invité à s'asseoir près
du feu, lui a servi une soupe chaude et lui a raconté les histoires que son grand-père lui
avait transmises. Le voyageur est resté plusieurs semaines, et à son départ il avait compris
que la science et la mémoire peuvent se rencontrer autour d'une même table."""

@pytest.mark.parametrize("cle", ["CLE", "SECRET", "BRUME", "ZEBRE", "AZ"])
def test_casseur(cle):
    c = vigenere_chiffrer(TEXTE, cle)
    assert casser_vigenere(c, len(cle)) == cle
    assert vigenere_dechiffrer(c, casser_vigenere(c, len(cle))) == majuscule_sans_accent(TEXTE)