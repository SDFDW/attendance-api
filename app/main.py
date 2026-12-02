from fastapi import FastAPI

app = FastAPI(title="Attendance API")

@app.get("/health")
def health():
    return {"status": "ok"}