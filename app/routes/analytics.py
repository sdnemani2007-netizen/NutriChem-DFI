from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database.database import get_db
from app.database.models import InteractionHistory, User, UserProfile

router = APIRouter(prefix="/api/analytics", tags=["Analytics Dashboard"])

@router.get("/{user_id}")
def get_user_analytics(user_id: int, db: Session = Depends(get_db)):
    """
    Calculates summary statistics and interaction risk distributions 
    for a specific user's persistent analysis history.
    """
    # Total analyses count
    total_analyses = db.query(InteractionHistory).filter(InteractionHistory.user_id == user_id).count()
    
    if total_analyses == 0:
        return {
            "user_id": user_id,
            "total_analyses": 0,
            "unsafe_count": 0,
            "neutral_count": 0,
            "safe_count": 0,
            "category_distribution": {"unsafe": 0, "neutral": 0, "safe": 0},
            "frequently_analyzed_drugs": [],
            "frequently_analyzed_foods": []
        }

    # Category breakdown (normalize unsafe/negative, neutral, safe/positive)
    records = db.query(InteractionHistory.prediction_category).filter(
        InteractionHistory.user_id == user_id
    ).all()
    
    unsafe_count = 0
    neutral_count = 0
    safe_count = 0

    for (cat,) in records:
        c = (cat or "").lower()
        if c in ("unsafe", "negative", "critical"):
            unsafe_count += 1
        elif c in ("safe", "positive", "beneficial", "compatible"):
            safe_count += 1
        else:
            neutral_count += 1

    # Frequently analyzed drugs (Top 5)
    top_drugs = db.query(
        InteractionHistory.drug_name, 
        func.count(InteractionHistory.id).label("count")
    ).filter(
        InteractionHistory.user_id == user_id
    ).group_by(
        InteractionHistory.drug_name
    ).order_by(
        func.count(InteractionHistory.id).desc()
    ).limit(5).all()

    # Frequently analyzed foods (Top 5)
    top_foods = db.query(
        InteractionHistory.food_name, 
        func.count(InteractionHistory.id).label("count")
    ).filter(
        InteractionHistory.user_id == user_id
    ).group_by(
        InteractionHistory.food_name
    ).order_by(
        func.count(InteractionHistory.id).desc()
    ).limit(5).all()

    return {
        "user_id": user_id,
        "total_analyses": total_analyses,
        "unsafe_count": unsafe_count,
        "neutral_count": neutral_count,
        "safe_count": safe_count,
        "category_distribution": {
            "unsafe": unsafe_count,
            "neutral": neutral_count,
            "safe": safe_count
        },
        "frequently_analyzed_drugs": [{"drug": d, "count": c} for d, c in top_drugs],
        "frequently_analyzed_foods": [{"food": f, "count": c} for f, c in top_foods]
    }
