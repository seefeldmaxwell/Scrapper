// Business Data Scraper - JavaScript

// Initialize Socket.IO connection
const socket = io();

// Global state
let currentConfig = null;

// DOM Elements
const tabs = document.querySelectorAll('.tab-button');
const tabContents = document.querySelectorAll('.tab-content');
const startBtn = document.getElementById('start-btn');
const scraperTypeSelect = document.getElementById('scraper-type');
const configEditor = document.getElementById('config-editor');
const saveConfigBtn = document.getElementById('save-config-btn');
const resetConfigBtn = document.getElementById('reset-config-btn');
const refreshResultsBtn = document.getElementById('refresh-results-btn');
const logContainer = document.getElementById('log-container');
const resultsListContainer = document.getElementById('results-list');
const previewSection = document.getElementById('preview-section');

// Tab switching
tabs.forEach(tab => {
    tab.addEventListener('click', () => {
        const targetTab = tab.dataset.tab;

        // Remove active class from all tabs and contents
        tabs.forEach(t => t.classList.remove('active'));
        tabContents.forEach(c => c.classList.remove('active'));

        // Add active class to clicked tab and corresponding content
        tab.classList.add('active');
        document.getElementById(`${targetTab}-tab`).classList.add('active');

        // Load data based on tab
        if (targetTab === 'config') {
            loadConfiguration();
        } else if (targetTab === 'results') {
            loadResults();
        }
    });
});

// Start scraping
startBtn.addEventListener('click', async () => {
    const scraperType = scraperTypeSelect.value;

    // Disable button
    startBtn.disabled = true;
    startBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Scraping...';

    // Reset progress
    resetProgress();

    try {
        const response = await fetch('/api/scrape/start', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ scraper_type: scraperType })
        });

        const data = await response.json();

        if (data.success) {
            addLog('success', data.message);
        } else {
            addLog('error', `Error: ${data.error}`);
            enableStartButton();
        }
    } catch (error) {
        addLog('error', `Error: ${error.message}`);
        enableStartButton();
    }
});

// Configuration management
async function loadConfiguration() {
    try {
        const response = await fetch('/api/config');
        const data = await response.json();

        if (data.success) {
            currentConfig = data.config;
            configEditor.value = JSON.stringify(data.config, null, 2);
        } else {
            addLog('error', `Error loading config: ${data.error}`);
        }
    } catch (error) {
        addLog('error', `Error loading config: ${error.message}`);
    }
}

saveConfigBtn.addEventListener('click', async () => {
    try {
        const config = JSON.parse(configEditor.value);

        const response = await fetch('/api/config', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(config)
        });

        const data = await response.json();

        if (data.success) {
            alert('Configuration saved successfully!');
            currentConfig = config;
        } else {
            alert(`Error: ${data.error}`);
        }
    } catch (error) {
        alert(`Error: ${error.message}`);
    }
});

resetConfigBtn.addEventListener('click', () => {
    if (currentConfig) {
        configEditor.value = JSON.stringify(currentConfig, null, 2);
    }
});

// Results management
refreshResultsBtn.addEventListener('click', loadResults);

async function loadResults() {
    try {
        const response = await fetch('/api/results');
        const data = await response.json();

        if (data.success) {
            displayResults(data.files);
        } else {
            resultsListContainer.innerHTML = `<p class="text-muted">Error loading results: ${data.error}</p>`;
        }
    } catch (error) {
        resultsListContainer.innerHTML = `<p class="text-muted">Error loading results: ${error.message}</p>`;
    }
}

function displayResults(files) {
    if (files.length === 0) {
        resultsListContainer.innerHTML = '<p class="text-muted">No results yet. Run a scraper to generate data.</p>';
        return;
    }

    const html = files.map(file => `
        <div class="result-item">
            <div class="result-info">
                <h4><i class="fas fa-file"></i> ${file.name}</h4>
                <div class="result-meta">
                    <span><i class="fas fa-hdd"></i> ${formatFileSize(file.size)}</span>
                    <span><i class="fas fa-clock"></i> ${formatDate(file.modified)}</span>
                </div>
            </div>
            <div class="result-actions">
                <button class="btn btn-secondary btn-small" onclick="previewFile('${file.name}')">
                    <i class="fas fa-eye"></i> Preview
                </button>
                <button class="btn btn-primary btn-small" onclick="downloadFile('${file.name}')">
                    <i class="fas fa-download"></i> Download
                </button>
            </div>
        </div>
    `).join('');

    resultsListContainer.innerHTML = html;
}

