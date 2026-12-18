import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.core.database import Base, engine
from app.core.exceptions import register_exception_handlers
from app.modules.users import models as m1
from app.modules.tickets import models as m2
from app.modules.sla import models as m3
from app.modules.notifications import models as m4
from app.modules.users.router import router as r1
from app.modules.tickets.router import router as r2
from app.modules.sla.router import router as r3
from app.modules.notifications.router import router as r4
from app.modules.sla.service import register_sla_handlers
from app.modules.notifications.service import register_notification_handlers

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
register_sla_handlers()
register_notification_handlers()

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(title="ServiceDesk Core API", version="1.0.0", lifespan=lifespan)
register_exception_handlers(app)
app.include_router(r1)
app.include_router(r2)
app.include_router(r3)
app.include_router(r4)
