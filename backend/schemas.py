from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Any


class UserCreate(BaseModel):
	email: EmailStr
	password: str
	name: Optional[str] = None


class UserOut(BaseModel):
	id: int
	email: EmailStr
	name: Optional[str] = None
	major: Optional[str] = None
	year: Optional[str] = None
	class Config:
		from_attributes = True


class Token(BaseModel):
	access_token: str
	token_type: str = "bearer"


class CourseCreate(BaseModel):
	course_id: str
	name: str


class CourseOut(BaseModel):
	course_id: str
	name: str
	class Config:
		from_attributes = True


class EnrollInCourse(BaseModel):
	course_id: str


class PreferenceIn(BaseModel):
	name: Optional[str] = None
	major: Optional[str] = None
	year: Optional[str] = None
	learning_style: Optional[str] = Field(default=None, pattern="^(visual|auditory|reading|kinesthetic)$")
	availability: Optional[Any] = None


class MatchGroupMember(BaseModel):
	email: EmailStr
	name: Optional[str]


class MatchGroup(BaseModel):
	course_id: str
	members: List[MatchGroupMember]
	suggested_times: List[Any] = []


class MatchResponse(BaseModel):
	groups: List[MatchGroup]
