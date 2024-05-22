from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from db.models import Datapoint


load_dotenv()


def get_db_engine():

    DATABASE_URL = "sqlite:///db.sqlite"
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

    return engine


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=get_db_engine())


# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def save_datapoint(data):

    session = next(get_db())
    datapoint = Datapoint(**data)

    session.add(datapoint)
    session.commit()
