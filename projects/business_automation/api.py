from fastapi import FastAPI

app = FastAPI(
    title="AI Business Agent API",
    description="API for AI-powered business automation",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "AI Business Agent API is running!"
    }