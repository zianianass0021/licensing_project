# Ré-export pratique: permet d'importer depuis `app.models` directement.
from app.models.license import License, MachineActivation

# `__all__` définit les symboles publics du module.
__all__ = ["License", "MachineActivation"]
