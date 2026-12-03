from pydantic import field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite:///./dev.db"
    secret_key: str = "change-me-in-production"
    access_token_expire_minutes: int = 60
    cors_origins: str = "http://localhost:3000"  # явный список origin через запятую
    redis_url: str = "redis://localhost:6379/0"
    rate_limit_login: str = "5/minute"
    rate_limit_storage: str = "memory://"
    admin_email: str = ""
    admin_password: str = ""

    @field_validator("database_url")
    @classmethod
    def fix_driver(cls, v: str) -> str:
        # Railway отдаёт postgresql:// или postgres://
        for prefix in ("postgres://", "postgresql://"):
            if v.startswith(prefix):
                return "postgresql+psycopg2://" + v[len(prefix):]
        return v

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
