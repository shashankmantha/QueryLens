import json
import mysql.connector
from mysql.connector import Error


def load_config():
    try:
        with open("config.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        raise FileNotFoundError(
            "config.json not found. Create it from config.example.json."
        )


def get_connection():
    config = load_config()

    try:
        conn = mysql.connector.connect(
            host=config["host"],
            user=config["user"],
            password=config["password"],
            database=config["database"]
        )
        return conn
    except Error as e:
        print(f"[DB ERROR] Failed to connect: {e}")
        raise


def run_explain(query: str):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("EXPLAIN " + query)
        rows = cursor.fetchall()

        cursor.close()
        conn.close()

        return rows
    
    except Error as e:
        print(f"[DB ERROR] Failed to run EXPLAIN: {e}")
        raise