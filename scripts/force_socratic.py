from memory.learner_store import LearnerStore

def force_socratic(user_id):
    store = LearnerStore()
    learner = store.get_learner(user_id)
    if learner:
        print(f"Forcing Socratic pedagogy for user {user_id}...")
        store.update_learner(user_id=user_id, pedagogy="Socratic Inquiry (Active)")
        print("Done.")
    else:
        print(f"User {user_id} not found.")

if __name__ == "__main__":
    force_socratic("1")
