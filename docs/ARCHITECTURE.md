# JIT Infrastructure - Technical Architecture

## Overview

The JIT Infrastructure demo implements a three-layer architecture for ephemeral collaborative workspaces:

```
┌─────────────────────────────────────────────────────────────┐
│                    Layer 3: Workspace                       │
│              (Generated Collaborative Canvas)               │
├─────────────────────────────────────────────────────────────┤
│                    Layer 2: Protocol                        │
│              (LLM Coordination & Negotiation)               │
├─────────────────────────────────────────────────────────────┤
│                    Layer 1: Storage                         │
│              (Local POD - Personal Data Only)               │
└─────────────────────────────────────────────────────────────┘
```

## Layer 1: Local Storage (POD)

**File**: `client/storage.js`

### Purpose
Implements a Personal Online Datastore (POD) that keeps all user data local to their device.

### Key Components

#### UserPOD Class
- Manages user profile and preferences
- Persists data to browser localStorage
- Never transmits data except during active collaboration

#### Data Structure
```javascript
{
  username: string,
  canvasBackgroundColor: string,
  preferredDrawColor: string,
  preferredToolSize: number,
  drawingHistory: Array<SessionMetadata>,
  createdAt: ISO8601 timestamp
}
```

#### Session History
Only metadata is stored:
- Timestamp
- Partner username
- Duration
- **NO drawing data** - this is intentional

### Privacy Guarantees
1. Data stored in browser's localStorage only
2. Not accessible to other websites (same-origin policy)
3. Never uploaded to any server
4. User can clear at any time

## Layer 2: LLM Coordination

**File**: `client/llm-coordinator.js`

### Purpose
Simulates how two local LLMs would coordinate to generate a workspace.

### Handshake Protocol

#### Phase 1: Introduction
```
LLM_A: "Initiating handshake for user 'Alice'"
LLM_B: "Acknowledging handshake for user 'Bob'"
```

#### Phase 2: Preference Exchange
```
LLM_A: "Sharing preferences: {canvasBackground: '#e3f2fd', ...}"
LLM_B: "Sharing preferences: {canvasBackground: '#ffe3e3', ...}"
```

#### Phase 3: Negotiation
```
PROTOCOL: "Beginning workspace negotiation..."
LLM_A: "Proposing merged workspace specification"
LLM_B: "Validating specification compatibility"
PROTOCOL: "Workspace specification agreed"
```

#### Phase 4: Generation
```
GENERATION: "Generating collaborative canvas interface..."
GENERATION: "Interface code generated successfully"
PROTOCOL: "Handshake complete - workspace ready"
```

### Merging Logic

The demo uses simple heuristics:
- **Colors**: Average RGB values
- **Sizes**: Average numeric values
- **Participants**: Combine both usernames

In a real implementation, LLMs would use natural language reasoning:
```
LLM_A: "My user prefers dark mode"
LLM_B: "My user needs high contrast for accessibility"
NEGOTIATION: "Using dark mode with enhanced contrast ratios"
```

### Why This Matters

Traditional platforms impose ONE interface on everyone. JIT Infrastructure generates custom interfaces for each collaboration based on participants' needs.

## Layer 3: Workspace Generation

**Files**: `client/canvas.js`, `client/app.js`

### Purpose
The actual collaborative workspace - in this demo, a drawing canvas.

### Architecture

#### Canvas Component (`canvas.js`)
- HTML5 Canvas for drawing
- Real-time stroke rendering
- Tool system (pen, eraser)
- Configurable colors and sizes

#### Drawing Protocol
```javascript
{
  type: 'draw',
  tool: 'pen' | 'eraser',
  color: '#rrggbb',
  size: number,
  fromX: number,
  fromY: number,
  toX: number,
  toY: number
}
```

#### Synchronization
1. User draws locally
2. Stroke rendered immediately (no lag)
3. Draw data sent to peer via WebRTC
4. Peer receives and renders stroke

### Ephemeral Design

The workspace is **truly ephemeral**:

