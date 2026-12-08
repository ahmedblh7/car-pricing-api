"""FastAPI application exposing the pricing models.

Usage: uv run uvicorn pricing.api.main:app
"""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse

from pricing import config
from pricing.api.schemas import (
    EXAMPLE_CONTRACT,
    Amount,
    Contract,
    Error,
    Frequency,
    Health,
    Premium,
)
from pricing.predict import (
    OutOfDomainError,
    load_models,
    predict_amount,
    predict_frequency,
    predict_premium,
)


async def _invalid_input(request: Request, error: RequestValidationError) -> JSONResponse:
    # The received value is not echoed: NaN or Infinity cannot be written back as JSON.
    details = [{key: item[key] for key in ["loc", "msg", "type"]} for item in error.errors()]
    return JSONResponse(status_code=422, content={"detail": details})


async def _out_of_domain(request: Request, error: OutOfDomainError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": str(error)})


INVALID_RESPONSE = {
    422: {
        "model": Error,
        "description": "Invalid contract, or outside the range the models can price",
    }
}


def _keep_null_in_example(app: FastAPI) -> None:
    """FastAPI drops null values from the schema, which would break the Swagger example."""
    generate = app.openapi

    def openapi() -> dict:
        schema = generate()
        schema["components"]["schemas"]["Contract"]["examples"] = [EXAMPLE_CONTRACT]
        return schema

    app.openapi = openapi


def create_app(models_dir: Path = config.MODELS_DIR) -> FastAPI:
    """Build the application. It refuses to start if the models cannot be loaded."""

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.models = load_models(models_dir)
        yield

    app = FastAPI(
        title="Car insurance pricing API",
        description="Claim frequency, claim amount and pure premium for one contract.",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.add_exception_handler(RequestValidationError, _invalid_input)
    app.add_exception_handler(OutOfDomainError, _out_of_domain)

    @app.get("/", include_in_schema=False)
    def root():
        return RedirectResponse("/docs")

    @app.get("/health", response_model=Health, summary="Health check")
    def health():
        """Tells whether the application is running."""
        return {"status": "ok"}

    @app.post(
        "/predict_frequency",
        response_model=Frequency,
        summary="Claim frequency",
        responses=INVALID_RESPONSE,
    )
    def frequency(contract: Contract, request: Request):
        """Probability that the contract has at least one claim."""
        return {"frequency": predict_frequency(request.app.state.models, contract.model_dump())}

    @app.post(
        "/predict_amount",
        response_model=Amount,
        summary="Claim amount",
        responses=INVALID_RESPONSE,
    )
    def amount(contract: Contract, request: Request):
        """Expected cost of a claim, if there is one."""
        return {"amount": predict_amount(request.app.state.models, contract.model_dump())}

    @app.post(
        "/predict",
        response_model=Premium,
        summary="Pure premium",
        responses=INVALID_RESPONSE,
    )
    def premium(contract: Contract, request: Request):
        """Pure premium: frequency multiplied by amount."""
        return predict_premium(request.app.state.models, contract.model_dump())

    _keep_null_in_example(app)
    return app


app = create_app()
