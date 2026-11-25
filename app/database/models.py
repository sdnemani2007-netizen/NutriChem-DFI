from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Index
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database.database import Base

def utc_now():
    return datetime.now(timezone.utc)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=True)
    email = Column(String, unique=True, index=True, nullable=True)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=utc_now)

    # Relationships
    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    history = relationship("InteractionHistory", back_populates="user", cascade="all, delete-orphan")
    cabinet_items = relationship("UserCabinet", back_populates="user", cascade="all, delete-orphan")


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    full_name = Column(String, nullable=True)
    age = Column(Integer, nullable=True)
    gender = Column(String, nullable=True)
    medical_conditions = Column(Text, nullable=True) # e.g., allergies, chronic conditions
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    # Relationship back to user
    user = relationship("User", back_populates="profile")


class InteractionHistory(Base):
    __tablename__ = "interaction_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    drug_name = Column(String, nullable=False, index=True)
    food_name = Column(String, nullable=False, index=True)
    prediction_category = Column(String, nullable=False)  # negative, neutral, positive / unsafe, neutral, safe
    score = Column(Float, nullable=True)                   # e.g., 95.0
    colour = Column(String, nullable=False)                # red, yellow, green / is-unsafe, is-neutral, is-safe
    explanation_summary = Column(Text, nullable=True)
    shap_data = Column(Text, nullable=True)                # stored as JSON string if needed
    created_at = Column(DateTime, default=utc_now, index=True)

    # Relationship back to user
    user = relationship("User", back_populates="history")

    __table_args__ = (
        Index("idx_history_user_created", "user_id", "created_at"),
    )


class UserCabinet(Base):
    __tablename__ = "user_cabinet"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    item_type = Column(String, nullable=False)             # 'drug' | 'food'
    item_name = Column(String, nullable=False)
    created_at = Column(DateTime, default=utc_now)

    user = relationship("User", back_populates="cabinet_items")

    __table_args__ = (
        Index("idx_cabinet_user_type", "user_id", "item_type"),
    )
