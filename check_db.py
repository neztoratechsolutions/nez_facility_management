from sqlalchemy import text, inspect

from app.database import engine

print("Connected to:", engine.url.render_as_string(hide_password=True))

with engine.connect() as conn:
    info = conn.execute(text("SELECT current_database(), current_schema(), inet_server_port()")).fetchone()
    print("Database:", info[0], "| Schema:", info[1], "| Port:", info[2])

columns = [c["name"] for c in inspect(engine).get_columns("users")]
print("\nusers columns BEFORE:", columns)

SQL = [
    "ALTER TABLE users ADD COLUMN IF NOT EXISTS business_name VARCHAR(200)",
    "ALTER TABLE users ADD COLUMN IF NOT EXISTS whatsapp_number VARCHAR(20)",
    "ALTER TABLE users ADD COLUMN IF NOT EXISTS business_address TEXT",
    "ALTER TABLE users ADD COLUMN IF NOT EXISTS service_areas TEXT",
    "ALTER TABLE users ADD COLUMN IF NOT EXISTS description TEXT",
    "DROP TABLE IF EXISTS vendor_profiles",
]

with engine.begin() as conn:
    for sql in SQL:
        conn.execute(text(sql))
        print("Done:", sql)

columns = [c["name"] for c in inspect(engine).get_columns("users")]
print("\nusers columns AFTER:", columns)

if "business_name" in columns:
    print("\nSUCCESS: business_name column is there now")
else:
    print("\nFAILED: business_name still missing")