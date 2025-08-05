import bcrypt
from db_connection import connect_db

def verify_user(username, password):
    conn = connect_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT password, role FROM users WHERE username=%s", (username,))
            row = cur.fetchone()
            if row:
                db_password, role = row
                if db_password.startswith('$2b$') or db_password.startswith('$2a$'):
                    if bcrypt.checkpw(password.encode(), db_password.encode()):
                        return role
                else:
                    print("[!] Warning: Invalid hash format in DB")
    finally:
        conn.close()
    return None
