from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc, select
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import get_current_user, require_roles
from ..models import Story, User
from ..schemas import StoryCreate, StoryOut

router = APIRouter(prefix="/api/stories", tags=["stories"])


@router.get("", response_model=list[StoryOut])
def list_stories(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = select(Story).order_by(desc(Story.created_at))
    if current_user.role == "viewer":
        stmt = stmt.where(Story.approved.is_(True))
    return list(db.scalars(stmt).all())


@router.post("", response_model=StoryOut, status_code=201)
def create_story(
    payload: StoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "staff")),
):
    story = Story(
        title=payload.title.strip(),
        theme=payload.theme.strip(),
        narrative=payload.narrative.strip(),
        approved=current_user.role == "admin",
        created_by=current_user.id,
    )
    db.add(story)
    db.commit()
    db.refresh(story)
    return story


@router.patch("/{story_id}/approve", response_model=StoryOut)
def approve_story(
    story_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin")),
):
    story = db.get(Story, story_id)
    if not story:
        raise HTTPException(status_code=404, detail="Story not found")
    story.approved = True
    db.commit()
    db.refresh(story)
    return story
