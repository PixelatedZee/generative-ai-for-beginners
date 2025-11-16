"""
Web scraper for Takealot and Amazon product prices.
"""
import re
import time
from typing import Optional, Tuple
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse


class PriceScraper:
    """Web scraper for e-commerce sites."""

    def __init__(self):
        """Initialize scraper with headers."""
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        self.timeout = 10

    def scrape_product(self, url: str) -> Tuple[Optional[str], Optional[float], Optional[str]]:
        """
        Scrape product information from URL.

        Args:
            url: Product URL

        Returns:
            Tuple of (product_name, price, store)
        """
        store = self._identify_store(url)

        if store == 'takealot':
            return self._scrape_takealot(url)
        elif store == 'amazon':
            return self._scrape_amazon(url)
        else:
            raise ValueError(f"Unsupported store. URL must be from Takealot or Amazon.")

    def _identify_store(self, url: str) -> Optional[str]:
        """
        Identify the store from URL.

        Args:
            url: Product URL

        Returns:
            Store name (takealot or amazon)
        """
        domain = urlparse(url).netloc.lower()

        if 'takealot' in domain:
            return 'takealot'
        elif 'amazon' in domain:
            return 'amazon'
        else:
            return None

    def _scrape_takealot(self, url: str) -> Tuple[Optional[str], Optional[float], str]:
        """
        Scrape Takealot product.

        Args:
            url: Takealot product URL

        Returns:
            Tuple of (product_name, price, 'takealot')
        """
        try:
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Extract product name
            name = None
            name_tag = soup.find('h1', {'class': 'page-heading'})
            if not name_tag:
                name_tag = soup.find('h1')
            if name_tag:
                name = name_tag.text.strip()

            # Extract price - Takealot uses various price selectors
            price = None

            # Try primary price selector
            price_tag = soup.find('span', {'class': 'currency'})
            if price_tag:
                price_text = price_tag.find_next('span')
                if price_text:
                    price = self._parse_price(price_text.text)

            # Try alternative selectors
            if not price:
                price_selectors = [
                    {'class': 'price'},
                    {'class': 'product-price'},
                    {'data-ref': 'product-price'}
                ]

                for selector in price_selectors:
                    price_tag = soup.find('div', selector)
                    if not price_tag:
                        price_tag = soup.find('span', selector)

                    if price_tag:
                        price = self._parse_price(price_tag.text)
                        if price:
                            break

            return name, price, 'takealot'

        except requests.RequestException as e:
            print(f"Error scraping Takealot: {e}")
            return None, None, 'takealot'
        except Exception as e:
            print(f"Unexpected error scraping Takealot: {e}")
            return None, None, 'takealot'

    def _scrape_amazon(self, url: str) -> Tuple[Optional[str], Optional[float], str]:
        """
        Scrape Amazon product.

        Args:
            url: Amazon product URL

        Returns:
            Tuple of (product_name, price, 'amazon')
        """
        try:
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Extract product name
            name = None
            name_selectors = [
                {'id': 'productTitle'},
                {'id': 'title'},
                {'class': 'product-title'}
            ]

            for selector in name_selectors:
                name_tag = soup.find('span', selector)
                if not name_tag:
                    name_tag = soup.find('h1', selector)

                if name_tag:
                    name = name_tag.text.strip()
                    break

            # Extract price - Amazon has multiple price formats
            price = None

            # Try different price selectors
            price_selectors = [
                {'class': 'a-price-whole'},
                {'class': 'a-offscreen'},
                {'id': 'priceblock_ourprice'},
                {'id': 'priceblock_dealprice'},
                {'class': 'priceToPay'}
            ]

            for selector in price_selectors:
                price_tag = soup.find('span', selector)

                if price_tag:
                    price = self._parse_price(price_tag.text)
                    if price:
                        break

            return name, price, 'amazon'

        except requests.RequestException as e:
            print(f"Error scraping Amazon: {e}")
            return None, None, 'amazon'
        except Exception as e:
            print(f"Unexpected error scraping Amazon: {e}")
            return None, None, 'amazon'

    def _parse_price(self, price_text: str) -> Optional[float]:
        """
        Parse price from text.

        Args:
            price_text: Raw price text

        Returns:
            Price as float or None
        """
        try:
            # Remove currency symbols, commas, and whitespace
            cleaned = re.sub(r'[^\d.,]', '', price_text)

            # Handle different decimal separators
            # Replace comma with dot if it appears to be a decimal separator
            if ',' in cleaned and '.' not in cleaned:
                cleaned = cleaned.replace(',', '.')
            elif ',' in cleaned and '.' in cleaned:
                # Remove comma (thousands separator)
                cleaned = cleaned.replace(',', '')

            price = float(cleaned)
            return price if price > 0 else None

        except (ValueError, AttributeError):
            return None


def test_scraper():
    """Test the scraper with sample URLs."""
    scraper = PriceScraper()

    # Test URLs (replace with actual product URLs for testing)
    test_urls = [
        # Add real Takealot URL here for testing
        # 'https://www.takealot.com/...',
        # Add real Amazon URL here for testing
        # 'https://www.amazon.com/...'
    ]

    for url in test_urls:
        print(f"\nTesting URL: {url}")
        name, price, store = scraper.scrape_product(url)
        print(f"Store: {store}")
        print(f"Product: {name}")
        print(f"Price: {price}")


if __name__ == '__main__':
    test_scraper()
