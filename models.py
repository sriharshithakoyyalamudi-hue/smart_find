from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from flask_login import UserMixin

# Create database object
db = SQLAlchemy()


# ==================================
# 1. USERS TABLE
# ==================================


class User(UserMixin, db.Model):

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    role = db.Column(
        db.String(20),
        default="user",
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    # Relationships
    items = db.relationship(
        "Item",
        backref="reporter",
        lazy=True
    )

    claims = db.relationship(
        "Claim",
        backref="claimant",
        lazy=True
    )


# ==================================
# 2. ITEMS TABLE
# ==================================

class Item(db.Model):

    __tablename__ = "items"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    item_name = db.Column(
        db.String(100),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=False
    )

    category = db.Column(
        db.String(50)
    )

    item_type = db.Column(
        db.String(20),
        nullable=False
    )

    location = db.Column(
        db.String(200),
        nullable=False
    )

    item_date = db.Column(
        db.Date,
        nullable=False
    )

    image_filename = db.Column(
        db.String(255)
    )

    status = db.Column(
        db.String(30),
        default="pending"
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    claims = db.relationship(
        "Claim",
        backref="item",
        lazy=True
    )


# ==================================
# 3. CLAIMS TABLE
# ==================================

class Claim(db.Model):

    __tablename__ = "claims"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    item_id = db.Column(
        db.Integer,
        db.ForeignKey("items.id"),
        nullable=False
    )

    message = db.Column(db.Text)

    status = db.Column(
        db.String(30),
        default="pending"
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


# ==================================
# 4. NOTIFICATIONS TABLE
# ==================================

class Notification(db.Model):

    __tablename__ = "notifications"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    message = db.Column(
        db.String(255),
        nullable=False
    )

    is_read = db.Column(
        db.Boolean,
        default=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )
    # ==================================
# 5. ITEM HANDOVER TABLE
# ==================================

class ItemHandover(db.Model):

    __tablename__ = "item_handover"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    lost_item_id = db.Column(
        db.Integer,
        db.ForeignKey("items.id"),
        nullable=False
    )

    found_item_id = db.Column(
        db.Integer,
        db.ForeignKey("items.id"),
        nullable=False
    )

    finder_phone = db.Column(
        db.String(20)
    )

    latitude = db.Column(
        db.Float,
        nullable=True
    )

    longitude = db.Column(
        db.Float,
        nullable=True
    )

    meeting_location = db.Column(
        db.String(255),
        nullable=True
    )

    location_shared = db.Column(
        db.Boolean,
        default=False
    )

    status = db.Column(
        db.String(30),
        default="Pending"
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    __table_args__ = (
        db.UniqueConstraint(
            "lost_item_id",
            "found_item_id",
            name="unique_item_handover"
        ),
    )