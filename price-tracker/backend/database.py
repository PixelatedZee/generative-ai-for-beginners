"""
Database models and operations for the price tracker application.
"""
import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional, Tuple

DATABASE_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'price_tracker.db')


class Database:
    """Database manager for price tracking."""

    def __init__(self, db_path: str = DATABASE_PATH):
        """Initialize database connection."""
        self.db_path = db_path
        self._ensure_data_directory()
        self._init_db()

    def _ensure_data_directory(self):
        """Ensure the data directory exists."""
        data_dir = os.path.dirname(self.db_path)
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)

    def _get_connection(self) -> sqlite3.Connection:
        """Get a database connection."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        """Initialize database schema."""
        conn = self._get_connection()
        cursor = conn.cursor()

        # Products table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                url TEXT NOT NULL UNIQUE,
                store TEXT NOT NULL,
                current_price REAL,
                lowest_price REAL,
                highest_price REAL,
                last_checked TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                active INTEGER DEFAULT 1
            )
        ''')

        # Price history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS price_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                price REAL NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        ''')

        # Create indexes for better performance
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_product_id
            ON price_history(product_id)
        ''')

        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_timestamp
            ON price_history(timestamp)
        ''')

        conn.commit()
        conn.close()

    def add_product(self, name: str, url: str, store: str, price: Optional[float] = None) -> int:
        """
        Add a new product to track.

        Args:
            name: Product name
            url: Product URL
            store: Store name (takealot or amazon)
            price: Initial price (optional)

        Returns:
            Product ID
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute('''
                INSERT INTO products (name, url, store, current_price, lowest_price, highest_price, last_checked)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (name, url, store.lower(), price, price, price, datetime.now()))

            product_id = cursor.lastrowid

            # Add initial price to history if provided
            if price is not None:
                cursor.execute('''
                    INSERT INTO price_history (product_id, price)
                    VALUES (?, ?)
                ''', (product_id, price))

            conn.commit()
            return product_id
        except sqlite3.IntegrityError:
            raise ValueError(f"Product with URL {url} already exists")
        finally:
            conn.close()

    def remove_product(self, product_id: int) -> bool:
        """
        Remove a product from tracking (soft delete).

        Args:
            product_id: Product ID

        Returns:
            True if successful
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE products SET active = 0 WHERE id = ?
        ''', (product_id,))

        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success

    def get_all_active_products(self) -> List[Dict]:
        """
        Get all active products.

        Returns:
            List of product dictionaries
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, name, url, store, current_price, lowest_price, highest_price,
                   last_checked, created_at
            FROM products
            WHERE active = 1
            ORDER BY created_at DESC
        ''')

        products = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return products

    def get_product_by_id(self, product_id: int) -> Optional[Dict]:
        """
        Get a product by ID.

        Args:
            product_id: Product ID

        Returns:
            Product dictionary or None
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, name, url, store, current_price, lowest_price, highest_price,
                   last_checked, created_at
            FROM products
            WHERE id = ? AND active = 1
        ''', (product_id,))

        row = cursor.fetchone()
        conn.close()

        return dict(row) if row else None

    def update_product_price(self, product_id: int, new_price: float) -> Tuple[bool, bool]:
        """
        Update product price and track in history.

        Args:
            product_id: Product ID
            new_price: New price

        Returns:
            Tuple of (success, price_dropped)
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        # Get current product data
        cursor.execute('''
            SELECT current_price, lowest_price, highest_price
            FROM products
            WHERE id = ? AND active = 1
        ''', (product_id,))

        row = cursor.fetchone()
        if not row:
            conn.close()
            return False, False

        current_price = row['current_price']
        lowest_price = row['lowest_price']
        highest_price = row['highest_price']

        # Determine if price dropped
        price_dropped = current_price is not None and new_price < current_price

        # Update lowest and highest prices
        new_lowest = min(lowest_price, new_price) if lowest_price is not None else new_price
        new_highest = max(highest_price, new_price) if highest_price is not None else new_price

        # Update product
        cursor.execute('''
            UPDATE products
            SET current_price = ?, lowest_price = ?, highest_price = ?, last_checked = ?
            WHERE id = ?
        ''', (new_price, new_lowest, new_highest, datetime.now(), product_id))

        # Add to price history
        cursor.execute('''
            INSERT INTO price_history (product_id, price)
            VALUES (?, ?)
        ''', (product_id, new_price))

        conn.commit()
        conn.close()

        return True, price_dropped

    def get_price_history(self, product_id: int, limit: Optional[int] = None) -> List[Dict]:
        """
        Get price history for a product.

        Args:
            product_id: Product ID
            limit: Maximum number of records to return

        Returns:
            List of price history dictionaries
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        query = '''
            SELECT id, product_id, price, timestamp
            FROM price_history
            WHERE product_id = ?
            ORDER BY timestamp DESC
        '''

        if limit:
            query += f' LIMIT {limit}'

        cursor.execute(query, (product_id,))

        history = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return history

    def get_products_needing_update(self) -> List[Dict]:
        """
        Get all active products that need price updates.

        Returns:
            List of product dictionaries
        """
        return self.get_all_active_products()
