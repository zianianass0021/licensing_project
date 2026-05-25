from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings


# Classe de base ORM: tous les modèles SQLAlchemy hériteront d'elle.
class Base(DeclarativeBase):
    pass


# SQLite nécessite cet argument pour usage multi-thread côté API.
connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
# `engine` = objet connexion principal SQLAlchemy.
engine = create_engine(settings.database_url, future=True, connect_args=connect_args)
# Factory de sessions transactionnelles.
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


# Générateur utilisé par FastAPI avec Depends(get_db).
def get_db():
    db = SessionLocal()
    try:
        # `yield` fournit la session au endpoint appelant.
        yield db
    finally:
        # Fermeture garantie, même si une exception survient.
        db.close()
