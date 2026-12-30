
from fastapi import FastAPI
app = FastAPI(
    title="TraceWeave API",
    description="AI powered investigation platform",
    version="0.1.0"
)

@app.get("/health")
def health_check():
  return {
      "status": "healthy",
      "project": "TraceWeave",
      "message": "BE is running successfully"
  }
