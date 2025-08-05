import bcrypt
from db_connection import connect_db

def create_user(username, password, role='user'):
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    conn = connect_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (username, password, role) VALUES (%s,%s,%s)",
                (username, hashed, role)
            )
        conn.commit()
        return True
    except:
        return False
    finally:
        conn.close()
