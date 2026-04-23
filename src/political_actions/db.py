from __future__ import annotations

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from political_actions.config import get_settings
from political_actions.models import Actor, Base


ACTOR_INFLUENCE = {
    "president": 5.0,
    "vice_president": 4.5,
    "senate_leadership": 4.5,
    "house_leadership": 4.5,
    "senator": 3.5,
    "representative": 3.0,
    "governor": 4.0,
    "federal_agency": 4.0,
    "state_agency": 2.5,
    "cabinet": 4.2,
}



def get_engine():
    settings = get_settings()
    return create_engine(settings.database_url, future=True)



def get_session_factory() -> sessionmaker[Session]:
    return sessionmaker(bind=get_engine(), future=True, expire_on_commit=False)



def init_db() -> None:
    engine = get_engine()
    Base.metadata.create_all(engine)



def get_or_create_actor(session: Session, actor_name: str, actor_type: str, chamber_or_state: str | None = None) -> Actor:
    stmt = select(Actor).where(Actor.actor_name == actor_name, Actor.actor_type == actor_type)
    actor = session.execute(stmt).scalar_one_or_none()
    if actor is not None:
        return actor

    influence = ACTOR_INFLUENCE.get(actor_type, 1.0)
    actor = Actor(
        actor_name=actor_name,
        actor_type=actor_type,
        chamber_or_state=chamber_or_state,
        influence_base=influence,
        is_active=True,
    )
    session.add(actor)
    session.flush()
    return actor
