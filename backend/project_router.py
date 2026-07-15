from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

from backend.database.connection import get_db
from backend.database.models import User, Project
from backend.authentication.auth import get_current_user

router = APIRouter(prefix="/projects", tags=["Projects Workspaces"])

class ProjectIn(BaseModel):
    name: str

@router.get("")
async def list_projects(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Project).where(Project.user_id == current_user.id))
    projects = result.scalars().all()
    
    # Ensure there is always a default "General" project
    if not any(p.name == "General" for p in projects):
        general = Project(user_id=current_user.id, name="General")
        db.add(general)
        await db.commit()
        await db.refresh(general)
        projects.append(general)
        
    return [{"id": p.id, "name": p.name, "created_at": p.created_at} for p in projects]

@router.post("")
async def create_project(
    payload: ProjectIn,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Check if project already exists
    result = await db.execute(
        select(Project).where(Project.user_id == current_user.id, Project.name == payload.name)
    )
    existing = result.scalars().first()
    if existing:
        raise HTTPException(status_code=400, detail="Project with this name already exists.")
        
    new_project = Project(user_id=current_user.id, name=payload.name)
    db.add(new_project)
    await db.commit()
    await db.refresh(new_project)
    return {"status": "success", "project": {"id": new_project.id, "name": new_project.name}}

@router.delete("/{project_id}")
async def delete_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Project).where(Project.user_id == current_user.id, Project.id == project_id)
    )
    project = result.scalars().first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")
        
    if project.name == "General":
        raise HTTPException(status_code=400, detail="Cannot delete the default 'General' project.")
        
    await db.delete(project)
    await db.commit()
    return {"status": "success", "message": "Project deleted successfully"}
