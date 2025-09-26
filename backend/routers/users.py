from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from ..db import get_db, engine, Base
from ..models import User
from ..schemas import UserCreate, UserOut
from ..security import get_password_hash
from ..deps import get_current_user

router = APIRouter()

# Ensure tables exist when users router is imported
Base.metadata.create_all(bind=engine)


@router.post("/", response_model=UserOut)
def create_user(payload: UserCreate, db: Session = Depends(get_db)):
	try:
		existing = db.query(User).filter(User.email == payload.email).first()
		if existing:
			raise HTTPException(status_code=400, detail="Email already registered")
		
		# Validate password strength
		if len(payload.password) < 6:
			raise HTTPException(status_code=400, detail="Password must be at least 6 characters long")
		
		user = User(
			email=payload.email,
			name=payload.name,
			password_hash=get_password_hash(payload.password),
		)
		db.add(user)
		db.commit()
		db.refresh(user)
		return user
	except IntegrityError:
		db.rollback()
		raise HTTPException(status_code=400, detail="Email already registered")
	except Exception as e:
		db.rollback()
		raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/me", response_model=UserOut)
def get_current_user_info(user: User = Depends(get_current_user)):
	return user
