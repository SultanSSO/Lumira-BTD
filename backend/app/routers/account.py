from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from ..auth import clear_session_cookie, current_user
from ..db import get_db
from ..models import DataReport, Event, Feedback, User

router = APIRouter(prefix="/api/account", tags=["account"])


@router.delete("")
def delete_account(
    response: Response,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    db.query(Feedback).filter(Feedback.user_id == user.id).delete()
    db.query(DataReport).filter(DataReport.user_id == user.id).delete()
    db.query(Event).filter(Event.user_id == user.id).delete()
    db.delete(user)
    db.commit()
    clear_session_cookie(response)
    return {"ok": True, "message": "Akun dan seluruh data telah dihapus"}
