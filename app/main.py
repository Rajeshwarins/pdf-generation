from fastapi import FastAPI
from app.routes.pqr_routes import router as pqr_router

app = FastAPI()

app.include_router(pqr_router)