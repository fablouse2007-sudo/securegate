"""Règle de décision d'accès (EF-02)."""

ACCES, OTP, REFUS = "acces", "otp", "refus"


def decider_acces(score: int) -> str:
    """Score < 30 : accès ; 30 à 69 : OTP ; >= 70 : refus."""
    if not 0 <= score <= 100:
        raise ValueError("Le score doit être compris entre 0 et 100")
    if score < 30:
        return ACCES
    if score < 70:
        return OTP
    return REFUS
