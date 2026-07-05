import logging
import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from models.database import init_db
from routers.export import router as export_router
from routers.outputs import router as outputs_router
from routers.prompts import router as prompts_router
from routers.runs import router as runs_router
from routers.test import router as test_router

load_dotenv()

logging.basicConfig(level=logging.INFO)

ALLOWED_ORIGIN = os.getenv("ALLOWED_ORIGIN", "http://localhost:5173")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await init_db()
    yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[ALLOWED_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(export_router, prefix="/api")
app.include_router(outputs_router, prefix="/api")
app.include_router(prompts_router, prefix="/api")
app.include_router(runs_router, prefix="/api")
app.include_router(test_router, prefix="/api")


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
