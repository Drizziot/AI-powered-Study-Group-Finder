from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Course, UserCourse
from ..schemas import CourseCreate, CourseOut, EnrollInCourse
from ..deps import get_current_user

router = APIRouter()


@router.post("/", response_model=CourseOut)
def create_course(payload: CourseCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
	course = db.query(Course).filter(Course.course_id == payload.course_id).first()
	if course:
		course.name = payload.name
	else:
		course = Course(course_id=payload.course_id, name=payload.name)
		db.add(course)
	db.commit()
	return {"course_id": course.course_id, "name": course.name}


@router.get("/", response_model=list[CourseOut])
def list_courses(db: Session = Depends(get_db)):
	courses = db.query(Course).all()
	return [{"course_id": c.course_id, "name": c.name} for c in courses]


@router.post("/enroll")
def enroll(payload: EnrollInCourse, db: Session = Depends(get_db), user=Depends(get_current_user)):
	course = db.query(Course).filter(Course.course_id == payload.course_id).first()
	if not course:
		raise HTTPException(status_code=404, detail="Course not found")
	exists = db.query(UserCourse).filter(UserCourse.user_id == user.id, UserCourse.course_id == course.id).first()
	if exists:
		return {"status": "already_enrolled"}
	enrollment = UserCourse(user_id=user.id, course_id=course.id)
	db.add(enrollment)
	db.commit()
	return {"status": "enrolled"}


@router.get("/mine")
def my_courses(db: Session = Depends(get_db), user=Depends(get_current_user)):
	rows = db.query(UserCourse).filter(UserCourse.user_id == user.id).all()
	course_ids = [r.course_id for r in rows]
	courses = db.query(Course).filter(Course.id.in_(course_ids)).all() if course_ids else []
	return [{"course_id": c.course_id, "name": c.name} for c in courses]
