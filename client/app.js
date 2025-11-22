/**
 * Main Application Controller
 * Orchestrates the entire JIT infrastructure demo
 */

class JITInfrastructureApp {
    constructor() {
        this.userPOD = new UserPOD();
        this.llmCoordinator = new LLMCoordinator();
        this.connection = null;
        this.canvas = null;
        this.workspaceSpec = null;
        this.sessionStartTime = null;

        this.state = 'setup'; // setup, connecting, negotiating, active, dissolved
    }

    async init() {
        this.renderSetupScreen();
    }

    renderSetupScreen() {
        const container = document.getElementById('app');
        const profile = this.userPOD.getProfile();

        container.innerHTML = `
            <div class="setup-screen">
                <div class="header">
                    <h1>🌐 JIT Infrastructure Demo</h1>
                    <p class="subtitle">Just-In-Time Digital Infrastructure</p>
                </div>

                <div class="concept-box">
                    <h3>The Concept</h3>
                    <p>No persistent platform. Your local "LLM" coordinates with a peer's to generate a temporary collaborative workspace on-demand.</p>
                    <p><strong>All your data stays local. The workspace exists only during the session.</strong></p>
                </div>

                <div class="profile-section">
                    <h3>Your Local Profile (POD)</h3>
                    <div class="profile-settings">
                        <div class="setting">
                            <label>Username:</label>
                            <input type="text" id="username" value="${profile.username}">
                        </div>
                        <div class="setting">
                            <label>Preferred Draw Color:</label>
                            <input type="color" id="drawColor" value="${profile.preferredDrawColor}">
                        </div>
                        <div class="setting">
                            <label>Canvas Background Preference:</label>
                            <input type="color" id="bgColor" value="${profile.canvasBackgroundColor}">
                        </div>
                        <div class="setting">
                            <label>Tool Size:</label>
                            <input type="range" id="toolSize" min="1" max="10" value="${profile.preferredToolSize}">
                            <span id="toolSizeValue">${profile.preferredToolSize}</span>
                        </div>
                    </div>
                    <button id="saveProfile" class="btn btn-secondary">Save Profile</button>
                </div>

                <div class="connection-section">
                    <h3>Connect to Peer</h3>
                    <p>Enter a room ID to connect with another user. Both users must use the same room ID.</p>
                    <div class="room-input">
                        <input type="text" id="roomId" placeholder="Enter room ID (e.g., demo-123)">
                        <button id="connectBtn" class="btn btn-primary">Generate Workspace</button>
                    </div>
                </div>

                <div class="history-section">
                    <h3>Session History (Local Only)</h3>
                    <p class="note">This data never leaves your device</p>
                    <div id="historyList">
                        ${this.renderHistory(profile.drawingHistory)}
                    </div>
                </div>
            </div>
        `;

        // Attach event listeners
        document.getElementById('toolSize').addEventListener('input', (e) => {
            document.getElementById('toolSizeValue').textContent = e.target.value;
        });

        document.getElementById('saveProfile').addEventListener('click', () => {
            this.saveProfile();
        });

        document.getElementById('connectBtn').addEventListener('click', () => {
            this.startConnection();
        });

        // Auto-generate room ID suggestion
        const roomInput = document.getElementById('roomId');
        if (!roomInput.value) {
            roomInput.value = 'room-' + Math.random().toString(36).substr(2, 6);
        }
    }

    renderHistory(history) {
        if (history.length === 0) {
            return '<p class="empty">No sessions yet</p>';
        }

        return history.map(session => `
            <div class="history-item">
                <strong>${new Date(session.timestamp).toLocaleString()}</strong>
                <br>Partner: ${session.partner || 'Unknown'}
                <br>Duration: ${Math.round(session.duration / 1000)}s
            </div>
        `).join('');
    }

    saveProfile() {
        this.userPOD.updateProfile({
            username: document.getElementById('username').value,
            preferredDrawColor: document.getElementById('drawColor').value,
            canvasBackgroundColor: document.getElementById('bgColor').value,
            preferredToolSize: parseInt(document.getElementById('toolSize').value)
        });

        alert('Profile saved locally!');
    }

