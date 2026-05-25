import hashlib
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.security import create_validation_token, utcnow
from app.db.session import get_db
from app.models.license import ActivationStatus, License, LicenseStatus, MachineActivation
from app.schemas.license import (
    ActivationRequest,
    ActivationResponse,
    ValidationCheckRequest,
    ValidationCheckResponse,
)

# Routeur destiné aux appels de l'application cliente (SDK).
router = APIRouter(prefix="/v1/sdk", tags=["SDK"])


# Hash générique pour ne jamais comparer/stocker des secrets en clair.
def _hash_value(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


# Recherche une licence à partir de la clé brute transmise par le client.
def _license_by_key(db: Session, license_key: str) -> License | None:
    return db.query(License).filter(License.license_key_hash == _hash_value(license_key)).first()


# Endpoint d'activation initiale d'une machine.
@router.post("/activations", response_model=ActivationResponse)
def activate_license(payload: ActivationRequest, db: Session = Depends(get_db)):
    entity = _license_by_key(db, payload.license_key)
    if not entity:
        raise HTTPException(status_code=403, detail="LICENSE_NOT_FOUND")
    if entity.status == LicenseStatus.REVOKED:
        raise HTTPException(status_code=403, detail="LICENSE_REVOKED")
    if entity.expires_at and utcnow().replace(tzinfo=None) > entity.expires_at:
        raise HTTPException(status_code=403, detail="LICENSE_EXPIRED")

    # On hash la fingerprint machine avant comparaison/persistance.
    fingerprint_hash = _hash_value(payload.machine_fingerprint)
    activation = (
        db.query(MachineActivation)
        .filter(MachineActivation.license_id == entity.id, MachineActivation.machine_fingerprint_hash == fingerprint_hash)
        .first()
    )

    # Nombre d'activations actives existantes pour contrôler le quota.
    active_count = (
        db.query(MachineActivation)
        .filter(MachineActivation.license_id == entity.id, MachineActivation.status == ActivationStatus.ACTIVE)
        .count()
    )

    if not activation and active_count >= entity.max_activations:
        raise HTTPException(status_code=403, detail="ACTIVATION_LIMIT_REACHED")

    # Timestamp de référence unique pour cette requête.
    now = utcnow().replace(tzinfo=None)

    # Si machine inconnue: création. Sinon: mise à jour de l'activation existante.
    if not activation:
        activation = MachineActivation(
            license_id=entity.id,
            machine_fingerprint_hash=fingerprint_hash,
            machine_label=payload.machine_label,
            status=ActivationStatus.ACTIVE,
            app_version=payload.app_version,
            os_name=payload.os_name,
            last_validated_at=now,
        )
    else:
        activation.status = ActivationStatus.ACTIVE
        activation.machine_label = payload.machine_label
        activation.app_version = payload.app_version
        activation.os_name = payload.os_name
        activation.last_validated_at = now

    # Token provisoire (avant refresh) puis token final avec vrai activation_id.
    token = create_validation_token(subject=entity.id, extra={"activation_id": activation.id if activation.id else "pending"})
    next_check = now + timedelta(minutes=15)
    grace_until = now + timedelta(hours=entity.grace_period_hours)

    # Persistance SQLAlchemy.
    db.add(activation)
    db.commit()
    db.refresh(activation)

    token = create_validation_token(subject=entity.id, extra={"activation_id": activation.id})

    return ActivationResponse(
        licenseId=entity.id,
        activationId=activation.id,
        status="ACTIVE",
        validationToken=token,
        nextCheckAt=next_check,
        graceUntil=grace_until,
    )


# Endpoint de vérification périodique (heartbeat de licence).
@router.post("/validations/check", response_model=ValidationCheckResponse)
def check_validation(payload: ValidationCheckRequest, db: Session = Depends(get_db)):
    now = utcnow().replace(tzinfo=None)
    entity = _license_by_key(db, payload.license_key)
    if not entity:
        return ValidationCheckResponse(isValid=False, reasonCode="LICENSE_NOT_FOUND", checkedAt=now)

    if entity.status == LicenseStatus.REVOKED:
        return ValidationCheckResponse(isValid=False, reasonCode="LICENSE_REVOKED", checkedAt=now)

    if entity.expires_at and now > entity.expires_at:
        return ValidationCheckResponse(isValid=False, reasonCode="LICENSE_EXPIRED", checkedAt=now)

    # Vérifie qu'une activation active existe pour cette machine.
    fingerprint_hash = _hash_value(payload.machine_fingerprint)
    activation = (
        db.query(MachineActivation)
        .filter(
            MachineActivation.license_id == entity.id,
            MachineActivation.machine_fingerprint_hash == fingerprint_hash,
            MachineActivation.status == ActivationStatus.ACTIVE,
        )
        .first()
    )

    if not activation:
        return ValidationCheckResponse(isValid=False, reasonCode="MACHINE_MISMATCH", checkedAt=now)

    # Met à jour la date du dernier contrôle réussi.
    activation.last_validated_at = now
    db.add(activation)
    db.commit()

    next_check = now + timedelta(minutes=15)
    grace_until = now + timedelta(hours=entity.grace_period_hours)

    return ValidationCheckResponse(
        isValid=True,
        reasonCode="OK",
        checkedAt=now,
        nextCheckAt=next_check,
        graceUntil=grace_until,
    )
