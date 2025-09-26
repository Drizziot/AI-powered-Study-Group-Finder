from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import users, courses, preferences, matching, auth

app = FastAPI(title="AI-Powered Study Group Finder", version="0.1.0")

app.add_middleware(
	CORSMiddleware,
	allow_origins=["*"],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

app.include_router(users.router, prefix="/api/users", tags=["users"])
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(courses.router, prefix="/api/courses", tags=["courses"])
app.include_router(preferences.router, prefix="/api/preferences", tags=["preferences"])
app.include_router(matching.router, prefix="/api/matching", tags=["matching"])

@app.get("/api/health")
async def health():
	return {"status": "ok"}
