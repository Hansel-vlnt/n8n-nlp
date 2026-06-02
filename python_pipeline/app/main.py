from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# from app.api import routes

app = FastAPI(
    title="NLP Pipeline API",
    description="API for Automatic Question Generation and Validation using NLP",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Nanti kita akan uncomment baris ini setelah file routes.py diisi
# app.include_router(routes.router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {
        "status": "success",
        "message": "NLP Pipeline API is running! 🚀"
    }

@app.get("/health")
def health_check():
    return {"status": "ok"}
