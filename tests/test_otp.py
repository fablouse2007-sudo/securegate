import pytest

from app.otp import Otp


@pytest.mark.parametrize("instant, valide", [(300, True), (301, False)])
def test_duree(instant, valide):
    assert Otp(0, "123456").verifier("123456", instant) is valide


@pytest.mark.parametrize("erreurs, valide", [(2, True), (3, False)])
def test_nombre_d_essais(erreurs, valide):
    otp = Otp(0, "123456")
    for _ in range(erreurs):
        assert not otp.verifier("000000", 1)
    assert otp.verifier("123456", 1) is valide


def test_usage_unique():
    otp = Otp(0, "123456")
    assert otp.verifier("123456", 1)
    assert not otp.verifier("123456", 2)


def test_code_genere_a_six_chiffres():
    code = Otp(0).code
    assert len(code) == 6 and code.isdigit()
