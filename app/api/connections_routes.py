from fastapi import  APIRouter,  Depends
from app.validation.token_val import *
from app.services.connections_service import ConnectionsService
from app.services.user_search_service import UserSearchService
from app.services.not_restructured_yet.admin_service import AdminService
from app.repositories.user_search_repository import *
from app.repositories.connections_repository import *
from app.exceptions.exceptions import *
from app.models.connections_models import NewRequestInfoModel, RequestResponseModel
from app.dependencies import get_connections_service, get_search_service


router = APIRouter(prefix="/network", tags=["Network"])
CurrentUser = Annotated[str, Depends(get_current_user)]


#CONNECTIONS_OF_THE_USER
@router.get("/user_conn", status_code=status.HTTP_200_OK)
async def user_conn(
    current_user: CurrentUser,
    connections_service: ConnectionsService = Depends(get_connections_service)
):
    try:
        results = connections_service.connections_of_user(current_user['user'])
    except InternalError:
        raise HTTPException(status_code=500, detail="Internal Searching Problem.")    
    except NoUserConnections:
        raise HTTPException(status_code=400, detail="User has no connections.")

    return {
        "message": "Connections of the User.",
        "results": results
    }

#CONNECTION_REQUEST 
@router.post("/connection_request", status_code=status.HTTP_201_CREATED)
async def connection_req(
    current_user: CurrentUser, 
    user_to_connect: int, 
    connections_service: ConnectionsService = Depends(get_connections_service)
): 
    request_data = NewRequestInfoModel(
        sender_id= current_user['user'],
        receiver_id= user_to_connect
    )

    try:
        request_id = connections_service.connection_request(request_data)
    except InvalidUserConnectionRequest:
        raise HTTPException(status_code=400, detail="Cannot Request to Itself.")
    except ConnectionExistsError:
        raise HTTPException(status_code=400, detail="Connection Between Users Exists.")
    except InternalError:
        raise HTTPException(status_code=500, detail="Internal Insertion Problem.")
    
    return {
        "message": "Connection Request Succesfully Submitted.",
        "request_id": request_id
    }


# HANDLE_CONNECTION_REQUEST  
@router.patch("/handle_request", status_code=status.HTTP_200_OK )
async def handle_request( 
    current_user: CurrentUser, 
    handle: ConnectionHandleSchema, 
    connections_service: ConnectionsService = Depends(get_connections_service)
):
        
    response_info = RequestResponseModel(
        sender_id= handle.sender_id,
        receiver_id= current_user['user'],
        action= handle.action
    )

    try:
        request_id = connections_service.connection_request_response(response_info)
    except InvalidUserConnectionRequest:
        raise HTTPException(status_code=400, detail="Request does not exist.")
    except InternalError:
        raise HTTPException(status_code=500, detail="Internal Insertion Problem.")

    return {
        "message": "Connection Response Succesfully Submitted.",
        "request_id": request_id
    }


#SEARCH_FOR_USERS
@router.post("/user_search", status_code=status.HTTP_200_OK)
async def user_search(
    _: CurrentUser, 
    profess: UserSearchSchema, 
    search_service: UserSearchService = Depends(get_search_service)
):
    
    try:
        results = search_service.search_user(profess.query)
    except NoSearchResult:
        raise HTTPException(status_code=400, detail="No Results.")
    except SearchForUsersFailed:
        raise HTTPException(status_code=500, detail="Internal Searching Problem.")

    return {
        "message": "Results of the Search.",
        "results": results
    }
            

# USER_VIEW
@router.get("/user_view/{user_id}", status_code = status.HTTP_200_OK)
async def user_view(
    current_user: CurrentUser,
    user_id: int,  
    search_service: UserSearchService = Depends(get_search_service)
):
    

    users = ConnectionStatusUsers(
         user_id= current_user['user'],
         search_user_id= user_id
    )
    try:
        results  = search_service.user_full_view(users=users)
    except InternalError:
        raise HTTPException(status_code=500, detail="Internal Searching Problem.")

    # if current_user['is_admin']:
    #     adm = AdminService(conn)
    #     res = adm.user_view(user_id)
    # else:
  
    return {
        "message":"Result for Full User Informations.",
        "results": results
        }
    