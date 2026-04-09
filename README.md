# Licensing Project - MVP Backend

Backend MVP pour un système de gestion de licences logicielles.

## Démarrage rapide

1. Créer l'environnement Python
2. Installer les dépendances:
   pip install -r requirements.txt
3. Copier la config:
   copy .env.example .env
4. Lancer l'API:
   uvicorn app.main:app --reload

## Endpoints MVP

- GET /health
- POST /v1/admin/licenses
- POST /v1/admin/licenses/{license_id}/revoke
- POST /v1/sdk/activations
- POST /v1/sdk/validations/check

## Notes MVP

- Base par défaut: SQLite (fichier local licensing.db)
- Les clés de licence sont stockées hachées (SHA-256)
- JWT court retourné au client SDK après activation/validation
