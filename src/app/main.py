from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from .database import async_engine, BaseORMModel
from .routers import posts, users, auths, votes


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await async_engine.dispose()


origins = [
    "http://localhost:3000",      # Для React/Vue
    "http://127.0.0.1:5500",      # Для Live Server
    "http://localhost:8080",      # Для других фреймворков
]
app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(posts.router)
app.include_router(users.router)
app.include_router(auths.router)
app.include_router(votes.router)

@app.get("/")
async def root():
    return {"message": "Hello World ;)"}


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )