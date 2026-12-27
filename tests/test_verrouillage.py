import pytest

from app.verrouillage import (ACTIF, DEFINITIF, TEMPORAIRE, Compte,
                              TransitionInterdite)


def echouer(compte, fois, maintenant):
    for _ in range(fois):
        compte.echec(maintenant)


def bloquer_definitivement():
    compte = Compte()
    for instant in (0, 900, 1800):
        echouer(compte, 5, instant)
    return compte


@pytest.mark.parametrize("echecs, etat", [(4, ACTIF), (5, TEMPORAIRE)])
def test_limite_des_echecs(echecs, etat):
    compte = Compte()
    echouer(compte, echecs, 0)
    assert compte.etat(0) == etat


@pytest.mark.parametrize("instant, etat", [(899, TEMPORAIRE), (900, ACTIF)])
def test_duree_du_verrou(instant, etat):
    compte = Compte()
    echouer(compte, 5, 0)
    assert compte.etat(instant) == etat


def test_succes_remet_le_compteur_a_zero():
    compte = Compte()
    echouer(compte, 4, 0)
    compte.succes(1)
    echouer(compte, 4, 2)
    assert compte.etat(2) == ACTIF


def test_echecs_ignores_pendant_le_verrou():
    compte = Compte()
    echouer(compte, 15, 0)
    assert compte.etat(900) == ACTIF


def test_trois_verrous_en_24h():
    assert bloquer_definitivement().etat(10**6) == DEFINITIF


def test_verrous_trop_espaces():
    compte = Compte()
    for instant in (0, 90000, 180000):
        echouer(compte, 5, instant)
    assert compte.etat(181000) == ACTIF


def test_admin_debloque():
    compte = bloquer_definitivement()
    compte.debloquer(par_admin=True)
    assert compte.etat(1800) == ACTIF


def test_transitions_interdites():
    with pytest.raises(TransitionInterdite):
        bloquer_definitivement().debloquer(par_admin=False)
    with pytest.raises(TransitionInterdite):
        bloquer_definitivement().succes(10**6)
    with pytest.raises(TransitionInterdite):
        Compte().debloquer(par_admin=True)
