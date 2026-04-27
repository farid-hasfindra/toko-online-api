from fastapi import FastAPI
from app.core.config import settings

from app.modules.auth_service.router import router as auth_router
from app.modules.product_service.router import router as product_router
from app.modules.order_service.router import router as order_router
from app.modules.payment_service.router import router as payment_router

def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        openapi_url=f"{settings.API_V1_STR}/openapi.json",
    )
    
    @app.get("/healthz", tags=["Health"])
    async def health_check():
        return {"status": "ok", "app": settings.PROJECT_NAME}

    # Register routers here
    app.include_router(auth_router, prefix=settings.API_V1_STR)
    app.include_router(product_router, prefix=settings.API_V1_STR)
    app.include_router(order_router, prefix=settings.API_V1_STR)
    app.include_router(payment_router, prefix=settings.API_V1_STR)

    return app

app = create_app()
