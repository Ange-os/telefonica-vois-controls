from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql://coop:coop_demo@localhost:5432/cooperativa"
    jwt_secret: str = "cambia-este-secreto-en-produccion-demo-merlo"
    jwt_expire_hours: int = 8
    jwt_algorithm: str = "HS256"
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-flash"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    mercadopago_demo_url: str = "https://www.mercadopago.com.ar/"
    # Stub RAG (Cohere/Qdrant después) — no obligatorio
    rag_enabled: bool = False
    cohere_api_key: str = ""
    qdrant_url: str = ""
    qdrant_api_key: str = ""
    qdrant_collection: str = "coop_merlo_docs"
    upload_dir: str = "uploads"
    # Voz: el audio solo vive en memoria durante la transcripción (nunca se guarda)
    voz_enabled: bool = True
    voz_max_segundos: int = 45
    voz_max_segundos_dia: int = 7200
    voz_max_pedidos_minuto: int = 10
    # Memoria de chat del usuario logueado (ventana deslizante)
    chat_memoria_max: int = 20
    chat_memoria_dias: int = 30

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
