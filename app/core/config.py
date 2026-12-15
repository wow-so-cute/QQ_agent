from pathlib import Path

from pydantic import Field, PostgresDsn, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict

APP_ROOT = Path(__file__).resolve().parents[2]

class EnvSettings(BaseSettings):
    """公共settings，配置.env文件位置"""
    model_config = SettingsConfigDict(
        env_file=APP_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore"  #settings中未定义的字段被忽略
    )

class AppSettings(EnvSettings):
    """应用settings"""
    name: str = Field(alias="APP_NAME")
    host: str = Field(alias="APP_HOST")
    port: int = Field(alias="APP_PORT")
    debug: bool = Field(alias="APP_DEBUG")
    log_level: str = Field(alias="APP_LOG_LEVEL")


class LLMSettings(EnvSettings):
    """LLM settings"""
    api_key: str = Field(alias="DEEPSEEK_API_KEY")
    chat_model: str = Field(alias="CHAT_MODEL")

class QQSettings(EnvSettings):
    """QQ settings"""
    appid: str = Field(alias="APPID")
    clientsecret: str = Field(alias="CLIENTSECRET")
    wss: str = Field(alias="WSS")
    access_token_url: str = Field(alias="ACCESS_TOKEN_URL")

class DBSettings(EnvSettings):
    """数据库 settings"""
    host: str = Field(alias="DB_HOST")
    port: int = Field(alias="DB_PORT")
    name: str = Field(alias="DB_NAME")
    user: str = Field(alias="DB_USER")
    password: str = Field(alias="DB_PASSWORD")

    @computed_field  # 属性自动计算得来
    @property
    def checkpoint_url(self) -> str:
            return PostgresDsn.build(
                scheme="postgresql",
                host=self.host,
                port=self.port,
                username=self.user,
                password=self.password,
                path=self.name,
            ).encoded_string()

class ToolsSettings(EnvSettings):
    tavily_api_key: str = Field(alias="TAVILY_API_KEY")


class Settings(BaseSettings):
    app: AppSettings = Field(default_factory=AppSettings)
    llm: LLMSettings = Field(default_factory=LLMSettings)
    qq: QQSettings = Field(default_factory=QQSettings)
    db: DBSettings = Field(default_factory=DBSettings)
    tools: ToolsSettings = Field(default_factory=ToolsSettings)


settings = Settings()
