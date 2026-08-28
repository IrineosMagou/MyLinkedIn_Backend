
from fastapi import  APIRouter,  Depends
from app.validation.token_val import *
from app.services.user_info_service import UserInformationService
from app.services.credential_updates_service import ChangesCredentialsService
from app.models.user_models import UserInfoModel
from app.models.user_credentials_models import ChangePasswordModel, ChangeEmailModel
from app.exceptions.exceptions import *
from app.exceptions.credentials_exceptions import *

router = APIRouter(prefix="/account_setting", tags=["Account Settings"])
CurrentUser = Annotated[str, Depends(get_current_user)]

#SAVE USER'S INFORMATION
@router.post("/personal_info", status_code=status.HTTP_201_CREATED)
async def save_personal_info(
    current_user: CurrentUser, 
    info: UserInformationSchema, 
    info_service: UserInformationService = Depends(get_user_info_service)
):

    user_model = UserInfoModel(
        id=current_user['user'],
        profession=info.profession,
        age=info.age,
        experience=info.experience,
        skills=info.skills,
        employment_agency=info.employment_agency,
        is_age_p=info.is_age_p,
        is_experience_p=info.is_experience_p,
        is_education_p=info.is_education_p,
        is_skills_p=info.is_skills_p,
        is_employment_p=info.is_employment_p
    )

    try:
        user_id = info_service.save_user_info(user_model)
    except UserInfoSaveError:
        raise HTTPException(status_code=500, detail="Could not save information.")

    return{
        "message": "User Information Successfully Updated.",
        "user_id": user_id
    }
    

#UPDATE USER'S INFORMATION
@router.patch("/personal_info", status_code=status.HTTP_200_OK)
async def update_personal_info(
    current_user: CurrentUser, 
    info: UserInformationUpdateSchema, 
    info_service: UserInformationService = Depends(get_user_info_service)
):
    
    updates = info.model_dump(exclude_unset=True)

    try:
        user_id = info_service.update_user_info(current_user['user'], updates)
    except UserInfoSaveError:
        raise HTTPException(status_code=500, detail="Could not save information.")

    return{
        "message": "User Information Successfully Updated.",
        "user_id": user_id
    }


#FETCH USER'S INFORMATION
@router.get("/get_personal_info", status_code=status.HTTP_200_OK)
async def get_personal_info(
    current_user: CurrentUser,
    info_service: UserInformationService = Depends(get_user_info_service)
):

    try:
        user_info = info_service.get_user_info(current_user['user'])
    except NoUserinformationError:
        raise HTTPException(status_code=400, detail="This user didn't provide information.")
    except FetchUserInfoError:
        raise HTTPException(status_code=500, detail="Could not fetch user information.")

    return {
        "message": "User Information Successfully Fetched.",
        "info": user_info
        }


# CHANGE_PΑSSWD 
@router.patch("/change_password", status_code=status.HTTP_200_OK)
async def change_password(
    current_user: CurrentUser, 
    password: ChangePasswordSchema,  
    info_service: ChangesCredentialsService = Depends(get_update_credentials_service)
):
    
    user_password = ChangePasswordModel(
        id = current_user['user'],
        new_password = password.new,
        current_password = password.current
    )
    
    try:
        user_id = info_service.change_password(user_password)
    except InvalidPasswordError:
        raise HTTPException(status_code=400, detail="The current code you provided is wrong.")
    except PasswordUpdateError:
        raise HTTPException(status_code=500, detail="Could not update user's password.")
    
    return {
        "message": "User's Password Updated Succesfully",
        "user_id": user_id
    }


# CHANGE_USΕRNΑME
@router.patch("/change_email", status_code=status.HTTP_200_OK )
async def change_mail(
    current_user: CurrentUser, 
    mail: ChangeMailSchema, 
    info_service: ChangesCredentialsService = Depends(get_update_credentials_service)
):
    
    mail_data = ChangeEmailModel(
        id = current_user['user'],
        current_mail=mail.current_mail,
        new_mail= mail.new_mail,
        password= mail.password
    )
    try:
        user_id = info_service.change_email(mail_data)
    except InvalidPasswordError:
        raise HTTPException(status_code=400, detail="The provided password is wrong.")
    except WrongEmailError:
        raise HTTPException(status_code=400, detail="The provided current email is wrong.")
    except EmailAlreadyExists:
        raise HTTPException(status_code=400, detail="There is a registered account with this email")
    except EmailUpdateError:
        raise HTTPException(status_code=500, detail="Could not update user's email.")

    return {
        "message": "User's Email Updated Succesfully",
        "user_id": user_id
    }
 

