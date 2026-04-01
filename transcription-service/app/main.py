from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router as api_router

app = FastAPI(
    title="Transcription Service",
    description="A microservice for transcribing audio/video files",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(api_router, prefix="/v1")

@app.get("/")
async def root():
    return {"message": "Transcription Service API"}

@app.get("/health")
async def health():
    return {"status": "healthy"}