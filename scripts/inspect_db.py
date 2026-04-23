import sqlite3
import json

def check_db():
    conn = sqlite3.connect('tutor_app.db')
    cursor = conn.cursor()
    
    print("--- LEARNERS TABLE ---")
    cursor.execute("SELECT user_id, profile_data, pedagogical_preference, completed_topics FROM learners")
    rows = cursor.fetchall()
    for user_id, profile_data, pedagogy, completed in rows:
        profile = json.loads(profile_data)
        print(f"User: {user_id}, Target Role: {profile.get('target_role')}")
        print(f"  Pedagogy: {pedagogy or 'Default'}")
        print(f"  Completed: {completed}")
        # Check curriculum plan
        curriculum = profile.get('curriculum_plan', {})
        stages = curriculum.get('learning_stages', [])
        if stages:
            print(f"  First Stage Name: {stages[0].get('stage_name')}")
            for skill in stages[0].get('skills', []):
                print(f"    Skill: {skill.get('skill')}")
    
    conn.close()

if __name__ == "__main__":
    check_db()
