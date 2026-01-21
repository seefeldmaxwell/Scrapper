#!/usr/bin/env python3
"""
Business Data Scraper - Production Web Application
Flask-based web interface with production optimizations
"""

import json
import os
import logging
from pathlib import Path
from datetime import datetime
from flask import Flask, render_template, jsonify, request, send_file
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import threading
from scrapers import (
    GoogleMapsScraper,
    WhitePagesScraper,
    YellowPagesScraper,
    SunBizScraper
)

# Configure logging for production
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
CORS(app)

# Initialize SocketIO with production settings
socketio = SocketIO(
    app,
    cors_allowed_origins="*",
    async_mode='eventlet',
    logger=False,
    engineio_logger=False
)

# Global state
scraping_tasks = {}
active_scrapers = {}


class WebScraperWrapper:
    """Wrapper to add web-specific functionality to scrapers"""

    def __init__(self, scraper, scraper_type):
        self.scraper = scraper
        self.scraper_type = scraper_type
        self.status = 'idle'
        self.progress = 0
        self.total = 0
        self.current_item = ''
        self.results_count = 0

    def scrape_with_progress(self, query):
        """Scrape with progress updates via WebSocket"""
        try:
            self.status = 'running'
            self.progress = 0
            socketio.emit('scraper_update', {
                'scraper': self.scraper_type,
                'status': self.status,
                'progress': self.progress,
                'message': f'Starting {self.scraper_type} scraper...'
            })

            results = self.scraper.scrape(query)

            self.results_count = len(results)
            self.status = 'completed'
            self.progress = 100

            socketio.emit('scraper_update', {
                'scraper': self.scraper_type,
                'status': self.status,
                'progress': self.progress,
                'results_count': self.results_count,
                'message': f'Completed! Found {self.results_count} results.'
            })

            return results

        except Exception as e:
            self.status = 'error'
            logger.error(f"Error in {self.scraper_type}: {e}")
            socketio.emit('scraper_update', {
                'scraper': self.scraper_type,
                'status': 'error',
                'message': f'Error: {str(e)}'
            })
            return []


