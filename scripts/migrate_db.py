from database import engine, Base
from sqlalchemy import text

def migrate():
    with engine.connect() as conn:
        print("Checking for 'score' column in 'clickstream_events'...")
        try:
            # Check if column exists
            result = conn.execute(text("PRAGMA table_info(clickstream_events)"))
            columns = [row[1] for row in result]
            
            if "score" not in columns:
                print("Adding 'score' column to 'clickstream_events' table...")
                conn.execute(text("ALTER TABLE clickstream_events ADD COLUMN score INTEGER"))
                conn.commit()
                print("Column 'score' added successfully.")
            else:
                print("Column 'score' already exists.")
        except Exception as e:
            print(f"Migration failed: {e}")

if __name__ == "__main__":
    migrate()
