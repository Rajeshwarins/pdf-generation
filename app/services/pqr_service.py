import httpx
import os
from dotenv import load_dotenv

load_dotenv()

PQR_API_URL = os.getenv("PQR_API_URL")
PQR_API_TIMEOUT = float(os.getenv("PQR_API_TIMEOUT", 60))


async def get_pqr_data(pqr_id: int, auth_header: str = None):

    headers = {
        "Content-Type": "application/json",
    }

    if auth_header:
        headers["Authorization"] = auth_header

    url = f"{PQR_API_URL}/{pqr_id}"

    async with httpx.AsyncClient(timeout=PQR_API_TIMEOUT) as client:
        response = await client.get(url, headers=headers)
        response.raise_for_status()
        return response.json()