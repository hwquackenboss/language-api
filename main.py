import os
import psycopg2
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Field, Session, SQLModel, create_engine, select
from sqlalchemy.engine import make_url
from dotenv import load_dotenv

# Models
class Language(SQLModel, table=True):
  language_id: str | None = Field(default = None, primary_key=True)
  language_name: str = Field(index=True)
  family: str | None = Field(index=True)
  speaker_count: int | None = Field(index=True)
  status_id: int | None = Field(index=True)

class Languoid(SQLModel, table=True):
  languoid_id: str | None = Field(default=None, primary_key=True)
  languoid_name: str | None = Field(index=True)
  level: str | None = Field(index=True)
  parent: str | None = Field(index=True)
  iso: str | None = Field(index=True)
  latitude: float = Field(index=True)
  longitude: float = Field(index=True)

class Country(SQLModel, table=True):
  country_id: str | None = Field(default=None, primary_key=True)
  country_name: str | None = Field(index=True)
  region_id: int | None = Field(index=True)
  gdp_pc: int | None = Field(index=True)
  population: int | None = Field(index=True)
  pop_density: float | None = Field(index=True)
  literacy_rate: float | None = Field(index=True)
  phones_per_k: float | None = Field(index=True)


# DB Config
load_dotenv()

db_url = os.getenv("DATABASE_URL")
if db_url is None:
  raise RuntimeError("DATABASE_URL environment variable is not set")

db_url = make_url(db_url)
if db_url.drivername in ("postgresql", "postgresql+psycopg"):
  db_url = db_url.set(drivername="postgresql+psycopg2")

engine = create_engine(db_url, echo=True, pool_pre_ping=True)

def create_db_and_tables():
  SQLModel.metadata.create_all(engine)

def get_session():
  with Session(engine) as session:
    yield session

SessionDep = Annotated[Session, Depends(get_session)]

app = FastAPI(dependencies=[Depends(create_db_and_tables, scope="lifespan")])


# Language Endpoints
@app.get("/language/")
def read_languages(
  session: SessionDep,
  offset: int = 0,
  limit: Annotated[int, Query(le=100)] = 100,
) -> list[Language]:
  languages = session.exec(select(Language).offset(offset).limit(limit)).all()
  return list(languages)

@app.get("/language/{language_id}")
def read_language(language_id: str, session: SessionDep) -> Language:
  language = session.get(Language, language_id)
  if not language:
    raise HTTPException(status_code=404, detail="Language not found")
  return language


# Languoid Endpoints
@app.get("/languoid/")
def read_languoids(
session: SessionDep,
  offset: int = 0,
  limit: Annotated[int, Query(le=100)] = 100,
) -> list[Languoid]:
  languoids = session.exec(select(Languoid).offset(offset).limit(limit)).all()
  return list(languoids)

@app.get("/languoid/{languoid_id}")
def read_languoid(languoid_id: str, session: SessionDep) -> Languoid:
  languoid = session.get(Languoid, languoid_id)
  if not languoid:
    raise HTTPException(status_code=404, detail="Languoid not found")
  return languoid


# Country Endpoints
@app.get("/country/")
def read_countries(
  session: SessionDep,
  offset: int = 0,
  limit: Annotated[int, Query(le=100)] = 100,
) -> list[Country]:
  countries = session.exec(select(Country).offset(offset).limit(limit)).all()
  return list(countries)

@app.get("/country/{country_id}")
def read_country(country_id: str, session: SessionDep) -> Country:
  country = session.get(Country, country_id)
  if not country:
    raise HTTPException(status_code=404, detail="Country not found")
  return country