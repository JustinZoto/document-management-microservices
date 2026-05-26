import sqlite3
import json
import os
import hashlib
from flask import Flask, request
import requests
#code taken from project1
app = Flask(__name__)
db_name = "search.db"
sql_file = "search.sql"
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
@app.route('/search', methods=['GET'])
def search():
    jwt = request.headers.get('Authorization')
    filename = request.args.get('filename')
    verify = requests.get(
        "http://users:5000/verify_jwt",
        headers = {"Authorization": jwt}
    ).json()
    if verify["status"] != 1:
        return {"status": 2, "data": "NULL"}
    access = requests.get(
        "http://docs:5000/check_document_access",
        params = {"filename": filename},
        headers = {"Authorization": jwt}
    ).json()
    if access["status"] !=1:
        return {"status": 3, "data": "NULL"}
    summary = requests.get(
        "http://logs:5000/log_summary",
        params = {"filename": filename}
    ).json()
    hash_result = requests.get(
        "http://docs:5000/get_hash",
        params = {"filename": filename}
    ).json()
    username = verify["username"]
    requests.post(
        "http://logs:5000/add_log",
        data = {
            "event": "document_search",
            "username": username,
            "filename": filename
        }
    )
    return {
        "status": 1,
        "data": {
            "filename": filename,
            "owner": summary["owner"],
            "last_mod": summary["last_mod"],
            "total_mod": summary["total_mod"],
            "hash": hash_result["hash"]
        }
    }

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
