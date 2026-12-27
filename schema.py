from typing import Literal
from pydantic import BaseModel


class HouseListing(BaseModel):
    title: str
    property_type: Literal["house", "apartment", "townhouse", "villa"]
    neighborhood: str
    price_usd: int
    bedrooms: int
    bathrooms: float
    area_sqft: int
    move_in_ready: bool
    highlights: list[str]
    description: str


class Result(BaseModel):
    search_summary: str
    listings: list[HouseListing]
