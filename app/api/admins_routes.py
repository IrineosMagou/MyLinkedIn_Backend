#===========================================================
#ADMIN
#===========================================================
from fastapi import  APIRouter,  Depends, Response, Security 
from app.validation.token_val import *
from app.services.not_restructured_yet.admin_service import AdminService

router = APIRouter(prefix="/admin", tags=["AdminService"])
CurrentUser = Annotated[str, Depends(get_current_user)]


@router.get("/users_list", dependencies=[Security(get_current_user, scopes=["admin"])], status_code = 200)
async def user_list(_: CurrentUser, conn = Depends(establish_conn)):
    adm = AdminService(conn)
    users = adm.get_user_list()
    return {'users': users}

@router.get("/user_data/{user_id}", dependencies=[Security(get_current_user, scopes=["admin"])], status_code = 200)
async def user_list(_: CurrentUser, user_id: int, conn = Depends(establish_conn)):
    adm = AdminService(conn)
    user_data = adm.user_data(user_id)
    
    return {'user': user_data}

@router.get("/user_data/xml/{user_id}", dependencies=[Security(get_current_user, scopes=["admin"])], status_code=200)
async def user_list_xml(
    _: CurrentUser,
    user_id: int,
    conn=Depends(establish_conn)
):
    adm = AdminService(conn)
    user_data = adm.user_data(user_id)
    xml_content = adm.user_data_to_xml(user_data)
    return Response(content=xml_content, media_type="application/xml")