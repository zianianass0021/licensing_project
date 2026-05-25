# Ré-export des schémas pour simplifier les imports depuis `app.schemas`.
from app.schemas.license import (
    ActivationRequest,
    ActivationResponse,
    CreateLicenseRequest,
    LicenseResponse,
    RevokeLicenseRequest,
    ValidationCheckRequest,
    ValidationCheckResponse,
)

# `__all__` expose la surface publique du module.
__all__ = [
    "CreateLicenseRequest",
    "LicenseResponse",
    "RevokeLicenseRequest",
    "ActivationRequest",
    "ActivationResponse",
    "ValidationCheckRequest",
    "ValidationCheckResponse",
]
