"""Verrouillage des comptes (EF-03). Le temps est en secondes, passé en paramètre."""

ACTIF = "actif"
TEMPORAIRE = "verrouille_temporairement"
DEFINITIF = "verrouille_definitivement"

MAX_ECHECS = 5
DUREE_VERROU = 15 * 60
MAX_VERROUS = 3
FENETRE = 24 * 3600


class TransitionInterdite(Exception):
    pass


class Compte:
    def __init__(self):
        self.echecs = 0
        self.verrous = []
        self.definitif = False

    def etat(self, maintenant):
        if self.definitif:
            return DEFINITIF
        if self.verrous and maintenant < self.verrous[-1] + DUREE_VERROU:
            return TEMPORAIRE
        return ACTIF

    def echec(self, maintenant):
        if self.etat(maintenant) != ACTIF:
            return
        self.echecs += 1
        if self.echecs < MAX_ECHECS:
            return
        self.echecs = 0
        self.verrous = [t for t in self.verrous if maintenant - t < FENETRE]
        self.verrous.append(maintenant)
        if len(self.verrous) >= MAX_VERROUS:
            self.definitif = True

    def succes(self, maintenant):
        if self.etat(maintenant) != ACTIF:
            raise TransitionInterdite("Compte verrouillé")
        self.echecs = 0

    def debloquer(self, par_admin):
        if not par_admin or not self.definitif:
            raise TransitionInterdite("Déblocage non autorisé")
        self.definitif = False
        self.verrous = []
        self.echecs = 0
