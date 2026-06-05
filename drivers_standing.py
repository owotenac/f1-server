import asyncio
from firestore_client import FirestoreClient
from fastapi import HTTPException

def drivers_standing(year : int):
    try:
        standings = FirestoreClient().client.collection('drivers_standing').document(str(year)).get()
        return standings.to_dict()

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get drivers standing: {str(e)}")