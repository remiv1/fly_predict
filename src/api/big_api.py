from fastapi import FastAPI
from fastapi import BackgroundTasks, FastAPI
from functions.lufthansa_api import retrieve_flights
from typing import Dict, Any

app = FastAPI(
    title="Big API",
    description="API responsable de des discutions Small API <> Base de données pour le projet Datascientest DE mai25 airlines",
    version="0.1"
)

def write_notification(email: str, message: str = ""): #Exemple de fonction de fond
    with open("log.txt", mode="w") as email_file:
        content = f"notification for {email}: {message}"
        email_file.write(content)

@app.post("/send-notification/{email}") #Exmeple d'enpoint de foonction de fond
async def send_notification(email: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(write_notification, email, message="some notification")
    return {"message": "Notification sent in the background"}

@app.post("/inject-lufthansa-flights")
async def inject_lufthansa_flights() -> Dict[str, Any]:
    
    result = retrieve_flights()
    if not result:
        return {"success": False, "details": "No flights retrieved or an error occurred."}
    else:
        return {"success": all(result), "details": result}