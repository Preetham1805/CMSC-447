from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import require_roles
from ..models import User, AuditEvent
from ..schemas import AdminUserOut, UserCreate, UserUpdate
from ..auth import hash_password

router = APIRouter(prefix='/api/users', tags=['administration'])

@router.get('', response_model=list[AdminUserOut])
def list_users(db: Session = Depends(get_db), _: User = Depends(require_roles('admin'))):
    return list(db.scalars(select(User).order_by(User.email)))

@router.post('', response_model=AdminUserOut, status_code=201)
def create_user(payload: UserCreate, db: Session = Depends(get_db), admin: User = Depends(require_roles('admin'))):
    user = User(email=payload.email.lower(), full_name=payload.full_name, password_hash=hash_password(payload.password), role=payload.role, is_active=payload.is_active)
    db.add(user)
    try:
        db.flush()
        db.add(AuditEvent(actor_id=admin.id, action='user.create', target_id=user.id))
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, 'Email already exists')
    db.refresh(user)
    return user

@router.patch('/{user_id}', response_model=AdminUserOut)
def update_user(user_id: int, payload: UserUpdate, db: Session = Depends(get_db), admin: User = Depends(require_roles('admin'))):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(404, 'User not found')
    if user.id == admin.id and (payload.role != 'admin' or not payload.is_active):
        raise HTTPException(409, 'You cannot disable or demote your own administrator account')
    user.role, user.is_active = payload.role, payload.is_active
    db.add(AuditEvent(actor_id=admin.id, action='user.update', target_id=user.id))
    db.commit(); db.refresh(user)
    return user
