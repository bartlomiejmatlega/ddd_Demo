import uvicorn

def main() -> None:
    uvicorn.run(
        "demo.presentation.api.routes:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
