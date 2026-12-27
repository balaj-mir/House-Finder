from fastapi import FastAPI
from pydantic import BaseModel
from reader import analyze_listing
from schema import Result

app = FastAPI(title="House Listings API")


class ListingRequest(BaseModel):
    text: str


@app.get("/")
def home():
    return {"message": "House Listings API works"}


@app.post("/analyze", response_model=Result)
@app.post("/listings", response_model=Result)
def get_listings(request: ListingRequest):
    return analyze_listing(request.text)
