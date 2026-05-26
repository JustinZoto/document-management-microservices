import sqlite3
import json
import os
import hashlib
from flask import Flask, request
import requests
#code taken from project1
app = Flask(__name__)
db_name = "documents.db"
sql_file = "docs.sql"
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
def get_doc_path(filename):
    return filename
def jwt_to_username(jwt):
    verify = requests.get(
        "http://users:5000/verify_jwt",
        headers = {"Authorization": jwt}
        ).json()
    if verify["status"] != 1:
        return None
    return verify["username"]
def username_to_group(username):
    result = requests.get(
        "http://users:5000/get_group",
        params={"username": username}
        ).json()
    if result["status"] != 1:
        return None
    return result["group"]
def group_has_access(filename,group_name):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT groups FROM docs WHERE filename = ?",
        (filename,)
    )
    result = cursor.fetchone()
    conn.close()
    if not result:
        return False
    groups_json = result[0]
    groups_dict = json.loads(groups_json)
    return group_name in groups_dict.values()
@app.route('/create_document', methods=['POST'])
def create_document():
    jwt = request.headers.get('Authorization')
    username = jwt_to_username(jwt)
    if username is None:
        return {"status": 2}
    filename = request.form.get('filename')
    body = request.form.get('body')
    groups = request.form.get('groups')
    with open(get_doc_path(filename), "w", newline= "\n") as f:
        f.write(body)
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR REPLACE INTO docs(filename, groups) VALUES (?,?)",
        (filename, groups)
    )
    conn.commit()
    conn.close()
    requests.post(
        "http://logs:5000/add_log",
        data = {
            "event": "document_creation",
            "username": username,
            "filename": filename
        }
    )
    return {"status": 1}
@app.route('/edit_document', methods=['POST'])
def edit_document():
    jwt = request.headers.get('Authorization')
    username = jwt_to_username(jwt)
    if username is None:
        return {"status": 2}
    filename = request.form.get('filename')
    body = request.form.get('body')
    group_name = username_to_group(username)
    if group_name is None:
        return {"status": 3}
    if not group_has_access(filename, group_name):
        return {"status": 3}
    with open(get_doc_path(filename), "a", newline = "\n") as f:
        f.write(body)
    requests.post(
        "http://logs:5000/add_log",
        data = {
            "event": "document_edit",
            "username": username,
            "filename": filename
        }
    )
    return {"status": 1}
@app.route('/check_document_access', methods=['GET'])
def check_document_access():
    jwt = request.headers.get('Authorization')
    username = jwt_to_username(jwt)
    if username is None:
        return {"status": 2}
    filename = request.args.get('filename')
    group_name = username_to_group(username)

    if group_name is None:
        return {"status": 3}
    if not group_has_access(filename, group_name):
        return {"status": 3}
    return {"status": 1}
@app.route('/get_hash', methods=['GET'])
def get_hash():
    filename = request.args.get('filename')
    with open(get_doc_path(filename), "rb") as f:
        file_hash = hashlib.sha256(f.read()).hexdigest()
    return {"status": 1, "hash": file_hash}
         
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