1. **No Server Storage**: Drawing data never touches a server
2. **No Browser Caching**: Canvas data not stored in localStorage
3. **Automatic Cleanup**: Canvas destroyed on disconnect
4. **Memory Management**: JavaScript objects garbage collected

When session ends:
```javascript
canvas.destroy() {
  // Remove event listeners
  // Clear canvas pixels
  // No data persists anywhere
}
```

## Peer-to-Peer Connection

**File**: `client/webrtc-connection.js`

### WebRTC Architecture

```
┌─────────┐                    ┌─────────┐
│ Alice   │                    │ Bob     │
│ Browser │                    │ Browser │
└────┬────┘                    └────┬────┘
     │                              │
     │  1. join(roomId)             │
     │─────────────┐   ┌────────────│
     │             ▼   ▼            │
     │       ┌──────────────┐       │
     │       │  Signaling   │       │
     │       │   Server     │       │
     │       └──────────────┘       │
     │             │   │            │
     │  2. offer   │   │ 3. answer  │
     │◄────────────┘   └───────────►│
     │                              │
     │  4. ICE candidates exchange  │
     │◄────────────────────────────►│
     │                              │
     │  5. Direct P2P Connection    │
     │══════════════════════════════│
     │      (Data Channel)          │
     │                              │
     │  Drawing data flows here     │
     │    (server can't see it)     │
     └──────────────────────────────┘
```

### Connection Flow

#### 1. Signaling Phase
- Both users connect to signaling server via WebSocket
- Join same room ID
- Server facilitates WebRTC handshake

#### 2. WebRTC Negotiation
- Initiator creates offer (SDP)
- Responder creates answer (SDP)
- Exchange ICE candidates for NAT traversal

#### 3. Data Channel Establishment
- Direct peer-to-peer connection
- Low-latency, real-time communication
- Server no longer involved

### Why WebRTC?

1. **Direct Connection**: No server in the middle
2. **Low Latency**: Critical for real-time collaboration
3. **Built-in Security**: DTLS encryption
4. **Browser Native**: No plugins required

### Signaling Server Role

**File**: `server/signaling-server.js`

The signaling server is **minimal by design**:

```javascript
// ALL it does:
1. Accept WebSocket connections
2. Create/join rooms
3. Forward SDP offers/answers
4. Forward ICE candidates
5. Clean up on disconnect
```

It **never sees**:
- Drawing data
- User preferences
- Workspace content
- Any collaboration data

### Security Considerations

Current demo:
- Basic WebRTC encryption (DTLS)
- No authentication
- Room IDs as shared secrets (weak)

Production would add:
- End-to-end encryption on data channel
- Cryptographic identity verification
- Signed handshake messages
- Perfect forward secrecy

## Data Flow Diagram

### Setup Phase
```
┌───────────┐                   ┌───────────┐
│  Alice    │                   │    Bob    │
└─────┬─────┘                   └─────┬─────┘
      │                               │
      │ 1. Load profile from          │
      │    localStorage               │
      │◄────────────────              │
      │                               │
      │                               │ 2. Load profile
      │                               │◄───────────────
      │                               │
      │ 3. Configure preferences      │
      │    (colors, sizes, etc.)      │
      │                               │
      │                               │ 4. Configure
      │                               │
      │ 5. Click "Generate Workspace" │
      ▼                               ▼
```

### Connection Phase
```
      │                               │
      │ 6. Connect to signaling       │
      ├──────────────┐                │
      │              ▼                │
      │        ┌──────────┐           │
      │        │Signaling │           │
      │        │ Server   │           │
      │        └──────────┘           │
      │              ▲                │
      │              └────────────────┤
      │                               │
      │ 7. WebRTC handshake           │
      │◄─────────────────────────────►│
      │                               │
      │ 8. P2P connection established │
      │═══════════════════════════════│
      │                               │
```

