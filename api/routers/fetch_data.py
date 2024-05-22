from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db.database import get_db
from db.models import Datapoint
from db.schemas import DatapointSchema


router = APIRouter()


@router.get("/data", status_code=200)
async def fetch_data(session: Session = Depends(get_db)):

    data_sqla = session.query(Datapoint).all()
    data = [DatapointSchema.from_orm(d) for d in data_sqla]

    return data
