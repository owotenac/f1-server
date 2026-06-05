from fastapi.concurrency import asynccontextmanager

from races import getRaces
from store import storeRaces, storeSessionsResults, store_drivers_standing
from sessions import getSessions 
from session_result import get_session_result, getLastResults, getNextGP
from drivers_standing import drivers_standing
from constructors_standing import constructors_standing   
from briefing import generate_briefing, get_briefing, raceData

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from cron import scheduler, rehydrate_scheduler
import logging
logging.basicConfig(level=logging.DEBUG)
                    
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    scheduler.start()
    await rehydrate_scheduler()
    
    logging.info("Server is up and running!")
    print("Server is up and running!")
    yield 
    
    # Shutdown
    scheduler.shutdown()


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST", "PUT", "OPTIONS", "DELETE"],
    allow_headers=["Content-Type"],
)

@app.get("/")
def index():
    return "Ready"


app.add_api_route('/api/v1/meetings', getRaces, methods=["GET"])
app.add_api_route('/api/v1/sessions', getSessions, methods=["GET"])
app.add_api_route('/api/v1/getLastResults', getLastResults, methods=["GET"])
app.add_api_route('/api/v1/getNextGP', getNextGP, methods=["GET"])

app.add_api_route('/api/v1/session_result', get_session_result,  methods=["GET"])
app.add_api_route('/api/v1/drivers_standing', drivers_standing,  methods=["GET"])
app.add_api_route('/api/v1/constructors_standing', constructors_standing,  methods=["GET"])

app.add_api_route('/api/v1/storeRaces', storeRaces, methods=["POST"])
app.add_api_route('/api/v1/storeSessionsResults', storeSessionsResults, methods=["POST"])
app.add_api_route('/api/v1/storeDriversStanding', store_drivers_standing, methods=["POST"])

app.add_api_route('/api/v1/generate-briefing', generate_briefing, methods=["POST"])
app.add_api_route('/api/v1/raceData', raceData, methods=["GET"])


app.add_api_route('/api/v1/briefing', get_briefing, methods=["GET"])


def main():
    uvicorn.run("main:app", host="0.0.0.0", port=5001, reload=True)

if __name__ == "__main__":
    main()