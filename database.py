import sqlite3


def create_connection():
    conn = sqlite3.connect("meals.db")
    return conn


def create_user_table():
    conn=create_connection()
    cursor=conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT 
    )
    """) 

    conn.commit()
    conn.close()

def create_table():
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS searches (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ingredients TEXT
    )
    """)

    conn.commit()
    conn.close()

