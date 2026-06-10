from fastapi import APIRouter, Response, Depends
from app.schema.user import SUserRegistration, SLogin, SUserResponse
from app.api.dependencies import get_current_user
from app.auth.auth import AuthService

router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)


@router.post("/register")
async def register_user(response: Response, user: SUserRegistration):
    result = await AuthService.register(
            email=user.email, 
            password=user.password,
            first_name=user.first_name,
            last_name=user.last_name
        )
    
    # Set cookies for auto-login after registration
    if "access_token" in result:
        response.set_cookie("access_token", result["access_token"], httponly=True)
    if "refresh_token" in result:
        response.set_cookie("refresh_token", result["refresh_token"], httponly=True)
    
    return result

@router.post("/login")
async def login_user(response: Response, user: SLogin):
    return await AuthService.login(response=response, email=user.email, password=user.password)

@router.post("/logout")
async def logout_user(response: Response, user: SUserResponse = Depends(get_current_user)):
    return await AuthService.logout(response=response)


@router.post("/refresh")
async def refresh(response: Response, refresh_token: str):
    return await AuthService.refresh(response=response, refresh_token=refresh_token)
