import sqlite3
import json

def check_user_1_full():
    conn = sqlite3.connect('tutor_app.db')
    cursor = conn.cursor()
    cursor.execute("SELECT profile_data, completed_topics FROM learners WHERE user_id = '1'")
    row = cursor.fetchone()
    if row:
        profile = json.loads(row[0])
        completed = json.loads(row[1])
        print("--- COMPLETED TOPICS ---")
        print(completed)
        print("\n--- CURRICULUM ---")
        print(json.dumps(profile.get('curriculum_plan'), indent=2))
        print("\n--- INDICES ---")
        print(f"Module Index: {profile.get('current_module_index')}")
        print(f"Topic Index: {profile.get('current_topic_index')}")
    conn.close()

if __name__ == "__main__":
    check_user_1_full()