    async startConnection() {
        const roomId = document.getElementById('roomId').value.trim();
        if (!roomId) {
            alert('Please enter a room ID');
            return;
        }

        this.state = 'connecting';
        this.sessionStartTime = Date.now();

        // Show loading screen
        this.renderLoadingScreen('Connecting to peer...');

        try {
            // Connect via WebRTC
            const signalingUrl = `ws://${window.location.hostname}:3000`;
            this.connection = new WebRTCConnection(signalingUrl);

            this.connection.on('connected', () => this.onPeerConnected());
            this.connection.on('message', (data) => this.onPeerMessage(data));
            this.connection.on('disconnected', () => this.onPeerDisconnected());
            this.connection.on('error', (error) => this.onError(error));

            await this.connection.connect(roomId);

        } catch (error) {
            console.error('Connection error:', error);
            alert('Failed to connect. Make sure the signaling server is running.\n\nRun: node server/signaling-server.js');
            this.renderSetupScreen();
        }
    }

    renderLoadingScreen(message) {
        const container = document.getElementById('app');
        container.innerHTML = `
            <div class="loading-screen">
                <div class="spinner"></div>
                <p>${message}</p>
            </div>
        `;
    }

    async onPeerConnected() {
        console.log('Peer connected! Starting LLM negotiation...');
        this.state = 'negotiating';

        this.renderLoadingScreen('Connected! LLMs negotiating workspace...');

        // Get local and simulate remote user data
        const localUser = this.userPOD.exportForHandshake();

        // In a real demo with two browsers, we'd exchange this data via WebRTC
        // For now, we'll simulate the remote user
        const remoteUser = {
            username: 'RemoteUser-' + Math.random().toString(36).substr(2, 4),
            preferences: {
                canvasBackground: '#f0f0f0',
                drawColor: '#ff0000',
                toolSize: 5
            }
        };

        // Simulate LLM negotiation
        const result = await this.llmCoordinator.negotiate(localUser, remoteUser);
        this.workspaceSpec = result.workspaceSpec;

        // Exchange workspace spec with peer
        this.connection.send({
            type: 'workspace-spec',
            spec: this.workspaceSpec,
            negotiationLog: result.negotiationLog
        });

        // Show workspace
        this.state = 'active';
        this.renderWorkspace(result.negotiationLog);
    }

    renderWorkspace(negotiationLog) {
        const container = document.getElementById('app');

        container.innerHTML = `
            <div class="workspace">
                <div class="workspace-header">
                    <h2>🎨 Ephemeral Workspace</h2>
                    <div class="participants">
                        <span>👤 ${this.workspaceSpec.participants[0]}</span>
                        <span>👤 ${this.workspaceSpec.participants[1]}</span>
                    </div>
                    <button id="endSession" class="btn btn-danger">End Session (Dissolve)</button>
                </div>

                <div class="workspace-main">
                    <div class="canvas-container">
                        <canvas id="drawingCanvas"></canvas>
                        <div class="tools">
                            <button id="penTool" class="tool-btn active">✏️ Pen</button>
                            <button id="eraserTool" class="tool-btn">🧹 Eraser</button>
                            <button id="clearCanvas" class="tool-btn">🗑️ Clear</button>
                            <div class="color-picker">
                                <input type="color" id="colorPicker" value="${this.workspaceSpec.userAColor}">
                            </div>
                            <div class="size-slider">
                                <input type="range" id="sizePicker" min="1" max="20" value="${this.workspaceSpec.defaultToolSize}">
                            </div>
                        </div>
                    </div>

                    <div class="negotiation-log">
                        <h3>🤖 LLM Negotiation Log</h3>
                        <p class="log-desc">This shows how the LLMs coordinated to generate this workspace</p>
                        <div class="log-entries">
                            ${negotiationLog.map(entry => `
                                <div class="log-entry log-${entry.source.toLowerCase()}">
                                    <strong>[${entry.source}]</strong> ${entry.message}
                                </div>
                            `).join('')}
                        </div>

                        <div class="workspace-spec">
                            <h4>Generated Workspace Spec:</h4>
                            <pre>${JSON.stringify(this.workspaceSpec, null, 2)}</pre>
                        </div>
                    </div>
                </div>
            </div>
        `;

        // Initialize canvas
        const canvasElement = document.getElementById('drawingCanvas');
        this.canvas = new CollaborativeCanvas(canvasElement, this.workspaceSpec, true);

        // Set up canvas callback to send drawing data
        this.canvas.setOnDrawCallback((data) => {
            this.connection.send(data);
        });

        // Attach tool event listeners
        document.getElementById('penTool').addEventListener('click', () => {
            this.canvas.setTool('pen');
            document.querySelectorAll('.tool-btn').forEach(btn => btn.classList.remove('active'));
            document.getElementById('penTool').classList.add('active');
        });

        document.getElementById('eraserTool').addEventListener('click', () => {
            this.canvas.setTool('eraser');
            document.querySelectorAll('.tool-btn').forEach(btn => btn.classList.remove('active'));
            document.getElementById('eraserTool').classList.add('active');
        });

        document.getElementById('clearCanvas').addEventListener('click', () => {
            this.canvas.clear();
        });

        document.getElementById('colorPicker').addEventListener('change', (e) => {
            this.canvas.setColor(e.target.value);
        });

        document.getElementById('sizePicker').addEventListener('input', (e) => {
            this.canvas.setSize(parseInt(e.target.value));
        });

        document.getElementById('endSession').addEventListener('click', () => {
            this.endSession();
        });
    }

