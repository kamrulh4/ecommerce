from arq import ArqRedis

from core.errors import InvalidRequest, MissingResources
from crud import (
    CRUDAuthUser,
    CRUDProduct,
    CRUDProductCategory,
    CRUDProductImage,
    CRUDProductReview,
)
from models import AuthUser, ProductCategory
from schemas import (
    ProductCreate,
    ProductImageUpdate,
    ProductReviewCreate,
    ProductReviewUpdate,
    ProductUpdate,
    ProductImageCreate,
)
from utils.generate_sku import generate_random_sku


class ProductService:

    def __init__(
        self,
        crud_auth_user: CRUDAuthUser,
        crud_product: CRUDProduct,
        crud_product_category: CRUDProductCategory,
        crud_product_image: CRUDProductImage,
        crud_product_review: CRUDProductReview,
        queue_connection: ArqRedis,
    ):
        self.crud_auth_user = crud_auth_user
        self.crud_product = crud_product
        self.crud_product_category = crud_product_category
        self.crud_product_image = crud_product_image
        self.crud_product_review = crud_product_review
        self.queue_connection = queue_connection
        
    async def create_product(
        self,
        data_obj: ProductCreate,
        current_user: AuthUser,
    ):
        """Create a product."""
        # Check if category exists or create new one
        category = self.crud_product_category.get_by_category_name(data_obj.category.value)
        if not category:
            category = await self.crud_product_category.create({"category_name": data_obj.category.value})
        
        # Generate SKU
        sku = generate_random_sku(prefix="PROD-")
        
        # Prepare product data
        product_data = data_obj.model_dump(exclude={"category", "product_images"})
        product_data["vendor_id"] = current_user.id # Assuming current_user is the vendor
        product_data["sku"] = sku
        product_data["product_category_id"] = category.id
        
        # Create product
        product = await self.crud_product.create(product_data)
        
        # Create product images
        if data_obj.product_images:
            for img_url in data_obj.product_images:
                await self.crud_product_image.create({
                    "product_id": product.id,
                    "product_image": str(img_url)
                })
        
        return self.crud_product.get_single_product_by_id(product.id)
    
    async def create_product_review(
        self,
        data_obj: ProductReviewCreate,
    ):
        """Create a product review."""
        product = self.crud_product.get(data_obj.product_id)
        if not product:
            raise MissingResources("Product not found")
        
        return await self.crud_product_review.create(data_obj)
    
    async def update_product(
        self,
        product_id: int,
        data_obj: ProductUpdate,
        vendor_id: int,
    ):
        """Update a product."""
        product = self.crud_product.get(product_id)
        if not product:
            raise MissingResources("Product not found")
        if product.vendor_id != vendor_id:
            raise InvalidRequest("You do not own this product")
        
        update_data = data_obj.model_dump(exclude_unset=True)
        if "category" in update_data:
            category_name = update_data.pop("category")
            category = self.crud_product_category.get_by_category_name(category_name if isinstance(category_name, str) else category_name.value)
            if not category:
                category = await self.crud_product_category.create({"category_name": category_name if isinstance(category_name, str) else category_name.value})
            update_data["product_category_id"] = category.id
            
        return await self.crud_product.update(product_id, update_data)
    
    async def delete_product(
        self,
        product_id: int,
        vendor_id: int,
    ):
        """Delete a product."""
        product = self.crud_product.get(product_id)
        if not product:
            raise MissingResources("Product not found")
        if product.vendor_id != vendor_id:
            raise InvalidRequest("You do not own this product")
        
        return await self.crud_product.delete(product_id)

    async def get_product_categories(self):
        """Return all product categories."""
        return self.crud_product_category._db.query(ProductCategory).all()

    async def get_products_customer(
        self,
        search: str,
        skip: int,
        limit: int,
    ):
        """Return public products (paged/search)."""
        return self.crud_product.get_all_products_public(search, skip, limit)

    async def get_products_vendor(
        self,
        search: str,
        skip: int,
        limit: int,
        vendor_id: int,
    ):
        """Return products for a vendor."""
        return self.crud_product.get_products_for_vendor(vendor_id, search, skip, limit)

    async def sort_product_by_price(
        self,
        skip: int,
        limit: int,
    ):
        """Return products sorted by price."""
        return self.crud_product.sort_product_by_price(skip, limit)

    async def get_one_product(
        self,
        product_id: int,
    ):
        """Return single active product by id."""
        return self.crud_product.get_single_product_by_id(product_id)
    
    async def update_product_image(
        self,
        product_image_id: int,
        data_obj: ProductImageUpdate,
    ):
        """Update a product image."""
        product_image = self.crud_product_image.get(product_image_id)
        if not product_image:
            raise MissingResources("Product image not found")
            
        return await self.crud_product_image.update(product_image_id, data_obj)


    async def update_product_review(
        self,
        review_id: int,
        data_obj: ProductReviewUpdate,
    ):
        """Update a product review."""
        review = self.crud_product_review.get(review_id)
        if not review:
            raise MissingResources("Review not found")
            
        return await self.crud_product_review.update(review_id, data_obj)
