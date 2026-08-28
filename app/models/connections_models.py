from dataclasses import dataclass

@dataclass
class NewRequestInfoModel():
    sender_id: int
    receiver_id: int

@dataclass
class RequestResponseModel():
    receiver_id: int
    sender_id: int
    action: str