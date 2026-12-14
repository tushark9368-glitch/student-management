from db_config import ensure_tables

def create_db():
    ensure_tables()
    print("✅ Database and all tables created successfully!")

if __name__ == "__main__":
    create_db()
