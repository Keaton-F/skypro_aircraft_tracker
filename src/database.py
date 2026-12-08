import os

import psycopg2
from psycopg2.extensions import connection


def get_db_connection() -> connection:
    """Создает и возвращает подключение к базе данных PostgreSQL"""
    return psycopg2.connect(
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
    )


def create_tables() -> None:
    """Создает таблицы countries и aeroplanes, если они еще не существуют"""
    commands = (
        """
        CREATE TABLE IF NOT EXISTS countries (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL UNIQUE,
            lamin NUMERIC NOT NULL,
            lamax NUMERIC NOT NULL,
            lomin NUMERIC NOT NULL,
            lomax NUMERIC NOT NULL
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS aeroplanes (
            icao24 VARCHAR(50) PRIMARY KEY,
            callsign VARCHAR(50),
            origin_country VARCHAR(100) NOT NULL,
            velocity NUMERIC,
            country_id INTEGER NOT NULL REFERENCES countries(id)
                ON DELETE CASCADE
        );
        """,
    )

    conn = get_db_connection()

    try:
        with conn.cursor() as cursor:
            for command in commands:
                cursor.execute(command)

        conn.commit()
    except psycopg2.DatabaseError:
        conn.rollback()
        raise
    finally:
        conn.close()