### Negotiation Phase
```
      │                               │
      │ 9. Export preferences         │
      │    {bg: blue, color: blue}    │
      │─────────────────────────────► │
      │                               │
      │ 10. Export preferences        │
      │    {bg: pink, color: red}     │
      │ ◄─────────────────────────────│
      │                               │
      │ 11. Simulate LLM negotiation  │
      │     (both sides run same      │
      │      algorithm for demo)      │
      │                               │
      │ 12. Generate workspace spec   │
      │     {bg: blended,             │
      │      userA: blue,              │
      │      userB: red}               │
      │                               │
      │ 13. Render canvas             │
      │    with merged spec           │
      ▼                               ▼
```

### Collaboration Phase
```
  ┌────────┐                   ┌────────┐
  │ Canvas │                   │ Canvas │
  └────┬───┘                   └───┬────┘
       │                           │
       │ 14. Alice draws (blue)    │
       ├──────────────────────────►│
       │    {draw, blue, x, y}     │
       │                           │
       │                           │ 15. Bob draws (red)
       │    {draw, red, x, y}      │
       │◄──────────────────────────┤
       │                           │
       │ (continues in real-time)  │
       │◄─────────────────────────►│
       │                           │
```

### Dissolution Phase
```
       │                           │
       │ 16. Click "End Session"   │
       │                           │
       │ 17. Close P2P connection  │
       │  ×  ×  ×  ×  ×  ×  ×  ×   │
       │                           │
       │ 18. Destroy canvas        │
       │     (delete all pixels)   │
       │                           │
       │ 19. Save metadata to      │
       │     localStorage          │
       │     {partner, duration}   │
       │                           │
       │ 20. Show dissolution      │
       │     screen                │
       ▼                           ▼
```

## Key Architectural Decisions

### 1. Why Simulate LLM Coordination?

Running two actual local LLMs coordinating in real-time is complex for a demo:
- Requires users to install local LLMs (Ollama, llama.cpp)
- Slow on most consumer hardware
- Complex prompt engineering
- Non-deterministic results

The simulation proves the **protocol** works. Swapping in real LLMs is straightforward:

```javascript
// Current (simulated)
const result = await llmCoordinator.negotiate(localUser, remoteUser);

// Real version
const result = await realLLMNegotiate({
  localLLM: 'llama-3.2',
  remoteLLMProtocol: webRTCChannel,
  localPreferences: localUser,
  negotiationGoal: 'collaborative-workspace'
});
```

### 2. Why Browser LocalStorage?

For the demo, localStorage is sufficient:
- No server setup required
- Familiar to developers
- Built into browsers
- Easy to inspect (DevTools)

Production POD would use:
- Encrypted local database
- Optional cloud sync (user-controlled)
- Versioning and backups
- Cross-device sync protocols

### 3. Why Only Drawing?

