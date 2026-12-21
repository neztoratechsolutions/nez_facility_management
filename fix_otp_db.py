from sqlalchemy import text, inspect

from app.database import engine

columns = [c["name"] for c in inspect(engine).get_columns("users")]

SQL = []
if "reset_token" in columns and "reset_otp" not in columns:
    SQL.append("ALTER TABLE users RENAME COLUMN reset_token TO reset_otp")
if "reset_token_expiry" in columns and "reset_otp_expiry" not in columns:
    SQL.append("ALTER TABLE users RENAME COLUMN reset_token_expiry TO reset_otp_expiry")
SQL.append("ALTER TABLE users ADD COLUMN IF NOT EXISTS reset_otp VARCHAR(255)")
SQL.append("ALTER TABLE users ADD COLUMN IF NOT EXISTS reset_otp_expiry TIMESTAMP")
SQL.append("ALTER TABLE users ADD COLUMN IF NOT EXISTS reset_otp_attempts INTEGER DEFAULT 0")
SQL.append("UPDATE users SET reset_otp = NULL, reset_otp_expiry = NULL, reset_otp_attempts = 0")

with engine.begin() as conn:
    for sql in SQL:
        conn.execute(text(sql))
        print("Done:", sql)

columns = [c["name"] for c in inspect(engine).get_columns("users")]
print("\nusers columns:", columns)
print("SUCCESS" if "reset_otp_attempts" in columns else "FAILED")