    onPeerMessage(data) {
        if (data.type === 'draw') {
            this.canvas.handleRemoteDrawing(data);
        } else if (data.type === 'clear') {
            const ctx = this.canvas.ctx;
            ctx.fillStyle = this.workspaceSpec.canvasBackground;
            ctx.fillRect(0, 0, this.canvas.canvas.width, this.canvas.canvas.height);
        }
    }

    onPeerDisconnected() {
        if (this.state === 'active') {
            alert('Peer disconnected. Session ending...');
            this.endSession();
        }
    }

    onError(error) {
        console.error('Connection error:', error);
        alert('Connection error: ' + error.message);
    }

    endSession() {
        this.state = 'dissolved';

        const sessionDuration = Date.now() - this.sessionStartTime;

        // Save session metadata locally (NO drawing data)
        this.userPOD.addSessionToHistory({
            partner: this.workspaceSpec.participants.find(p => p !== this.userPOD.getProfile().username),
            duration: sessionDuration
        });

        // Clean up
        if (this.canvas) {
            this.canvas.destroy();
        }

        if (this.connection) {
            this.connection.disconnect();
        }

        // Show dissolution screen
        this.renderDissolutionScreen(sessionDuration);
    }

    renderDissolutionScreen(duration) {
        const container = document.getElementById('app');

        container.innerHTML = `
            <div class="dissolution-screen">
                <h1>💨 Infrastructure Dissolved</h1>
                <p class="message">The ephemeral workspace has been destroyed.</p>

                <div class="dissolution-info">
                    <h3>What Just Happened:</h3>
                    <ul>
                        <li>✅ Peer connection closed</li>
                        <li>✅ Canvas interface removed</li>
                        <li>✅ All drawing data deleted (nowhere to persist it!)</li>
                        <li>✅ Session metadata saved locally</li>
                    </ul>

                    <div class="session-summary">
                        <h4>Session Summary (Stored Locally):</h4>
                        <p>Duration: ${Math.round(duration / 1000)} seconds</p>
                        <p>Partner: ${this.workspaceSpec.participants.find(p => p !== this.userPOD.getProfile().username)}</p>
                        <p><em>No drawing data was saved anywhere.</em></p>
                    </div>

                    <h3>Key Points Demonstrated:</h3>
                    <div class="demo-points">
                        <div class="point">
                            <strong>🚫 No Persistent Platform</strong>
                            <p>There was no server storing your drawings or workspace.</p>
                        </div>
                        <div class="point">
                            <strong>🔒 Local Data Sovereignty</strong>
                            <p>Your preferences stayed on your device.</p>
                        </div>
                        <div class="point">
                            <strong>🤖 LLM-Generated Infrastructure</strong>
                            <p>The workspace was "negotiated" and created on-demand.</p>
                        </div>
                        <div class="point">
                            <strong>💨 Truly Ephemeral</strong>
                            <p>Everything dissolved when the session ended.</p>
                        </div>
                    </div>
                </div>

                <button id="newSession" class="btn btn-primary">Start New Session</button>
            </div>
        `;

        document.getElementById('newSession').addEventListener('click', () => {
            this.init();
        });
    }
}

// Start the app when DOM is ready
window.addEventListener('DOMContentLoaded', () => {
    const app = new JITInfrastructureApp();
    app.init();
});
