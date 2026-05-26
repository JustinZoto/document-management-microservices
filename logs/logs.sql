DROP TABLE IF EXISTS logs;

CREATE TABLE logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    event TEXT,
    username TEXT,
    filename TEXT
);