from pydantic import BaseModel, ConfigDict
from datetime import datetime


class Product(BaseModel):
    model_config = ConfigDict(json_encoders={datetime: lambda dt: dt.isoformat()})
    product_id: str
    name: str
    category: str  # e.g. "Laptop", "Smartphone", "Appliance"
    brand: str  # e.g. "Apple", "Samsung"
    model_number: str  # or SKU
    condition: str  # e.g. "Like New", "Refurbished", "Used - Good"
    price: str
    original_price: str  # to show discount
    discount_percent: str  # (price / original_price * 100)
    warranty_period: str  # e.g. "6 months", "1 year"
    is_available: str  # "true" or "false"
