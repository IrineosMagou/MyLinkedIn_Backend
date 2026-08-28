# ========================================ARTICLES==========================================
GET_USER_AND_CONNECTIONS_ARTICLES_TITLES = """
SELECT
    u.name,
    u.surname,
    ua.id AS article_id,
    ua.title,
    ua.uploader_id,
    ac.category_name
FROM uploaded_articles ua
JOIN users u
    ON ua.uploader_id = u.id
LEFT JOIN article_categories ac
    ON ua.category_id = ac.id
WHERE
    ua.uploader_id = ?
    OR EXISTS (
        SELECT 1
        FROM connections c
        WHERE
            c.state = 'Accepted'
            AND (
                (c.sender = ? AND c.receiver = ua.uploader_id)
                OR
                (c.receiver = ? AND c.sender = ua.uploader_id)
            )
    )
ORDER BY ua.uploaded_at DESC
"""
GET_USER_UPLOADED_TITLES ="""
SELECT
    u.name,
    u.surname,
    ua.id AS article_id,
    ua.title,
    ac.category_name
FROM uploaded_articles ua
JOIN users u
    ON ua.uploader_id = u.id
LEFT JOIN article_categories ac
    ON ua.category_id = ac.id
WHERE
    ua.uploader_id = ?
ORDER BY ua.uploaded_at DESC
"""

GET_USER_ARTICLES_TITLES= """
SELECT 
    ua.id,
    ua.title,
    ua.uploaded_at,
    ac.category_name 
FROM uploaded_articles ua
LEFT JOIN article_categories ac
    ON ua.category_id = ac.id
WHERE ua.uploader_id = ?
"""



GET_CONNECTIONS_UPLOADED_ARTICLES="""
SELECT
    u.name,
    u.surname,
    ua.id AS article_id,
    ua.title,
    ua.uploader_id,
    ac.category_name
FROM uploaded_articles ua
JOIN users u
    ON ua.uploader_id = u.id
LEFT JOIN article_categories ac
    ON ua.category_id = ac.id
WHERE
    EXISTS (
        SELECT 1
        FROM connections c
        WHERE
            c.state = 'Accepted'
            AND (
                (c.sender = ? AND c.receiver = ua.uploader_id)
                OR
                (c.receiver = ? AND c.sender = ua.uploader_id)
            )
    )
ORDER BY ua.uploaded_at DESC
"""


GET_CONNECTIONS_INTEREST_ARTICLES_TITLES = """
SELECT DISTINCT
    u.name,
    u.surname,
    ua.id AS article_id,
    ua.title,
    ua.uploader_id,
    ai.user_id,
    ac.category_name
FROM uploaded_articles ua
JOIN users u
    ON ua.uploader_id = u.id
JOIN article_interest ai
    ON ua.id = ai.article_id
JOIN connections c
    ON (
        (c.sender = ? AND c.receiver = ai.user_id)
        OR
        (c.receiver = ? AND c.sender = ai.user_id)
    )
LEFT JOIN article_categories ac
    ON ua.category_id = ac.id
WHERE
    c.state = 'Accepted'
    AND ai.user_id != ?
    AND ua.uploader_id != ?
"""
GET_FEED_ARTICLES = """

-----------------------------------
-- 1. USER UPLOADS
-----------------------------------
SELECT
    u.name,
    u.surname,
    a.id AS article_id,
    a.title,
    a.uploader_id,
    NULL AS user_connection_id,
    c.category_name,
    'user_upload' AS group_tag

FROM uploaded_articles a
JOIN users u ON u.id = a.uploader_id
JOIN article_categories c ON c.id = a.category_id

WHERE a.uploader_id = ?


UNION ALL

-----------------------------------
-- 2. CONNECTION UPLOADS
-----------------------------------
SELECT
    u.name,
    u.surname,
    a.id,
    a.title,
    a.uploader_id,

    CASE
        WHEN con.sender = ? THEN con.receiver
        ELSE con.sender
    END AS user_connection_id,

    c.category_name,
    'connection_upload'

FROM connections con

JOIN users u
    ON u.id =
        CASE
            WHEN con.sender = ? THEN con.receiver
            ELSE con.sender
        END

JOIN uploaded_articles a
    ON a.uploader_id = u.id

JOIN article_categories c
    ON c.id = a.category_id

WHERE
    con.state = 'Accepted'
    AND (
        con.sender = ?
        OR con.receiver = ?
    )


UNION ALL

-----------------------------------
-- 3. USER INTEREST
-----------------------------------
SELECT
    u.name,
    u.surname,
    a.id,
    a.title,
    a.uploader_id,
    NULL,
    c.category_name,
    'user_interest'

FROM interactions i
JOIN uploaded_articles a ON a.id = i.article_id
JOIN users u ON u.id = a.uploader_id
JOIN article_categories c ON c.id = a.category_id

WHERE i.user_id = ?


UNION ALL

-----------------------------------
-- 4. CONNECTION INTEREST
-----------------------------------
SELECT
    u.name,
    u.surname,
    a.id,
    a.title,
    a.uploader_id,
    i.user_id AS user_connection_id,
    c.category_name,
    'connection_interest'

FROM interactions i

JOIN uploaded_articles a
    ON a.id = i.article_id

JOIN users u
    ON u.id = a.uploader_id

JOIN article_categories c
    ON c.id = a.category_id

WHERE i.user_id IN (

    SELECT
        CASE
            WHEN sender = ? THEN receiver
            ELSE sender
        END

    FROM connections

    WHERE
        state = 'Accepted'
        AND (sender = ? OR receiver = ?)
)

"""


