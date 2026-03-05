from fastapi import Depends, APIRouter, Query, status
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from core.db import get_db
from core.tokens import get_current_auth_user
from models import AuthUser
from services import ProductService
from api.dependencies.services import get_product_service
from schemas import (
    ProductCreate,
    ProductUpdate,
    ProductReturn,
    ProductsReturn,
    ProductUpdateReturn,
    ProductImageUpdate,
    ProductImageUpdateReturn,
    ProductReviewCreate,
    ProductReviewReturn,
    ProductReviewUpdate,
    ProductReviewUpdateReturn,
)

router = APIRouter(prefix="/products", tags=["Product"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=ProductReturn)
async def create_product(
    data_obj: ProductCreate,
    current_user: AuthUser = Depends(get_current_auth_user),
    product_service: ProductService = Depends(get_product_service)
):
    return await product_service.create_product(data_obj, current_user)


@router.get("", response_model=list[ProductsReturn])
async def get_products_customer(
    search: str | None = Query(default="", max_length=20, description="Search products with name or category"),
    skip: int = Query(default=0),
    limit: int = Query(default=20),
    product_service: ProductService = Depends(get_product_service)
):
    return await product_service.get_products_customer(search, skip, limit)


@router.get("/me", response_model=list[ProductReturn])
async def get_products_vendor(
    search: str | None = Query(default="", max_length=20, description="Search products with name or category"),
    skip: int = Query(default=0),
    limit: int = Query(default=10),
    current_user: AuthUser = Depends(get_current_auth_user),
    product_service: ProductService = Depends(get_product_service)
):
    return await product_service.get_products_vendor(search, skip, limit, current_user.id)

@router.get("/price", response_model=list[ProductsReturn])
async def sort_product_by_price(
    skip: int = Query(default=0),
    limit: int = Query(default=20),
    product_service: ProductService = Depends(get_product_service)
):
    return await product_service.sort_product_by_price(skip, limit)


@router.get("/{id}", response_model=ProductReturn)
async def get_one_product(
    id: int,
    product_service: ProductService = Depends(get_product_service)
):
    return await product_service.get_one_product(id)


@router.put("/{id}", response_model=ProductUpdateReturn)
async def update_product(
    id: int,
    data_obj: ProductUpdate,
    current_user: AuthUser = Depends(get_current_auth_user),
    product_service: ProductService = Depends(get_product_service)
):
    return await product_service.update_product(id, data_obj, current_user.id)


@router.put("/image/{product_image_id}", response_model=ProductImageUpdateReturn)
async def update_product_image(
    product_image_id: int, 
    data_obj: ProductImageUpdate, 
    product_service: ProductService = Depends(get_product_service)
):
    return await product_service.update_product_image(product_image_id, data_obj)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    id: int,
    current_user: AuthUser = Depends(get_current_auth_user),
    product_service: ProductService = Depends(get_product_service)
):
    await product_service.delete_product(id, current_user.id)
    return None


@router.post("/add-review", status_code=status.HTTP_201_CREATED, response_model=ProductReviewReturn)
async def create_product_review(
    data_obj: ProductReviewCreate, 
    product_service: ProductService = Depends(get_product_service)
):
    return await product_service.create_product_review(data_obj)


@router.put("/edit-review/{review_id}", status_code=status.HTTP_201_CREATED, response_model=ProductReviewUpdateReturn)
async def update_product_review(
    review_id: int, 
    data_obj: ProductReviewUpdate, 
    product_service: ProductService = Depends(get_product_service)
):
    return await product_service.update_product_review(review_id, data_obj)
