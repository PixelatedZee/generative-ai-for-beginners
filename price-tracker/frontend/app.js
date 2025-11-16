// API Configuration
const API_BASE_URL = 'http://localhost:5000/api';

// Global state
let products = [];
let currentChart = null;

// Initialize the application
document.addEventListener('DOMContentLoaded', () => {
    loadProducts();

    // Allow Enter key to add product
    document.getElementById('productUrl').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            addProduct();
        }
    });
});

// Load all products
async function loadProducts() {
    try {
        const response = await fetch(`${API_BASE_URL}/products`);
        const data = await response.json();

        if (data.success) {
            products = data.products;
            renderProducts();
            updateStatistics();
        } else {
            showError('Failed to load products');
        }
    } catch (error) {
        console.error('Error loading products:', error);
        showError('Failed to connect to the server');
    }
}

// Render products in the grid
function renderProducts() {
    const container = document.getElementById('productsContainer');

    if (products.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <h3>No products tracked yet</h3>
                <p>Add a product URL above to start tracking prices!</p>
            </div>
        `;
        return;
    }

    container.innerHTML = products.map(product => {
        const trend = calculateTrend(product);
        const trendClass = trend.direction;
        const trendIcon = trend.direction === 'down' ? '📉' :
                         trend.direction === 'up' ? '📈' : '➡️';

        return `
            <div class="product-card">
                <div class="product-header">
                    <div class="product-name">${escapeHtml(product.name)}</div>
                    <span class="store-badge ${product.store}">${product.store}</span>
                </div>

                <div class="price-info">
                    <div class="current-price">
                        $${product.current_price ? product.current_price.toFixed(2) : 'N/A'}
                    </div>

                    ${product.current_price ? `
                        <div class="price-trend ${trendClass}">
                            ${trendIcon} ${trend.text}
                        </div>
                    ` : ''}

                    <div class="price-stats">
                        <div class="price-stat">
                            <div class="price-stat-label">Lowest</div>
                            <div class="price-stat-value">
                                $${product.lowest_price ? product.lowest_price.toFixed(2) : 'N/A'}
                            </div>
                        </div>
                        <div class="price-stat">
                            <div class="price-stat-label">Highest</div>
                            <div class="price-stat-value">
                                $${product.highest_price ? product.highest_price.toFixed(2) : 'N/A'}
                            </div>
                        </div>
                    </div>
                </div>

                <div class="product-actions">
                    <button onclick="viewHistory(${product.id})" class="btn btn-info">
                        History
                    </button>
                    <button onclick="refreshProduct(${product.id})" class="btn btn-secondary">
                        Refresh
                    </button>
                    <button onclick="deleteProduct(${product.id})" class="btn btn-danger">
                        Remove
                    </button>
                </div>

                ${product.last_checked ? `
                    <div class="last-checked">
                        Last checked: ${formatDate(product.last_checked)}
                    </div>
                ` : ''}
            </div>
        `;
    }).join('');
}

// Add a new product
async function addProduct() {
    const urlInput = document.getElementById('productUrl');
    const url = urlInput.value.trim();
    const messageDiv = document.getElementById('addProductMessage');

    if (!url) {
        showMessage('Please enter a product URL', 'error', messageDiv);
        return;
    }

    // Validate URL
    if (!url.includes('takealot.com') && !url.includes('amazon.')) {
        showMessage('Please enter a valid Takealot or Amazon URL', 'error', messageDiv);
        return;
    }

    try {
        showMessage('Adding product...', 'success', messageDiv);

        const response = await fetch(`${API_BASE_URL}/products`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ url }),
        });

        const data = await response.json();

        if (data.success) {
            showMessage('Product added successfully!', 'success', messageDiv);
            urlInput.value = '';
            await loadProducts();
        } else {
            showMessage(`Error: ${data.error}`, 'error', messageDiv);
        }
    } catch (error) {
        console.error('Error adding product:', error);
        showMessage('Failed to add product. Please try again.', 'error', messageDiv);
    }
}

// Delete a product
async function deleteProduct(productId) {
    if (!confirm('Are you sure you want to remove this product from tracking?')) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/products/${productId}`, {
            method: 'DELETE',
        });

        const data = await response.json();

        if (data.success) {
            await loadProducts();
        } else {
            alert(`Error: ${data.error}`);
        }
    } catch (error) {
        console.error('Error deleting product:', error);
        alert('Failed to delete product. Please try again.');
    }
}

// Refresh a single product's price
async function refreshProduct(productId) {
    try {
        const response = await fetch(`${API_BASE_URL}/products/${productId}/refresh`, {
            method: 'POST',
        });

        const data = await response.json();

        if (data.success) {
            await loadProducts();

            if (data.price_dropped) {
                alert('🎉 Price dropped! Check your email for details.');
            } else {
                alert('Price updated successfully!');
            }
        } else {
            alert(`Error: ${data.error}`);
        }
    } catch (error) {
        console.error('Error refreshing product:', error);
        alert('Failed to refresh product. Please try again.');
    }
}

