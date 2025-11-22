/**
 * Local Storage System - POD-like Layer
 * All user data stays on their device
 */

class UserPOD {
    constructor() {
        this.storageKey = 'jit-user-profile';
        this.init();
    }

    init() {
        const stored = localStorage.getItem(this.storageKey);
        if (!stored) {
            // Create default profile
            this.profile = {
                username: 'User-' + Math.random().toString(36).substr(2, 6),
                canvasBackgroundColor: '#ffffff',
                preferredDrawColor: '#000000',
                preferredToolSize: 3,
                drawingHistory: [],
                createdAt: new Date().toISOString()
            };
            this.save();
        } else {
            this.profile = JSON.parse(stored);
        }
    }

    save() {
        localStorage.setItem(this.storageKey, JSON.stringify(this.profile));
    }

    getProfile() {
        return { ...this.profile };
    }

    updateProfile(updates) {
        this.profile = { ...this.profile, ...updates };
        this.save();
    }

    addSessionToHistory(sessionData) {
        this.profile.drawingHistory.push({
            timestamp: new Date().toISOString(),
            partner: sessionData.partner,
            duration: sessionData.duration,
            // Note: NO drawing data stored, only metadata
        });
        this.save();
    }

    clearHistory() {
        this.profile.drawingHistory = [];
        this.save();
    }

    exportForHandshake() {
        // Export only what's needed for LLM negotiation
        return {
            username: this.profile.username,
            preferences: {
                canvasBackground: this.profile.canvasBackgroundColor,
                drawColor: this.profile.preferredDrawColor,
                toolSize: this.profile.preferredToolSize
            }
        };
    }

    reset() {
        localStorage.removeItem(this.storageKey);
        this.init();
    }
}

// Export for use in main app
window.UserPOD = UserPOD;
