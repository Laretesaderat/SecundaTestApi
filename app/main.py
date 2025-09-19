from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text
from .routers import organizations, buildings, activities
from .database import engine, Base, get_db

app = FastAPI(
    title="Organization Directory API",
    description="REST API для справочника организаций, зданий и видов деятельности",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(organizations.router)
app.include_router(buildings.router)
app.include_router(activities.router)

@app.get("/")
def read_root():
    return {"message": "Organization Directory API"}

@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        # Простая проверка подключения к БД с использованием text()
        db.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": "disconnected", "error": str(e)}

@app.on_event("startup")
async def startup():
    # Create database tables
    try:
        Base.metadata.create_all(bind=engine)
        print("Database tables created successfully")
    except Exception as e:
        print(f"Error creating database tables: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)