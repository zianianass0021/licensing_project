from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


# BaseModel = validation/serialization automatique des données JSON.
class CreateLicenseRequest(BaseModel):
    # populate_by_name=True: accepte soit le nom Python, soit l'alias JSON.
    model_config = ConfigDict(populate_by_name=True)

    # `Annotated[type, Field(...)]` associe type + métadonnées de validation/alias.
    product_id: Annotated[str, Field(alias="productId")]
    customer_id: Annotated[str, Field(alias="customerId")]
    plan: str
    starts_at: Annotated[datetime, Field(alias="startsAt")]
    expires_at: Annotated[datetime | None, Field(alias="expiresAt")] = None
    max_activations: Annotated[int, Field(alias="maxActivations", ge=1, le=100)]
    grace_period_hours: Annotated[int, Field(alias="gracePeriodHours", ge=0, le=720)] = 72


class LicenseResponse(BaseModel):
    # from_attributes=True permet de sérialiser à partir d'objets ORM.
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: str
    status: str
    plan: str
    max_activations: Annotated[int, Field(alias="maxActivations")]
    starts_at: Annotated[datetime, Field(alias="startsAt")]
    expires_at: Annotated[datetime | None, Field(alias="expiresAt")] = None
    issued_license_key: Annotated[str | None, Field(alias="issuedLicenseKey")] = None


class RevokeLicenseRequest(BaseModel):
    reason: str | None = None


class ActivationRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    license_key: Annotated[str, Field(alias="licenseKey", min_length=16)]
    machine_fingerprint: Annotated[str, Field(alias="machineFingerprint", min_length=16)]
    machine_label: Annotated[str | None, Field(alias="machineLabel")] = None
    app_version: Annotated[str, Field(alias="appVersion")]
    os_name: Annotated[str | None, Field(alias="osName")] = None


class ActivationResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    license_id: Annotated[str, Field(alias="licenseId")]
    activation_id: Annotated[str, Field(alias="activationId")]
    status: str
    validation_token: Annotated[str, Field(alias="validationToken")]
    next_check_at: Annotated[datetime, Field(alias="nextCheckAt")]
    grace_until: Annotated[datetime, Field(alias="graceUntil")]


class ValidationCheckRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    license_key: Annotated[str, Field(alias="licenseKey")]
    machine_fingerprint: Annotated[str, Field(alias="machineFingerprint")]
    validation_token: Annotated[str | None, Field(alias="validationToken")] = None


class ValidationCheckResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    is_valid: Annotated[bool, Field(alias="isValid")]
    reason_code: Annotated[str, Field(alias="reasonCode")]
    checked_at: Annotated[datetime, Field(alias="checkedAt")]
    next_check_at: Annotated[datetime | None, Field(alias="nextCheckAt")] = None
    grace_until: Annotated[datetime | None, Field(alias="graceUntil")] = None
