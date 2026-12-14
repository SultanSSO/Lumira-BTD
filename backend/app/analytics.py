from sqlalchemy.orm import Session

from .models import Event


def log_event(db: Session, name: str, user_id: int | None = None, **props) -> None:
    """Tambah event analitik ke transaksi aktif. Caller yang melakukan commit."""
    db.add(Event(name=name, user_id=user_id, props=props))
