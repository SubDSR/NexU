from __future__ import annotations
import logging
from pydantic import Field, AliasChoices, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


MIN_SECRET_KEY_LENGTH = 32
MIN_ADMIN_PASSWORD_LENGTH = 12
INSECURE_SECRET_KEYS = {
    "dev-insecure-secret-change-in-production",
    "cambia-esto-por-un-secreto-seguro-de-64-hex-chars",
    "changeme", "secret", "change-me",
}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    secret_key: str = "dev-insecure-secret-change-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    cors_origins: str = "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173,http://127.0.0.1:3000,http://localhost:8000,http://127.0.0.1:8000"

    api_host: str = "0.0.0.0"
    api_port: int = 8000
    # Producción por defecto: sin DEBUG=true, la app exige una SECRET_KEY propia y segura.
    debug: bool = False

    # Vacío = repositorios en memoria (datos mock, se pierden al reiniciar).
    # Ej.: postgresql://user:pass@localhost:5432/nexu
    database_url: str = ""
    # Siembra mock_data si la BD está vacía (útil en desarrollo).
    db_seed: bool = True

    storage_backend: str = "memory"

    # Cuenta de administrador (revisión de verificaciones). Se crea al arrancar si no existe.
    # Ambas vacías = no se crea ninguna. Nunca se promueve a un usuario ya registrado.
    admin_email: str = ""
    admin_password: str = ""

    # ── LLM (Groq, API compatible con OpenAI) ─────────────────────────────────
    # Dos API keys independientes para repartir el rate limit de Groq entre los
    # dos dominios de matching:
    #   • roommates: acepta LLM_API_KEY_ROOMMATES o, por compatibilidad, los
    #     nombres antiguos LLM_API_KEY / GROQ_API_KEY.
    #   • habitaciones (rooms): LLM_API_KEY_ROOMS / GROQ_API_KEY_ROOMS.
    # Vacío en un dominio = degradación a explicación por plantilla en ese
    # dominio. Si la key de habitaciones está vacía, cae a la de roommates para
    # no regresionar configuraciones con una sola key.
    llm_api_key_roommates: str = Field(
        default="",
        validation_alias=AliasChoices("LLM_API_KEY_ROOMMATES", "LLM_API_KEY", "GROQ_API_KEY"),
    )
    llm_api_key_rooms: str = Field(
        default="",
        validation_alias=AliasChoices("LLM_API_KEY_ROOMS", "GROQ_API_KEY_ROOMS"),
    )
    llm_base_url: str = "https://api.groq.com/openai/v1"
    llm_model: str = "llama-3.1-8b-instant"

    @model_validator(mode="after")
    def _validate_admin_account(self) -> "Settings":
        if bool(self.admin_email) != bool(self.admin_password):
            raise ValueError("ADMIN_EMAIL y ADMIN_PASSWORD deben definirse juntos (o ambos vacíos).")
        if self.admin_password and len(self.admin_password) < MIN_ADMIN_PASSWORD_LENGTH:
            raise ValueError(f"ADMIN_PASSWORD debe tener al menos {MIN_ADMIN_PASSWORD_LENGTH} caracteres.")
        return self

    @model_validator(mode="after")
    def _validate_secret_key(self) -> "Settings":
        """La clave firma los JWT: con una conocida, cualquiera puede forjar sesiones.

        Fuera de desarrollo (DEBUG=false) la app no arranca con una clave de ejemplo,
        vacía o corta. En desarrollo solo avisa.
        """
        problem = None
        if self.secret_key in INSECURE_SECRET_KEYS or not self.secret_key.strip():
            problem = "es un valor de ejemplo o está vacía"
        elif len(self.secret_key) < MIN_SECRET_KEY_LENGTH:
            problem = f"tiene menos de {MIN_SECRET_KEY_LENGTH} caracteres"
        if problem is None:
            return self
        if self.debug:
            logging.getLogger("nexu.config").warning(
                "SECRET_KEY insegura (%s). Se tolera solo porque DEBUG=true; no la uses en producción.", problem)
            return self
        raise ValueError(
            f"SECRET_KEY {problem}. Define una propia (mínimo {MIN_SECRET_KEY_LENGTH} caracteres), por ejemplo: "
            'python -c "import secrets; print(secrets.token_hex(32))" — o usa DEBUG=true solo en desarrollo local.'
        )

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",")]

    def llm_api_key_for(self, domain: str) -> str:
        """API key del LLM para el dominio dado ('room' | 'roommate').

        Habitaciones ('room') cae a la key de roommates si no define la suya.
        """
        if domain == "room":
            return self.llm_api_key_rooms or self.llm_api_key_roommates
        return self.llm_api_key_roommates

    def llm_enabled_for(self, domain: str) -> bool:
        return bool(self.llm_api_key_for(domain))


settings = Settings()
