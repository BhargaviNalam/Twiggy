import sqlite3
from pathlib import Path
from .config import DB_PATH

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY,email TEXT UNIQUE,password_hash TEXT NOT NULL,name TEXT NOT NULL,city TEXT DEFAULT 'Hyderabad',address TEXT DEFAULT '',diet TEXT DEFAULT '[]',allergens TEXT DEFAULT '[]',budget INTEGER DEFAULT 500);
CREATE TABLE IF NOT EXISTS restaurants(id TEXT PRIMARY KEY,name TEXT,cuisine TEXT,city TEXT,address TEXT,rating REAL,price_level INTEGER,is_open INTEGER,prep_minutes INTEGER,description TEXT);
CREATE TABLE IF NOT EXISTS dishes(id TEXT PRIMARY KEY,restaurant_id TEXT,name TEXT,description TEXT,price REAL,diet TEXT,allergens TEXT,spice_level INTEGER,is_available INTEGER,FOREIGN KEY(restaurant_id) REFERENCES restaurants(id));
CREATE TABLE IF NOT EXISTS cart_items(user_id TEXT,dish_id TEXT,quantity INTEGER,PRIMARY KEY(user_id,dish_id),FOREIGN KEY(user_id) REFERENCES users(id),FOREIGN KEY(dish_id) REFERENCES dishes(id));
CREATE TABLE IF NOT EXISTS orders(id TEXT PRIMARY KEY,user_id TEXT,status TEXT,subtotal REAL,delivery_fee REAL,total REAL,address TEXT,eta_minutes INTEGER,created_at TEXT DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY(user_id) REFERENCES users(id));
CREATE TABLE IF NOT EXISTS order_items(order_id TEXT,dish_name TEXT,quantity INTEGER,unit_price REAL,FOREIGN KEY(order_id) REFERENCES orders(id));
CREATE TABLE IF NOT EXISTS confirmations(token TEXT PRIMARY KEY,user_id TEXT,fingerprint TEXT,expires_at INTEGER,used INTEGER DEFAULT 0);
"""
def db():
    c=sqlite3.connect(DB_PATH,check_same_thread=False)
    c.row_factory=sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c
def init():
    Path(DB_PATH).parent.mkdir(parents=True,exist_ok=True)
    with db() as c: c.executescript(SCHEMA)
