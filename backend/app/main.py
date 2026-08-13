from fastapi import FastAPI

app = FastAPI(title="JewelVision API")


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