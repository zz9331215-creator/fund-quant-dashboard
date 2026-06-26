"""Run backend server."""

import uvicorn

if __name__ == "__main__":
    print("Starting API: http://127.0.0.1:8000")
    print("API Docs:  http://127.0.0.1:8000/docs")
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
