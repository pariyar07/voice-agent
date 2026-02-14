# Twilio Setup Guide

This guide walks you through setting up Twilio for phone-based therapy sessions.

## Overview

The AI Therapist uses Twilio's Programmable Voice to:
1. Receive incoming phone calls
2. Stream audio bidirectionally via WebSocket
3. Process speech and generate responses in real-time

## Step 1: Create a Twilio Account

1. Go to [twilio.com/try-twilio](https://twilio.com/try-twilio)
2. Sign up for a free trial (includes $15 credit)
3. Verify your phone number
4. Complete the account setup wizard

## Step 2: Get a Phone Number

1. In the Twilio Console, go to **Phone Numbers → Buy a number**
2. Select:
   - Country: United States
   - Capabilities: Voice (required)
   - Number type: Local or Toll-free
3. Purchase a number (~$1.15/month for local, $2/month for toll-free)

## Step 3: Get API Credentials

1. Go to **Account → API keys & tokens**
2. Find your credentials:
   - **Account SID**: Starts with `AC`
   - **Auth Token**: Click to reveal

3. Add to your `.env` file:

```bash
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+1xxxxxxxxxx
```

## Step 4: Start the Server

### Local Development

```bash
# Terminal 1: Start the Twilio server
uv run python twilio_main.py

# You should see:
# AI Therapist - Twilio Service
# Server: http://0.0.0.0:8000
# Endpoints:
#   POST /voice/incoming  - Twilio incoming call webhook
#   WS   /media/stream    - Twilio media stream WebSocket
#   GET  /health          - Health check
```

### Using Docker

```bash
docker-compose up twilio-server -d
```

## Step 5: Expose with ngrok

Twilio needs a public HTTPS URL to send webhooks. Use ngrok:

```bash
# Install ngrok if needed
brew install ngrok  # macOS
# or download from ngrok.com

# Start ngrok tunnel
ngrok http 8000
```

You'll see output like:
```
Forwarding    https://abc123.ngrok.io -> http://localhost:8000
```

Copy the **HTTPS** URL (e.g., `https://abc123.ngrok.io`).

## Step 6: Configure Twilio Webhook

1. Go to **Phone Numbers → Manage → Active numbers**
2. Click on your phone number
3. Scroll to **Voice Configuration**
4. Configure:

| Setting | Value |
|---------|-------|
| Configure with | Webhooks |
| A call comes in | Webhook |
| URL | `https://abc123.ngrok.io/voice/incoming` |
| HTTP Method | POST |

5. Click **Save configuration**

## Step 7: Test the System

1. Call your Twilio phone number from any phone
2. You should hear the therapist greeting:
   > "Hello, and thank you for reaching out. I'm an AI therapist here to support you..."
3. Have a brief conversation to verify everything works

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────────┐
│   Caller    │────▶│   Twilio    │────▶│  Your Server    │
│   (Phone)   │◀────│   (Cloud)   │◀────│  (twilio_main)  │
└─────────────┘     └─────────────┘     └─────────────────┘
                          │                      │
                          │    WebSocket         │
                          │    /media/stream     │
                          └──────────────────────┘
```

**Flow:**

1. User calls Twilio number
2. Twilio sends webhook to `/voice/incoming`
3. Server returns TwiML with `<Connect><Stream>` instructions
4. Twilio opens WebSocket to `/media/stream`
5. Bidirectional audio flows through WebSocket
6. Server processes audio, generates responses

## Webhook Endpoints

### POST /voice/incoming

Handles incoming call webhooks from Twilio.

**Request**: Form data from Twilio (From, To, CallSid, etc.)

**Response**: TwiML XML

```xml
<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Connect>
        <Stream url="wss://your-server/media/stream">
            <Parameter name="voice_gender" value="female" />
        </Stream>
    </Connect>
</Response>
```

### WebSocket /media/stream

Bidirectional audio streaming endpoint.

**Events received:**
- `connected` - WebSocket established
- `start` - Stream metadata
- `media` - Audio payload (base64 mulaw)
- `stop` - Call ended

**Events sent:**
- `media` - Audio to play (base64 mulaw)
- `mark` - Playback markers

## Production Configuration

### Signature Validation

For production, enable Twilio signature validation:

```python
# In src/channels/twilio/server.py
# The validate_twilio_signature function is already implemented
# Enable it in your endpoint handlers
```

### Status Callbacks

Configure status callbacks for call tracking:

1. In Twilio Console, set **Status callback URL** to:
   `https://your-domain/voice/status`

2. Select events to track:
   - initiated
   - ringing
   - answered
   - completed

### Error Handling

Configure fallback URL for errors:

1. Set **Fallback URL** to:
   `https://your-domain/voice/fallback`

## Troubleshooting

### "Webhook URL returned a 5xx error"

- Check server logs: `docker-compose logs -f twilio-server`
- Verify ngrok is running and URL is correct
- Test health endpoint: `curl https://your-ngrok/health`

### "No audio heard"

- Check ElevenLabs API key
- Verify Deepgram API key (for STT)
- Check server logs for audio processing errors

### "Call connects but immediately drops"

- WebSocket connection failing
- Check firewall/proxy settings
- Verify ngrok WebSocket support

### "TwiML parsing error"

- Check XML syntax in response
- Verify Content-Type is `application/xml`
- Test with Twilio TwiML Bin first

## Cost Estimation

| Item | Cost |
|------|------|
| Phone number | $1.15/month (local) |
| Incoming calls | $0.0085/min |
| Outbound (if enabled) | $0.014/min |
| Media Streams | Free (included) |

**Example**: 100 calls × 30 min = 3000 min × $0.0085 = $25.50/month

## Security Considerations

1. **Enable signature validation** in production
2. **Use HTTPS** for all webhooks
3. **Rotate auth tokens** periodically
4. **Monitor** call logs for abuse
5. **Set up alerts** for unusual call patterns

## Next Steps

- [Production Deployment](PRODUCTION.md) - HTTPS, scaling, monitoring
- [Configuration](CONFIGURATION.md) - All environment variables
- [Architecture](ARCHITECTURE.md) - System design details
