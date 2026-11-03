from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes.search import router as search_router
from app.api.routes.images import router as images_router

app = FastAPI(
    title="JewelVision API",
    description="Jewelry image similarity search API",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(search_router)
app.include_router(images_router)   

@app.get("/")
def root():
    return {
        "message": "Welcome to JewelVision API"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }