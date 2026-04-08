from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from economic_research.agent import ERAAgent

app = FastAPI(title="REIT Market Analyzer API")
agent = ERAAgent()

class QueryRequest(BaseModel):
    prompt: str

class QueryResponse(BaseModel):
    report: str
    audit: str

@app.post("/api/query", response_model=QueryResponse)
def query_agent(request: QueryRequest):
    try:
        res = agent.query(request.prompt)
        parts = res.split("\n\n---\n")
        report = parts[0]
        audit = parts[1] if len(parts) > 1 else ""
        return QueryResponse(report=report, audit=audit)
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
def health():
    return {"status": "healthy"}

# Serve static files
app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    import os
    port = int(os.getenv("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)
