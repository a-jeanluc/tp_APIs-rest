from datetime import datetime

from fastapi import FastAPI, Request

from .routes import router

app = FastAPI(title="Présences scolaires")
app.include_router(router)


@app.middleware("http")
async def timestamp(request: Request, call_next):
    request.state.received_at = datetime.now().astimezone()
    return await call_next(request)
