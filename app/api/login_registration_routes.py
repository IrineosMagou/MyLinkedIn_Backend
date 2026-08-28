from fastapi import  APIRouter, Depends, UploadFile, File
from fastapi.security import OAuth2PasswordRequestForm
from app.services.new_user_service import NewUserService
from app.services.sign_in_service import SignInService
from app.exceptions.credentials_exceptions import *
from app.exceptions.exceptions import *
from app.schemas.user_schemas import *
from app.validation.token_val import *
from app.models.user_models import *
from app.dependencies import *
from app.validation.picture_validation import validate_image

router = APIRouter(prefix="/users", tags=["Users"])
CurrentUser = Annotated[str, Depends(get_current_user)]


#CREATE_USER
@router.post("/register_user", status_code=status.HTTP_201_CREATED)
async def register_user(
    user_schema: UserRegistrationSchema = Depends(UserRegistrationSchema.as_form),
    picture: Optional[UploadFile] = File(None),
    new_user_service: NewUserService = Depends(get_new_user_service),
):

    try:
        access_token = new_user_service.register_user(user_schema, picture)
    except EmailAlreadyExists:
        raise HTTPException(status_code=406, detail="Email already exists.")
    except ProfilePictureSaveError:
        raise HTTPException(status_code=500, detail="Could not save profile picture.")
    except TokenCreationError:
        raise HTTPException(status_code=500, detail="Internal authentication error.")
    except RegisterUserError:
        raise HTTPException(status_code=500, detail="Could not register user.")

    
    return {
        "message": "User created successfully",
        "access_token": access_token,
        "token_type": "bearer",
    }

    
#UPDATE PROFILE-PICTURE
@router.post("/user_profile/picture", status_code=status.HTTP_201_CREATED)
async def picture_insert( 
    current_user: CurrentUser, 
    picture: UploadFile, 
    new_user_service: NewUserService = Depends(get_new_user_service)
):
   
    try:
        await validate_image(picture)#await cause I run the image validation
        new_user_service.profile_picture(picture, current_user['user']) 
    except (ProfilePictureSaveError, InvalidPictureData):
        raise HTTPException(status_code=500, detail="Could not update profile picture.")
    
    return {
        "message": "Profile Picture succesfully updated"
    }


#SIGN_IN
@router.post("/token", response_model=TokenSchema)
async def signIn(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    sign_in_service: SignInService = Depends(get_sign_in_service)
):
    credentials = CredentialsCheckModel(
        email=form_data.username,
        password=form_data.password
    )

    try:
        access_token = sign_in_service.check_credentials(credentials)
    except (InvalidUsernameError, InvalidPasswordError):
         raise HTTPException(status_code=401, detail="Invalid Credentials.")
    except LogInUserError:
         raise HTTPException(status_code=500, detail="Could not sign in user..")

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }