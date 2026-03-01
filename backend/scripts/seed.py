from sqlalchemy import func, select

from app.db.base import Base
from app.db.session import engine, SessionLocal
from app.models.checkin import CheckInQuestion
from app.models.recommendation import Recommendation

QUESTIONS = [
    {
        "text": "Where in life did I move on autopilot this week, and what was I unwilling to feel?",
        "category": "awareness",
    },
    {
        "text": "What recurring thought drained my energy, and what truth might be hidden underneath it?",
        "category": "mind",
    },
    {
        "text": "When did I seek external noise instead of sitting with silence?",
        "category": "silence",
    },
    {
        "text": "What fear shaped my decisions recently, and what would courage look like right now?",
        "category": "courage",
    },
    {
        "text": "What one compassionate action can I take in the next 24 hours to realign with my values?",
        "category": "integration",
    },
]

RECOMMENDATIONS = [
    ("boredom", "quote", "Boredom is often unlived purpose asking for attention."),
    ("boredom", "action", "Take a 20-minute walk without your phone and observe what arises."),
    ("boredom", "silent_practice", "Sit in silence for 8 minutes and track each urge to escape."),
    ("fear", "quote", "Fear shrinks when seen clearly, not when avoided."),
    ("fear", "action", "Name the worst-case outcome, then write one concrete prevention step."),
    ("fear", "teaching", "Breathe slower than your fear; the body teaches the mind safety."),
    ("insecurity", "quote", "Comparison blinds you to your own unfolding."),
    ("insecurity", "action", "Write three strengths you used this week and where they helped."),
    ("insecurity", "teaching", "Inner worth grows through honest action, not perfect image."),
    ("restlessness", "quote", "Restlessness is untrained attention searching for anchors."),
    ("restlessness", "action", "Practice focused breathing for 4-7-8 cycles, three rounds."),
    ("restlessness", "silent_practice", "Observe your impulses for 5 minutes before acting on any."),
    ("gossip", "quote", "Speech that lowers others lowers the speaker first."),
    ("gossip", "action", "For one day, pause three seconds before discussing anyone absent."),
    ("gossip", "teaching", "Convert judgment into inquiry: what in me reacts so strongly?"),
    ("silence_aversion", "quote", "Silence does not empty you; it introduces you to yourself."),
    ("silence_aversion", "action", "Keep 10 minutes device-free after waking, no audio inputs."),
    ("silence_aversion", "silent_practice", "Close your eyes and witness ambient sounds without labeling."),
]


def seed_questions() -> None:
    with SessionLocal() as db:
        existing_count = db.scalar(select(func.count()).select_from(CheckInQuestion))
        if existing_count:
            return
        for item in QUESTIONS:
            db.add(CheckInQuestion(text=item["text"], category=item["category"], is_active=True))
        db.commit()


def seed_recommendations() -> None:
    with SessionLocal() as db:
        existing_count = db.scalar(select(func.count()).select_from(Recommendation))
        if existing_count:
            return
        for theme, rec_type, content in RECOMMENDATIONS:
            db.add(Recommendation(theme=theme, type=rec_type, content=content, is_active=True))
        db.commit()


def main() -> None:
    Base.metadata.create_all(bind=engine)
    seed_questions()
    seed_recommendations()
    print("Seed complete")


if __name__ == "__main__":
    main()
