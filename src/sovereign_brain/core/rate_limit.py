"""Rate limits for expensive model calls, counted per signed-in analyst."""

from fastapi import Request, WebSocket
from slowapi import Limiter
from slowapi.util import get_remote_address

from sovereign_brain.core.security import CurrentUser
from sovereign_brain.core.settings import get_settings


def rate_limit_key(request: Request) -> str:
    """Count per analyst; fall back to the caller's address if nobody is signed in."""
    username = getattr(request.state, "username", None)
    return f"user:{username}" if username else f"ip:{get_remote_address(request)}"


# If the counter store (Redis, Lab 18) is unreachable, count in memory until it is back
limiter = Limiter(
    key_func=rate_limit_key,
    storage_uri=get_settings().rate_limit_storage_uri,
    in_memory_fallback_enabled=True,
)


@limiter.shared_limit(get_settings().model_rate_limit, scope="model-calls")
async def model_call_gate(request: Request, user: CurrentUser) -> None:
    """One shared gate for every endpoint that runs the model: each call counts once."""


@limiter.shared_limit(lambda: get_settings().brain_run_limit, scope="brain-runs")
@limiter.shared_limit(get_settings().model_rate_limit, scope="model-calls")
async def brain_run_gate(request: Request, user: CurrentUser) -> None:
    """Lab 99: a budget for Brain runs, per analyst, on top of the model gate (Lab 17).

    A run calls the model several times, so runaway clients are stopped by the hour.
    """


async def live_run_gate(websocket: WebSocket, username: str) -> None:
    """Lab 99: the same gate for the live channel; slowapi only understands HTTP requests."""
    scope = {**websocket.scope, "type": "http", "state": {"username": username}}
    await brain_run_gate(Request(scope), user=None)
