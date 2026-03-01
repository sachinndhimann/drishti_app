from collections import defaultdict
from random import shuffle

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.models.recommendation import Recommendation

DEFAULT_MIN_ITEMS = 3
DEFAULT_MAX_ITEMS = 5


def _query_recommendations(db: Session, themes: list[str]) -> list[Recommendation]:
    statement: Select[tuple[Recommendation]] = select(Recommendation).where(Recommendation.is_active.is_(True))
    if themes:
        statement = statement.where(Recommendation.theme.in_(themes))
    return list(db.scalars(statement).all())


def pick_recommendations(
    db: Session,
    themes: list[str],
    minimum: int = DEFAULT_MIN_ITEMS,
    maximum: int = DEFAULT_MAX_ITEMS,
) -> list[Recommendation]:
    candidates = _query_recommendations(db, themes)
    if not candidates and themes:
        candidates = _query_recommendations(db, [])
    if not candidates:
        return []

    deduped_by_content: dict[str, Recommendation] = {}
    for recommendation in candidates:
        deduped_by_content.setdefault(recommendation.content.strip().lower(), recommendation)

    grouped: dict[str, list[Recommendation]] = defaultdict(list)
    for recommendation in deduped_by_content.values():
        grouped[recommendation.type].append(recommendation)

    for recs in grouped.values():
        shuffle(recs)

    ordered_types = ["quote", "action", "teaching", "silent_practice"]
    selected: list[Recommendation] = []
    seen_ids: set[int] = set()

    while len(selected) < maximum:
        made_progress = False
        for recommendation_type in ordered_types:
            items = grouped.get(recommendation_type, [])
            while items:
                candidate = items.pop()
                if candidate.id in seen_ids:
                    continue
                selected.append(candidate)
                seen_ids.add(candidate.id)
                made_progress = True
                break
            if len(selected) >= maximum:
                break
        if not made_progress:
            break

    if len(selected) < minimum:
        overflow = [item for item in deduped_by_content.values() if item.id not in seen_ids]
        shuffle(overflow)
        for item in overflow:
            selected.append(item)
            if len(selected) >= minimum:
                break

    return selected[:maximum]

