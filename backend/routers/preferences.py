from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Preference
from ..schemas import PreferenceIn
from ..deps import get_current_user

router = APIRouter()


@router.post("/")
def save_preferences(payload: PreferenceIn, db: Session = Depends(get_db), user=Depends(get_current_user)):
	if payload.name is not None:
		user.name = payload.name
	if payload.major is not None:
		user.major = payload.major
	if payload.year is not None:
		user.year = payload.year

	pref = db.query(Preference).filter(Preference.user_id == user.id).first()
	if not pref:
		pref = Preference(user_id=user.id)
		db.add(pref)
	if payload.learning_style is not None:
		pref.learning_style = payload.learning_style
	if payload.availability is not None:
		pref.availability = payload.availability

	db.commit()
	return {"status": "ok"}


@router.get("/")
def get_preferences(db: Session = Depends(get_db), user=Depends(get_current_user)):
	pref = db.query(Preference).filter(Preference.user_id == user.id).first()
	return {
		"name": user.name,
		"major": user.major,
		"year": user.year,
		"learning_style": pref.learning_style if pref else None,
		"availability": pref.availability if pref else None
	}