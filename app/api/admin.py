import hashlib
import secrets
from datetime import timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.license import License, LicenseStatus
from app.schemas.license import CreateLicenseRequest, LicenseResponse, RevokeLicenseRequest

# Routeur FastAPI: toutes les routes ici commencent par /v1/admin/licenses.
router = APIRouter(prefix="/v1/admin/licenses", tags=["Admin"])


# Fonction utilitaire interne: hash SHA-256 d'une clé brute.
def _hash_license_key(raw_key: str) -> str:
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()


# Déclare l'endpoint POST /v1/admin/licenses.
@router.post("", response_model=LicenseResponse, status_code=status.HTTP_201_CREATED)
def create_license(payload: CreateLicenseRequest, db: Session = Depends(get_db)):
    # Règle métier: une SUBSCRIPTION doit avoir une date d'expiration.
    if payload.plan == "SUBSCRIPTION" and payload.expires_at is None:
        raise HTTPException(status_code=400, detail="expiresAt requis pour SUBSCRIPTION")

    # Variables temporaires remplies seulement si une clé unique est trouvée.
    raw_key = ""
    key_hash = ""
    # 5 tentatives max pour éviter collision (très improbable) sur hash unique.
    for _ in range(5):
        candidate = secrets.token_hex(16)
        candidate_hash = _hash_license_key(candidate)
        exists = db.query(License.id).filter(License.license_key_hash == candidate_hash).first()
        if not exists:
            raw_key = candidate
            key_hash = candidate_hash
            break

    # Sécurité: si aucune clé valide n'a été générée, on échoue explicitement.
    if not raw_key:
        raise HTTPException(status_code=500, detail="Impossible de générer une clé unique")

    # Construction de l'objet ORM avant insertion en base.
    entity = License(
        product_id=payload.product_id,
        customer_id=payload.customer_id,
        license_key_hash=key_hash,
        plan=payload.plan,
        status=LicenseStatus.ACTIVE,
        max_activations=payload.max_activations,
        starts_at=payload.starts_at.astimezone(timezone.utc).replace(tzinfo=None),
        expires_at=payload.expires_at.astimezone(timezone.utc).replace(tzinfo=None) if payload.expires_at else None,
        grace_period_hours=payload.grace_period_hours,
    )
    # Cycle SQLAlchemy standard: add -> commit -> refresh.
    db.add(entity)
    db.commit()
    db.refresh(entity)
    # Réponse API: renvoie la clé brute une seule fois (à la création).
    return {
        "id": entity.id,
        "status": entity.status.value if hasattr(entity.status, "value") else str(entity.status),
        "plan": entity.plan,
        "maxActivations": entity.max_activations,
        "startsAt": entity.starts_at,
        "expiresAt": entity.expires_at,
        "issuedLicenseKey": raw_key,
    }


# Déclare l'endpoint POST /v1/admin/licenses/{license_id}/revoke.
@router.post("/{license_id}/revoke", response_model=LicenseResponse)
def revoke_license(license_id: str, payload: RevokeLicenseRequest | None = None, db: Session = Depends(get_db)):
    # Recherche de la licence cible.
    entity = db.query(License).filter(License.id == license_id).first()
    if not entity:
        raise HTTPException(status_code=404, detail="Licence introuvable")

    # Révocation logique: on change le statut.
    entity.status = LicenseStatus.REVOKED
    db.add(entity)
    db.commit()
    db.refresh(entity)
    return {
        "id": entity.id,
        "status": entity.status.value if hasattr(entity.status, "value") else str(entity.status),
        "plan": entity.plan,
        "maxActivations": entity.max_activations,
        "startsAt": entity.starts_at,
        "expiresAt": entity.expires_at,
        "issuedLicenseKey": None,
    }
