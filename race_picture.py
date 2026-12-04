import asyncio
from urllib.request import urlparse
import requests
import fetch
from config import OPENF1_BASE_URL

height = 400


racePictureURLs = {
'Sakhir' : 'https://media.formula1.com/image/upload/c_fit,h_704/q_auto/v1740000000/common/f1/2026/track/2026tracksakhirdetailed.png',
'Melbourne' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/common/f1/2026/track/2026trackMelbournedetailed.png',
'Shanghai' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/common/f1/2026/track/2026trackShanghaidetailed.png',
'Suzuka' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/common/f1/2026/track/2026trackSuzukadetailed.png',
'Jeddah' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/common/f1/2026/track/2026trackJeddahdetailed.png',
'Miami' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/common/f1/2026/track/2026trackmiamidetailed.png',
'Imola' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/common/f1/2026/track/2026trackImoladetailed.png',
'Monaco' : 'https://media.formula1.com/image/upload/c_fit,h_704/q_auto/v1740000000/common/f1/2026/track/2026trackmontecarlodetailed.png',
'Barcelona' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/common/f1/2026/track/2026trackCatalunyadetailed.png',
'Montréal' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/common/f1/2026/track/2026trackMontréaldetailed.png',
'Spielberg' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/common/f1/2026/track/2026trackSpielbergdetailed.png',
'Silverstone' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/common/f1/2026/track/2026trackSilverstonedetailed.png',
'Spa-Francorchamps' : 'https://media.formula1.com/image/upload/c_fit,h_704/q_auto/v1740000000/common/f1/2026/track/2026trackspafrancorchampsdetailed.png',
'Budapest' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/common/f1/2026/track/2026trackHungaroringdetailed.png',
'Zandvoort' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/common/f1/2026/track/2026trackZandvoortdetailed.png',
'Monza' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/common/f1/2026/track/2026trackMonzadetailed.png',
'Baku' : 'https://media.formula1.com/image/upload/c_fit,h_704/q_auto/v1740000000/common/f1/2026/track/2026trackbakudetailed.png',
'Marina Bay' : 'https://media.formula1.com/image/upload/c_fit,h_704/q_auto/v1740000000/common/f1/2026/track/2026tracksingaporedetailed.png',
'Austin' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/common/f1/2026/track/2026trackAustindetailed.png',
'Mexico City' : 'https://media.formula1.com/image/upload/c_fit,h_704/q_auto/v1740000000/common/f1/2026/track/2026trackmexicocitydetailed.png',
'São Paulo' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/common/f1/2026/track/2026trackInterlagosdetailed.png',
'Las Vegas' : 'https://media.formula1.com/image/upload/c_fit,h_704/q_auto/v1740000000/common/f1/2026/track/2026tracklasvegasdetailed.png',
'Lusail' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/common/f1/2026/track/2026trackLusaildetailed.png',
'Yas Marina' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/common/f1/2026/track/2026trackyasmarinacircuitdetailed.png',
'Miami Gardens' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/common/f1/2026/track/2026trackmiamidetailed.png',
'Monte Carlo' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/content/dam/fom-website/2018-redesign-assets/Circuit%20maps%2016x9/Monaco_Circuit.png',
'Madrid' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/common/f1/2026/track/2026trackMadriddetailed.png',
'Yas Island' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/common/f1/2026/track/2026trackyasmarinacircuitdetailed.png',
'Bahrain' : 'https://media.formula1.com/image/upload/c_fit,h_400/q_auto/v1740000000/content/dam/fom-website/2018-redesign-assets/Circuit%20maps%2016x9/Bahrain_Circuit.png'
}


def extractRacePictureURL(year: int):
    params = {
        'year': year
    }
    response = asyncio.run(fetch.api_call(f'{OPENF1_BASE_URL}/v1/meetings', params=params))
    if (response.get("status_code") != 200):
        raise HTTPException(status_code=response.get("status_code"), detail=f"Failed to get team data: {str(response.get('error'))}")
    
    response = response["data"]
    for r in response:
        pictureURL = getRacesPicture(r)
        print(f"\'{r['location']}\' : \'{pictureURL}\',")


def getRacesPicture(race : dict) -> str:

    year = race['year']

    #first we test with the location
    raceName = race['location'].replace(" ","_").replace("-","_")
    r = testURL1(raceName)
    if r != "": return r
    #then we test with the location for the new url
    r = testURL2(year,raceName)
    if r != "": return r
    
    #then we test with the circuit short name    
    raceName = race['circuit_short_name'].replace(" ","_").replace("-","_")
    r = testURL1(raceName)
    if r != "": return r
    r = testURL2(year,raceName)
    if r != "": return r
    
    #then we test with the country name
    raceName = race['country_name'].replace(" ","_").replace("-","_")
    r = testURL1(raceName)
    if r != "": return r
    r = testURL2(year,raceName)
    if r != "": return r
    
    return ""

def testURL1(raceName: str) -> str:
    baseURL = f'https://media.formula1.com/image/upload/c_fit,h_{height}/q_auto/v1740000000/content/dam/fom-website/2018-redesign-assets/Circuit%20maps%2016x9/{raceName}_Circuit.png'
    response = fetch.is_valid_image_url(baseURL)
    if response['valid'] and response['status_code'] == 200:
        return baseURL
    return ""

def testURL2(year: int, raceName: str) -> str:
    baseURL = f'https://media.formula1.com/image/upload/c_fit,h_{height}/q_auto/v1740000000/common/f1/{year}/track/{year}track{raceName}detailed.png'
    response = fetch.is_valid_image_url(baseURL)
    if response['valid'] and response['status_code'] == 200:
        return baseURL
    return ""


if __name__ == "__main__":
    extractRacePictureURL(2026)
