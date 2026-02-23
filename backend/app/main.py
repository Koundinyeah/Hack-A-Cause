from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api import villages, tankers

app = FastAPI(title="Drought Warning & Smart Tanker Management System")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development; refine for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(villages.router)
app.include_router(tankers.router)

@app.get("/")
async def root():
    return {"message": "Welcome to the Drought Warning & Smart Tanker Management API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
