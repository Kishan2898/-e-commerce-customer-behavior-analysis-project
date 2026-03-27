DROP TABLE IF EXISTS cart_events;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS sessions;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id TEXT PRIMARY KEY,
    gender TEXT,
    age INTEGER,
    city TEXT,
    state TEXT,
    signup_date DATE,
    acquisition_channel TEXT
);

CREATE TABLE products (
    product_id TEXT PRIMARY KEY,
    product_name TEXT NOT NULL,
    category TEXT NOT NULL,
    subcategory TEXT NOT NULL,
    price REAL NOT NULL,
    brand TEXT
);

CREATE TABLE sessions (
    session_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    session_start TIMESTAMP NOT NULL,
    device_type TEXT NOT NULL,
    traffic_source TEXT NOT NULL,
    pages_viewed INTEGER NOT NULL,
    added_to_cart INTEGER NOT NULL CHECK (added_to_cart IN (0, 1)),
    purchased INTEGER NOT NULL CHECK (purchased IN (0, 1)),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE orders (
    order_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    product_id TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    order_date TIMESTAMP NOT NULL,
    payment_method TEXT NOT NULL,
    order_status TEXT NOT NULL,
    discount REAL NOT NULL,
    total_amount REAL NOT NULL,
    value_anomaly_flag INTEGER DEFAULT 0,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

CREATE TABLE cart_events (
    event_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    product_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    event_time TIMESTAMP NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);
