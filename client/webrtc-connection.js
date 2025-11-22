/**
 * WebRTC Peer-to-Peer Connection
 * Enables direct browser-to-browser communication
 */

class WebRTCConnection {
    constructor(signalingServerUrl) {
        this.signalingServerUrl = signalingServerUrl;
        this.ws = null;
        this.peerConnection = null;
        this.dataChannel = null;
        this.roomId = null;
        this.isInitiator = false;
        this.callbacks = {
            onConnected: null,
            onMessage: null,
            onDisconnected: null,
            onError: null
        };

        this.configuration = {
            iceServers: [
                { urls: 'stun:stun.l.google.com:19302' },
                { urls: 'stun:stun1.l.google.com:19302' }
            ]
        };
    }

    /**
     * Connect to signaling server and join/create room
     */
    async connect(roomId) {
        this.roomId = roomId;

        return new Promise((resolve, reject) => {
            this.ws = new WebSocket(this.signalingServerUrl);

            this.ws.onopen = () => {
                console.log('Connected to signaling server');
                this.ws.send(JSON.stringify({
                    type: 'join',
                    roomId: this.roomId
                }));
            };

            this.ws.onmessage = async (event) => {
                const message = JSON.parse(event.data);
                await this.handleSignalingMessage(message);

                if (message.type === 'ready') {
                    resolve();
                }
            };

            this.ws.onerror = (error) => {
                console.error('WebSocket error:', error);
                if (this.callbacks.onError) {
                    this.callbacks.onError(error);
                }
                reject(error);
            };

            this.ws.onclose = () => {
                console.log('Disconnected from signaling server');
                this.handleDisconnect();
            };
        });
    }

    /**
     * Handle signaling messages from server
     */
    async handleSignalingMessage(message) {
        switch (message.type) {
            case 'ready':
                this.isInitiator = message.isInitiator;
                console.log(`Ready - Initiator: ${this.isInitiator}`);

                if (this.isInitiator) {
                    await this.createOffer();
                }
                break;

            case 'offer':
                await this.handleOffer(message.offer);
                break;

            case 'answer':
                await this.handleAnswer(message.answer);
                break;

            case 'ice-candidate':
                await this.handleIceCandidate(message.candidate);
                break;
        }
    }

    /**
     * Initialize peer connection
     */
    createPeerConnection() {
        this.peerConnection = new RTCPeerConnection(this.configuration);

        // Handle ICE candidates
        this.peerConnection.onicecandidate = (event) => {
            if (event.candidate) {
                this.ws.send(JSON.stringify({
                    type: 'ice-candidate',
                    candidate: event.candidate,
                    roomId: this.roomId
                }));
            }
        };

        // Handle connection state changes
        this.peerConnection.onconnectionstatechange = () => {
            console.log('Connection state:', this.peerConnection.connectionState);

            if (this.peerConnection.connectionState === 'connected') {
                console.log('Peer connection established!');
                if (this.callbacks.onConnected) {
                    this.callbacks.onConnected();
                }
            } else if (this.peerConnection.connectionState === 'disconnected' ||
                       this.peerConnection.connectionState === 'failed') {
                this.handleDisconnect();
            }
        };

        // Handle data channel from remote peer (for non-initiator)
        this.peerConnection.ondatachannel = (event) => {
            this.dataChannel = event.channel;
            this.setupDataChannel();
        };

        return this.peerConnection;
    }

    /**
     * Create data channel and set up handlers
     */
    setupDataChannel() {
        this.dataChannel.onopen = () => {
            console.log('Data channel opened');
        };

        this.dataChannel.onclose = () => {
            console.log('Data channel closed');
        };

        this.dataChannel.onmessage = (event) => {
            if (this.callbacks.onMessage) {
                this.callbacks.onMessage(JSON.parse(event.data));
            }
        };
    }

    /**
     * Create WebRTC offer (initiator only)
     */
    async createOffer() {
        this.createPeerConnection();

        // Create data channel
        this.dataChannel = this.peerConnection.createDataChannel('drawingChannel');
        this.setupDataChannel();

        const offer = await this.peerConnection.createOffer();
        await this.peerConnection.setLocalDescription(offer);

        this.ws.send(JSON.stringify({
            type: 'offer',
            offer: offer,
            roomId: this.roomId
        }));
    }

    /**
     * Handle incoming offer
     */
    async handleOffer(offer) {
        this.createPeerConnection();

        await this.peerConnection.setRemoteDescription(new RTCSessionDescription(offer));

        const answer = await this.peerConnection.createAnswer();
        await this.peerConnection.setLocalDescription(answer);

        this.ws.send(JSON.stringify({
            type: 'answer',
            answer: answer,
            roomId: this.roomId
        }));
    }

    /**
     * Handle incoming answer
     */
    async handleAnswer(answer) {
        await this.peerConnection.setRemoteDescription(new RTCSessionDescription(answer));
    }

    /**
     * Handle incoming ICE candidate
     */
    async handleIceCandidate(candidate) {
        try {
            await this.peerConnection.addIceCandidate(new RTCIceCandidate(candidate));
        } catch (error) {
            console.error('Error adding ICE candidate:', error);
        }
    }

    /**
     * Send data to peer
     */
    send(data) {
        if (this.dataChannel && this.dataChannel.readyState === 'open') {
            this.dataChannel.send(JSON.stringify(data));
        } else {
            console.warn('Data channel not ready');
        }
    }

    /**
     * Handle disconnection
     */
    handleDisconnect() {
        if (this.callbacks.onDisconnected) {
            this.callbacks.onDisconnected();
        }

        this.cleanup();
    }

    /**
     * Clean up connection resources
     */
    cleanup() {
        if (this.dataChannel) {
            this.dataChannel.close();
            this.dataChannel = null;
        }

        if (this.peerConnection) {
            this.peerConnection.close();
            this.peerConnection = null;
        }

        if (this.ws) {
            this.ws.close();
            this.ws = null;
        }
    }

    /**
     * Manually disconnect
     */
    disconnect() {
        console.log('Manually disconnecting...');
        this.cleanup();
    }

    /**
     * Set event callbacks
     */
    on(event, callback) {
        if (this.callbacks.hasOwnProperty(`on${event.charAt(0).toUpperCase()}${event.slice(1)}`)) {
            this.callbacks[`on${event.charAt(0).toUpperCase()}${event.slice(1)}`] = callback;
        }
    }
}

window.WebRTCConnection = WebRTCConnection;
