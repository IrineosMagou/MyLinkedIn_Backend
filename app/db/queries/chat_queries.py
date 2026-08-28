CREATE_CHAT = """
INSERT INTO chats
VALUES (NULL , ? , ? , ?)
"""
GET_CHAT_ID ="""
SELECT id 
FROM chats
WHERE (user = ? AND user0 = ?) OR (user = ? AND user0 = ?)
"""
GET_USER_CHATS = """
SELECT c.id AS chat_id , u.id AS user_id , u.name , u.surname
FROM chats c
JOIN users u ON c.user = u.id OR c.user0 = u.id
WHERE (c.user = ? or c.user0 = ? ) AND u.id != ?
"""
GET_CHAT_MESSAGES = """
SELECT id , content , sender_id
FROM messages
WHERE chat_id = ? ORDER BY sent_at ASC
"""

UPDATE_CHAT_LAST_CONVERSATION = """
UPDATE chats SET last_txt = ?
WHERE id = ?
"""

GET_LAST_CHAT = """
SELECT c.id 
FROM messages m
JOIN chats c ON m.sender_id = c.user OR m.sender_id = c.user0
WHERE c.user = ? OR c.user0 = ?
ORDER BY m.sent_at
DESC LIMIT 1;
"""

GET_LAST_CHAT_INFO = """
SELECT  u.id AS user_id , u.name , u.surname
FROM chats c
JOIN users u ON c.user = u.id OR c.user0 = u.id
WHERE c.id = ? AND u.id != ?
"""