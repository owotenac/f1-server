
from requests import session

import race_picture
import fetch
import asyncio
from config import OPENF1_BASE_URL
from firestore_client import FirestoreClient
from fastapi import HTTPException
from datetime import datetime, timezone
from race_data import race_data 
import copy
import constructors_picture
import drivers_picture


def parse_dt(s: str) -> datetime:
    return datetime.fromisoformat(s).astimezone(timezone.utc)

def storeRaces(year: int):
    try:
        params = {
            'year': year
        }
        response = asyncio.run(fetch.api_call(f'{OPENF1_BASE_URL}/v1/meetings', params=params))

        if (response.get("status_code") != 200):
            raise HTTPException(status_code=response.get("status_code"), detail=f"Failed to storeRaces: {str(response.get('error'))}")
        
        response = response["data"]
        for race in response:
            #hack 2026 2 GP are still in openF1 but will not take place
            if (race['meeting_key'] == 1282 or race['meeting_key'] == 1283):
                continue
            pictureURL = race_picture.racePictureURLs.get(race['location'], "")
            race['pictureURL'] = pictureURL
            #get sessions for each
            raceSessions = storeSessions(race["meeting_key"])
            race['race_sessions'] = raceSessions
            #update date
            race['date_start']= parse_dt(race["date_start"])
            race['date_end']= parse_dt(race["date_end"])
            #get info from race_data 
            if race['location'] in race_data:
                circuit_info = race_data[race['location']]
                race['circuit_length_km'] = circuit_info['circuit_length_km']
                race['number_of_laps'] = circuit_info['number_of_laps']
                race['race_distance_km'] = circuit_info['race_distance_km']
                race['number_of_corners'] = circuit_info['number_of_corners']
                race['fastest_lap'] = circuit_info['fastest_lap']
            else:
                print(f"No circuit info found for {race['location']}")

                
            #store races
            FirestoreClient().client.collection('races').document(str(race["meeting_key"])).set(race)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get races: {str(e)}")
    
    return response

def storeSessions(meeting_key: int):
    try:
        params = {
            'meeting_key': meeting_key
        }
        response = asyncio.run(fetch.api_call(f'{OPENF1_BASE_URL}/v1/sessions', params=params))

        if (response.get("status_code") != 200):
            raise HTTPException(status_code=response.get("status_code"), detail=f"Failed to get team data: {str(response.get('error'))}")
        
        response = response["data"]
        raceSessions = {}
        for session in response:
            session['status'] = 'pending'
            FirestoreClient().client.collection('sessions').document(f'{meeting_key}-{session["session_key"]}').set(session)
            raceSessions[session['session_name']] = session['session_key']

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get session: {str(e)}")
    
    return raceSessions

async def storeSessionsResults(meeting_key: int, session_key: int):
    try:
        params = {
            'session_key': session_key
        }
        session_result = {}

        response = await fetch.api_call(f'{OPENF1_BASE_URL}/v1/session_result', params=params)

        if (response.get("status_code") != 200):
            raise HTTPException(status_code=response.get("status_code"), detail=f"Failed to get session results: {str(response.get('error'))}")
        
        response = response["data"]
        #then we retrieve the driver info
        drivers = await fetch.api_call(f'{OPENF1_BASE_URL}/v1/drivers', params=params)
        if (drivers.get("status_code") != 200):
            raise HTTPException(status_code=drivers.get("status_code"), detail=f"Failed to get session results drivers: {str(drivers.get('error'))}")
        
        drivers = drivers["data"]
        #create a map of driver id to driver info
        driver_map = {driver['driver_number']: driver for driver in drivers}
        #enrich the response with driver info     
        for result in response:
            driver_id = result['driver_number']
            if driver_id in driver_map:
                result['driver_info'] = driver_map[driver_id]

        session_result['results'] = response #because it's an array
        FirestoreClient().client.collection('session_results').document(f'{meeting_key}-{session_key}').set(session_result)

        #then update status to done
        session = FirestoreClient().client.collection('sessions').document(f'{meeting_key}-{session_key}')
        session.update({'status': 'done'})

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get store session: {str(e)}")
    
    return session_result 


async def store_drivers_standing_async(year: int):
    try:
        params = {"year": year}
        baseURL = f'https://api.jolpi.ca/ergast/f1/{year}/driverstandings/'
        response = await fetch.api_call(baseURL, params=params)

        if (response.get("status_code") != 200):
            raise HTTPException(status_code=response.get("status_code"), detail=f"Failed to get drivers standings: {str(response.get('error'))}")

        simplifiedResponse = copy.deepcopy(
            response["data"]['MRData']['StandingsTable']['StandingsLists'][0]
        )

        for driver in simplifiedResponse['DriverStandings']:
            driver["Driver"] = drivers_picture.driversPictureInfo.get(driver["Driver"]["code"], {})
            team_id = driver["Constructors"][0]["constructorId"]
            team = constructors_picture.contructorsInfo.get(team_id, {})
            driver["Constructors"] = team

        FirestoreClient().client.collection('drivers_standing').document(f'{year}').set(simplifiedResponse)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get drivers standings: {str(e)}")

    return simplifiedResponse


def store_drivers_standing(year: int):
    """
    Sync wrapper used by sync FastAPI routes / scripts.
    (The cron scheduler must call `store_drivers_standing_async` instead.)
    """
    try:
        return asyncio.run(store_drivers_standing_async(year))
    except RuntimeError as e:
        # Most common case: called from within an existing event loop.
        raise HTTPException(
            status_code=500,
            detail=(
                "store_drivers_standing() was called from an async context. "
                "Use await store_drivers_standing_async(year) instead. "
                f"Original error: {e}"
            ),
        )