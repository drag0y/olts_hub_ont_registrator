from pydantic import HttpUrl, SecretStr, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    SELF_TOKEN: SecretStr = Field(min_length=16)

    EPON_TAG: str
    GPON_TAG: str

    NB_TOKEN: SecretStr = Field(min_length=16)
    NB_URL: HttpUrl

    SNMP_R: str
    SNMP_W: str

    HOST: str
    PORT: int

    DEBUG: bool

    MAX_WORKERS: int = Field(ge=1, le=20)

    LOGFILE: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()