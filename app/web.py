"""Page de connexion de démonstration. SMS et géolocalisation simulés."""
import logging
import secrets
import sqlite3
import time

import bcrypt
from flask import Flask, redirect, render_template_string, request, session

from app.decision import ACCES, OTP, decider_acces
from app.modele import entrainer, score
from app.otp import MAX_ESSAIS, Otp
from app.verrouillage import Compte, TransitionInterdite

journal = logging.getLogger("securegate")

ECHEC = "Connexion impossible. Vérifiez vos identifiants ou réessayez plus tard."
# Comptes fictifs de démonstration : nom -> (mot de passe, appareil, pays)
COMPTES = {
    "etudiant": ("Demo-etudiant-1", "pc-maison", "ML"),
    "admin": ("Demo-admin-1", "pc-admin", "ML"),
}

PAGE = """<!doctype html><meta charset="utf-8"><title>SecureGate</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<h1>SecureGate</h1><p><b>{{ message }}</b></p>
{% if vue == "connexion" %}
<form method="post" action="/connexion">
<p>Utilisateur <input name="utilisateur"></p>
<p>Mot de passe <input name="mot_de_passe" type="password"></p>
<p>Appareil (simulé) <select name="appareil">
<option>pc-maison</option><option>pc-admin</option><option>inconnu</option></select></p>
<p>Pays (simulé) <select name="pays"><option>ML</option><option>FR</option></select></p>
<button>Se connecter</button></form>
{% elif vue == "otp" %}
<p>Téléphone simulé, SMS reçu : {{ sms }}</p>
<form method="post" action="/otp"><input name="code"><button>Valider</button></form>
{% elif vue == "admin" %}
<form method="post" action="/admin/debloquer">
<p>Compte à débloquer <input name="utilisateur"><button>Débloquer</button></p></form>
{% endif %}
<p><a href="/">Retour</a></p>"""


def creer_app(horloge=time.time):
    app = Flask(__name__)
    app.secret_key = secrets.token_hex()
    base = sqlite3.connect(":memory:", check_same_thread=False)
    base.execute("CREATE TABLE u (nom TEXT PRIMARY KEY, hash BLOB, "
                 "appareil TEXT, pays TEXT)")
    for nom, (mdp, appareil, pays) in COMPTES.items():
        empreinte = bcrypt.hashpw(mdp.encode(), bcrypt.gensalt(10))
        base.execute("INSERT INTO u VALUES (?, ?, ?, ?)",
                     (nom, empreinte, appareil, pays))
    leurre = bcrypt.hashpw(b"leurre", bcrypt.gensalt(10))
    modele = entrainer()[0]
    comptes = {nom: Compte() for nom in COMPTES}
    echecs = {nom: [] for nom in COMPTES}
    codes = {}
    app.notifications = []
    app.base, app.codes = base, codes

    def page(message="", vue="connexion", statut=200, **autres):
        return render_template_string(PAGE, message=message, vue=vue,
                                      **autres), statut

    @app.get("/")
    def accueil():
        return page()

    @app.post("/connexion")
    def connexion():
        session.clear()
        nom = request.form.get("utilisateur", "")
        mdp = request.form.get("mot_de_passe", "").encode()[:72]
        ligne = base.execute("SELECT hash, appareil, pays FROM u WHERE nom = ?",
                             (nom,)).fetchone()
        # Même travail que le compte existe ou non (pas d'énumération)
        correct = bcrypt.checkpw(mdp, ligne[0] if ligne else leurre)
        maintenant = horloge()
        if not ligne:
            journal.info("echec de connexion")
            return page(ECHEC, statut=401)
        compte = comptes[nom]
        if not correct:
            compte.echec(maintenant)
            echecs[nom].append(maintenant)
            journal.info("echec de connexion")
            return page(ECHEC, statut=401)
        try:
            compte.succes(maintenant)
        except TransitionInterdite:
            journal.info("connexion sur compte verrouille")
            return page(ECHEC, statut=401)
        recents = sum(maintenant - t < 3600 for t in echecs[nom])
        risque = score(modele,
                       int(request.form.get("appareil") == ligne[1]),
                       int(request.form.get("pays") == ligne[2]),
                       time.gmtime(maintenant).tm_hour, min(recents, 5))
        decision = decider_acces(risque)
        journal.info("decision=%s score=%s", decision, risque)
        if decision == ACCES:
            session["utilisateur"] = nom
            return page(f"Accès autorisé (score {risque})",
                        vue="admin" if nom == "admin" else "fin")
        if decision == OTP:
            session["attente"] = nom
            codes[nom] = Otp(maintenant)
            return page(f"Code demandé (score {risque})", vue="otp",
                        sms=codes[nom].code)
        app.notifications.append(f"Connexion refusée sur le compte {nom}")
        return page(f"Accès refusé (score {risque}). Une notification est envoyée.",
                    vue="fin", statut=403)

    @app.post("/otp")
    def verifier_otp():
        nom = session.get("attente")
        otp = codes.get(nom)
        if not otp:
            return page(ECHEC, statut=401)
        if otp.verifier(request.form.get("code", ""), horloge()):
            del codes[nom]
            session.clear()
            session["utilisateur"] = nom
            return page("Accès autorisé",
                        vue="admin" if nom == "admin" else "fin")
        if otp.essais >= MAX_ESSAIS or horloge() - otp.cree_a > 300:
            del codes[nom]
            return page("Code expiré ou bloqué. Reconnectez-vous.", statut=401)
        return page("Code incorrect", vue="otp", statut=401, sms=otp.code)

    @app.post("/admin/debloquer")
    def debloquer():
        if session.get("utilisateur") != "admin":
            return redirect("/")
        compte = comptes.get(request.form.get("utilisateur", ""))
        try:
            if compte is None:
                raise TransitionInterdite()
            compte.debloquer(par_admin=True)
        except TransitionInterdite:
            return page("Déblocage impossible", vue="admin", statut=400)
        return page("Compte débloqué", vue="admin")

    return app


if __name__ == "__main__":  # pragma: no cover
    logging.basicConfig(level=logging.INFO)
    creer_app().run(port=5000)
