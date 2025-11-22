/**
 * Minimal WebRTC Signaling Server
 *
 * This server ONLY facilitates the initial WebRTC handshake.
 * It does NOT store any data or act as a persistent platform.
 * Once peers connect, all communication is direct P2P.
 */

const WebSocket = require('ws');
const http = require('http');
const path = require('path');
const fs = require('fs');

const PORT = process.env.PORT || 3000;
const HTTP_PORT = 8080;

// Store active rooms (only for signaling, cleared when users disconnect)
const rooms = new Map();

// Create WebSocket server for signaling
const wss = new WebSocket.Server({ port: PORT });

console.log(`🔌 Signaling server running on port ${PORT}`);
console.log('⚠️  This server only facilitates WebRTC handshake - no data is stored!');

wss.on('connection', (ws) => {
    console.log('New client connected');

    ws.on('message', (message) => {
        try {
            const data = JSON.parse(message);
            handleMessage(ws, data);
        } catch (error) {
            console.error('Error parsing message:', error);
        }
    });

    ws.on('close', () => {
        console.log('Client disconnected');
        cleanupClient(ws);
    });

    ws.on('error', (error) => {
        console.error('WebSocket error:', error);
    });
});

function handleMessage(ws, data) {
    switch (data.type) {
        case 'join':
            handleJoin(ws, data.roomId);
            break;

        case 'offer':
        case 'answer':
        case 'ice-candidate':
            handleSignaling(ws, data);
            break;

        default:
            console.log('Unknown message type:', data.type);
    }
}

function handleJoin(ws, roomId) {
    console.log(`Client joining room: ${roomId}`);

    ws.roomId = roomId;

    if (!rooms.has(roomId)) {
        // First client - create room
        rooms.set(roomId, [ws]);
        ws.send(JSON.stringify({
            type: 'ready',
            isInitiator: true
        }));
        console.log(`Room ${roomId} created - waiting for peer...`);
    } else {
        // Second client - room already exists
        const room = rooms.get(roomId);

        if (room.length >= 2) {
            ws.send(JSON.stringify({
                type: 'error',
                message: 'Room is full'
            }));
            return;
        }

        room.push(ws);

        // Notify both clients they're ready
        room.forEach(client => {
            client.send(JSON.stringify({
                type: 'ready',
                isInitiator: client === room[0]
            }));
        });

        console.log(`Room ${roomId} full - both clients ready!`);
    }
}

function handleSignaling(ws, data) {
    const roomId = data.roomId;
    const room = rooms.get(roomId);

    if (!room) {
        console.error(`Room ${roomId} not found`);
        return;
    }

    // Forward signaling message to the other peer in the room
    room.forEach(client => {
        if (client !== ws && client.readyState === WebSocket.OPEN) {
            client.send(JSON.stringify({
                type: data.type,
                offer: data.offer,
                answer: data.answer,
                candidate: data.candidate
            }));
        }
    });
}

function cleanupClient(ws) {
    if (!ws.roomId) return;

    const room = rooms.get(ws.roomId);
    if (!room) return;

    // Remove client from room
    const index = room.indexOf(ws);
    if (index > -1) {
        room.splice(index, 1);
    }

    // If room is empty, delete it
    if (room.length === 0) {
        rooms.delete(ws.roomId);
        console.log(`Room ${ws.roomId} deleted (empty)`);
    } else {
        // Notify remaining client
        room.forEach(client => {
            if (client.readyState === WebSocket.OPEN) {
                client.send(JSON.stringify({
                    type: 'peer-disconnected'
                }));
            }
        });
    }
}

// Simple HTTP server to serve static files
const httpServer = http.createServer((req, res) => {
    // Serve files from client directory
    let filePath = path.join(__dirname, '../client', req.url === '/' ? 'index.html' : req.url);

    const extname = path.extname(filePath);
    const contentType = {
        '.html': 'text/html',
        '.js': 'text/javascript',
        '.css': 'text/css',
    }[extname] || 'text/plain';

    fs.readFile(filePath, (error, content) => {
        if (error) {
            if (error.code === 'ENOENT') {
                res.writeHead(404);
                res.end('File not found');
            } else {
                res.writeHead(500);
                res.end('Server error');
            }
        } else {
            res.writeHead(200, { 'Content-Type': contentType });
            res.end(content, 'utf-8');
        }
    });
});

httpServer.listen(HTTP_PORT, () => {
    console.log(`\n🌐 HTTP server running on http://localhost:${HTTP_PORT}`);
    console.log(`\n📝 Instructions:`);
    console.log(`   1. Open http://localhost:${HTTP_PORT} in two browser windows`);
    console.log(`   2. Use the same room ID in both windows`);
    console.log(`   3. Watch the LLM negotiation create the workspace!`);
    console.log(`   4. Draw together in real-time (peer-to-peer)`);
    console.log(`   5. End the session to see infrastructure dissolve\n`);
});

// Graceful shutdown
process.on('SIGINT', () => {
    console.log('\n🛑 Shutting down servers...');
    wss.close();
    httpServer.close();
    process.exit(0);
});
