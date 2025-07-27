from fastapi import FastAPI
from fastapi import BackgroundTasks, FastAPI
from functions.functions_database import retrieve_delayed_flights

app = FastAPI(
    title="Big API",
    description="API responsable de des discutions Small API <> Base de données pour le projet Datascientest DE mai25 airlines",
    version="0.1"
)

def write_notification(email: str, message=""): #Exemple de fonction de fond
    with open("log.txt", mode="w") as email_file:
        content = f"notification for {email}: {message}"
        email_file.write(content)

@app.get("/")
async def root():
    return {"message": "Hello world"}

@app.post("/send-notification/{email}") #Exmeple d'enpoint de foonction de fond
async def send_notification(email: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(write_notification, email, message="some notification")
    return {"message": "Notification sent in the background"}

@app.post("/inject-lufthansa-flights")
async def inject_lufthansa_flights():
    
    result = retrieve_delayed_flights()
    return {"success": all(result), "details": result}