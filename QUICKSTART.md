# Quick Start Guide

Get the JIT Infrastructure demo running in 2 minutes!

## Prerequisites

- Node.js installed (v14+)
- Modern web browser (Chrome, Firefox, Edge, Safari)

## Installation & Running

### Option 1: Quick Start (Recommended)

```bash
# Install dependencies and start server
npm start
```

### Option 2: Manual Steps

```bash
# 1. Install server dependencies
cd server
npm install

# 2. Start the signaling server
node signaling-server.js
```

## Access the Demo

Once the server is running, you'll see:

```
🔌 Signaling server running on port 3000
🌐 HTTP server running on http://localhost:8080
```

**Open two browser windows:**
1. Window 1: http://localhost:8080
2. Window 2: http://localhost:8080

## Using the Demo

### Step 1: Configure Your Profile (Optional)
- Set your username
- Choose your preferred colors
- Click "Save Profile"

### Step 2: Connect to Peer
- Note the pre-filled room ID (or create your own)
- **Use the same room ID in both windows**
- Click "Generate Workspace" in BOTH windows

### Step 3: Watch the Magic
- See the LLM negotiation log appear
- Workspace generated with merged preferences
- Start drawing!

### Step 4: Draw Together
- Draw in one window
- Watch strokes appear in real-time in the other
- Try different tools and colors

### Step 5: End Session
- Click "End Session (Dissolve)"
- See how the infrastructure dissolves
- Check what data was saved (only metadata!)

## Troubleshooting

### "Connection failed"
✅ Make sure server is running: `npm start`
✅ Use the SAME room ID in both windows
✅ Try refreshing both windows

### "Port already in use"
✅ Check if something is running on port 3000 or 8080
✅ Kill the process: `lsof -i :3000` then `kill <PID>`

### "Drawing not syncing"
✅ Check browser console for errors
✅ Verify both windows show "Connected"
✅ Make sure you're actually drawing (not just clicking)

## Next Steps

- Read [README.md](README.md) for full documentation
- See [DEMO_GUIDE.md](docs/DEMO_GUIDE.md) for presentation tips
- Explore [ARCHITECTURE.md](docs/ARCHITECTURE.md) for technical details

## Key Files

```
client/index.html       → Main interface
client/app.js           → Application logic
client/storage.js       → Local storage (POD)
client/llm-coordinator.js → LLM negotiation
server/signaling-server.js → WebRTC signaling
```

Enjoy exploring the future of ephemeral infrastructure! 🚀
