import asyncio
import fetch
import constructors_picture
from fastapi import HTTPException
import copy
from cachetools import cached, TTLCache

@cached(cache=TTLCache(maxsize=5, ttl=21600))
def constructors_standing(year: int):

    try: 
        params = {
            'year': year
        }
        baseURL = f'https://api.jolpi.ca/ergast/f1/{year}/constructorstandings/'
        response = asyncio.run(fetch.api_call(baseURL, params=params))

        if (response.get("status_code") != 200):
            raise HTTPException(status_code=response.get("status_code"), detail=f"Failed to get team data: {str(response.get('error'))}")
        # Deep copy pour ne pas muter l'objet en cache
        simplifiedResponse = copy.deepcopy(
            response["data"]["MRData"]['StandingsTable']['StandingsLists'][0]
        )
                #then rename keys to fit with Props in client
        for constructor in simplifiedResponse['ConstructorStandings']:
            #get the team name mapping
            teamID = constructor.get("Constructor", {}).get("constructorId","")
            constructor["Constructor"]["logo_url"] = constructors_picture.contructorsInfo.get(teamID, {}).get("logo_url", "")
            constructor["Constructor"]["color"] = constructors_picture.contructorsInfo.get(teamID, {}).get("color", "")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get team data: {str(e)}")

    return simplifiedResponse