import argparse
from typing import Literal

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel


class CapabilityResponse(BaseModel):
    service: Literal["mock-render-worker"] = "mock-render-worker"
    layer: Literal["L0"] = "L0"
    render_contract_ready: bool = True
    real_render_host_required: bool = False
    supported_profiles: tuple[str, ...] = ("current_patch_720p30",)


app = FastAPI(title="AI LoL Coach Mock Render Worker", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "mock-render-worker"}


@app.get("/capabilities")
def capabilities() -> CapabilityResponse:
    return CapabilityResponse()


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the local mock render worker.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=9087, type=int)
    args = parser.parse_args()
    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
