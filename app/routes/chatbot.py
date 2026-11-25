from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from app.services.chatbot_service import chatbot_service

router = APIRouter(prefix="/api/chatbot", tags=["AI Personal Assistant"])

class ChatInput(BaseModel):
    message: str
    user_id: Optional[int] = 1
    patient_profile: Optional[Dict[str, Any]] = None
    recent_interaction: Optional[Dict[str, Any]] = None
    conversation_history: Optional[List[Dict[str, Any]]] = None

@router.post("/ask")
def ask_ai_pharmacist(data: ChatInput):
    """
    Communicates with the AI personal assistant to get grounded, explainable answers 
    regarding drug-food interactions, pharmacokinetic mechanisms, and chronotherapy timing.
    """
    try:
        response = chatbot_service.get_response(
            user_message=data.message,
            user_id=data.user_id,
            profile=data.patient_profile,
            recent_interaction=data.recent_interaction,
            conversation_history=data.conversation_history
        )
        return response
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chatbot error: {str(e)}"
        )
