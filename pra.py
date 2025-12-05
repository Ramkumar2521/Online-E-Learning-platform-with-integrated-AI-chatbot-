import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",  # or your password
    database="elearn"
)
print("Connected to MySQL!")
conn.close()