@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration"""
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
        return jsonify({'success': True, 'config': config})
    except Exception as e:
        logger.error(f"Error loading config: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/config', methods=['POST'])
def update_config():
    """Update configuration"""
    try:
        config = request.json
        with open('config.json', 'w') as f:
            json.dump(config, f, indent=2)
        logger.info("Configuration updated")
        return jsonify({'success': True, 'message': 'Configuration updated'})
    except Exception as e:
        logger.error(f"Error updating config: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/scrape/start', methods=['POST'])
def start_scraping():
    """Start scraping process"""
    try:
        data = request.json
        scraper_type = data.get('scraper_type', 'all')

        # Load config
        with open('config.json', 'r') as f:
            config = json.load(f)

        # Start scraping in background thread
        thread = threading.Thread(
            target=run_scraper,
            args=(scraper_type, config)
        )
        thread.daemon = True
        thread.start()

        logger.info(f"Started scraping: {scraper_type}")
        return jsonify({
            'success': True,
            'message': f'Started scraping: {scraper_type}'
        })

    except Exception as e:
        logger.error(f"Error starting scraper: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


def run_scraper(scraper_type, config):
    """Run scraper in background"""
    try:
        output_dir = config.get('output', {}).get('directory', 'output')
        output_format = config.get('output', {}).get('format', 'csv')

        if scraper_type == 'google_maps' or scraper_type == 'all':
            if config.get('google_maps', {}).get('enabled', False):
                socketio.emit('log', {'message': 'Starting Google Maps scraper...', 'type': 'info'})
                scraper = GoogleMapsScraper(config)
                wrapper = WebScraperWrapper(scraper, 'google_maps')
                queries = config['google_maps'].get('search_queries', [])

                for query in queries:
                    wrapper.scrape_with_progress(query)

                if output_format == 'csv':
                    scraper.save_to_csv('google_maps_results.csv', output_dir)
                else:
                    scraper.save_to_json('google_maps_results.json', output_dir)

        if scraper_type == 'white_pages' or scraper_type == 'all':
            if config.get('white_pages', {}).get('enabled', False):
                socketio.emit('log', {'message': 'Starting White Pages scraper...', 'type': 'info'})
                scraper = WhitePagesScraper(config)
                wrapper = WebScraperWrapper(scraper, 'white_pages')
                queries = config['white_pages'].get('search_queries', [])

                for query in queries:
                    wrapper.scrape_with_progress(query)

                if output_format == 'csv':
                    scraper.save_to_csv('white_pages_results.csv', output_dir)
                else:
                    scraper.save_to_json('white_pages_results.json', output_dir)

        if scraper_type == 'yellow_pages' or scraper_type == 'all':
            if config.get('yellow_pages', {}).get('enabled', False):
                socketio.emit('log', {'message': 'Starting Yellow Pages scraper...', 'type': 'info'})
                scraper = YellowPagesScraper(config)
                wrapper = WebScraperWrapper(scraper, 'yellow_pages')
                queries = config['yellow_pages'].get('search_queries', [])

                for query in queries:
                    wrapper.scrape_with_progress(query)

                if output_format == 'csv':
                    scraper.save_to_csv('yellow_pages_results.csv', output_dir)
                else:
                    scraper.save_to_json('yellow_pages_results.json', output_dir)

        if scraper_type == 'sunbiz' or scraper_type == 'all':
            if config.get('sunbiz', {}).get('enabled', False):
                socketio.emit('log', {'message': 'Starting SunBiz scraper...', 'type': 'info'})
                scraper = SunBizScraper(config)
                wrapper = WebScraperWrapper(scraper, 'sunbiz')
                queries = config['sunbiz'].get('search_queries', [])

                for query in queries:
                    wrapper.scrape_with_progress(query)

                if output_format == 'csv':
                    scraper.save_to_csv('sunbiz_results.csv', output_dir)
                else:
                    scraper.save_to_json('sunbiz_results.json', output_dir)

        socketio.emit('scraping_complete', {
            'message': 'All scraping tasks completed!',
            'timestamp': datetime.now().isoformat()
        })
        logger.info("All scraping tasks completed")

    except Exception as e:
        logger.error(f"Error in scraper thread: {e}")
        socketio.emit('log', {'message': f'Error: {str(e)}', 'type': 'error'})


@app.route('/api/results', methods=['GET'])
def get_results():
    """Get list of result files"""
    try:
        output_dir = Path('output')
        if not output_dir.exists():
            return jsonify({'success': True, 'files': []})

        files = []
        for file in output_dir.iterdir():
            if file.is_file() and file.suffix in ['.csv', '.json']:
                files.append({
                    'name': file.name,
                    'size': file.stat().st_size,
                    'modified': datetime.fromtimestamp(file.stat().st_mtime).isoformat()
                })

        return jsonify({'success': True, 'files': files})

    except Exception as e:
        logger.error(f"Error getting results: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/results/<filename>', methods=['GET'])
def download_result(filename):
    """Download a result file"""
    try:
        file_path = Path('output') / filename
        if not file_path.exists():
            return jsonify({'success': False, 'error': 'File not found'}), 404

        return send_file(file_path, as_attachment=True)

    except Exception as e:
        logger.error(f"Error downloading file: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/results/<filename>/preview', methods=['GET'])
def preview_result(filename):
    """Preview result file content"""
    try:
        file_path = Path('output') / filename
        if not file_path.exists():
            return jsonify({'success': False, 'error': 'File not found'}), 404

        import pandas as pd

        if filename.endswith('.csv'):
            df = pd.read_csv(file_path)
            data = df.head(100).to_dict('records')
            columns = df.columns.tolist()
        elif filename.endswith('.json'):
            with open(file_path, 'r') as f:
                data = json.load(f)[:100]
            columns = list(data[0].keys()) if data else []
        else:
            return jsonify({'success': False, 'error': 'Unsupported file type'}), 400

        return jsonify({
            'success': True,
            'data': data,
            'columns': columns,
            'total': len(data)
        })

    except Exception as e:
        logger.error(f"Error previewing file: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@socketio.on('connect')
def handle_connect():
    """Handle WebSocket connection"""
    logger.info('Client connected')
    emit('log', {'message': 'Connected to scraper server', 'type': 'success'})


@socketio.on('disconnect')
def handle_disconnect():
    """Handle WebSocket disconnection"""
    logger.info('Client disconnected')


if __name__ == '__main__':
    # Ensure output directory exists
    Path('output').mkdir(exist_ok=True)

    # Get configuration from environment
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 5000))

    # Run the app
    logger.info(f"Starting Business Data Scraper Web App on {host}:{port}")
    socketio.run(app, host=host, port=port, debug=False)
