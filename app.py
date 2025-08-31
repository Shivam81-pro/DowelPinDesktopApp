from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import sqlite3
import uuid
from datetime import datetime, date, timedelta
import random
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# Database configuration
DATABASE = 'dowel_pin_system.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clients (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            phone TEXT,
            email TEXT,
            address TEXT,
            gst_number TEXT,
            credit_limit REAL DEFAULT 0,
            created_date TEXT NOT NULL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS workers (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            phone TEXT,
            email TEXT,
            address TEXT,
            hourly_rate REAL NOT NULL,
            join_date TEXT NOT NULL,
            department TEXT DEFAULT 'Production'
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id TEXT PRIMARY KEY,
            size TEXT NOT NULL,
            weight_per_piece REAL NOT NULL,
            price_per_kg REAL NOT NULL,
            min_stock INTEGER DEFAULT 100,
            current_stock INTEGER DEFAULT 0,
            supplier TEXT,
            created_date TEXT NOT NULL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id TEXT PRIMARY KEY,
            client_id TEXT NOT NULL,
            product_id TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            weight_kg REAL NOT NULL,
            price_per_kg REAL NOT NULL,
            total_amount REAL NOT NULL,
            status TEXT DEFAULT 'Pending',
            order_date TEXT NOT NULL,
            due_date TEXT,
            priority TEXT DEFAULT 'Normal',
            FOREIGN KEY (client_id) REFERENCES clients (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS inventory (
            id TEXT PRIMARY KEY,
            product_id TEXT NOT NULL,
            date TEXT NOT NULL,
            received_kg REAL NOT NULL,
            used_kg REAL NOT NULL,
            balance_kg REAL NOT NULL,
            supplier TEXT,
            cost_per_kg REAL,
            remarks TEXT,
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def insert_sample_data():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if data already exists
    cursor.execute("SELECT COUNT(*) FROM clients")
    if cursor.fetchone()[0] > 0:
        conn.close()
        return
    
    # Sample clients
    clients = [
        ("C001", "ABC Industries", "9876543210", "abc@example.com", "Mumbai, MH", "27ABCDE1234F2Z5", 500000),
        ("C002", "XYZ Corporation", "9876543211", "xyz@example.com", "Delhi, DL", "07ABCDE1234F2Z6", 300000),
        ("C003", "Delta Manufacturing", "9876543212", "delta@example.com", "Bangalore, KA", "29ABCDE1234F2Z7", 400000),
        ("C004", "Omega Solutions", "9876543213", "omega@example.com", "Chennai, TN", "33ABCDE1234F2Z8", 250000),
        ("C005", "Tech Innovations", "9876543214", "tech@example.com", "Hyderabad, TG", "36ABCDE1234F2Z9", 350000)
    ]
    
    for client in clients:
        cursor.execute('''
            INSERT INTO clients (id, name, phone, email, address, gst_number, credit_limit, created_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (client[0], client[1], client[2], client[3], client[4], client[5], client[6], date.today().isoformat()))
    
    # Sample products
    products = [
        ("P001", "3x2", 0.25, 120.0, 100, 500, "Steel Corp"),
        ("P002", "3x3", 0.35, 130.0, 150, 300, "Metal Supply"),
        ("P003", "4x2", 0.30, 125.0, 200, 400, "Industrial Metals"),
        ("P004", "4x3", 0.40, 135.0, 120, 250, "Quality Steel"),
        ("P005", "5x2", 0.35, 130.0, 180, 350, "Steel Corp")
    ]
    
    for product in products:
        cursor.execute('''
            INSERT INTO products (id, size, weight_per_piece, price_per_kg, min_stock, current_stock, supplier, created_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (product[0], product[1], product[2], product[3], product[4], product[5], product[6], date.today().isoformat()))
    
    # Sample workers
    workers = [
        ("W001", "Rahul Singh", "9123456780", "rahul@company.com", "Worker Colony, Block 1", 80.0, "2023-03-15", "Production"),
        ("W002", "Amit Kumar", "9123456781", "amit@company.com", "Worker Colony, Block 2", 75.0, "2023-04-20", "Quality"),
        ("W003", "Rajesh Sharma", "9123456782", "rajesh@company.com", "Worker Colony, Block 3", 85.0, "2023-05-10", "Maintenance"),
        ("W004", "Suresh Verma", "9123456783", "suresh@company.com", "Worker Colony, Block 4", 90.0, "2023-06-01", "Production"),
        ("W005", "Mohan Patel", "9123456784", "mohan@company.com", "Worker Colony, Block 5", 82.0, "2023-07-15", "Assembly")
    ]
    
    for worker in workers:
        cursor.execute('''
            INSERT INTO workers (id, name, phone, email, address, hourly_rate, join_date, department)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (worker[0], worker[1], worker[2], worker[3], worker[4], worker[5], worker[6], worker[7]))
    
    # Sample orders
    for i in range(5):
        order_id = f"O{str(i+1).zfill(3)}"
        client_id = f"C{str(i+1).zfill(3)}"
        product_id = f"P{str(i+1).zfill(3)}"
        quantity = random.randint(100, 5000)
        
        # Get product details
        cursor.execute("SELECT weight_per_piece, price_per_kg FROM products WHERE id = ?", (product_id,))
        product_data = cursor.fetchone()
        if product_data:
            weight_per_piece, price_per_kg = product_data
            weight_kg = weight_per_piece * quantity
            total_amount = weight_kg * price_per_kg
            
            status = random.choice(["Pending", "In Progress", "Completed", "Cancelled"])
            order_date = (date.today() - timedelta(days=random.randint(1, 30))).isoformat()
            due_date = (date.today() + timedelta(days=random.randint(1, 30))).isoformat()
            priority = random.choice(["Low", "Normal", "High", "Urgent"])
            
            cursor.execute('''
                INSERT INTO orders (id, client_id, product_id, quantity, weight_kg, price_per_kg, 
                                 total_amount, status, order_date, due_date, priority)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (order_id, client_id, product_id, quantity, weight_kg, price_per_kg,
                  total_amount, status, order_date, due_date, priority))
    
    # Sample inventory records
    for i in range(5):
        product_id = f"P{str(i+1).zfill(3)}"
        inventory_date = (date.today() - timedelta(days=random.randint(1, 30))).isoformat()
        received_kg = random.randint(100, 1000)
        used_kg = random.randint(50, 800)
        balance_kg = max(0, received_kg - used_kg)
        supplier = random.choice(["Steel Corp", "Metal Supply", "Industrial Metals", "Quality Steel"])
        cost_per_kg = random.randint(80, 120)
        remarks = f"Sample inventory update for {inventory_date}"
        
        inventory_id = f"I{str(i+1).zfill(3)}"
        
        cursor.execute('''
            INSERT INTO inventory (id, product_id, date, received_kg, used_kg, balance_kg, supplier, cost_per_kg, remarks)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (inventory_id, product_id, inventory_date, received_kg, used_kg, balance_kg, supplier, cost_per_kg, remarks))
    
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get dashboard statistics
    stats = {}
    
    # Count records
    tables = ['clients', 'workers', 'orders', 'products', 'inventory']
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        stats[table] = cursor.fetchone()[0]
    
    # Get total revenue
    cursor.execute("SELECT COALESCE(SUM(total_amount), 0) FROM orders WHERE status = 'Completed'")
    stats['total_revenue'] = cursor.fetchone()[0]
    
    # Get pending orders
    cursor.execute("SELECT COUNT(*) FROM orders WHERE status = 'Pending'")
    stats['pending_orders'] = cursor.fetchone()[0]
    
    # Get low stock products
    cursor.execute("SELECT COUNT(*) FROM products WHERE current_stock <= min_stock")
    stats['low_stock_products'] = cursor.fetchone()[0]
    
    # Get recent orders
    cursor.execute('''
        SELECT o.id, o.status, o.total_amount, c.name as client_name, o.order_date, o.priority
        FROM orders o
        JOIN clients c ON o.client_id = c.id
        ORDER BY o.order_date DESC
        LIMIT 5
    ''')
    recent_orders = cursor.fetchall()
    
    # Get recent activities
    cursor.execute('''
        SELECT w.name, w.join_date, w.department
        FROM workers w
        ORDER BY w.join_date DESC
        LIMIT 5
    ''')
    recent_activities = cursor.fetchall()
    
    conn.close()
    
    return render_template('dashboard.html', stats=stats, recent_orders=recent_orders, recent_activities=recent_activities)

@app.route('/clients')
def clients():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM clients ORDER BY name')
    clients = cursor.fetchall()
    conn.close()
    return render_template('clients.html', clients=clients)

@app.route('/workers')
def workers():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM workers ORDER BY name')
    workers = cursor.fetchall()
    conn.close()
    return render_template('workers.html', workers=workers)

@app.route('/orders')
def orders():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT o.*, c.name as client_name, p.size as product_size
        FROM orders o
        JOIN clients c ON o.client_id = c.id
        JOIN products p ON o.product_id = p.id
        ORDER BY o.order_date DESC
    ''')
    orders = cursor.fetchall()
    conn.close()
    return render_template('orders.html', orders=orders)

@app.route('/products')
def products():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM products ORDER BY size')
    products = cursor.fetchall()
    conn.close()
    return render_template('products.html', products=products)

@app.route('/inventory')
def inventory():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT i.*, p.size as product_size
        FROM inventory i
        JOIN products p ON i.product_id = p.id
        ORDER BY i.date DESC
    ''')
    inventory = cursor.fetchall()
    conn.close()
    return render_template('inventory.html', inventory=inventory)

# API endpoints for adding new items
@app.route('/api/add_client', methods=['POST'])
def add_client():
    try:
        data = request.get_json()
        client_id = f"C{str(uuid.uuid4())[:8].upper()}"
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO clients (id, name, phone, email, address, gst_number, credit_limit, created_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (client_id, data['name'], data['phone'], data['email'], data['address'], 
              data['gst_number'], data['credit_limit'], date.today().isoformat()))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Client added successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/add_worker', methods=['POST'])
def add_worker():
    try:
        data = request.get_json()
        worker_id = f"W{str(uuid.uuid4())[:8].upper()}"
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO workers (id, name, phone, email, address, hourly_rate, join_date, department)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (worker_id, data['name'], data['phone'], data['email'], data['address'], 
              data['hourly_rate'], data['join_date'], data['department']))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Worker added successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/add_product', methods=['POST'])
def add_product():
    try:
        data = request.get_json()
        product_id = f"P{str(uuid.uuid4())[:8].upper()}"
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO products (id, size, weight_per_piece, price_per_kg, min_stock, current_stock, supplier, created_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (product_id, data['size'], data['weight_per_piece'], data['price_per_kg'], 
              data['min_stock'], 0, data['supplier'], date.today().isoformat()))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Product added successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/add_order', methods=['POST'])
def add_order():
    try:
        data = request.get_json()
        order_id = f"O{str(uuid.uuid4())[:8].upper()}"
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get product details
        cursor.execute("SELECT weight_per_piece, price_per_kg FROM products WHERE id = ?", (data['product_id'],))
        product_data = cursor.fetchone()
        if product_data:
            weight_per_piece, price_per_kg = product_data
            weight_kg = weight_per_piece * data['quantity']
            total_amount = weight_kg * price_per_kg
            
            cursor.execute('''
                INSERT INTO orders (id, client_id, product_id, quantity, weight_kg, price_per_kg, 
                                 total_amount, status, order_date, due_date, priority)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (order_id, data['client_id'], data['product_id'], data['quantity'], 
                  weight_kg, price_per_kg, total_amount, 'Pending', data['order_date'], 
                  data['due_date'], data['priority']))
            conn.commit()
            conn.close()
            
            return jsonify({'success': True, 'message': 'Order created successfully'})
        else:
            return jsonify({'success': False, 'message': 'Product not found'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/add_inventory', methods=['POST'])
def add_inventory():
    try:
        data = request.get_json()
        inventory_id = f"I{str(uuid.uuid4())[:8].upper()}"
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Calculate balance
        cursor.execute("SELECT current_stock FROM products WHERE id = ?", (data['product_id'],))
        current_stock = cursor.fetchone()[0]
        balance_kg = current_stock + data['received_kg'] - data['used_kg']
        
        cursor.execute('''
            INSERT INTO inventory (id, product_id, date, received_kg, used_kg, balance_kg, supplier, cost_per_kg, remarks)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (inventory_id, data['product_id'], data['date'], data['received_kg'], 
              data['used_kg'], balance_kg, data['supplier'], data['cost_per_kg'], data['remarks']))
        
        # Update product stock
        cursor.execute('''
            UPDATE products SET current_stock = ? WHERE id = ?
        ''', (balance_kg, data['product_id']))
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Inventory record added successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# API endpoints for deleting items
@app.route('/api/delete_client/<client_id>', methods=['DELETE'])
def delete_client(client_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check if client has orders
        cursor.execute("SELECT COUNT(*) FROM orders WHERE client_id = ?", (client_id,))
        order_count = cursor.fetchone()[0]
        
        if order_count > 0:
            return jsonify({'success': False, 'message': f'Cannot delete client with {order_count} orders'})
        
        cursor.execute("DELETE FROM clients WHERE id = ?", (client_id,))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Client deleted successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/delete_worker/<worker_id>', methods=['DELETE'])
def delete_worker(worker_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM workers WHERE id = ?", (worker_id,))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Worker deleted successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/delete_product/<product_id>', methods=['DELETE'])
def delete_product(product_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check if product has orders
        cursor.execute("SELECT COUNT(*) FROM orders WHERE product_id = ?", (product_id,))
        order_count = cursor.fetchone()[0]
        
        if order_count > 0:
            return jsonify({'success': False, 'message': f'Cannot delete product with {order_count} orders'})
        
        # Delete inventory records first
        cursor.execute("DELETE FROM inventory WHERE product_id = ?", (product_id,))
        
        # Delete product
        cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Product deleted successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/delete_order/<order_id>', methods=['DELETE'])
def delete_order(order_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM orders WHERE id = ?", (order_id,))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Order deleted successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/delete_inventory/<inventory_id>', methods=['DELETE'])
def delete_inventory(inventory_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get inventory details to update product stock
        cursor.execute('''
            SELECT product_id, received_kg, used_kg FROM inventory WHERE id = ?
        ''', (inventory_id,))
        
        inventory_data = cursor.fetchone()
        if inventory_data:
            product_id, received_kg, used_kg = inventory_data
            
            # Update product stock
            cursor.execute('''
                UPDATE products SET current_stock = current_stock - ? + ? WHERE id = ?
            ''', (received_kg, used_kg, product_id))
        
        # Delete inventory record
        cursor.execute("DELETE FROM inventory WHERE id = ?", (inventory_id,))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Inventory record deleted successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# API endpoints for getting data for forms
@app.route('/api/get_clients')
def get_clients():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, name FROM clients ORDER BY name')
    clients = cursor.fetchall()
    conn.close()
    return jsonify([{'id': c['id'], 'name': c['name']} for c in clients])

@app.route('/api/get_products')
def get_products():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, size, price_per_kg FROM products ORDER BY size')
    products = cursor.fetchall()
    conn.close()
    return jsonify([{'id': p['id'], 'size': p['size'], 'price': p['price_per_kg']} for p in products])

if __name__ == '__main__':
    init_db()
    insert_sample_data()
    app.run(debug=True)
