from pydantic import BaseModel, Field
from typing import List, Optional

class PropertyDetails(BaseModel):
    address: str = Field(description="Full property address")
    price: Optional[str] = Field(description="Property price")
    bedrooms: Optional[str] = Field(description="Number of bedrooms")
    bathrooms: Optional[str] = Field(description="Number of bathrooms")
    square_feet: Optional[str] = Field(description="Square footage")
    property_type: Optional[str] = Field(description="Type of property")
    description: Optional[str] = Field(description="Property description")
    listing_url: Optional[str] = Field(description="Original listing URL")

class PropertyListing(BaseModel):
    properties: List[PropertyDetails] = Field(description="List of properties found")
    total_count: int = Field(description="Total number of properties found")
    source_website: str = Field(description="Website where properties were found")

class MarketAnalysis(BaseModel):
    market_condition: str = Field(description="Current market condition")
    price_trends: str = Field(description="Price trend analysis")
    neighborhood_insights: str = Field(description="Key neighborhood characteristics")
    investment_outlook: str = Field(description="Investment potential assessment")

class PropertyValuation(BaseModel):
    address: str = Field(description="Property address")
    value_assessment: str = Field(description="Fair price assessment")
    investment_potential: str = Field(description="Investment potential rating")
    recommendation: str = Field(description="Key recommendation")