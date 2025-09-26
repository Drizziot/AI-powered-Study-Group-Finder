from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..db import get_db
from ..deps import get_current_user
from ..matching import run_matching_for_user

router = APIRouter()


@router.post("/run")
def run(db: Session = Depends(get_db), user=Depends(get_current_user)):
	return run_matching_for_user(db, user)
