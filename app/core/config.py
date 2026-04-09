from pydantic_settings import BaseSettings, SettingsConfigDict


# `Settings` hérite de BaseSettings:
# - lit les variables d'environnement
# - applique des types Python automatiquement
class Settings(BaseSettings):
    # `model_config` est un attribut de classe lu par Pydantic v2.
    # Ici, on charge aussi un fichier `.env` local.
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Syntaxe `nom: type = valeur` => champ typé avec valeur par défaut.
    app_name: str = "Licensing API"
    env: str = "dev"
    database_url: str = "sqlite:///./licensing.db"
    jwt_secret: str = "change-me-in-prod"
    jwt_algorithm: str = "HS256"
    access_token_ttl_minutes: int = 15


# Instance unique importée partout dans le projet.
settings = Settings()
