import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status
from fastapi.security import OAuth2PasswordRequestForm

from app.auth import service
from app.auth.schemas import (
    ChangePasswordRequest,
    ProfileUpdate,
    RegisterRequest,
    SessionRead,
    TokenResponse,
)
from app.common import ClientInfo, client_info
from app.config import settings
from app.deps import AuthDep, SessionDep
from app.users.schemas import MeRead, UserRead

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

REFRESH_COOKIE = "refresh_token"
COOKIE_PATH = "/api/v1/auth"  # the browser only sends the cookie to auth endpoints

InfoDep = Annotated[ClientInfo, Depends(client_info)]


def _set_refresh_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        REFRESH_COOKIE,
        token,
        max_age=settings.refresh_token_expire_days * 24 * 3600,
        httponly=True,  # JavaScript cannot read it
        secure=settings.cookie_secure,
        samesite="lax",
        path=COOKIE_PATH,
    )


def _clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(REFRESH_COOKIE, path=COOKIE_PATH)


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest, session: SessionDep, info: InfoDep):
    return service.register(
        session, full_name=data.full_name, email=data.email, phone=data.phone,
        password=data.password, info=info,
    )


@router.post("/login", response_model=TokenResponse)
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    response: Response, session: SessionDep, info: InfoDep,
):
    payload, refresh_token = service.login(
        session, email=form.username, password=form.password, info=info
    )
    _set_refresh_cookie(response, refresh_token)
    return payload


@router.post("/refresh", response_model=TokenResponse)
def refresh(request: Request, response: Response, session: SessionDep, info: InfoDep):
    payload, refresh_token = service.refresh(
        session, refresh_token=request.cookies.get(REFRESH_COOKIE), info=info
    )
    _set_refresh_cookie(response, refresh_token)
    return payload


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response, auth: AuthDep, session: SessionDep, info: InfoDep):
    service.logout(session, auth, info)
    _clear_refresh_cookie(response)


@router.get("/me", response_model=MeRead)
def me(auth: AuthDep):
    return service.to_me(auth.user)


@router.put("/me", response_model=MeRead)
def update_me(data: ProfileUpdate, auth: AuthDep, session: SessionDep):
    user = service.update_profile(session, auth, full_name=data.full_name, phone=data.phone)
    return service.to_me(user)


@router.post("/change-password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(data: ChangePasswordRequest, auth: AuthDep, session: SessionDep, info: InfoDep):
    service.change_password(
        session, auth, current_password=data.current_password,
        new_password=data.new_password, info=info,
    )


@router.get("/sessions", response_model=list[SessionRead])
def list_sessions(auth: AuthDep, session: SessionDep):
    return service.list_sessions(session, auth)


@router.post("/sessions/revoke-others")
def revoke_other_sessions(auth: AuthDep, session: SessionDep, info: InfoDep):
    return {"revoked": service.revoke_others(session, auth, info)}


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_session(session_id: uuid.UUID, auth: AuthDep, session: SessionDep, info: InfoDep):
    service.revoke_one(session, auth, session_id, info)
