from sqlalchemy import func
from app import db


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)

    products = db.relationship(
        "Product",
        back_populates="category",
        lazy=True,
    )

    def __repr__(self) -> str:
        return f"<Category {self.id}: {self.name}>"


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    category_id = db.Column(
        db.Integer,
        db.ForeignKey("categories.id", name="fk_products_category_id_categories"),
        nullable=True,
    )
    category = db.relationship("Category", back_populates="products")

    def __repr__(self) -> str:
        return f"<Product {self.id}: {self.name} ({self.price})>"