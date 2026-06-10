from functools import cached_property

from pydantic_settings import BaseSettings
import boto3

class Settings(BaseSettings):
    # DB_HOST: str
    # DB_USER: str
    # DB_PASSWORD: str
    # DB_NAME: str    
    ACCESS_TOKEN_SECRET_KEY: str
    REFRESH_TOKEN_SECRET_KEY: str
    ALGORITHM: str
    DB_URL: str

    R2_ACCOUNT_ID: str
    R2_ACCESS_KEY_ID: str
    R2_SECRET_ACCESS_KEY: str
    R2_BUCKET_NAME: str
    SECRET_KEY: str
    GROQ_API_TOKEN: str

    # @property
    # def DATABASE_URL(self) -> str:
    #     return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}/{self.DB_NAME}"

    @cached_property 
    def r2(self):
        return boto3.client(
            "s3",
            endpoint_url=f"https://{self.R2_ACCOUNT_ID}.r2.cloudflarestorage.com",
            aws_access_key_id=self.R2_ACCESS_KEY_ID,
            aws_secret_access_key=self.R2_SECRET_ACCESS_KEY,
            region_name="auto",
        )

    @property
    def DATABASE_URL(self) -> str:
        return self.DB_URL

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()