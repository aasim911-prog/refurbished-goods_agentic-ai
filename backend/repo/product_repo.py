import aiosqlite
from typing import List, Optional
from fastapi import HTTPException
from models.product_model import Product
from constants import DB_NAME, PRODUCT_TABLE_NAME


class ProductRepo:
    def __init__(self, db_path: str = DB_NAME):
        self.db_path = db_path

    async def init_db(self):
        """Initialize table if not exists."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                f"""
                CREATE TABLE IF NOT EXISTS {PRODUCT_TABLE_NAME} (
                    product_id TEXT PRIMARY KEY,
                    name TEXT,
                    category TEXT,
                    brand TEXT,
                    model_number TEXT,
                    condition TEXT,
                    price TEXT,
                    original_price TEXT,
                    discount_percent TEXT,
                    warranty_period TEXT,
                    is_available TEXT
                )
            """
            )
            await db.commit()

    async def create_product(self, product: Product) -> Product:
        if isinstance(product, dict):
            product = Product(**product)
        async with aiosqlite.connect(self.db_path) as db:
            try:
                await db.execute(
                    f"""
                    INSERT INTO {PRODUCT_TABLE_NAME} (product_id, name, category, brand, model_number, condition, price, original_price, discount_percent, warranty_period, is_available)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                    (
                        product.product_id,
                        product.name,
                        product.category,
                        product.brand,
                        product.model_number,
                        product.condition,
                        product.price,
                        product.original_price,
                        product.discount_percent,
                        product.warranty_period,
                        product.is_available,
                    ),
                )
                await db.commit()
                return product
            except aiosqlite.IntegrityError:
                raise HTTPException(status_code=409, detail="Product already exists")

    async def get_all_products(self) -> List[Product]:
        """Ignore SQL query string; just return all Products."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(f"SELECT * FROM {PRODUCT_TABLE_NAME}")
            rows = await cursor.fetchall()
            products = [
                Product(
                    product_id=row[0],
                    name=row[1],
                    category=row[2],
                    brand=row[3],
                    model_number=row[4],
                    condition=row[5],
                    price=row[6],
                    original_price=row[7],
                    discount_percent=row[8],
                    warranty_period=row[9],
                    is_available=row[10],
                )
                for row in rows
            ]
            return products

    async def get_product_by_availability(self, is_available: str) -> List[Product]:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                f"""
                SELECT * FROM {PRODUCT_TABLE_NAME} WHERE is_available = ?
            """,
                (is_available,),
            )
            rows = await cursor.fetchall()
            if not rows:
                raise HTTPException(status_code=404, detail="Product not found")

            return [
                Product(
                    product_id=row[0],
                    name=row[1],
                    category=row[2],
                    brand=row[3],
                    model_number=row[4],
                    condition=row[5],
                    price=row[6],
                    original_price=row[7],
                    discount_percent=row[8],
                    warranty_period=row[9],
                    is_available=row[10],
                )
                for row in rows
            ]

    async def delete_product(self, product_id: str) -> bool:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                f"""
                DELETE FROM {PRODUCT_TABLE_NAME} WHERE product_id = ?
            """,
                (product_id,),
            )
            await db.commit()
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Product not found")
            return True

    async def update_product(self, product_id: str, product: Product) -> Product:
        if isinstance(product, dict):
            product = Product(**product)

        async with aiosqlite.connect(self.db_path) as db:
            try:
                cursor = await db.execute(
                    f"""
                    UPDATE {PRODUCT_TABLE_NAME}
                    SET name = ?,
                        category = ?,
                        brand = ?,
                        model_number = ?,
                        condition = ?,
                        price = ?,
                        original_price = ?,
                        discount_percent = ?,
                        warranty_period = ?,
                        is_available = ?
                    WHERE product_id = ?
                    """,
                    (
                        product.name,
                        product.category,
                        product.brand,
                        product.model_number,
                        product.condition,
                        product.price,
                        product.original_price,
                        product.discount_percent,
                        product.warranty_period,
                        product.is_available,
                        product_id,
                    ),
                )
                await db.commit()

                if cursor.rowcount == 0:
                    raise HTTPException(status_code=404, detail="Product not found")

                return product

            except Exception as e:
                raise HTTPException(
                    status_code=500, detail=f"Error updating product: {str(e)}"
                )
