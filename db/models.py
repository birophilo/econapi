from sqlalchemy import Column, String, Float, DateTime, Integer
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Datapoint(Base):
    __tablename__ = "datapoint"
    pk = Column(Integer, primary_key=True, autoincrement=True)
    id = Column(String)
    name = Column(String)
    datetime = Column(DateTime)
    value = Column(Float)
