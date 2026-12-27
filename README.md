# SecureGate
Authentification adaptative fondée sur le risque (projet d'examen).

## Lancer les tests
    pip install -r requirements.txt
    pytest --cov=app --cov-branch

## Lancer la démonstration
    python -m app.web
Puis ouvrir http://127.0.0.1:5000

Comptes fictifs : etudiant / Demo-etudiant-1 et admin / Demo-admin-1.
SMS et géolocalisation sont simulés. Ne pas exposer sur un réseau.
