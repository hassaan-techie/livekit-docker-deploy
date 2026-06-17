/**
 * LiveKit Token Server - Node.js/Express Example
 * 
 * Install: npm install express livekit-server-sdk dotenv
 * Run: node server.js
 */

require('dotenv').config();
const express = require('express');
const { AccessToken } = require('livekit-server-sdk');

const app = express();
app.use(express.json());

// ============================================
// CONFIGURATION
// ============================================
const API_KEY = process.env.LIVEKIT_API_KEY || 'app';
const API_SECRET = process.env.LIVEKIT_API_SECRET;

// ============================================
// MIDDLEWARE
// ============================================

// Simple API key auth
function authenticate(req, res, next) {
  const apiKey = req.headers['x-api-key'];
  if (!apiKey) {
    return res.status(401).json({ error: 'API key required' });
  }
  // NOTE: Replace with your actual API key validation
  next();
}

// ============================================
// ROUTES
// ============================================

// Health check
app.get('/health', (req, res) => {
  res.json({ status: 'ok', timestamp: new Date().toISOString() });
});

// Get LiveKit token
app.post('/token', authenticate, (req, res) => {
  try {
    const { userId, userName, roomId, role = 'participant' } = req.body;

    // Validate required fields
    if (!userId || !roomId) {
      return res.status(400).json({ 
        error: 'Missing required fields: userId, roomId' 
      });
    }

    // Generate token
    const token = new AccessToken(
      API_KEY,
      API_SECRET,
      {
        identity: `${role}-${userId}`,
        name: userName || userId,
      }
    );

    // Set permissions
    const grants = {
      roomJoin: true,
      room: roomId,
      canPublish: true,
      canSubscribe: true,
      canPublishData: true,
    };

    // Admin roles get extra permissions
    if (role === 'admin' || role === 'host') {
      grants.roomAdmin = true;
      grants.canRecord = true;
    }

    token.addGrant(grants);

    token.metadata = JSON.stringify({
      role,
      joinedAt: new Date().toISOString(),
    });

    const jwt = token.toJwt();

    res.json({
      token: jwt,
      roomName: roomId,
      expiresIn: '24h',
    });

  } catch (error) {
    console.error('Token generation error:', error);
    res.status(500).json({ error: 'Failed to generate token' });
  }
});

// Validate a token (for verification)
app.post('/validate-token', (req, res) => {
  const { token } = req.body;
  
  try {
    // NOTE: Implement token validation using livekit-server-sdk if needed
    res.json({ valid: true, note: 'Stub validation - implement as needed' });
  } catch (error) {
    res.status(400).json({ valid: false, error: error.message });
  }
});

// List active rooms (admin only)
app.get('/rooms', authenticate, async (req, res) => {
  try {
    // NOTE: Connect to LiveKit RoomService for real room listing
    res.json({
      rooms: [],
      note: 'Connect to LiveKit RoomService for real data',
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Webhook handler for LiveKit events
app.post('/webhooks/livekit', (req, res) => {
  const event = req.body;
  const roomName = event.room?.name || '';

  console.log(`Webhook: ${event.event} for room ${roomName}`);

  switch (event.event) {
    case 'participant_joined':
      console.log(`Participant joined: ${event.participant?.identity} in ${roomName}`);
      break;
    case 'participant_left':
      console.log(`Participant left: ${event.participant?.identity} from ${roomName}`);
      break;
    case 'room_finished':
      console.log(`Room ended: ${roomName}`);
      break;
  }

  res.sendStatus(200);
});

// ============================================
// START SERVER
// ============================================

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`LiveKit Token Server running on port ${PORT}`);
  console.log(`LiveKit URL: ${process.env.LIVEKIT_URL}`);
});

module.exports = app;
