from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.paths import DOTENV_PATH


class Config(BaseSettings):
    """Конфигурационные параметры, загружаемые из переменных окружения"""

    DB_USERNAME: str
    DB_PASSWORD: str
    DB_HOST: str
    DB_PORT: str
    DB_NAME: str

    @property
    def SQLALCHEMY_DATABASE_URL(self) -> str:  # noqa: N802
        return f"mysql+aiomysql://{self.DB_USERNAME}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @property
    def SQLALCHEMY_DATABASE_URL_SYNC(self) -> str:  # noqa: N802
        return f"mysql+pymysql://{self.DB_USERNAME}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    model_config = SettingsConfigDict(
        env_file=DOTENV_PATH, env_file_encoding="utf-8", env_ignore_empty=True, case_sensitive=True, extra="ignore"
    )


config = Config()  # pyright: ignore[reportCallIssue]