async function previewFile(filename) {
    try {
        const response = await fetch(`/api/results/${filename}/preview`);
        const data = await response.json();

        if (data.success) {
            displayPreview(filename, data.columns, data.data);
        } else {
            alert(`Error: ${data.error}`);
        }
    } catch (error) {
        alert(`Error: ${error.message}`);
    }
}

function displayPreview(filename, columns, data) {
    const tableHtml = `
        <h4><i class="fas fa-file"></i> ${filename} (showing first ${data.length} rows)</h4>
        <table class="preview-table">
            <thead>
                <tr>
                    ${columns.map(col => `<th>${col}</th>`).join('')}
                </tr>
            </thead>
            <tbody>
                ${data.map(row => `
                    <tr>
                        ${columns.map(col => `<td>${row[col] || ''}</td>`).join('')}
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;

    document.getElementById('preview-container').innerHTML = tableHtml;
    previewSection.style.display = 'block';
    previewSection.scrollIntoView({ behavior: 'smooth' });
}

function downloadFile(filename) {
    window.location.href = `/api/results/${filename}`;
}

// WebSocket event handlers
socket.on('connect', () => {
    addLog('success', 'Connected to server');
});

socket.on('disconnect', () => {
    addLog('warning', 'Disconnected from server');
    enableStartButton();
});

socket.on('log', (data) => {
    addLog(data.type || 'info', data.message);
});

socket.on('scraper_update', (data) => {
    updateProgress(data.scraper, data.status, data.progress || 0, data.message);
    addLog('info', `[${data.scraper}] ${data.message}`);
});

socket.on('scraping_complete', (data) => {
    addLog('success', data.message);
    enableStartButton();

    // Show notification
    if ('Notification' in window && Notification.permission === 'granted') {
        new Notification('Scraping Complete', {
            body: data.message,
            icon: '/static/favicon.ico'
        });
    }
});

// Helper functions
function addLog(type, message) {
    const time = new Date().toLocaleTimeString();
    const logEntry = document.createElement('div');
    logEntry.className = `log-entry log-${type}`;
    logEntry.innerHTML = `
        <span class="log-time">[${time}]</span>
        <span class="log-message">${message}</span>
    `;

    logContainer.appendChild(logEntry);
    logContainer.scrollTop = logContainer.scrollHeight;

    // Keep only last 100 logs
    const logs = logContainer.querySelectorAll('.log-entry');
    if (logs.length > 100) {
        logs[0].remove();
    }
}

function updateProgress(scraper, status, progress, message) {
    const statusElem = document.getElementById(`status-${scraper}`);
    const progressElem = document.getElementById(`progress-${scraper}`);
    const infoElem = document.getElementById(`info-${scraper}`);

    if (statusElem) {
        statusElem.textContent = status.charAt(0).toUpperCase() + status.slice(1);
        statusElem.className = `progress-status ${status}`;
    }

    if (progressElem) {
        progressElem.style.width = `${progress}%`;
    }

    if (infoElem) {
        infoElem.textContent = message;
    }
}

function resetProgress() {
    const scrapers = ['google_maps', 'white_pages', 'yellow_pages', 'sunbiz'];

    scrapers.forEach(scraper => {
        updateProgress(scraper, 'idle', 0, 'Waiting...');
    });

    // Clear logs
    logContainer.innerHTML = '<div class="log-entry log-info"><span class="log-time">[--:--:--]</span><span class="log-message">Starting scraper...</span></div>';
}

function enableStartButton() {
    startBtn.disabled = false;
    startBtn.innerHTML = '<i class="fas fa-play"></i> Start Scraping';
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
}

// Request notification permission
if ('Notification' in window && Notification.permission === 'default') {
    Notification.requestPermission();
}

// Initialize
window.addEventListener('load', () => {
    addLog('info', 'Business Data Scraper initialized');
    loadConfiguration();
});
