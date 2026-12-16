from datetime import datetime

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from .routes import router
from .service import SchoolNotFound

app = FastAPI(title="Présences scolaires", version="1.0.0")
app.include_router(router)


@app.middleware("http")
async def request_context(request: Request, call_next):
    request.state.received_at = datetime.now().astimezone()
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(SchoolNotFound)
async def school_not_found(request: Request, exc: SchoolNotFound):
    return JSONResponse(status_code=404, content={"detail": str(exc)})
