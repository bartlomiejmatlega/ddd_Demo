from pydantic import BaseModel

class GetProductsQuery(BaseModel):
    limit: int = 10
    offset: int = 0