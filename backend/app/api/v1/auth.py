"""Authentication, user profile, and learning preferences endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.security import (
    create_access_token,
    enforce_rate_limit,
    hash_password,
    verify_password,
)
from app.db.models import User
from app.db.session import get_db
from app.schemas.api_schemas import (
    AuthTokenOut,
    LoginRequest,
    PasswordChangeRequest,
    RegisterRequest,
    UpdateProfileRequest,
    UserProfileOut,
)

router = APIRouter(prefix="/auth", tags=["Authentication & Profile"])


def _serialize_user(user: User) -> UserProfileOut:
    return UserProfileOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        knowledge_level=user.knowledge_level,
        bio=user.bio,
        institution=user.institution,
        preferences=user.preferences_json or {},
        is_active=user.is_active,
        created_at=user.created_at,
    )


@router.post("/register", response_model=AuthTokenOut, status_code=status.HTTP_201_CREATED)
def register_user(
    payload: RegisterRequest,
    _: None = Depends(enforce_rate_limit),
    db: Session = Depends(get_db),
) -> AuthTokenOut:
    email_norm = payload.email.lower().strip()
    existing = db.query(User).filter(User.email == email_norm).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Alamat email ini sudah terdaftar. Silakan masuk.",
        )

    user = User(
        email=email_norm,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        role="learner",
        knowledge_level=payload.knowledge_level,
        institution=payload.institution,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(subject=user.id, role=user.role)
    return AuthTokenOut(access_token=token, user=_serialize_user(user))


@router.post("/login", response_model=AuthTokenOut)
def login_user(
    payload: LoginRequest,
    _: None = Depends(enforce_rate_limit),
    db: Session = Depends(get_db),
) -> AuthTokenOut:
    email_norm = payload.email.lower().strip()
    user = db.query(User).filter(User.email == email_norm).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email atau kata sandi tidak sesuai.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akun Anda sedang dinonaktifkan oleh Administrator.",
        )

    token = create_access_token(subject=user.id, role=user.role)
    return AuthTokenOut(access_token=token, user=_serialize_user(user))


@router.get("/me", response_model=UserProfileOut)
def get_me(current_user: User = Depends(get_current_user)) -> UserProfileOut:
    return _serialize_user(current_user)


@router.patch("/profile", response_model=UserProfileOut)
def update_profile(
    payload: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserProfileOut:
    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()
    if payload.knowledge_level is not None:
        current_user.knowledge_level = payload.knowledge_level
    if payload.bio is not None:
        current_user.bio = payload.bio.strip()
    if payload.institution is not None:
        current_user.institution = payload.institution.strip()
    if payload.preferences is not None:
        merged = dict(current_user.preferences_json or {})
        merged.update(payload.preferences)
        current_user.preferences_json = merged

    db.commit()
    db.refresh(current_user)
    return _serialize_user(current_user)


@router.post("/change-password")
def change_password(
    payload: PasswordChangeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.current_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Kata sandi saat ini tidak sesuai.",
        )
    current_user.password_hash = hash_password(payload.new_password)
    db.commit()
    return {"message": "Kata sandi berhasil diperbarui."}
