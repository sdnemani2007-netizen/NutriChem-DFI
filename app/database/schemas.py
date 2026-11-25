from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# --- User Schemas ---
class UserRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=30)
    password: str = Field(..., min_length=6)
    age: int = Field(..., ge=12, le=120)
    gender: str = Field(..., min_length=1)

class UserCreate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    password: str
    name: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None

class UserLogin(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None
    password: str = Field(..., min_length=1)

class GuestLoginRequest(BaseModel):
    name: str = Field(..., min_length=1)
    age: int = Field(..., ge=1, le=125)
    gender: str = Field(..., min_length=1)

class UserProfileOut(BaseModel):
    full_name: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    medical_conditions: Optional[str] = None

    class Config:
        from_attributes = True

class UserResponse(BaseModel):
    id: int
    username: Optional[str] = None
    email: Optional[str] = None
    profile: Optional[UserProfileOut] = None
    created_at: datetime

    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    profile: Dict[str, Any]

# --- Profile Schemas ---
class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    medical_conditions: Optional[str] = None

# --- Prediction Request Schema ---
class PredictionRequest(BaseModel):
    drug_name: str
    food_name: str
    input_features: Optional[List[float]] = None

# --- History Schemas ---
class HistoryCreate(BaseModel):
    user_id: Optional[int] = None
    drug_name: str
    food_name: str
    prediction_category: str
    score: Optional[float] = None
    colour: Optional[str] = "yellow"
    explanation_summary: Optional[str] = None
    shap_data: Optional[str] = None

class HistoryItemResponse(BaseModel):
    id: int
    user_id: int
    drug_name: str
    food_name: str
    prediction_category: str
    score: Optional[float] = None
    colour: str
    explanation_summary: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

# --- Cabinet Schemas ---
class CabinetItemAdd(BaseModel):
    user_id: int
    item_type: str  # 'drug' | 'food'
    item_name: str

class CabinetItemRemove(BaseModel):
    user_id: int
    item_type: str
    item_name: str
