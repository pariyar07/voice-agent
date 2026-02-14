"""FastAPI server for Twilio voice webhook and media streaming."""

import random
import logging
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

from fastapi import FastAPI, WebSocket, Request, Response, WebSocketDisconnect
from fastapi.responses import PlainTextResponse

if TYPE_CHECKING:
    from .adapter import TwilioAdapter
    from ...core.agent import TherapistAgent

logger = logging.getLogger(__name__)

# Global adapter reference (set by create_app)
_adapter: "TwilioAdapter | None" = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    logger.info("AI Therapist Twilio server starting...")
    yield
    logger.info("AI Therapist Twilio server shutting down...")


app = FastAPI(
    title="AI Therapist - Twilio Service",
    description="Phone-based AI therapy sessions via Twilio",
    version="1.0.0",
    lifespan=lifespan,
)


def create_app(therapist: "TherapistAgent") -> FastAPI:
    """
    Create a FastAPI app configured with the therapist agent.

    Args:
        therapist: TherapistAgent instance to use

    Returns:
        Configured FastAPI application
    """
    global _adapter

    from .adapter import TwilioAdapter

    _adapter = TwilioAdapter(therapist)

    return app


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "ai-therapist-twilio"}


@app.post("/voice/incoming")
async def incoming_call(request: Request):
    """
    Handle incoming Twilio voice calls.

    This webhook is called when a user dials the Twilio number.
    Returns TwiML to connect the call to a WebSocket stream.
    """
    # Get request info for webhook URL construction
    host = request.headers.get("host", "localhost:8000")
    scheme = "wss" if request.url.scheme == "https" else "ws"

    # Random voice assignment for this call
    voice_gender = random.choice(["male", "female"])

    # Log incoming call
    form_data = await request.form()
    caller = form_data.get("From", "Unknown")
    logger.info(f"Incoming call from {caller}, assigned voice: {voice_gender}")

    # Generate TwiML response to connect to WebSocket stream
    twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Connect>
        <Stream url="{scheme}://{host}/media/stream">
            <Parameter name="voice_gender" value="{voice_gender}" />
        </Stream>
    </Connect>
</Response>"""

    return Response(content=twiml, media_type="application/xml")


@app.post("/voice/status")
async def call_status(request: Request):
    """
    Handle Twilio call status callbacks.

    Called when call status changes (initiated, ringing, answered, completed).
    """
    form_data = await request.form()
    call_sid = form_data.get("CallSid", "Unknown")
    call_status = form_data.get("CallStatus", "Unknown")

    logger.info(f"Call {call_sid} status: {call_status}")

    return PlainTextResponse("OK")


@app.websocket("/media/stream")
async def media_stream(websocket: WebSocket):
    """
    WebSocket endpoint for Twilio media streams.

    Handles bidirectional audio streaming between Twilio and the AI therapist.
    """
    await websocket.accept()

    if _adapter is None:
        logger.error("TwilioAdapter not initialized")
        await websocket.close()
        return

    # Extract voice gender from query params or use random
    voice_gender = websocket.query_params.get("voice_gender")

    try:
        await _adapter.handle_media_stream(websocket, voice_gender)
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.exception(f"Error in media stream: {e}")
    finally:
        try:
            await websocket.close()
        except Exception:
            pass


@app.post("/voice/fallback")
async def voice_fallback(request: Request):
    """
    Fallback handler for Twilio errors.

    Called when the primary voice handler fails.
    """
    form_data = await request.form()
    error_code = form_data.get("ErrorCode", "Unknown")
    error_message = form_data.get("ErrorMessage", "Unknown error")

    logger.error(f"Twilio error: {error_code} - {error_message}")

    # Return a friendly error message
    twiml = """<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say voice="alice">
        I apologize, but I'm experiencing technical difficulties.
        Please try calling again in a few minutes.
        If you're in crisis, please call 988 for immediate support.
    </Say>
</Response>"""

    return Response(content=twiml, media_type="application/xml")


# Twilio signature validation middleware (for production)
async def validate_twilio_signature(request: Request) -> bool:
    """
    Validate that the request came from Twilio.

    For production use, enable signature validation in the endpoint handlers.
    """
    import os
    from twilio.request_validator import RequestValidator

    auth_token = os.getenv("TWILIO_AUTH_TOKEN")
    if not auth_token:
        logger.warning("TWILIO_AUTH_TOKEN not set, skipping signature validation")
        return True

    validator = RequestValidator(auth_token)

    # Get the full URL
    url = str(request.url)

    # Get signature from headers
    signature = request.headers.get("X-Twilio-Signature", "")

    # Get POST parameters
    form_data = await request.form()
    params = dict(form_data)

    return validator.validate(url, params, signature)
