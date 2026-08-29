import mysql.connector
import os

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "root",
    "database": "cuidado_mascotas",
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def inicializar():
    conn = mysql.connector.connect(
        host=DB_CONFIG["host"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
    )
    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']};")
    cursor.execute(f"USE {DB_CONFIG['database']};")

    sql_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "cuidado_mascotas.sql",
    )

    if os.path.exists(sql_path):
        with open(sql_path, "r", encoding="utf-8") as file:
            sentencias = file.read().split(";")
            for sentencia in sentencias:
                if sentencia.strip():
                    cursor.execute(sentencia)

    conn.commit()
    cursor.close()
    conn.close()
