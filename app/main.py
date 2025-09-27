import uvicorn
from fastapi import FastAPI
from .presentation.routes import router
from .adapters.db import init_db
app = FastAPI(title="SOLID Webhook Listener")
app.include_router(router)
@app.on_event("startup")
async def on_startup():
    await init_db()
if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)