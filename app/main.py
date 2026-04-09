from fastapi import FastAPI

from app.api.admin import router as admin_router
from app.api.sdk import router as sdk_router
from app.core.config import settings
from app.db.session import Base, engine

# `app` est une variable qui contient l'instance principale FastAPI.
# FastAPI(...) appelle le constructeur de la classe `FastAPI`.
app = FastAPI(title=settings.app_name)


# Décorateur: enregistre la fonction pour l'événement "startup".
@app.on_event("startup")
def on_startup():
    # Crée toutes les tables ORM non existantes dans la base ciblée.
    Base.metadata.create_all(bind=engine)


# Décorateur: expose une route HTTP GET sur /health.
@app.get("/health")
def health():
    # Un dict Python est automatiquement sérialisé en JSON par FastAPI.
    return {"status": "ok", "service": settings.app_name}


# Monte (enregistre) les routes définies dans les sous-modules.
app.include_router(admin_router)
app.include_router(sdk_router)
