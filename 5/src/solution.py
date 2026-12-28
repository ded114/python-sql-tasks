import psycopg
from psycopg.rows import dict_row


conn = psycopg.connect(
    host="127.0.0.1",
    port=5432,
    user="python_sql_user",
    password="python_sql_password",
    dbname="python_sql_db",
    row_factory=dict_row,
)


# BEGIN (write your solution here)
def create_post(conn, post):
    with conn.cursor(row_factory=dict_row) as curs:
        curs.execute(
            "INSERT INTO posts (title, content, author_id) "
            "VALUES (%s, %s, %s) RETURNING id",
            (post["title"], post["content"], post["author_id"]),
        )
        return curs.fetchone()["id"]

def add_comment(conn, comment):
    with conn.cursor(row_factory=dict_row) as curs:
        curs.execute(
            "INSERT INTO comments (post_id, author_id, content) "
            "VALUES (%s, %s, %s) RETURNING id",
            (comment["post_id"], comment["author_id"], comment["content"]),
        )
        return curs.fetchone()["id"]

def get_latest_posts(conn, count):
    with conn.cursor(row_factory=dict_row) as curs:
        curs.execute(
            "SELECT id, title, content, author_id, created_at "
            "FROM posts ORDER BY created_at DESC, id DESC LIMIT %s",
            (count,),
        )
        posts = curs.fetchall()

        if not posts:
            return []

        post_ids = [p["id"] for p in posts]
        curs.execute(
            "SELECT id, post_id, author_id, content, created_at "
            "FROM comments WHERE post_id = ANY(%s) ORDER BY created_at, id",
            (post_ids,),
        )
        comments = curs.fetchall()

    comments_by_post = {}
    for comment in comments:
        comments_by_post.setdefault(comment["post_id"], []).append(comment)

    for post in posts:
        post["comments"] = comments_by_post.get(post["id"], [])

    return posts
# END
