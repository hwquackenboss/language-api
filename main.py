import os
import psycopg2
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Field, Session, SQLModel, create_engine, select
from dotenv import load_dotenv

# Models
class Language(SQLModel, table=True):
  language_id: str | None = Field(default = None, primary_key=True)
  language_name: str = Field(index=True)
  family: str | None = Field(index=True)
  speaker_count: int | None = Field(index=True)
  status_id: int | None = Field(index=True)

# DB Config
load_dotenv()

db_url = os.getenv("DATABASE_URL")

engine = create_engine(db_url, echo=True, pool_pre_ping=True)

def create_db_and_tables():
  SQLModel.metadata.create_all(engine)

def get_session():
  with Session(engine) as session:
    yield session

SessionDep = Annotated[Session, Depends(get_session)]

app = FastAPI(dependencies=[Depends(create_db_and_tables, scope="lifespan")])

# Endpoints
@app.get("/language/")
def read_language(
  session: SessionDep,
  offset: int = 0,
  limit: Annotated[int, Query(le=100)] = 100,
) -> list[Language]:
  languages = session.exec(select(Language).offset(offset).limit(limit)).all()
  return languages

@app.get("/language/{language_id}")
def read_language(language_id: str, session: SessionDep) -> Language:
  language = session.get(Language, language_id)
  if not language:
    raise HTTPException(status_code=404, detail="Language not found")
  return language