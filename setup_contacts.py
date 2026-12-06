import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

CONTACTS = [
    ("김민수", "justinweon+minsu@gmail.com"),
    ("박지은", "justinweon+jieun@gmail.com"),
    ("이영희", "justinweon+younghee1@gmail.com"),
    ("이영희", "justinweon+younghee2@gmail.com"),  # 동명이인 테스트용
]

with psycopg.connect(os.getenv("DATABASE_URL")) as conn:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            id SERIAL PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        )
    """)
    for name, email in CONTACTS:
        conn.execute(
            "INSERT INTO contacts (name, email) VALUES (%s, %s) ON CONFLICT (email) DO NOTHING",
            (name, email),
        )
    print("주소록 준비 완료 ✅")