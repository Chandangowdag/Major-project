from database import SessionLocal, ClickstreamEvent
from sqlalchemy.orm import Session
from typing import Dict, Any

class AnalyticsAgent:
    def __init__(self):
        self.db_session = SessionLocal()

    def track_event(self, user_id: str, data: Dict[str, Any]):
        """
        Saves a clickstream event to the database.
        data schema: {topic, time_spent, attempts, hints_used, skipped, score}
        """
        new_event = ClickstreamEvent(
            user_id=str(user_id),
            topic=data.get("topic", "General"),
            time_spent=data.get("time_spent", 0),
            attempts=data.get("attempts", 0),
            hints_used=data.get("hints_used", 0),
            skipped=1 if data.get("skipped") else 0,
            score=data.get("score")
        )
        self.db_session.add(new_event)
        self.db_session.commit()
        self.db_session.refresh(new_event)
        return {"status": "success", "event_id": new_event.id}

    def analyze_behavior(self, user_id: str) -> str:
        """
        Analyzes user's historical events to classify overall behavior.
        """
        events = self.db_session.query(ClickstreamEvent).filter(ClickstreamEvent.user_id == str(user_id)).all()
        return self.classify_events(events)

    def classify_events(self, events: list[ClickstreamEvent]) -> str:
        """
        Classifies a list of events into a behavior category based on:
        - Score-based evaluation
        - Previous attempt tracking (performance drop detection)
        - Classical metrics (hints, time, attempts)
        """
        if not events:
            return "new_learner"

        # Tally metrics
        confusion_count = 0
        disengaged_count = 0
        advanced_count = 0
        struggling_count = 0

        # Sort events by ID (chronological) to detect score drops
        events.sort(key=lambda e: e.id)

        for i, event in enumerate(events):
            score = event.score if event.score is not None else 0
            
            # Rule 1: Performance Drop Detection (Previous vs Current)
            if i > 0:
                prev_score = events[i-1].score if events[i-1].score is not None else 0
                if score < prev_score:
                    struggling_count += 1

            # Rule 2: Multiple attempts + Low score → Confused
            if event.attempts >= 3 and score < 70:
                confusion_count += 1
            
            # Rule 3: High Score (>90) → Advanced
            elif score >= 90:
                advanced_count += 1
            
            # Rule 4: Classical metric fallback
            elif event.attempts >= 3 and event.hints_used >= 1:
                confusion_count += 1
            elif event.time_spent < 30 and event.skipped == 1:
                disengaged_count += 1
            elif event.time_spent < 120 and event.attempts == 1 and event.skipped == 0:
                advanced_count += 1

        scores = {
            "struggling": struggling_count,
            "confused": confusion_count,
            "disengaged": disengaged_count,
            "advanced": advanced_count
        }
        
        predominant = max(scores, key=scores.get)
        if scores[predominant] == 0:
            return "regular"
            
        return predominant

    def __del__(self):
        self.db_session.close()
