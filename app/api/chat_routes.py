# ================================================================
# CHAT
# WEB_SOCKET  
# ================================================================
import json
from fastapi import  APIRouter,  Depends, WebSocket
from app.validation.token_val import *
from app.services.not_restructured_yet.communication_service import ChatManagerService

router = APIRouter(prefix="/chat", tags=["Chat"])
CurrentUser = Annotated[str, Depends(get_current_user)]

comm = None

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, conn = Depends(establish_conn)):
    token = websocket.query_params.get("token") 
    user = await get_current_user_ws(token, conn)
    await comm.connect(str(user), websocket)
    while True:
        raw_data = await websocket.receive_text()
        parsed_data = json.loads(raw_data)
        chat_id = parsed_data["data"].get("chat_id")
        receiver_id = parsed_data["data"].get("receiver_id")
        message_text = parsed_data["data"].get("text")
        print(f'This the evverything from the receive message: chat{chat_id}, receiver {receiver_id}, message: {message_text}' )
        active = comm.get_active_ws(str(receiver_id))
        if active:
            await comm.send_personal_message(message_text, active)  
        comm.add_message_to_buffer(chat_id, user, message_text)
        # await websocket.send_text(f"Message text was: {message_text}")


@router.get("/chatroom/{user_id}", status_code = 200)
async def chatroom(current_user: CurrentUser, user_id: int, conn = Depends(establish_conn)):
    chat = ChatManagerService(conn)
    chat_id = chat.get_chat_id(current_user['user'], user_id )
    return {"chat_id": chat_id}

@router.get("/get_user_chats", status_code = 200)
async def get_user_chats(current_user: CurrentUser, conn = Depends(establish_conn)):
    chat = ChatManagerService(conn)
    chats = chat.get_chats(current_user['user'])
    return {"data": chats}

@router.get("/get_chat_messages/{room_id}", status_code = 200)
async def chat_messages(current_user: CurrentUser, room_id: int, conn = Depends(establish_conn)):
    chat = ChatManagerService(conn)
    messages = chat.get_chat_messages(room_id)
    if messages is None:
        return {"messages": [], "id": current_user['user']} 
    return {"messages": messages, "id": current_user['user'] }

@router.get("/get_last_chat", status_code = 200)
async def get_last(current_user: CurrentUser ,conn = Depends(establish_conn)):
    chat = ChatManagerService(conn)
    messages = chat.get_last_chat(current_user['user'])
    if messages is None:
        return {"messages": []} 
    return {"info": messages }

@router.get("/get_chat_info/{room_id}", status_code = 200)
async def get_last(current_user: CurrentUser, room_id: int ,conn = Depends(establish_conn)):
    chat = ChatManagerService(conn)
    info = chat.get_chat_info(room_id, current_user['user'] )
    return{'info': info}
