import pytest

from app.modele import entrainer, evaluer, score


@pytest.fixture(scope="module")
def appris():
    return entrainer()


def test_score_entre_0_et_100(appris):
    modele = appris[0]
    for heure in (0, 12, 23):
        for echecs in range(6):
            assert 0 <= score(modele, 1, 1, heure, echecs) <= 100


def test_contexte_habituel_moins_risque(appris):
    modele = appris[0]
    assert score(modele, 1, 1, 12, 0) < 30
    assert score(modele, 0, 0, 3, 5) >= 70


def test_qualite_sur_le_jeu_fige(appris):
    resultat = evaluer(*appris)
    assert resultat["fraudes_acces"] <= 10
    assert resultat["legitimes_refus"] <= 5
