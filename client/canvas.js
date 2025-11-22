/**
 * Collaborative Drawing Canvas
 * Generated ephemeral workspace for two users
 */

class CollaborativeCanvas {
    constructor(canvasElement, workspaceSpec, isLocalUser) {
        this.canvas = canvasElement;
        this.ctx = this.canvas.getContext('2d');
        this.workspaceSpec = workspaceSpec;
        this.isLocalUser = isLocalUser;

        this.isDrawing = false;
        this.currentTool = 'pen';
        this.currentColor = isLocalUser ? workspaceSpec.userAColor : workspaceSpec.userBColor;
        this.currentSize = workspaceSpec.defaultToolSize;

        this.lastX = 0;
        this.lastY = 0;

        this.init();
    }

    init() {
        // Set canvas size
        this.resizeCanvas();
        window.addEventListener('resize', () => this.resizeCanvas());

        // Set background color from workspace spec
        this.ctx.fillStyle = this.workspaceSpec.canvasBackground;
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);

        // Set up drawing context
        this.ctx.lineCap = 'round';
        this.ctx.lineJoin = 'round';

        // Attach event listeners
        this.attachEventListeners();
    }

    resizeCanvas() {
        const container = this.canvas.parentElement;
        this.canvas.width = container.clientWidth;
        this.canvas.height = container.clientHeight;

        // Redraw background
        this.ctx.fillStyle = this.workspaceSpec.canvasBackground;
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);
    }

    attachEventListeners() {
        // Mouse events
        this.canvas.addEventListener('mousedown', (e) => this.startDrawing(e));
        this.canvas.addEventListener('mousemove', (e) => this.draw(e));
        this.canvas.addEventListener('mouseup', () => this.stopDrawing());
        this.canvas.addEventListener('mouseout', () => this.stopDrawing());

        // Touch events for mobile
        this.canvas.addEventListener('touchstart', (e) => {
            e.preventDefault();
            const touch = e.touches[0];
            const mouseEvent = new MouseEvent('mousedown', {
                clientX: touch.clientX,
                clientY: touch.clientY
            });
            this.canvas.dispatchEvent(mouseEvent);
        });

        this.canvas.addEventListener('touchmove', (e) => {
            e.preventDefault();
            const touch = e.touches[0];
            const mouseEvent = new MouseEvent('mousemove', {
                clientX: touch.clientX,
                clientY: touch.clientY
            });
            this.canvas.dispatchEvent(mouseEvent);
        });

        this.canvas.addEventListener('touchend', (e) => {
            e.preventDefault();
            const mouseEvent = new MouseEvent('mouseup', {});
            this.canvas.dispatchEvent(mouseEvent);
        });
    }

    startDrawing(e) {
        this.isDrawing = true;
        const pos = this.getMousePos(e);
        this.lastX = pos.x;
        this.lastY = pos.y;
    }

    draw(e) {
        if (!this.isDrawing) return;

        const pos = this.getMousePos(e);

        const drawData = {
            type: 'draw',
            tool: this.currentTool,
            color: this.currentColor,
            size: this.currentSize,
            fromX: this.lastX,
            fromY: this.lastY,
            toX: pos.x,
            toY: pos.y
        };

        // Draw locally
        this.drawStroke(drawData);

        // Send to peer
        if (this.onDrawCallback) {
            this.onDrawCallback(drawData);
        }

        this.lastX = pos.x;
        this.lastY = pos.y;
    }

    stopDrawing() {
        this.isDrawing = false;
    }

    getMousePos(e) {
        const rect = this.canvas.getBoundingClientRect();
        return {
            x: e.clientX - rect.left,
            y: e.clientY - rect.top
        };
    }

    /**
     * Draw stroke on canvas (local or remote)
     */
    drawStroke(drawData) {
        this.ctx.beginPath();
        this.ctx.moveTo(drawData.fromX, drawData.fromY);
        this.ctx.lineTo(drawData.toX, drawData.toY);

        if (drawData.tool === 'eraser') {
            this.ctx.globalCompositeOperation = 'destination-out';
            this.ctx.lineWidth = drawData.size * 3;
            this.ctx.strokeStyle = 'rgba(0,0,0,1)';
        } else {
            this.ctx.globalCompositeOperation = 'source-over';
            this.ctx.lineWidth = drawData.size;
            this.ctx.strokeStyle = drawData.color;
        }

        this.ctx.stroke();
    }

    /**
     * Handle remote drawing data
     */
    handleRemoteDrawing(drawData) {
        this.drawStroke(drawData);
    }

    /**
     * Set callback for when local user draws
     */
    setOnDrawCallback(callback) {
        this.onDrawCallback = callback;
    }

    /**
     * Change tool
     */
    setTool(tool) {
        this.currentTool = tool;
    }

    /**
     * Change color
     */
    setColor(color) {
        this.currentColor = color;
    }

    /**
     * Change brush size
     */
    setSize(size) {
        this.currentSize = size;
    }

    /**
     * Clear canvas
     */
    clear() {
        this.ctx.fillStyle = this.workspaceSpec.canvasBackground;
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);

        // Notify peer
        if (this.onDrawCallback) {
            this.onDrawCallback({ type: 'clear' });
        }
    }

    /**
     * Destroy canvas (for session dissolution)
     */
    destroy() {
        // Remove event listeners
        this.canvas.removeEventListener('mousedown', this.startDrawing);
        this.canvas.removeEventListener('mousemove', this.draw);
        this.canvas.removeEventListener('mouseup', this.stopDrawing);
        this.canvas.removeEventListener('mouseout', this.stopDrawing);

        // Clear canvas
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
    }
}

window.CollaborativeCanvas = CollaborativeCanvas;
