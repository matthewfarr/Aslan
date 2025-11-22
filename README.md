# JIT Infrastructure Demo

**Just-In-Time Digital Infrastructure** - A proof-of-concept demonstrating ephemeral collaborative workspaces generated through LLM coordination.

## The Concept

Instead of relying on persistent platforms that lock in users and control their data, this demo shows a different future:

- **No Persistent Platform**: Workspaces exist only during active collaboration
- **Local Data Sovereignty**: All user data stays on their device
- **LLM-Coordinated**: Local LLMs negotiate and generate infrastructure on-demand
- **Truly Ephemeral**: Everything dissolves when the session ends

Like having a conversation in any language - the infrastructure exists only during use, then disappears.

## What This Demo Proves

1. **Digital infrastructure CAN be ephemeral** - No central server stores your work
2. **Coordination protocols CAN be minimal** - Simple LLM handshakes create workspaces
3. **Users CAN collaborate without platform lock-in** - Direct peer-to-peer connection
4. **The technical foundation is viable** - This actually works!

## Demo: Collaborative Drawing Canvas

The simplest possible multiplayer workspace to validate the architecture:

- ✅ 2 users connect peer-to-peer (WebRTC)
- ✅ Their "LLMs" coordinate to generate a shared drawing canvas
- ✅ Canvas exists only during the session
- ✅ No persistent server infrastructure
- ✅ All personalization/history stays local

## Architecture

### Layer 1: Local Data (POD-like)
- User preferences stored in browser localStorage
- Data includes: username, color preferences, drawing history metadata
- **Data never leaves the device** except during active collaboration

### Layer 2: LLM Coordination Protocol
- Simulated handshake between two "LLMs"
- Exchange user preferences via JSON messages
- Negotiate workspace specifications
- Generate compatible interface code

### Layer 3: Generated Ephemeral Workspace
- Collaborative drawing canvas created on-demand
- WebRTC for direct peer-to-peer connection
- Real-time stroke synchronization
- Workspace disappears when session ends

## Project Structure

```
Aslan/
├── client/                  # Client-side application
│   ├── index.html          # Main HTML page
│   ├── styles.css          # Styling
│   ├── app.js              # Main application controller
│   ├── storage.js          # Local storage (POD-like layer)
│   ├── llm-coordinator.js  # LLM handshake simulator
│   ├── webrtc-connection.js # Peer-to-peer connection
│   └── canvas.js           # Collaborative drawing canvas
├── server/                 # Signaling server
│   ├── signaling-server.js # Minimal WebRTC signaling
│   └── package.json        # Server dependencies
└── docs/                   # Documentation
    └── DEMO_GUIDE.md       # Detailed demo instructions
```

## Quick Start

### Prerequisites
- Node.js (v14 or higher)
- Modern web browser (Chrome, Firefox, Edge, Safari)

### Installation

1. **Install server dependencies:**
```bash
cd server
npm install
```

2. **Start the signaling server:**
```bash
npm start
```

The server will start on:
- WebSocket (signaling): `ws://localhost:3000`
- HTTP (static files): `http://localhost:8080`

### Running the Demo

1. **Open two browser windows:**
   - Window 1: `http://localhost:8080`
   - Window 2: `http://localhost:8080`

2. **Configure profiles** (optional):
   - Set username, preferred colors, tool size
   - Click "Save Profile" to store locally

3. **Connect peers:**
   - Use the **same room ID** in both windows (e.g., "demo-123")
   - Click "Generate Workspace" in both windows

4. **Watch the magic:**
   - See the LLM negotiation log in real-time
   - Workspace appears with merged preferences
   - Draw together in real-time!

5. **End session:**
   - Click "End Session (Dissolve)"
   - Watch infrastructure disappear
   - See what data was saved (only metadata!)

## Key Features Demonstrated

### 🚫 No Persistent Platform
Open browser DevTools → Network tab. After the initial handshake, **all drawing data flows peer-to-peer**. The server never sees your drawings.

### 🔒 Local Data Sovereignty
Open browser DevTools → Application → Local Storage. Your profile and preferences are stored locally and never uploaded to any server.

### 🤖 LLM-Generated Infrastructure
The "LLM Negotiation Log" shows how two LLMs would coordinate to create the workspace. In this demo, it's simulated. In the real version, actual local LLMs would exchange these messages.

### 💨 Truly Ephemeral
When you end the session:
- Peer connection closes
- Canvas is destroyed
- Drawing data is **completely deleted** (nowhere to save it!)
- Only session metadata saved locally (timestamp, duration, partner name)

## Current Limitations (Demo vs. Real Version)

| Feature | Demo | Real Version |
|---------|------|--------------|
| LLM Coordination | Simulated | Actual local LLMs |
| User Profiles | Simple localStorage | Full POD implementation |
| Workspace Types | Drawing only | Notes, games, project tools |
| Security | Basic | End-to-end encryption |
| Signaling | Centralized server | Distributed/P2P signaling |

## Technical Stack

- **Frontend**: Vanilla JavaScript (no frameworks - proves simplicity)
- **Storage**: Browser localStorage
- **P2P**: WebRTC DataChannel
- **Signaling**: WebSocket (minimal, only for handshake)
- **Backend**: Node.js + ws library

## Testing

Open the demo in two browser windows:

1. **Test local storage:**
   - Change profile settings
   - Refresh the page
   - Settings should persist

2. **Test LLM negotiation:**
   - Set different colors in each window
   - Connect with same room ID
   - Workspace should merge both preferences

3. **Test P2P drawing:**
   - Draw in one window
   - Strokes appear in real-time in the other

4. **Test dissolution:**
   - End session
   - Refresh page
   - Drawing data is gone (only metadata remains)

## Next Steps (Post-Demo)

If this demo proves the concept, the real version would add:

1. **Real LLM Integration**: Replace simulation with actual local LLMs (e.g., Ollama, llama.cpp)
2. **More Workspaces**: Notes, games, project management, code collaboration
3. **Better Security**: End-to-end encryption, identity verification
4. **Distributed Signaling**: P2P discovery without central server
5. **Mobile Support**: Native apps for iOS/Android
6. **Offline-First**: Work without internet, sync when available

## Philosophy

This demo asks: **What if digital platforms were like conversations?**

When you have a conversation, you don't need a company to mediate it. You just need a shared language. When it's over, it's over. Nothing persists except what you choose to remember.

Digital infrastructure should work the same way.

## Contributing

This is a proof-of-concept. Feedback welcome!

## License

MIT
