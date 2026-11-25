from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List, Any
from app.database.database import get_db
from app.database.models import InteractionHistory, User, UserProfile
from app.utils.helpers import hash_password

router = APIRouter(prefix="/api/history", tags=["Interaction History"])

class HistoryCreate(BaseModel):
    user_id: Optional[int] = None
    drug_name: str
    food_name: str
    prediction_category: str  # unsafe, neutral, safe / negative, neutral, positive
    score: Optional[float] = None
    colour: Optional[str] = "yellow"  # red, yellow, green
    explanation_summary: Optional[str] = None
    shap_data: Optional[str] = None

@router.post("/save", status_code=status.HTTP_201_CREATED)
def save_interaction_history(data: HistoryCreate, db: Session = Depends(get_db)):
    """Saves a completed interaction analysis against a user's persistent record."""
    user_id = data.user_id

    # Fallback auto-provision for guest user if user_id is missing or invalid
    if not user_id:
        guest = db.query(User).filter(User.email == "guest@nutrichem.local").first()
        if not guest:
            guest = User(email="guest@nutrichem.local", hashed_password=hash_password("guest1234"))
            db.add(guest)
            db.commit()
            db.refresh(guest)
            db.add(UserProfile(user_id=guest.id, full_name="Guest Patient", age=42, gender="Other"))
            db.commit()
        user_id = guest.id
    else:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            # Auto-create profile for this ID to ensure zero data loss
            user = User(email=f"patient_{user_id}@nutrichem.local", hashed_password=hash_password(f"pass_{user_id}"))
            db.add(user)
            db.commit()
            db.refresh(user)
            user_id = user.id

    # Normalize category
    cat = (data.prediction_category or "neutral").lower()
    if cat == "negative":
        cat = "unsafe"
    elif cat == "positive":
        cat = "safe"

    # Normalize colour
    col = (data.colour or "yellow").lower()
    if cat == "unsafe":
        col = "red"
    elif cat == "safe":
        col = "green"

    new_record = InteractionHistory(
        user_id=user_id,
        drug_name=data.drug_name.strip(),
        food_name=data.food_name.strip(),
        prediction_category=cat,
        score=data.score if data.score is not None else 95.0,
        colour=col,
        explanation_summary=data.explanation_summary,
        shap_data=data.shap_data
    )
    
    db.add(new_record)
    db.commit()
    db.refresh(new_record)
    
    return {
        "message": "Analysis saved to history successfully!",
        "history_id": new_record.id,
        "user_id": user_id
    }

@router.get("/{user_id}")
def get_user_history(user_id: int, db: Session = Depends(get_db)):
    """Retrieves all past interaction analyses belonging to a specific user ID."""
    records = db.query(InteractionHistory).filter(
        InteractionHistory.user_id == user_id
    ).order_by(InteractionHistory.created_at.desc()).limit(50).all()
    
    formatted = []
    for r in records:
        formatted.append({
            "id": r.id,
            "drug": r.drug_name,
            "food": r.food_name,
            "risk": r.prediction_category,
            "verdict": r.explanation_summary or r.prediction_category.upper(),
            "score": r.score,
            "colour": r.colour,
            "created_at": r.created_at.isoformat() if r.created_at else None
        })

    return {
        "user_id": user_id,
        "total_records": len(formatted),
        "history": formatted
    }
