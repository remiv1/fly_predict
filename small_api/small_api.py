from fastapi import FastAPI

app = FastAPI(
    title="Small API",
    description="API responsable de des discutions Front <> Big API pour le projet Datascientest DE mai25 airlines",
    version="0.1"
)

@app.get("/")
async def root():
    return {"message": "Hello world"}