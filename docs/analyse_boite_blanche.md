# Analyse boîte blanche de `decider_acces` (app/decision.py)

## Graphe de flot

```mermaid
flowchart TD
    S([Début]) --> C1{score < 0 ?}
    C1 -- oui --> E[ValueError]
    C1 -- non --> C2{score > 100 ?}
    C2 -- oui --> E
    C2 -- non --> C3{score < 30 ?}
    C3 -- oui --> A[accès]
    C3 -- non --> C4{score < 70 ?}
    C4 -- oui --> O[OTP]
    C4 -- non --> R[refus]
    E --> F([Fin])
    A --> F
    O --> F
    R --> F
```

La condition `not 0 <= score <= 100` est décomposée en deux conditions simples (C1, C2).

## Complexité cyclomatique

- Arcs E = 13, nœuds N = 10
- V(G) = E - N + 2 = 13 - 10 + 2 = **5**
- Vérification : 4 conditions simples + 1 = **5**

Si l'on compte la condition composée comme une seule décision, on obtient V(G) = 4.

## Chemins indépendants et cas de test

| Chemin | Entrée | Résultat attendu |
|---|---|---|
| C1 vrai | -1 | ValueError |
| C1 faux, C2 vrai | 101 | ValueError |
| C3 vrai | 0 | accès |
| C3 faux, C4 vrai | 30 | OTP |
| C4 faux | 70 | refus |

Chaque condition est évaluée à vrai et à faux : couverture des conditions de 100 %.
Tests : `tests/test_decision.py` (avec les valeurs limites 29, 69, 100).
