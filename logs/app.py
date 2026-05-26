import sqlite3
import os
from flask import Flask, request
import requests


app = Flask(__name__)

db_name = "logs.db"
sql_file = "logs.sql"
db_flag = False

def create_db():
    conn = sqlite3.connect(db_name)
    with open(sql_file, "r") as sql_startup:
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
    return sqlite3.connect(db_name)

@app.route('/clear', methods=['GET'])
def clear():
    create_db()
    return {"status": 1}
@app.route('/add_log', methods=['POST'])
def add_log():
    event = request.form.get('event')
    username = request.form.get('username')
    filename = request.form.get('filename')

    if filename is None:
        filename = "NULL"
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO logs(event, username, filename) VALUES (?,?,?)",
        (event, username, filename))
        
    conn.commit()
    conn.close()
    return {"status": 1}
@app.route('/log_summary', methods=['GET'])
def log_summary():
    filename = request.args.get('filename')
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT username FROM logs WHERE filename = ? AND event = ? ORDER BY log_id LIMIT 1",
        (filename, "document_creation")
    )
    owner_row = cursor.fetchone()

    cursor.execute(
        "SELECT username FROM logs WHERE filename = ? AND event IN (?, ?) ORDER BY log_id DESC LIMIT 1",
        (filename, "document_creation", "document_edit")
    )
    last_mod_row = cursor.fetchone()

    cursor.execute(
        "SELECT COUNT(*) FROM logs WHERE filename = ? AND event IN (?, ?)",
        (filename, "document_creation", "document_edit")
    )
    total_mod_row = cursor.fetchone()

    conn.close()

    owner = "NULL"
    last_mod = "NULL"
    total_mod = 0

    if owner_row:
        owner = owner_row[0]
    if last_mod_row:
        last_mod = last_mod_row[0]
    if total_mod_row:
        total_mod = total_mod_row[0]

    return {
        "status": 1,
        "owner": owner,
        "last_mod": last_mod,
        "total_mod": total_mod
    }
@app.route('/view_log',methods=['GET'])
def view_log():
    jwt = request.headers.get('Authorization')
    filename = request.args.get('filename')
    username_param = request.args.get('username')
    verify = requests.get(
        "http://users:5000/verify_jwt",
        headers = {"Authorization": jwt}
    ).json()
    if verify["status"] != 1:
        return {"status": 2, "data": "NULL"}
    requester = verify["username"]
    conn = get_db()
    cursor = conn.cursor()
    if username_param is not None:
        if requester != username_param:
            conn.close()
            return {"status": 3, "data": "NULL"}
        cursor.execute(
            "SELECT event, username, filename FROM logs WHERE username = ? ORDER BY log_id",
            (username_param,))
        rows   = cursor.fetchall()
    elif filename is not None:
        auth = requests.get(
            "http://docs:5000/check_document_access",
            params={"filename": filename},
            headers = {"Authorization": jwt}
        ).json()
        if auth["status"] != 1:
            conn.close()
            return {"status": 3, "data": "NULL"}

        cursor.execute(
            "SELECT event, username, filename FROM logs WHERE filename = ? ORDER BY log_id",
            (filename,)
        )
        rows = cursor.fetchall()
    else:
        conn.close()
        return {"status": 3, "data": "NULL"}
    conn.close()
    data = {}
    counter = 1
    for row in rows:
        data[str(counter)] = {
            "event": row[0],
            "user": row[1],
            "filename": row[2]}
        counter += 1
    return {"status": 1, "data": data}
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
         
   
