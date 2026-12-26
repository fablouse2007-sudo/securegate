import pytest

from app.decision import ACCES, OTP, REFUS, decider_acces


# Valeurs limites des seuils (EF-02)
@pytest.mark.parametrize("score, attendu", [
    (0, ACCES), (29, ACCES),
    (30, OTP), (69, OTP),
    (70, REFUS), (100, REFUS),
])
def test_seuils(score, attendu):
    assert decider_acces(score) == attendu


@pytest.mark.parametrize("score", [-1, 101])
def test_score_hors_intervalle(score):
    with pytest.raises(ValueError):
        decider_acces(score)
