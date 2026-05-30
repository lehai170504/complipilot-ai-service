from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.evidence import router as evidence_router
from app.api.routes.compliance import router as compliance_router
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    docs_url="/docs",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {
        "status": "UP",
        "service": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env,
    }


app.include_router(evidence_router, prefix=settings.api_prefix)
app.include_router(compliance_router, prefix=settings.api_prefix)