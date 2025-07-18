from fastapi import FastAPI, Depends, FastAPI, HTTPException, Query

from typing import Optional, List

from sqlmodel import Field, SQLModel, create_engine, Session, select

from contextlib import contextmanager

#Configuration de la connexion à la bdd
database_name = "database.db"
database_url = f"sqlite:///{database_name}"

connect_args = {"check_same_thread": False}
engine = create_engine(database_url, connect_args=connect_args, echo=True)

class Flight(SQLModel, table=True): # table=True indique que c'est une table de base de données
    id: Optional[int] = Field(default=None, primary_key=True)
    flight_number: str = Field(index=True, unique=True, nullable=False)
    origin: str
    destination: str
    status: str = "Scheduled"  # Ex: "Scheduled", "Delayed", "Cancelled", "Landed"
    scheduled_departure: str
    actual_departure: Optional[str] = None
    scheduled_arrival: str
    actual_arrival: Optional[str] = None

@contextmanager
def get_db_session():
    with Session(engine) as session:
        yield session

#Initialisation small_api
app = FastAPI(
    title="Small API",
    description="API responsable de des discutions Front <> Big API pour le projet Datascientest DE mai25 airlines",
    version="0.1"
)


@app.get("/")
async def root():
    return {"message": "Hello world"}

@app.get("/vol/{flight_id}")
async def get_flight_prediction(flight_id: str, db: Session = Depends(get_db_session)):
    flight = db.exec(select(flight_id).where(flight_id.flight_number == flight_id.upper())).first()
    if not flight:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vol {flight_number} non trouvé."
        )
    return flight

@app.get("/flights/{flight_number}", response_model=Flight, summary="Obtenir le statut d'un vol par numéro")
async def get_flight_status(flight_number: str, db: Session = Depends(get_db_session)):
    """
    Récupère le statut détaillé d'un vol en utilisant son numéro de vol.
    """
    flight = db.exec(select(Flight).where(Flight.flight_number == flight_number.upper())).first()
    if not flight:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vol {flight_number} non trouvé."
        )
    return flight