Drawing is the simplest multiplayer interaction that demonstrates:
- Real-time synchronization
- Conflict-free data (strokes don't conflict)
- Visual feedback (you SEE the collaboration)
- Ephemeral nature (who saves drawings anyway?)

The same architecture extends to:
- **Text editing**: Operational transforms for conflicts
- **Spreadsheets**: Cell-based locking
- **Games**: State synchronization
- **Video calls**: WebRTC video streams

### 4. Why "Dissolution" Instead of "Save"?

This is philosophical but critical:

Traditional platforms train users to rely on them for persistence. "Your files are safe in the cloud!"

JIT Infrastructure inverts this:
- **Collaboration is temporary** (like a conversation)
- **Storage is user-controlled** (like your notebook)
- **Platform is ephemeral** (like a conference room)

If users want to save, they explicitly export to THEIR storage:
```javascript
button.onclick = () => {
  const data = canvas.export();
  userPOD.saveToMyFiles(data); // User's device
  // OR
  userPOD.syncToMyCloud(data); // User's cloud
};
```

## Performance Characteristics

### Latency
- **LLM Negotiation**: Simulated ~2s (real: 5-30s depending on model)
- **WebRTC Connection**: 1-3s for handshake
- **Drawing Sync**: <50ms peer-to-peer (network dependent)

### Bandwidth
- **Signaling**: <10 KB total (only during setup)
- **Drawing Data**: ~100 bytes per stroke
- **No ongoing server traffic** after connection

### Scalability
- **Current**: 2 users (1:1 demo)
- **WebRTC Mesh**: Up to ~10 users (N² connections)
- **WebRTC SFU**: Up to ~50 users (with relay)
- **Hybrid**: Unlimited (some users relay for others)

## Future Architecture Enhancements

### 1. Distributed Signaling
Remove centralized signaling server:
- QR code exchange (local network)
- Email/messaging (exchange connection strings)
- DHT discovery (BitTorrent-style)
- Blockchain coordination (for public workspaces)

### 2. Advanced LLM Coordination
Real LLMs negotiating:
- Natural language preferences ("I need high contrast")
- Conflict resolution ("Your dark mode vs. my light mode")
- Feature generation ("Neither of us specified audio, but we both need it")
- Security negotiation ("What encryption do we both support?")

### 3. Workspace Types
Beyond drawing:
- **Documents**: Collaborative text editor
- **Spreadsheets**: Shared calculations
- **Games**: Multiplayer experiences
- **Code**: Pair programming
- **3D**: Shared virtual spaces

### 4. Persistence Layer
User-controlled saving:
- Export to local filesystem
- IPFS for decentralized storage
- User's personal cloud (Dropbox, etc.)
- Git for version control

### 5. Identity & Trust
- Cryptographic identity (public/private keys)
- Web of trust (social graph verification)
- Reputation systems (for public workspaces)
- Revocation (block bad actors)

## Comparison to Alternatives

### vs. Google Docs
| Feature | Google Docs | JIT Infrastructure |
|---------|-------------|-------------------|
| Server Storage | ✅ All data | ❌ Only metadata |
| Data Ownership | Google | User |
| Offline | Limited | Full (with local save) |
| Customization | Fixed UI | Generated per-session |
| Privacy | Company policy | User-controlled |
| Platform Lock-in | High | None |

### vs. P2P Apps (BitTorrent, etc.)
| Feature | BitTorrent | JIT Infrastructure |
|---------|------------|-------------------|
| P2P Connection | ✅ Yes | ✅ Yes |
| Fixed Interface | ✅ Yes | ❌ Generated |
| LLM Coordination | ❌ No | ✅ Yes |
| Workspace Types | Single purpose | Any purpose |

### vs. Web3/Blockchain
| Feature | Web3 | JIT Infrastructure |
|---------|------|-------------------|
| Decentralized | ✅ Yes | ✅ Yes |
| Blockchain | ✅ Yes | ❌ No (simpler) |
| Smart Contracts | ✅ Yes | ❌ Not needed |
| Complexity | High | Low |
| Cost | Gas fees | None (P2P) |

## Code Organization

### Client-Side
```
client/
├── index.html          # Entry point
├── styles.css          # UI styling
├── storage.js          # Layer 1: POD
├── llm-coordinator.js  # Layer 2: Protocol
├── webrtc-connection.js# P2P transport
├── canvas.js           # Layer 3: Workspace
└── app.js              # Controller
```

### Server-Side
```
server/
├── signaling-server.js # Minimal WebRTC signaling
└── package.json        # Dependencies (only ws)
```

### Documentation
```
docs/
├── DEMO_GUIDE.md       # How to present
├── ARCHITECTURE.md     # This file
└── (future: API.md)    # For developers
```

## Testing Strategy

### Unit Tests (Future)
- `storage.js`: POD operations
- `llm-coordinator.js`: Negotiation logic
- `canvas.js`: Drawing algorithms

### Integration Tests (Future)
- Full handshake flow
- P2P connection establishment
- Drawing synchronization
- Session dissolution

### Manual Testing Checklist
- [ ] Profile persistence across refreshes
- [ ] Two browsers can connect
- [ ] Drawing appears in both windows
- [ ] Tools (eraser, color, size) work
- [ ] Session ends cleanly
- [ ] No data persists after dissolution
- [ ] History shows metadata only

## Conclusion

This architecture demonstrates that:
1. **Ephemeral infrastructure is technically viable**
2. **Users can control their own data**
3. **LLMs can coordinate to generate workspaces**
4. **P2P eliminates platform intermediaries**

The proof-of-concept works. The question now is: do we build this future?
