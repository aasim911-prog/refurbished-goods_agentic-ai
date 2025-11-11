from services.product_service import ProductService
from models.product_model import Product
from repo.product_repo import ProductRepo
from constants import DB_NAME

repo = ProductRepo(DB_NAME)
product_service = ProductService(repo)


async def fetch_all_products() -> dict:
    return await product_service.get_all_products()


async def fetch_products_by_availability(is_available: str) -> dict:
    return await product_service.get_product_by_availability(is_available)