GET_ARTICLES_TITLES_BY_IDS_BASE = """
SELECT DISTINCT
    u.name,
    u.surname,
    ua.id AS article_id,
    ua.title,
    ua.uploader_id,
    ac.category_name,
    'recommendation' AS group_tag
FROM uploaded_articles ua
JOIN users u ON ua.uploader_id = u.id
LEFT JOIN article_categories ac ON ua.category_id = ac.id
WHERE ua.id IN ({placeholders})
"""


GET_USER_INTEREST = """
SELECT DISTINCT
    u.name,
    u.surname,
    ua.id AS article_id,
    ua.title,
    ua.uploader_id,
    ac.category_name
FROM uploaded_articles ua
JOIN users u
    ON ua.uploader_id = u.id
JOIN article_interest ai
    ON ua.id = ai.article_id
LEFT JOIN article_categories ac
    ON ua.category_id = ac.id
WHERE 
    ai.user_id = ?
"""
GET_FULL_ARTICLE="""
SELECT article , path_to_media
FROM uploaded_articles
WHERE id = ?
"""

GET_CATEGORY_ID="""
SELECT id 
FROM article_categories 
WHERE category_name = ?
"""


UPLOAD_ARTICLE = """
INSERT INTO uploaded_articles
VALUES (NULL, ?, ?, ?, ?, ?)
RETURNING id
"""

INSERT_MEDIA = """
    INSERT INTO article_media (article_id, type, path) 
    VALUES (?, ?, ?) RETURNING id;
"""
UPDATE_MEDIA_PATH = """UPDATE article_media SET path = ? WHERE id = ?;"""

UPLOAD_ARTICLE_MEDIA = """
UPDATE uploaded_articles
SET path_to_media = ?
WHERE id = ? 
"""
POST_ARTICLE_INTEREST = """
INSERT INTO article_interest
VALUES (NULL , ? , ? , ?)
"""
DELETE_ARTICLE_INTEREST="""
DELETE FROM article_interest
WHERE article_id = ? AND user_id = ?
"""

GET_LAST_INSERT =   """
SELECT last_insert_rowid() 
"""

COMMENT_ARTICLE="""
INSERT INTO article_comments
VALUES (NULL , ? , ? , ? , ?)
"""


UPDATE_ARTICLE ="""
UPDATE uploaded_articles 
SET title = ? , article = ? , category_id = ?
WHERE id = ?
"""

