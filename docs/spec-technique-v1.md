# Spécification Technique V1 — Système de Gestion de Licences

## 1) Objectif V1
Construire un système de licences **serveur-centrique** avec :
- activation initiale liée à une empreinte machine,
- validation périodique via API REST sécurisée,
- révocation instantanée côté serveur,
- cache local côté client pour tolérance réseau courte.

## 2) Architecture cible
- **Backend API**: service REST stateless (JWT signé serveur).
- **DB relationnelle**: stockage des produits, clients, licences, activations, événements.
- **Client SDK**: intégration dans logiciel protégé, obfusqué, gestion cache local + heartbeat.
- **Sécurité transport**: HTTPS obligatoire.

## 3) Rôles et permissions
- **Publisher Admin**: crée produits, plans, licences, révoque.
- **System Admin**: maintenance infra, supervision.
- **Client App (SDK)**: active et valide une licence pour un poste.

## 4) Flux fonctionnels V1
### 4.1 Activation
1. Le client envoie `license_key` + `machine_fingerprint` + métadonnées app version.
2. Le serveur vérifie état licence (active, non expirée, non révoquée).
3. Si autorisé: création (ou mise à jour) d’une activation machine.
4. Le serveur renvoie un `validation_token` (JWT court) + `next_check_at`.

### 4.2 Validation périodique
1. Le SDK appelle `/v1/sdk/validations/check` avec clé + fingerprint + token courant.
2. Le serveur confirme/infirme validité et renvoie raison normalisée.
3. Le SDK met à jour le cache local et applique la politique produit.

### 4.3 Révocation
1. Admin déclenche révocation licence.
2. État licence passe `REVOKED`.
3. Toute validation ultérieure retourne `LICENSE_REVOKED`.

## 5) Politique cache local (SDK)
- Cache signé localement avec:
  - `license_id`, `machine_id`, `last_validated_at`, `expires_at`, `grace_until`.
- Tolérance réseau V1: `grace_period_hours = 72` (configurable par produit).
- Si hors-ligne et `now <= grace_until` => fonctionnement autorisé en mode normal.
- Si hors-ligne et `now > grace_until` => mode restreint (ou blocage selon politique).

## 6) Règles métier minimales V1
- Une licence appartient à un produit et un client.
- Limite d’activations simultanées: `max_activations` par licence.
- Changement matériel toléré si fingerprint distance <= seuil (option V2), sinon nouvelle activation.
- Les plans supportés V1: `PERPETUAL`, `SUBSCRIPTION`.

## 7) Non-fonctionnel (aligné SRS)
- Disponibilité cible API: **99.9%**.
- Overhead lancement client: **< 10%**.
- Scalabilité: API stateless + index DB sur clés de recherche fréquentes.
- Journalisation d’audit obligatoire sur activation, validation, révocation.

## 8) Contrats techniques
- API détaillée: `api/openapi.yaml`
- Schéma SQL initial: `db/schema.sql`

## 9) Plan d’implémentation recommandé
1. Créer DB + migrations à partir de `db/schema.sql`.
2. Implémenter endpoints Admin (création licence, révocation).
3. Implémenter endpoints SDK (activation, check).
4. Ajouter JWT signing + rotation clé.
5. Ajouter métriques (latence check, taux refus, taux offline-grace).
6. Intégrer SDK minimal dans app pilote.

## 10) Critères d’acceptation V1
- Activation réussie pour une clé valide sur poste autorisé.
- Refus propre pour licence expirée/révoquée/invalide.
- Révocation effective en moins d’un cycle de validation.
- Fonctionnement hors-ligne pendant la fenêtre de grâce configurée.
- Traçabilité complète via table d’événements.
