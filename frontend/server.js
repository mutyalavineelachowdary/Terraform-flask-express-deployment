const express = require('express');
const path = require('path');
const cors = require('cors');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 3000;
const BACKEND_URL = process.env.BACKEND_URL || 'http://localhost:5000';

app.use(cors());
app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));

// Config endpoint exposing backend url to client
app.get('/api/config', (req, res) => {
    res.json({
        backendUrl: BACKEND_URL,
        frontendPort: PORT,
        nodeEnv: process.env.NODE_ENV || 'production'
    });
});

// Proxy route to avoid CORS or complex networking issues if needed
app.get('/api/proxy/status', async (req, res) => {
    try {
        const response = await fetch(`${BACKEND_URL}/api/status`);
        const data = await response.json();
        res.json(data);
    } catch (err) {
        res.status(502).json({ error: 'Failed to connect to Flask backend', details: err.message, targetUrl: BACKEND_URL });
    }
});

app.get('/api/proxy/items', async (req, res) => {
    try {
        const response = await fetch(`${BACKEND_URL}/api/items`);
        const data = await response.json();
        res.json(data);
    } catch (err) {
        res.status(502).json({ error: 'Failed to connect to Flask backend', details: err.message });
    }
});

app.post('/api/proxy/items', async (req, res) => {
    try {
        const response = await fetch(`${BACKEND_URL}/api/items`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(req.body)
        });
        const data = await response.json();
        res.status(response.status).json(data);
    } catch (err) {
        res.status(502).json({ error: 'Failed to post to Flask backend', details: err.message });
    }
});

app.listen(PORT, '0.0.0.0', () => {
    console.log(`Express frontend running on port ${PORT}`);
    console.log(`Connected Flask Backend URL: ${BACKEND_URL}`);
});
