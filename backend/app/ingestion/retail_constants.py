STATES_AND_CITIES = {
    "Delhi": ("DL", ["New Delhi"]),
    "Uttar Pradesh": ("UP", ["Noida", "Lucknow", "Agra"]),
    "Maharashtra": ("MH", ["Mumbai", "Pune"]),
    "Karnataka": ("KA", ["Bengaluru", "Mysuru"]),
    "Tamil Nadu": ("TN", ["Chennai", "Coimbatore"]),
    "Telangana": ("TG", ["Hyderabad"]),
    "Gujarat": ("GJ", ["Ahmedabad", "Surat"]),
    "Rajasthan": ("RJ", ["Jaipur", "Jodhpur"]),
    "West Bengal": ("WB", ["Kolkata"]),
    "Madhya Pradesh": ("MP", ["Indore", "Bhopal"]),
    "Bihar": ("BR", ["Patna"]),
    "Odisha": ("OD", ["Bhubaneswar"]),
}

CATEGORIES = {
    "Electronics": {
        "products": ["Headphones", "Keyboard", "Mouse", "Power Bank", "Speaker"],
        "price_range": (500, 15000),
    },
    "Clothing": {
        "products": ["Shirt", "Jeans", "T-Shirt", "Kurta", "Jacket"],
        "price_range": (300, 3500),
    },
    "Groceries": {
        "products": ["Rice", "Atta", "Dal", "Tea", "Cooking Oil"],
        "price_range": (50, 1200),
    },
    "Footwear": {
        "products": [
            "Sneakers",
            "Sandals",
            "Formal Shoes",
            "Slippers",
            "Running Shoes",
        ],
        "price_range": (300, 5000),
    },
    "Home Appliances": {
        "products": ["Mixer", "Fan", "Iron", "Kettle", "Induction Cooktop"],
        "price_range": (800, 8000),
    },
    "Personal Care": {
        "products": ["Shampoo", "Face Wash", "Soap", "Hair Oil", "Moisturiser"],
        "price_range": (80, 1500),
    },
    "Sports": {
        "products": [
            "Cricket Bat",
            "Football",
            "Dumbbells",
            "Yoga Mat",
            "Badminton Racket",
        ],
        "price_range": (200, 5000),
    },
    "Stationery": {
        "products": ["Notebook", "Pen Set", "Calculator", "Diary", "Geometry Box"],
        "price_range": (30, 1000),
    },
    "Furniture": {
        "products": ["Chair", "Study Table", "Bookshelf", "Stool", "Bedside Table"],
        "price_range": (500, 20000),
    },
    "Accessories": {
        "products": ["Wallet", "Backpack", "Watch", "Sunglasses", "Belt"],
        "price_range": (200, 5000),
    },
}

PRODUCT_VARIANTS = [
    "Basic",
    "Standard",
    "Select",
    "Premium",
]

PAYMENT_METHODS = [
    "UPI",
    "Cash on Delivery",
    "Credit Card",
    "Debit Card",
    "Net Banking",
    "Wallet",
]

ORDER_STATUSES = [
    "completed",
    "pending",
    "cancelled",
    "returned",
]

PAYMENT_STATUS_MAP = {
    "completed": "paid",
    "pending": "pending",
    "cancelled": "failed",
    "returned": "refunded",
}
