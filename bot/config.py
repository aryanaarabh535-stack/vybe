from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    bot_token: str
    mongo_uri: str = "mongodb://localhost:27017"
    mongo_db: str = "osint_bot"

    admin_ids: str = ""

    icmr_base_url: str = "https://icmr-hitek.onrender.com"
    icmr_timeout: float = 20.0
    icmr_limit: int = 10

    truecaller_installation_id: str = ""
    enable_truecaller_fallback: bool = True

    default_credits: int = -1          # -1 = unlimited
    lookup_cost: int = 1

    throttle_rate: float = 1.0
    environment: str = "production"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def admin_id_list(self) -> list[int]:
        return [int(x) for x in self.admin_ids.split(",") if x.strip().isdigit()]

    def is_admin(self, user_id: int) -> bool:
        return user_id in self.admin_id_list


@lru_cache
def get_settings() -> Settings:
    return Settings()
