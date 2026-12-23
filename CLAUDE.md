# SportsBet MVP - consignes pour Claude

## Règles prioritaires

- Aucun tiret cadratin (U+2014) ni demi-cadratin (U+2013), nulle part : textes, métadonnées, code, commentaires,
  documentation, commits, PR. À la place : virgule, deux-points, parenthèses ou point ; " - " ou " | " dans un
  titre ; "9h-12h" pour une plage.
- L'application reste constructible avec Docker Compose, Nginx en reverse proxy.
- Ne pas retirer une route d'API existante sans version rétrocompatible.
- Sources de données et bibliothèques libres ou gratuites ; pas de dépendance à un fournisseur payant.
- Code simple, typé et lisible. Tout changement de comportement central s'accompagne de tests (`tests/`).
- Conserver la calibration des probabilités du modèle.

## Feuille de route

1. Stabiliser : gestion d'erreurs, normalisation des noms d'équipes, journaux structurés, validation des réglages.
2. Cotes : ingestion, probabilité implicite, écart = probabilité du modèle - probabilité implicite, signaux dans l'API et l'interface.
3. Modèle : backtest temporel, variables enrichies (forme domicile/extérieur, repos, Elo), comparaison avec le gradient boosting.
4. Production : Postgres, Redis, tâche de fond, sondes de santé et métriques.

Démarrage et API : [`README.md`](README.md).
