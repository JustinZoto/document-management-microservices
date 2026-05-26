DROP TABLE IF EXISTS users;

CREATE TABLE users (
    first_name TEXT,
    last_name TEXT,
    username TEXT,
    email_address TEXT,
    salt TEXT,
    pass_hash TEXT,
    group_name TEXT
);