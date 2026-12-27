"""Génération de journaux de connexion fictifs (aucun vrai compte)."""
import csv
import random

COLONNES = ["utilisateur", "appareil_connu", "pays_habituel",
            "heure", "echecs_recents", "fraude"]


def _connexion(rng, fraude):
    # Les profils se recouvrent exprès : un modèle parfait serait irréaliste.
    if fraude:
        appareil = int(rng.random() < 0.20)
        pays = int(rng.random() < 0.30)
        heure = rng.randint(0, 23)
        echecs = rng.choices(range(6), weights=[25, 15, 15, 20, 15, 10])[0]
    else:
        appareil = int(rng.random() < 0.92)
        pays = int(rng.random() < 0.95)
        heure = rng.randint(7, 22) if rng.random() < 0.93 else rng.randint(0, 23)
        echecs = rng.choices(range(6), weights=[82, 11, 4, 2, 0.7, 0.3])[0]
    return [f"etu{rng.randint(1, 300):03d}", appareil, pays, heure, echecs,
            int(fraude)]


def generer(total=5000, taux_fraude=0.05, graine=42):
    rng = random.Random(graine)
    fraudes = round(total * taux_fraude)
    etiquettes = [True] * fraudes + [False] * (total - fraudes)
    rng.shuffle(etiquettes)
    return [_connexion(rng, f) for f in etiquettes]


def ecrire_csv(chemin, lignes):
    with open(chemin, "w", newline="", encoding="utf-8") as fichier:
        sortie = csv.writer(fichier)
        sortie.writerow(COLONNES)
        sortie.writerows(lignes)


if __name__ == "__main__":
    ecrire_csv("data/connexions.csv", generer())
