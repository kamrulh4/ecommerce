from typing import List, Union
from fastapi import Depends
from sqlalchemy import desc

import sqlalchemy
import sqlalchemy.orm

from core.db import get_db
from core.errors import MissingResources
import crud.base
from crud.base import CRUDBase
from models import Product, ProductCategory, ProductImage, ProductReview
from schemas import (
    ProductCreate,
    ProductUpdate,
    ProductCategoryCreate,
    ProductImageCreate,
    ProductReviewCreate,
    ProductReviewUpdate,
)

class CRUDProduct(CRUDBase[Product, ProductCreate, ProductUpdate]):

    def get_all_products_public(
        self, search: str | None, skip=0, limit=10
    ) -> List[Product]:
        """Return public products (search + pagination)."""
        query = self._db.query(self.model).filter(self.model.product_status == True)
        if search:
            query = query.join(ProductCategory).filter(
                (self.model.product_name.ilike(f"%{search}%")) |
                (ProductCategory.category_name.ilike(f"%{search}%"))
            )
        result = query.offset(skip).limit(limit).all()
        if not result:
            raise MissingResources("No products found")
        return result

    def get_products_for_vendor(
        self, vendor_id: int, search: str | None, skip=0, limit=10
    ) -> List[Product]:
        """Return vendor products (search + pagination)."""
        query = self._db.query(self.model).filter(self.model.vendor_id == vendor_id)
        if search:
            query = query.join(ProductCategory).filter(
                (self.model.product_name.ilike(f"%{search}%")) |
                (ProductCategory.category_name.ilike(f"%{search}%"))
            )
        result = query.offset(skip).limit(limit).all()
        if not result:
            raise MissingResources("No products found for vendor")
        return result

    def sort_product_by_price(self, skip: int = 0, limit: int = 20) -> List[Product]:
        """Return products ordered by price."""
        return (
            self._db.query(self.model)
            .order_by(self.model.price)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_active_products(self, id: int) -> Product:
        """Return a single active product by id or raise MissingResources."""
        product = (
            self._db.query(self.model)
            .filter(self.model.id == id, self.model.product_status == True)
            .first()
        )
        if not product:
            raise MissingResources("Product not found or inactive")
        return product

    def get_single_product_by_id(self, id: int):
        """Return single product with relations preloaded."""
        result = (
            self._db.query(self.model)
            .filter(self.model.id == id)
            .options(
                sqlalchemy.orm.joinedload(self.model.product_images),
                sqlalchemy.orm.joinedload(self.model.category)
            )
            .first()
        )
        if not result:
            raise MissingResources("Product not found")
        return result


class CRUDProductReview(
    CRUDBase[ProductReview, ProductReviewCreate, ProductReviewUpdate]
):
    pass


class CRUDProductImage(CRUDBase[ProductImage, ProductImageCreate, ProductImageCreate]):
    pass


class CRUDProductCategory(
    CRUDBase[ProductCategory, ProductCategoryCreate, ProductCategoryCreate]
):
    def get_by_category_name(self, category_name):
        query = (
            self._db.query(self.model)
            .filter(self.model.category_name == category_name)
            .first()
        )
        return query if query else None


crud_product_image = CRUDProductImage(db=get_db(), model=ProductImage)
crud_product_category = CRUDProductCategory(db=get_db(), model=ProductCategory)


def get_crud_product(db=Depends(get_db)) -> CRUDProduct:
    return CRUDProduct(db=db, model=Product)


def get_crud_product_image(db=Depends(get_db)) -> CRUDProductImage:
    return CRUDProductImage(db=db, model=ProductImage)


def get_crud_product_category(db=Depends(get_db)) -> CRUDProductCategory:
    return CRUDProductCategory(db=db, model=ProductCategory)


def get_crud_product_review(db=Depends(get_db)) -> CRUDProductReview:
    return CRUDProductReview(db=db, model=ProductReview)