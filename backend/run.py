"""Run backend server."""

import os

import uvicorn

if __name__ == "__main__":
    reload = os.getenv("RELOAD", "false").lower() in ("1", "true", "yes")
    print("Starting API: http://127.0.0.1:8000")
    print("API Docs:  http://127.0.0.1:8000/docs")
    if reload:
        print("Reload mode ON (set RELOAD=false to avoid duplicate processes on Windows)")
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=reload)
