from sqlalchemy import Column, Integer, String, ForeignKey, UniqueConstraint, JSON
from sqlalchemy.orm import relationship
from .db import Base


class User(Base):
	__tablename__ = "users"
	id = Column(Integer, primary_key=True, index=True)
	email = Column(String, unique=True, index=True, nullable=False)
	name = Column(String, nullable=True)
	password_hash = Column(String, nullable=False)
	major = Column(String, nullable=True)
	year = Column(String, nullable=True)

	courses = relationship("UserCourse", back_populates="user", cascade="all, delete-orphan")
	preference = relationship("Preference", back_populates="user", uselist=False, cascade="all, delete-orphan")


class Course(Base):
	__tablename__ = "courses"
	id = Column(Integer, primary_key=True, index=True)
	course_id = Column(String, unique=True, index=True, nullable=False)
	name = Column(String, nullable=False)

	users = relationship("UserCourse", back_populates="course", cascade="all, delete-orphan")


class UserCourse(Base):
	__tablename__ = "user_courses"
	id = Column(Integer, primary_key=True, index=True)
	user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
	course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
	__table_args__ = (UniqueConstraint("user_id", "course_id", name="uq_user_course"),)

	user = relationship("User", back_populates="courses")
	course = relationship("Course", back_populates="users")


class Preference(Base):
	__tablename__ = "preferences"
	id = Column(Integer, primary_key=True, index=True)
	user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
	learning_style = Column(String, nullable=True)
	availability = Column(JSON, nullable=True)  # 7x24 array

	user = relationship("User", back_populates="preference")
