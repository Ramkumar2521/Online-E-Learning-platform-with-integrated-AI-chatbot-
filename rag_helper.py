import os
import mysql.connector
import numpy as np
import ast
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# OpenAI client
client = OpenAI(api_key=os.getenv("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"))

# MySQL credentials from .env
DB_HOST = os.getenv("MYSQL_HOST", "localhost")
DB_USER = os.getenv("MYSQL_USER", "root")
DB_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
DB_NAME = os.getenv("MYSQL_DATABASE", "elearn")

def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def search_all_sources(query):
    # Connect to MySQL
    conn = mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME
    )
    cursor = conn.cursor(dictionary=True)

    # Embed user query
    q_emb = client.embeddings.create(
        model="text-embedding-3-small",
        input=query
    ).data[0].embedding

    best_result = {"score": -1, "source": None, "content": None}

    # Helper function to check embeddings
    def check_embeddings(table_embed, table_data, id_col, title_col, desc_col, source_name):
        cursor.execute(f"SELECT {id_col}, embedding FROM {table_embed}")
        for row in cursor.fetchall():
            emb = np.array(ast.literal_eval(row["embedding"]))
            score = cosine_similarity(q_emb, emb)
            if score > best_result["score"]:
                cursor.execute(f"SELECT {title_col}, {desc_col} FROM {table_data} WHERE {id_col}=%s", (row[id_col],))
                fetch = cursor.fetchone()
                if fetch:
                    title, desc = fetch
                    best_result.update({
                        "score": score,
                        "source": source_name,
                        "content": f"{title}: {desc}"
                    })

    # Check courses
    check_embeddings("course_embeddings", "course", "course_id", "course_name", "course_desc", "course")

    # Check blogs
    check_embeddings("blog_embeddings", "blog", "blog_id", "b_title", "b_dec", "blog")

    # Check quiz questions
    cursor.execute("SELECT ques_id, embedding FROM question_embeddings")
    for row in cursor.fetchall():
        emb = np.array(ast.literal_eval(row["embedding"]))
        score = cosine_similarity(q_emb, emb)
        if score > best_result["score"]:
            cursor.execute("SELECT question, answer FROM add_ques WHERE id=%s", (row["ques_id"],))
            fetch = cursor.fetchone()
            if fetch:
                q, ans = fetch
                best_result.update({
                    "score": score,
                    "source": "question",
                    "content": f"Q: {q}\nA: {ans}"
                })

    conn.close()
    return best_result
