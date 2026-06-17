# LiveKit Voice Agent Stack

Self-hosted **LiveKit Server** + **AI Voice Agent** deployed with Docker Compose. Works on any VPS, cloud provider, or platform like [Coolify](https://coolify.io), [Dokploy](https://dokploy.com), or plain Docker.

---

## Project Structure

```
livekit-coolify-deploy/
├── docker-compose.yaml         # Single compose for the full stack
├── .env.example                # Environment variables template
│
├── server/
│   └── livekit.yaml            # LiveKit server configuration
│
├── agents/
│   ├── Dockerfile              # Agent container image
│   ├── agent.py                # General-purpose AI voice agent
│   └── requirements.txt        # Python dependencies
│
├── backend-examples/
│   ├── nodejs-express.js       # Token server (Node.js)
│   └── python-fastapi.py       # Token server (Python)
│
└── monitoring/
    └── usage_analytics.py      # Server usage analytics
```

---

## What's Included

| Component | Description |
|-----------|-------------|
| **LiveKit Server** | WebRTC SFU with Redis session management |
| **Voice Agent** | General-purpose AI assistant (OpenAI + Deepgram + Cartesia) |
| **Backend Examples** | Token generation servers in Node.js and Python |
| **Monitoring** | Usage analytics script for room/participant tracking |

---

## Quick Start

### 1. Clone and configure

```bash
git clone https://github.com/YOUR_USERNAME/livekit-coolify-deploy.git
cd livekit-coolify-deploy
cp .env.example .env
```

Edit `.env` with your API keys:

```env
LIVEKIT_URL=wss://livekit.yourdomain.com
LIVEKIT_API_KEY=app
LIVEKIT_API_SECRET=your-secure-secret

OPENAI_API_KEY=sk-...
DEEPGRAM_API_KEY=...
CARTESIA_API_KEY=...
```

Also update `server/livekit.yaml` to use the same API secret.

### 2. Launch the stack

```bash
docker compose up -d
```

This starts:
- **LiveKit Server** on port 7880
- **Redis** for session management
- **Voice Agent** that auto-connects to the LiveKit server

### 3. Generate a token and test

```bash
# Install LiveKit CLI
curl -sSL https://get.livekit.io/cli | bash

# Create a token
lk token create \
  --api-key app \
  --api-secret your-secure-secret \
  --join --room test-room --identity user-1 \
  --valid-for 24h
```

Then connect at [meet.livekit.io/custom](https://meet.livekit.io/custom) using your server URL and token.

---

## Running the Backend

The agent joins rooms automatically. To generate tokens from your app, use one of the example backends:

**Node.js:**
```bash
cd backend-examples
npm install express livekit-server-sdk dotenv
node nodejs-express.js
```

**Python:**
```bash
cd backend-examples
pip install fastapi uvicorn livekit-api python-dotenv
uvicorn python-fastapi:app --reload
```

---

## Monitoring

```bash
cd monitoring
pip install livekit-api python-dotenv
python usage_analytics.py
```

---

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `LIVEKIT_URL` | Yes | Your LiveKit server URL |
| `LIVEKIT_API_KEY` | Yes | API key (matches `livekit.yaml`) |
| `LIVEKIT_API_SECRET` | Yes | API secret (matches `livekit.yaml`) |
| `OPENAI_API_KEY` | Yes | [OpenAI](https://platform.openai.com) API key |
| `DEEPGRAM_API_KEY` | Yes | [Deepgram](https://console.deepgram.com) API key |
| `CARTESIA_API_KEY` | Yes | [Cartesia](https://play.cartesia.ai) API key |
| `TURN_DOMAIN` | No | TURN server domain for restrictive networks |

---

## Deployment Options

### Docker Compose (Any VPS / Local)

```bash
docker compose up -d
```

### Coolify

1. Push this repo to GitHub
2. In Coolify, create a new **Docker Compose** resource
3. Connect your GitHub repository
4. Set the environment variables from `.env.example`
5. Deploy — Coolify handles the rest

### Other Platforms

- **Dokploy** — Import as a Docker Compose template
- **Railway** — Use the `docker-compose.yaml` with environment variables
- **AWS/GCP/Azure** — Deploy to any VM with Docker installed

---

## Multi-App Setup (One LiveKit Server, Many Clients)

If you run multiple applications against the same LiveKit server, all clients share the **same API key and secret** defined in `server/livekit.yaml`.

**Flow:**

```
┌─────────────────┐      ┌─────────────────┐      ┌─────────────────┐
│   Your App #1   │      │   Your App #2   │      │  Voice Agent    │
│  (React/Web/etc)│      │  (Mobile/etc)   │      │  (this repo)    │
└────────┬────────┘      └────────┬────────┘      └────────┬────────┘
         │                          │                          │
         └──────────────────────────┼──────────────────────────┘
                                    │
                         ┌──────────▼──────────┐
                         │   LiveKit Server    │
                         │  (server/livekit.yaml)
                         │  keys: app: <secret>│
                         └─────────────────────┘
```

1. **Set the keys once** in `server/livekit.yaml` (pick a strong secret)
2. **Distribute the same key/secret** to every app or backend that connects
3. **Each app generates tokens** for its own users — the server doesn't care which app the user came from

**Token generation happens in your backend**, not in this repo. See `backend-examples/` for Node.js and Python token servers.

---

## Customization

- **Agent behavior** — Edit `agents/agent.py` to change the agent's personality, tools, or LLM model
- **Server config** — Edit `server/livekit.yaml` for codecs, TURN, webhooks, etc.
- **Backend** — Extend the example backends with your own auth, database, and business logic

---

## Tech Stack

- [LiveKit](https://livekit.io) — WebRTC SFU
- [LiveKit Agents](https://docs.livekit.io/agents/) — Python agent framework
- [OpenAI](https://platform.openai.com) — GPT-4o-mini LLM
- [Deepgram](https://deepgram.com) — Speech-to-text
- [Cartesia](https://cartesia.ai) — Text-to-speech
- [Silero](https://github.com/snakers4/silero-vad) — Voice activity detection

---

## License

MIT — see [LICENSE](LICENSE) for details.  
> Remember to replace `[Your Name]` in the LICENSE file with your actual name or organization.
