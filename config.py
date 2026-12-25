# ==============================================================================
# CONFIGURATION MODULE
# ==============================================================================
"""
Configuration file containing all constants and settings for the funnel analysis.
"""

# Funnel stages in order
FUNNEL_STAGES: list[str] = [                                                                 # noqa
    "Landing Page View",
    "Product Details View",
    "Add to Cart",
    "Checkout Initiation",
    "Purchase Confirmation"
]

# Realistic conversion probabilities (based on industry averages)
ADVANCE_PROBABILITIES: dict[str, float] = {
    "Landing Page View": 0.55,
    "Product Details View": 0.48,
    "Add to Cart": 0.72,
    "Checkout Initiation": 0.78,
}

# Action mapping for raw clickstream events
ACTION_MAPPING: dict[str, str] = {
    'page_view': 'Landing Page View',
    'landing': 'Landing Page View',
    'product_view': 'Product Details View',
    'view_product': 'Product Details View',
    'add_cart': 'Add to Cart',
    'cart_add': 'Add to Cart',
    'checkout_start': 'Checkout Initiation',
    'begin_checkout': 'Checkout Initiation',
    'purchase': 'Purchase Confirmation',
    'order_complete': 'Purchase Confirmation',
}

# User segment definitions
USER_SEGMENTS: list[str] = ['new_user', 'returning_user', 'premium_user']

# Device types for analysis
DEVICE_TYPES: list[str] = ['mobile', 'desktop', 'tablet']

# Visualization settings
CHART_COLORS: dict[str, str] = {
    'primary': '#2E86AB',
    'success': '#06A77D',
    'warning': '#F18F01',
    'danger': '#C73E1D',
    'neutral': '#6C757D'
}

# Report settings
CRITICAL_DROPOUT_THRESHOLD: float = 35.0  # Alert if dropout exceeds 35%
LOW_CONVERSION_THRESHOLD: float = 50.0    # Flag stages with <50% conversion

# Export settings
EXPORT_FORMATS: list[str] = ['csv', 'json', 'html']
DEFAULT_EXPORT_DIR: str = './reports/'