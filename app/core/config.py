from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    neo4j_uri: str
    neo4j_user: str
    neo4j_password: str
    neo4j_database: str
    input_folder_path: str

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()
