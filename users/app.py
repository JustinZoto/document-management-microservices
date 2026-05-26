import sqlite3
import json
import os
import hashlib
import hmac
import base64
from flask import Flask, request
#code taken from project1
app = Flask(__name__)
db_name = "user.db"
sql_file = "users.sql"
db_flag = False

def create_db():
    conn = sqlite3.connect(db_name)
    with open(sql_file, 'r') as sql_startup:
        init_db = sql_startup.read()
    cursor = conn.cursor()
    cursor.executescript(init_db)
    conn.commit()
    conn.close()
    global db_flag
    db_flag = True

def get_db():
    if not db_flag or not os.path.exists(db_name):
        create_db()
    conn = sqlite3.connect(db_name)
    return conn

@app.route('/clear', methods=['GET'])
def clear():
    create_db()
    return {"status": 1}

@app.route('/create_user', methods=['POST'])
def create_user():
    first_name = request.form.get('first_name')
    last_name = request.form.get('last_name')
    username = request.form.get('username')
    email_address = request.form.get('email_address')
    password = request.form.get('password')
    salt = request.form.get('salt')
    group = request.form.get('group')

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    if cursor.fetchone():
        conn.close()
        return {"status": 2, "pass_hash": "NULL"}

    cursor.execute("SELECT * FROM users WHERE email_address = ?", (email_address,))
    if cursor.fetchone():
        conn.close()
        return {"status": 3, "pass_hash": "NULL"}

    has_upper = False
    has_lower = False
    has_digit = False

    for ch in password:
        if ch.isupper():
            has_upper = True
        elif ch.islower():
            has_lower = True
        elif ch.isdigit():
            has_digit = True

    if len(password) < 8 or not has_upper or not has_lower or not has_digit:
        conn.close()
        return {"status": 4, "pass_hash": "NULL"}

    pass_hash = hashlib.sha256((password + salt).encode()).hexdigest()

    cursor.execute(
        "INSERT INTO users(first_name,last_name,username,email_address,salt,pass_hash,group_name) VALUES(?,?,?,?,?,?,?)",
        (first_name, last_name, username, email_address, salt, pass_hash, group)
    )

    conn.commit()
    conn.close()

    return {"status": 1, "pass_hash": pass_hash}

def make_jwt(username):
    with open("key.txt", "r") as f:
        key = f.read().strip()

    header = {"alg": "HS256", "typ": "JWT"}
    payload = {"username": username}

    header64 = base64.b64encode(json.dumps(header).encode()).decode()
    payload64 = base64.b64encode(json.dumps(payload).encode()).decode()

    signature = hmac.new(
        key.encode(),
        (header64 + "." + payload64).encode(),
        hashlib.sha256
    ).hexdigest()

    return header64 + "." + payload64 + "." + signature

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT salt, pass_hash FROM users WHERE username = ?",
        (username,)
    )

    result = cursor.fetchone()

    if not result:
        conn.close()
        return {"status": 2, "jwt": "NULL"}

    salt = result[0]
    saved_hash = result[1]
    pass_hash = hashlib.sha256((password + salt).encode()).hexdigest()

    if pass_hash != saved_hash:
        conn.close()
        return {"status": 2, "jwt": "NULL"}

    jwt = make_jwt(username)

    conn.close()
    return {"status": 1, "jwt": jwt}
def check_jwt(jwt):
    try:
        parts = jwt.split(".")
        if len(parts) != 3:
            return None

        header64 = parts[0]
        payload64 = parts[1]
        signature = parts[2]

        with open("key.txt", "r") as f:
            key = f.read().strip()

        expected = hmac.new(
            key.encode(),
            (header64 + "." + payload64).encode(),
            hashlib.sha256
        ).hexdigest()

        if expected != signature:
            return None

        payload = json.loads(base64.b64decode(payload64).decode())
        return payload["username"]

    except:
        return None
@app.route('/verify_jwt', methods=['GET'])
def verify_jwt():
    jwt=request.headers.get('Authorization')
    username = check_jwt(jwt)
    if username is None:
        return {"status": 2}
    return {"status": 1, "username": username}
@app.route('/get_group', methods=['GET'])
def get_group():
    username = request.args.get('username')
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT group_name FROM users WHERE username = ?",
        (username,)
    )
    result = cursor.fetchone()
    conn.close()
    if not result:
        return {"status": 2, "group": "NULL"}
    return {"status": 1, "group": result[0]}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
