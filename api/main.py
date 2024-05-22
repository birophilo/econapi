from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# from api.config import get_settings
from api.routers import fetch_data
from db import models
from db.database import get_db_engine

engine = get_db_engine()

models.Base.metadata.create_all(bind=engine)

# settings = get_settings()


def create_application() -> FastAPI:
    application = FastAPI()

    # Track/untrack wallet in database (and add/remove subscription if Cryptoapis source)
    application.include_router(fetch_data.router)

    return application


app = create_application()


origins = [
    "http://localhost",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
