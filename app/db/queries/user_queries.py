
# =================================CREATION-AND-SIGN-IN===========================
CHECK_NEW_EMAIL_QUERY = """ 
SELECT * FROM users 
WHERE email = ?
"""
CREATE_USER_QUERY = """
INSERT INTO users (name, surname, email, password_hash, phone, is_active)
VALUES (?, ?, ?, ?, ?,?)

"""
GET_LAST_INSERT =   """
SELECT last_insert_rowid() 
"""

SIGN_IN_CHECK_QUERY = """ 
SELECT  email , password_hash , id  , is_admin
FROM users
WHERE email = ?
"""



INSERT_PICTURE_QUERY = """
INSERT INTO user_picture(user_pic, path)
VALUES (? , ?)
"""
AUTHORIZE_TOKEN_QUERY = """ 
SELECT id FROM users 
WHERE id = ?
"""



#CHAT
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
# ==================================USER_VIEW=========================================
CONNECTED_USER_FULL_VIEW = """
SELECT
    u.id,
    u.name,
    u.surname,
    u.email,
    u.phone,
    p.age,
    p.profession,
    p.employment_agency,
    p.experience,
    p.education,
    p.skills,
    up.path AS profile_picture
FROM users AS u
JOIN personal_info AS p
    ON u.id = p.user_id
JOIN user_picture AS up
    ON u.id = up.user_pic
WHERE u.id = ?
"""

NOT_CONNECTED_USER_FULL_VIEW = """
SELECT
    u.id,
    u.name,
    u.surname,
    u.email,
    u.phone,
    p.age,
    p.profession,
    p.employment_agency,
    p.experience,
    p.education,
    p.skills,
    up.path AS profile_picture,
    p.is_age_p, 
    p.is_experience_p, 
    p.is_education_p, 
    p.is_skills_p, 
    p.is_employment_p
FROM users AS u
LEFT JOIN personal_info AS p
    ON u.id = p.user_id
LEFT JOIN user_picture AS up
    ON u.id = up.user_pic
WHERE u.id = ?
"""

CONNECTION_PENDING = """
SELECT sender
FROM connections
WHERE ((sender = ? and receiver = ?) or (sender = ? and receiver = ?)) and state = "Pending"
"""
IS_USER_CONNECTED = """
SELECT 1
FROM connections
WHERE state = 'Accepted'
  AND (
        (sender = ? AND receiver = ?)
     OR (sender = ? AND receiver = ?)
  )
"""

GET_CONNECTION_STATUS = """
SELECT state , sender
FROM connections
WHERE (sender = ? and receiver = ?) or (sender = ? and receiver = ?)
"""


# ========================================NOTIFICATIONS=====================================
PENDING_CONNECTIONS = """
SELECT u.id , u.name , u.email, u.phone, p.PathToPic  
FROM users u
JOIN user_picture p ON u.id = p.user_pic
JOIN connections c ON u.id = c.sender
WHERE  (c.receiver = ? and c.state = "Pending")
"""

ARTICLES_INTERACT = """
SELECT 
    ua.id AS article_id, 
    ua.title, 
    u.id AS user_id,
    u.name,
    u.surname,
    ua.uploader_id ,
    'interest' AS interaction_type,
    ai.interest_at AS interaction_time
FROM uploaded_articles ua
JOIN article_interest ai ON ua.id = ai.article_id
JOIN users u ON ai.user_id = u.id
WHERE ua.uploader_id = ?

UNION

SELECT 
    ua.id AS article_id, 
    ua.title, 
    u.id AS user_id,
    u.name,
    u.surname,
    ua.uploader_id ,
    'comment' AS interaction_type,
    ac.comment_at AS interaction_time
FROM uploaded_articles ua
JOIN article_comments ac ON ua.id = ac.article_id
JOIN users u ON ac.user_id = u.id
WHERE ua.uploader_id = ?;

"""
# ========================================CONNECTIONS=======================================
SEARCH_USERS = """
SELECT u.id, u.name, u.surname, p.profession, up.path
FROM users u
LEFT JOIN personal_info p ON p.user_id = u.id
JOIN user_picture up ON up.user_pic = u.id
WHERE
    u.name       LIKE ? COLLATE NOCASE
 OR u.surname    LIKE ? COLLATE NOCASE
 OR p.profession LIKE ? COLLATE NOCASE

"""
NEW_CONNECTION_REQUEST = """
INSERT INTO connections
VALUES(NULL , ? , ? , "Pending" , ? , NULL , NULL)
"""

CHECK_CONNECTION_EXIST = """
SELECT 1
FROM connections
WHERE (sender = ? AND receiver = ?)
   OR (sender = ? AND receiver = ?)
LIMIT 1;

"""

GET_USER_CONNECTIONS = """
SELECT u.id, u.name, u.email, u.phone, up.path
FROM connections c
JOIN users u ON u.id = c.receiver
JOIN user_picture up ON up.user_pic = u.id
WHERE c.sender = ?
  AND c.state = 'Accepted'

UNION

SELECT u.id, u.name, u.email, u.phone, up.path
FROM connections c
JOIN users u ON u.id = c.sender
JOIN user_picture up ON up.user_pic = u.id
WHERE c.receiver = ?
  AND c.state = 'Accepted'
"""

#REQUESTS   
ACCEPT_REQUEST = """
UPDATE connections 
SET state = "Accepted" , accepted_at = ? 
WHERE (sender = ? and receiver = ? ) AND state = "Pending"
RETURNING id
"""
DECLINE_REQUEST = """
UPDATE connections 
SET state =  "Rejected" , rejected_at = ? 
WHERE (sender = ? and receiver = ? ) AND state = "Pending"
RETURNING id
"""
CANCEL_REQUEST = """
DELETE FROM connections 
WHERE ( receiver = ? and sender = ? )
"""

#==============================PERSONAL_INFO================================
INSERT_USER_INFO = """
INSERT INTO personal_info
VALUES (?, ?, ? , ? , ?, ?, ?, ?, ?, ? , ? , ? )
"""
UPDATE_PERSONAL_INFO = """
UPDATE personal_info 
SET ? = ? 
WHERE user_id = ?
"""
GET_PERSONAL_INFO = """
SELECT * 
FROM personal_info
WHERE user_id = ?
"""
CHECK_FOR_PERSONAL_INFO = """
SELECT * 
FROM personal_info
WHERE user_id = ?
"""
# ###################################CHANGE############################

GET_PASSWORD_QUERY = """SELECT password_hash FROM users 
WHERE id = ?"""

CHANGE_PASSWORD_QUERY = """UPDATE users 
SET password_hash = ? 
WHERE id = ?"""

GET_EMAIL_QUERY = """ 
SELECT email 
FROM users 
WHERE id = ? 
"""

CHANGE_EMAIL_QUERY = """
UPDATE users 
SET email = ? 
WHERE id = ?
"""
USER_ALL_PICTURES = """SELECT pathTopic 
FROM user_picture
WHERE user_pic = ?
"""
GET_USER_ID_QUERY = """ SELECT id 
FROM users 
WHERE email = ?
"""