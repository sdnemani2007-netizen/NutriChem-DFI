from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from typing import Optional, Dict, Any
from app.database.database import get_db
from app.database.models import User, UserProfile
from app.database.schemas import TokenResponse
from app.utils.helpers import hash_password, verify_password, create_access_token, decode_access_token

router = APIRouter(tags=["Authentication"])

def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """Helper dependency to extract the current user from Bearer JWT token."""
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token = authorization.split(" ")[1]
    payload = decode_access_token(token)
    if not payload:
        return None
    user_id = payload.get("user_id")
    if user_id:
        return db.query(User).filter(User.id == user_id).first()
    sub = payload.get("sub")
    if sub:
        return db.query(User).filter(
            or_(
                func.lower(User.username) == sub.lower(),
                func.lower(User.email) == sub.lower()
            )
        ).first()
    return None


@router.post("/api/auth/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(request: Dict[str, Any], db: Session = Depends(get_db)):
    """
    Registers a new first-time persistent user:
    - Username (3-30 chars, unique)
    - Password (min 6 chars, hashed via bcrypt)
    - Age (12-120)
    - Gender (Required)
    Generates JWT and logs in automatically.
    """
    raw_email = str(request.get("email") or "").strip()
    raw_name = str(request.get("name") or "").strip()
    raw_username = str(request.get("username") or "").strip()
    password = str(request.get("password") or "").strip()
    age_raw = request.get("age")
    gender = str(request.get("gender") or "").strip()

    # Determine username
    username = raw_username or raw_name or (raw_email.split("@")[0] if raw_email else "")
    username = username.strip()

    # 1. Validation
    if not username:
        raise HTTPException(status_code=400, detail="Username is required.")
    if len(username) < 3 or len(username) > 30:
        raise HTTPException(status_code=400, detail="Username must be between 3 and 30 characters.")
    if not password:
        raise HTTPException(status_code=400, detail="Password is required.")
    if len(password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters long.")
    if age_raw is None or str(age_raw).strip() == "":
        raise HTTPException(status_code=400, detail="Age is required.")
    try:
        age = int(age_raw)
        if age < 12 or age > 120:
            raise HTTPException(status_code=400, detail="Age must be between 12 and 120.")
    except (ValueError, TypeError):
        raise HTTPException(status_code=400, detail="Age must be a valid integer between 12 and 120.")
    if not gender:
        raise HTTPException(status_code=400, detail="Gender is required.")

    # 2. Check if username already exists (Case-Insensitive)
    email_val = raw_email.lower() if raw_email else f"{username.lower()}@nutrichem.local"
    existing_user = db.query(User).filter(
        or_(
            func.lower(User.username) == username.lower(),
            func.lower(User.email) == email_val
        )
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists. Please login instead."
        )

    # 3. Hash password using bcrypt and save User
    new_user = User(
        username=username,
        email=email_val,
        hashed_password=hash_password(password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # 4. Save profile (age, gender, display name)
    profile = UserProfile(
        user_id=new_user.id,
        full_name=raw_name or username,
        age=age,
        gender=gender
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)

    # 5. Generate JWT and return auto-login payload
    token = create_access_token({"sub": new_user.username, "user_id": new_user.id})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": new_user.id,
        "profile": {
            "username": new_user.username,
            "name": profile.full_name,
            "age": profile.age,
            "gender": profile.gender
        }
    }


@router.post("/api/auth/login", response_model=TokenResponse)
@router.post("/login", response_model=TokenResponse)
def login(request: Dict[str, Any], db: Session = Depends(get_db)):
    """
    Authenticates returning user via username and password.
    Returns JWT and existing profile so returning users NEVER re-enter age or gender.
    """
    username = str(request.get("username") or request.get("email") or request.get("name") or "").strip()
    password = str(request.get("password") or "").strip()
    age = request.get("age")
    gender = str(request.get("gender") or "").strip()

    # Legacy guest profile support if password is omitted but age & gender provided
    if not password and username and age is not None:
        guest_email = f"patient_{username.lower().replace(' ', '_')}@nutrichem.local"
        user = db.query(User).filter(
            or_(
                func.lower(User.username) == username.lower(),
                func.lower(User.email) == guest_email
            )
        ).first()
        if not user:
            user = User(
                username=username,
                email=guest_email,
                hashed_password=hash_password(f"guest_{username}")
            )
            db.add(user)
            db.commit()
            db.refresh(user)

        profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()
        if not profile:
            profile = UserProfile(
                user_id=user.id,
                full_name=username,
                age=int(age),
                gender=gender
            )
            db.add(profile)
        else:
            profile.age = int(age)
            profile.gender = gender
        db.commit()
        db.refresh(profile)

        token = create_access_token({"sub": user.username or username, "user_id": user.id})
        return {
            "access_token": token,
            "token_type": "bearer",
            "user_id": user.id,
            "profile": {
                "username": user.username or username,
                "name": profile.full_name,
                "age": profile.age,
                "gender": profile.gender
            }
        }

    # Standard credentials validation
    if not username:
        raise HTTPException(status_code=400, detail="Username is required.")
    if not password:
        raise HTTPException(status_code=400, detail="Password is required.")

    user = db.query(User).filter(
        or_(
            func.lower(User.username) == username.lower(),
            func.lower(User.email) == username.lower(),
            func.lower(User.email) == f"{username.lower()}@nutrichem.local"
        )
    ).first()

    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password."
        )

    profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()
    display_name = profile.full_name if (profile and profile.full_name) else (user.username or username)

    token = create_access_token({"sub": user.username or username, "user_id": user.id})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": user.id,
        "profile": {
            "username": user.username or username,
            "name": display_name,
            "age": profile.age if profile else None,
            "gender": profile.gender if profile else None
        }
    }


@router.get("/api/auth/me")
def get_me(
    current_user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Restores user session from Bearer JWT token on app load."""
    if not current_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired session token.")

    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    display_name = profile.full_name if (profile and profile.full_name) else (current_user.username or current_user.email.split("@")[0])

    return {
        "user_id": current_user.id,
        "username": current_user.username or current_user.email.split("@")[0],
        "profile": {
            "username": current_user.username or current_user.email.split("@")[0],
            "name": display_name,
            "age": profile.age if profile else None,
            "gender": profile.gender if profile else None,
            "conditions": profile.medical_conditions if profile else ""
        }
    }


@router.post("/api/auth/logout")
@router.post("/logout")
def logout():
    """Client-side token clearing acknowledgement."""
    return {"message": "Logged out successfully"}