// Refresh all products
async function refreshAllProducts() {
    if (!confirm('This will check prices for all tracked products. Continue?')) {
        return;
    }

    const promises = products.map(product => refreshProduct(product.id));

    try {
        await Promise.all(promises);
        alert('All products refreshed!');
    } catch (error) {
        console.error('Error refreshing products:', error);
        alert('Some products failed to refresh. Please try again.');
    }
}

// View price history
async function viewHistory(productId) {
    try {
        const product = products.find(p => p.id === productId);
        if (!product) return;

        const response = await fetch(`${API_BASE_URL}/products/${productId}/history`);
        const data = await response.json();

        if (data.success && data.history.length > 0) {
            showHistoryModal(product, data.history);
        } else {
            alert('No price history available yet.');
        }
    } catch (error) {
        console.error('Error loading history:', error);
        alert('Failed to load price history.');
    }
}

// Show history modal with chart
function showHistoryModal(product, history) {
    const modal = document.getElementById('historyModal');
    const productName = document.getElementById('modalProductName');

    productName.textContent = product.name;

    // Prepare chart data (reverse to show oldest first)
    const sortedHistory = [...history].reverse();
    const labels = sortedHistory.map(h => formatDate(h.timestamp));
    const prices = sortedHistory.map(h => h.price);

    // Destroy existing chart if any
    if (currentChart) {
        currentChart.destroy();
    }

    // Create new chart
    const ctx = document.getElementById('priceChart').getContext('2d');
    currentChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Price ($)',
                data: prices,
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                tension: 0.4,
                fill: true,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: false
                },
                title: {
                    display: true,
                    text: 'Price History'
                }
            },
            scales: {
                y: {
                    beginAtZero: false,
                    ticks: {
                        callback: function(value) {
                            return '$' + value.toFixed(2);
                        }
                    }
                }
            }
        }
    });

    // Show history details
    const detailsDiv = document.getElementById('historyDetails');
    detailsDiv.innerHTML = `
        <h3 style="margin-bottom: 10px;">Price Changes</h3>
        ${history.slice(0, 10).map(h => `
            <div class="history-item">
                <span>${formatDate(h.timestamp)}</span>
                <strong>$${h.price.toFixed(2)}</strong>
            </div>
        `).join('')}
        ${history.length > 10 ? `<p style="text-align: center; margin-top: 10px; color: #666;">Showing 10 of ${history.length} records</p>` : ''}
    `;

    modal.classList.add('show');
}

// Close modal
function closeModal() {
    const modal = document.getElementById('historyModal');
    modal.classList.remove('show');
}

// Calculate price trend
function calculateTrend(product) {
    if (!product.current_price || !product.highest_price || !product.lowest_price) {
        return { direction: 'stable', text: 'No data' };
    }

    const range = product.highest_price - product.lowest_price;
    const fromLowest = product.current_price - product.lowest_price;
    const percentageFromLowest = (fromLowest / range) * 100;

    if (percentageFromLowest < 33) {
        const savings = product.highest_price - product.current_price;
        return {
            direction: 'down',
            text: `Great price! Save $${savings.toFixed(2)}`
        };
    } else if (percentageFromLowest > 66) {
        return {
            direction: 'up',
            text: 'Price is high'
        };
    } else {
        return {
            direction: 'stable',
            text: 'Average price'
        };
    }
}

// Update statistics
function updateStatistics() {
    const totalProducts = products.length;
    let priceDrops = 0;
    let totalSavings = 0;

    products.forEach(product => {
        if (product.current_price && product.highest_price) {
            const trend = calculateTrend(product);
            if (trend.direction === 'down') {
                priceDrops++;
                totalSavings += (product.highest_price - product.current_price);
            }
        }
    });

    document.getElementById('totalProducts').textContent = totalProducts;
    document.getElementById('priceDrops').textContent = priceDrops;
    document.getElementById('totalSavings').textContent = `$${totalSavings.toFixed(2)}`;
}

// Helper functions
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function showMessage(message, type, element) {
    element.textContent = message;
    element.className = `message ${type}`;

    if (type === 'success') {
        setTimeout(() => {
            element.className = 'message';
        }, 5000);
    }
}

function showError(message) {
    const container = document.getElementById('productsContainer');
    container.innerHTML = `
        <div class="empty-state">
            <h3>Error</h3>
            <p>${message}</p>
        </div>
    `;
}

// Close modal when clicking outside
window.onclick = function(event) {
    const modal = document.getElementById('historyModal');
    if (event.target === modal) {
        closeModal();
    }
}
