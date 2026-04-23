import sqlite3
import json

def check_user_1():
    conn = sqlite3.connect('tutor_app.db')
    cursor = conn.cursor()
    cursor.execute("SELECT profile_data, completed_topics FROM learners WHERE user_id = '1'")
    row = cursor.fetchone()
    if row:
        profile = json.loads(row[0])
        completed = json.loads(row[1])
        print("--- COMPLETED TOPICS ---")
        print(completed)
        print("\n--- CURRICULUM STAGES ---")
        stages = profile.get('curriculum_plan', {}).get('learning_stages', [])
        for s in stages:
            print(f"Stage {s.get('stage')}: {s.get('stage_name')}")
    conn.close()

if __name__ == "__main__":
    check_user_1()
