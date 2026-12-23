from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import open_pool, close_pool
from app.auth.router import router as auth_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    open_pool()
    yield
    close_pool()    


app = FastAPI(title="Planner Service", lifespan=lifespan)

app.include_router(auth_router)