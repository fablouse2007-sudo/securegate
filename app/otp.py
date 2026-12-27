"""Code à usage unique (EF-04)."""
import hmac
import secrets

DUREE = 300
MAX_ESSAIS = 3


class Otp:
    def __init__(self, maintenant, code=None):
        self.code = code or f"{secrets.randbelow(1_000_000):06d}"
        self.cree_a = maintenant
        self.essais = 0
        self.utilise = False

    def verifier(self, saisi, maintenant):
        expire = maintenant - self.cree_a > DUREE
        if self.utilise or expire or self.essais >= MAX_ESSAIS:
            return False
        self.essais += 1
        if hmac.compare_digest(self.code.encode(), saisi.encode()):
            self.utilise = True
            return True
        return False
