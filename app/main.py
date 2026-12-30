from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import API_V1_STR
from app.core.security import verify_api_key
from app.api.v1.endpoints.reading import router as reading_router
from app.api.v1.endpoints.health import router as health_router

app = FastAPI(
    title="BookDog backend",
    version="1.0.0",
)

# Configurar orígenes permitidos para CORS (y así permitir que el frontend pueda llamar los endpoints de esta API)
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:8081",
    "http://127.0.0.1:8081",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(reading_router, prefix=API_V1_STR, dependencies=[Depends(verify_api_key)])
app.include_router(health_router, prefix=API_V1_STR, dependencies=[Depends(verify_api_key)])


@app.get("/")
def read_root():
    return {"message": "BookDog API"}
