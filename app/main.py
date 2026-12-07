from fastapi import FastAPI

from app.routers import admin, attendance, auth, reports

app = FastAPI(title="Attendance API")
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(attendance.router)
app.include_router(reports.router)


@app.get("/health")
def health():
    return {"status": "ok"}
