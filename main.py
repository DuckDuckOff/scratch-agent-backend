from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Any
import scratchattach as sa
import os
import json

app = FastAPI(title="Scratch Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SCRATCH_USERNAME = os.environ.get("SCRATCH_USERNAME")
SCRATCH_PASSWORD = os.environ.get("SCRATCH_PASSWORD")

def get_session():
    if not SCRATCH_USERNAME or not SCRATCH_PASSWORD:
        raise HTTPException(status_code=500, detail="Scratch credentials not configured")
    try:
        return sa.login(SCRATCH_USERNAME, SCRATCH_PASSWORD)
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Login failed: {str(e)}")

@app.get("/health")
def health():
    return {"status": "ok", "user": SCRATCH_USERNAME}

# --- Profile ---
class ProfileUpdate(BaseModel):
    bio: Optional[str] = None
    status: Optional[str] = None

@app.get("/profile")
def get_profile():
    session = get_session()
    user = session.connect_user(SCRATCH_USERNAME)
    return {
        "username": user.username,
        "bio": user.bio,
        "status": user.status,
        "followers": user.follower_count,
        "following": user.following_count,
        "joined": str(user.join_date),
        "country": user.country,
    }

@app.post("/profile/update")
def update_profile(data: ProfileUpdate):
    session = get_session()
    user = session.connect_user(SCRATCH_USERNAME)
    if data.bio is not None:
        user.set_bio(data.bio)
    if data.status is not None:
        user.set_status(data.status)
    return {"success": True, "message": "Profile updated"}

# --- Projects ---
@app.get("/projects")
def list_projects():
    session = get_session()
    user = session.connect_user(SCRATCH_USERNAME)
    projects = user.projects()
    return [{"id": p.id, "title": p.title, "views": p.views, "loves": p.loves, "favorites": p.favorites} for p in projects]

@app.get("/projects/{project_id}")
def get_project(project_id: int):
    session = get_session()
    project = session.connect_project(project_id)
    return {
        "id": project.id,
        "title": project.title,
        "description": project.description,
        "instructions": project.instructions,
        "views": project.views,
        "loves": project.loves,
        "favorites": project.favorites,
        "remixes": project.remix_count,
    }

class CommentPost(BaseModel):
    project_id: int
    content: str

@app.post("/projects/comment")
def post_comment(data: CommentPost):
    session = get_session()
    project = session.connect_project(data.project_id)
    project.post_comment(data.content)
    return {"success": True, "message": f"Comment posted on project {data.project_id}"}

# --- Cloud Variables ---
class CloudSet(BaseModel):
    project_id: int
    variable: str
    value: Any

@app.post("/cloud/set")
def set_cloud_var(data: CloudSet):
    session = get_session()
    cloud = session.connect_cloud(str(data.project_id))
    cloud.set_var(data.variable, data.value)
    return {"success": True, "message": f"Set {data.variable} = {data.value}"}

@app.get("/cloud/{project_id}/{variable}")
def get_cloud_var(project_id: int, variable: str):
    session = get_session()
    cloud = session.connect_cloud(str(project_id))
    value = cloud.get_var(variable)
    return {"variable": variable, "value": value}

# --- Studios ---
@app.get("/studios/{studio_id}")
def get_studio(studio_id: int):
    session = get_session()
    studio = session.connect_studio(studio_id)
    return {
        "id": studio.id,
        "title": studio.title,
        "description": studio.description,
        "followers": studio.follower_count,
        "project_count": studio.project_count,
    }

class StudioAction(BaseModel):
    studio_id: int
    project_id: int

@app.post("/studios/add-project")
def add_to_studio(data: StudioAction):
    session = get_session()
    studio = session.connect_studio(data.studio_id)
    studio.add_project(data.project_id)
    return {"success": True, "message": f"Added project {data.project_id} to studio {data.studio_id}"}

@app.post("/studios/remove-project")
def remove_from_studio(data: StudioAction):
    session = get_session()
    studio = session.connect_studio(data.studio_id)
    studio.remove_project(data.project_id)
    return {"success": True, "message": f"Removed project {data.project_id} from studio {data.studio_id}"}

# --- Sandbox ---
class SandboxRequest(BaseModel):
    action: str
    params: dict = {}

@app.post("/sandbox")
def sandbox(data: SandboxRequest):
    """Safe sandbox for testing API calls without side effects"""
    return {
        "sandbox": True,
        "action": data.action,
        "params": data.params,
        "simulated_result": f"[SANDBOX] Would execute: {data.action} with {json.dumps(data.params)}",
        "note": "No real action taken. Remove /sandbox prefix to execute for real."
    }

