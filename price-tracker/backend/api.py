"""
Flask API for the price tracker application.
"""
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import json
from typing import Dict

from database import Database
from scraper import PriceScraper
from notifications import EmailNotifier


class PriceTrackerAPI:
    """Price Tracker API server."""

    def __init__(self, config_path: str = None):
        """Initialize the API server."""
        self.app = Flask(__name__)
        CORS(self.app)  # Enable CORS for frontend

        # Load configuration
        self.config = self._load_config(config_path)

        # Initialize components
        self.db = Database()
        self.scraper = PriceScraper()

        # Initialize email notifier if configured
        self.notifier = None
        if self._is_email_configured():
            self.notifier = EmailNotifier(
                smtp_server=self.config['email']['smtp_server'],
                smtp_port=self.config['email']['smtp_port'],
                sender_email=self.config['email']['sender_email'],
                sender_password=self.config['email']['sender_password'],
                recipient_email=self.config['email']['recipient_email']
            )

        # Register routes
        self._register_routes()

    def _load_config(self, config_path: str = None) -> Dict:
        """Load configuration from file."""
        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(__file__), '..', 'config.json'
            )

        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                return json.load(f)
        else:
            # Return default configuration
            return {
                'email': {
                    'smtp_server': '',
                    'smtp_port': 587,
                    'sender_email': '',
                    'sender_password': '',
                    'recipient_email': ''
                },
                'scheduler': {
                    'check_time': '06:00'
                }
            }

    def _is_email_configured(self) -> bool:
        """Check if email is properly configured."""
        email_config = self.config.get('email', {})
        return all([
            email_config.get('smtp_server'),
            email_config.get('sender_email'),
            email_config.get('sender_password'),
            email_config.get('recipient_email')
        ])

    def _register_routes(self):
        """Register API routes."""

        # Serve frontend files
        frontend_dir = os.path.join(os.path.dirname(__file__), '..', 'frontend')

        @self.app.route('/')
        def serve_frontend():
            """Serve the main frontend page."""
            return send_from_directory(frontend_dir, 'index.html')

        @self.app.route('/<path:path>')
        def serve_static(path):
            """Serve static files."""
            return send_from_directory(frontend_dir, path)

        @self.app.route('/api/health', methods=['GET'])
        def health_check():
            """Health check endpoint."""
            return jsonify({
                'status': 'healthy',
                'email_configured': self._is_email_configured()
            })

        @self.app.route('/api/products', methods=['GET'])
        def get_products():
            """Get all tracked products."""
            try:
                products = self.db.get_all_active_products()
                return jsonify({'success': True, 'products': products})
            except Exception as e:
                return jsonify({'success': False, 'error': str(e)}), 500

        @self.app.route('/api/products/<int:product_id>', methods=['GET'])
        def get_product(product_id):
            """Get a specific product."""
            try:
                product = self.db.get_product_by_id(product_id)
                if product:
                    return jsonify({'success': True, 'product': product})
                else:
                    return jsonify({'success': False, 'error': 'Product not found'}), 404
            except Exception as e:
                return jsonify({'success': False, 'error': str(e)}), 500

        @self.app.route('/api/products', methods=['POST'])
        def add_product():
            """Add a new product to track."""
            try:
                data = request.get_json()
                url = data.get('url')

                if not url:
                    return jsonify({'success': False, 'error': 'URL is required'}), 400

                # Scrape product information
                name, price, store = self.scraper.scrape_product(url)

                if not name:
                    return jsonify({
                        'success': False,
                        'error': 'Could not scrape product information. Please check the URL.'
                    }), 400

                # Add to database
                product_id = self.db.add_product(name, url, store, price)

                product = self.db.get_product_by_id(product_id)

                return jsonify({
                    'success': True,
                    'message': 'Product added successfully',
                    'product': product
                }), 201

            except ValueError as e:
                return jsonify({'success': False, 'error': str(e)}), 400
            except Exception as e:
                return jsonify({'success': False, 'error': str(e)}), 500

        @self.app.route('/api/products/<int:product_id>', methods=['DELETE'])
        def delete_product(product_id):
            """Remove a product from tracking."""
            try:
                success = self.db.remove_product(product_id)
                if success:
                    return jsonify({
                        'success': True,
                        'message': 'Product removed successfully'
                    })
                else:
                    return jsonify({
                        'success': False,
                        'error': 'Product not found'
                    }), 404
            except Exception as e:
                return jsonify({'success': False, 'error': str(e)}), 500

        @self.app.route('/api/products/<int:product_id>/history', methods=['GET'])
        def get_price_history(product_id):
            """Get price history for a product."""
            try:
                limit = request.args.get('limit', type=int)
                history = self.db.get_price_history(product_id, limit)
                return jsonify({'success': True, 'history': history})
            except Exception as e:
                return jsonify({'success': False, 'error': str(e)}), 500

        @self.app.route('/api/products/<int:product_id>/refresh', methods=['POST'])
        def refresh_product_price(product_id):
            """Manually refresh a product's price."""
            try:
                product = self.db.get_product_by_id(product_id)
                if not product:
                    return jsonify({
                        'success': False,
                        'error': 'Product not found'
                    }), 404

                # Scrape current price
                _, price, _ = self.scraper.scrape_product(product['url'])

                if price is None:
                    return jsonify({
                        'success': False,
                        'error': 'Could not scrape current price'
                    }), 400

                # Update price
                old_price = product['current_price']
                success, price_dropped = self.db.update_product_price(product_id, price)

                # Send notification if price dropped
                if price_dropped and self.notifier and old_price:
                    updated_product = self.db.get_product_by_id(product_id)
                    self.notifier.send_price_drop_alert(updated_product, old_price, price)

                updated_product = self.db.get_product_by_id(product_id)

                return jsonify({
                    'success': True,
                    'message': 'Price updated successfully',
                    'product': updated_product,
                    'price_dropped': price_dropped
                })

            except Exception as e:
                return jsonify({'success': False, 'error': str(e)}), 500

        @self.app.route('/api/test-email', methods=['POST'])
        def test_email():
            """Send a test email."""
            try:
                if not self.notifier:
                    return jsonify({
                        'success': False,
                        'error': 'Email not configured'
                    }), 400

                self.notifier.send_test_email()
                return jsonify({
                    'success': True,
                    'message': 'Test email sent successfully'
                })

            except Exception as e:
                return jsonify({
                    'success': False,
                    'error': f'Failed to send email: {str(e)}'
                }), 500

        @self.app.route('/api/config', methods=['GET'])
        def get_config():
            """Get current configuration (without sensitive data)."""
            safe_config = {
                'email_configured': self._is_email_configured(),
                'check_time': self.config.get('scheduler', {}).get('check_time', '06:00')
            }
            return jsonify({'success': True, 'config': safe_config})

    def run(self, host='0.0.0.0', port=5000, debug=False):
        """Run the Flask application."""
        self.app.run(host=host, port=port, debug=debug)


def create_app(config_path: str = None):
    """Create and return the Flask app instance."""
    api = PriceTrackerAPI(config_path)
    return api.app


if __name__ == '__main__':
    api = PriceTrackerAPI()
    print("Starting Price Tracker API on http://localhost:5000")
    api.run(debug=True)
