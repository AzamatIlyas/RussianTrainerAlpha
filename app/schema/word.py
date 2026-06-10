from pydantic import BaseModel

class SWordRequest(BaseModel):

    russian: str
    kazakh: str
    level_id: int