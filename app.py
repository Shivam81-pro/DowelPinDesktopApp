from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session

import sqlite3
import uuid
from datetime import datetime, date, timedelta
import random
import os
<<<<<<< HEAD
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from io import BytesIO
=======
>>>>>>> 2be996ffdcd076a5c57d4031bbe9e769573d30fa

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

def ensure_schema_upgrades():
    """Perform non-destructive schema upgrades (e.g., new columns)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    # Add material column to products if missing
    cursor.execute("PRAGMA table_info(products)")
    cols = [row[1] for row in cursor.fetchall()]
    if 'material' not in cols:
        cursor.execute("ALTER TABLE products ADD COLUMN material TEXT")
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
        ("P001", "3x2", 0.25, 120.0, 100, 500, "Steel Corp", "Alloy Steel"),
        ("P002", "3x3", 0.35, 130.0, 150, 300, "Metal Supply", "Carbon Steel"),
        ("P003", "4x2", 0.30, 125.0, 200, 400, "Industrial Metals", "Stainless Steel"),
        ("P004", "4x3", 0.40, 135.0, 120, 250, "Quality Steel", "Tool Steel"),
        ("P005", "5x2", 0.35, 130.0, 180, 350, "Steel Corp", "Alloy Steel")
    ]
    
    for product in products:
        cursor.execute('''
            INSERT INTO products (id, size, weight_per_piece, price_per_kg, min_stock, current_stock, supplier, material, created_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (product[0], product[1], product[2], product[3], product[4], product[5], product[6], product[7], date.today().isoformat()))
    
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

def is_logged_in() -> bool:
    return bool(session.get('is_admin'))

def get_next_id(prefix: str, pad_width: int = 3) -> str:
    """Return next monotonically increasing ID like C001, W012 based on existing IDs."""
    table_map = {
        'C': 'clients',
        'W': 'workers',
        'P': 'products',
        'O': 'orders',
        'I': 'inventory',
    }
    table = table_map.get(prefix)
    if not table:
        raise ValueError('Unsupported prefix')
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(f"SELECT id FROM {table} WHERE id LIKE ?", (f"{prefix}%",))
    rows = cursor.fetchall()
    conn.close()
    max_num = 0
    for r in rows:
        rid = r['id']
        if rid and rid.startswith(prefix):
            suffix = rid[len(prefix):]
            if suffix.isdigit():
                max_num = max(max_num, int(suffix))
    next_num = max_num + 1
    return f"{prefix}{str(next_num).zfill(pad_width)}"

def require_login():
    if not is_logged_in():
        return redirect(url_for('login', next=request.path))
    return None

@app.route('/login', methods=['GET', 'POST'])
def login():
    # Simple predefined credentials
    ADMIN_USERNAME = 'admin'
    ADMIN_PASSWORD = 'admin@123'

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['is_admin'] = True
            flash('Login successful', 'success')
            dest = request.args.get('next') or url_for('dashboard')
            return redirect(dest)
        flash('Invalid username or password', 'danger')
        return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out', 'info')
    return redirect(url_for('login'))

@app.route('/')
def index():
    if not is_logged_in():
        return redirect(url_for('login'))
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    guard = require_login()
    if guard:
        return guard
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
    guard = require_login()
    if guard:
        return guard
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM clients ORDER BY name')
    clients = cursor.fetchall()
    conn.close()
    return render_template('clients.html', clients=clients)

@app.route('/workers')
def workers():
    guard = require_login()
    if guard:
        return guard
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM workers ORDER BY name')
    workers = cursor.fetchall()
    conn.close()
    return render_template('workers.html', workers=workers)

@app.route('/orders')
def orders():
    guard = require_login()
    if guard:
        return guard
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
    guard = require_login()
    if guard:
        return guard
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM products ORDER BY size')
    products = cursor.fetchall()
    conn.close()
    return render_template('products.html', products=products)

@app.route('/inventory')
def inventory():
    guard = require_login()
    if guard:
        return guard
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
        # Validation rules
        name = (data.get('name') or '').strip()
        address = (data.get('address') or '').strip()
        phone = (data.get('phone') or '').strip()
        gst = (data.get('gst_number') or '').strip()
        email = (data.get('email') or '').strip()

        # Name and Address: Max 250 characters each
        if not name:
            return jsonify({'success': False, 'message': 'Name is required'}), 400
        if len(name) > 250:
            return jsonify({'success': False, 'message': 'Name must be at most 250 characters'}), 400
        # Address required
        if not address:
            return jsonify({'success': False, 'message': 'Address is required'}), 400

        # Phone: Exactly 10 digits (if provided)
        if phone and (not phone.isdigit() or len(phone) != 10):
            return jsonify({'success': False, 'message': 'Phone number must be exactly 10 digits'}), 400

        # GST: Exactly 15 alphanumeric characters (if provided)
        if gst and (len(gst) != 15 or not gst.isalnum()):
            return jsonify({'success': False, 'message': 'GST number must be exactly 15 alphanumeric characters'}), 400
        # Email must contain '@' (if provided)
        if email and ('@' not in email):
            return jsonify({'success': False, 'message': "Email must contain '@'"}), 400
        client_id = get_next_id('C', 3)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO clients (id, name, phone, email, address, gst_number, credit_limit, created_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (client_id, name, phone, email, address, 
              gst, data.get('credit_limit', 0), date.today().isoformat()))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Client added successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/reports')
def reports():
    guard = require_login()
    if guard:
        return guard
<<<<<<< HEAD
    
    # Get filter parameters
    from_date = request.args.get('from_date', '')
    to_date = request.args.get('to_date', '')
    status_filter = request.args.get('status', '')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    summary = {}
    
    # Build where conditions for filtering
    where_conditions = []
    params = []
    
    if from_date:
        where_conditions.append("o.order_date >= ?")
        params.append(from_date)
    if to_date:
        where_conditions.append("o.order_date <= ?")
        params.append(to_date)
    if status_filter:
        where_conditions.append("o.status = ?")
        params.append(status_filter)
    
    where_clause = "WHERE " + " AND ".join(where_conditions) if where_conditions else ""
    
    # Summary cards
    cursor.execute('SELECT COUNT(*) FROM clients')
    summary['total_clients'] = cursor.fetchone()[0]
    
    # Filtered orders summary
    if where_conditions:
        cursor.execute(f"SELECT COUNT(*), COALESCE(SUM(total_amount),0) FROM orders o {where_clause}", params)
    else:
        cursor.execute('SELECT COUNT(*), COALESCE(SUM(total_amount),0) FROM orders')
=======
    conn = get_db_connection()
    cursor = conn.cursor()
    summary = {}
    # Summary cards
    cursor.execute('SELECT COUNT(*) FROM clients')
    summary['total_clients'] = cursor.fetchone()[0]
    cursor.execute('SELECT COUNT(*), COALESCE(SUM(total_amount),0) FROM orders')
>>>>>>> 2be996ffdcd076a5c57d4031bbe9e769573d30fa
    row = cursor.fetchone()
    summary['total_orders'] = row[0]
    summary['total_revenue'] = row[1]
    cursor.execute('SELECT COUNT(*) FROM inventory')
    summary['total_inventory'] = cursor.fetchone()[0]

<<<<<<< HEAD
    # Revenue over time (by month) - with filters
    if where_conditions:
        cursor.execute(f"""
            SELECT strftime('%Y-%m', o.order_date) as ym, COALESCE(SUM(o.total_amount),0)
            FROM orders o
            {where_clause}
            GROUP BY ym
            ORDER BY ym
        """, params)
    else:
        cursor.execute("""
            SELECT strftime('%Y-%m', order_date) as ym, COALESCE(SUM(total_amount),0)
            FROM orders
            GROUP BY ym
            ORDER BY ym
        """)
    revenue_series = cursor.fetchall()

    # Order status distribution - with filters
    if where_conditions:
        cursor.execute(f"SELECT o.status, COUNT(*) FROM orders o {where_clause} GROUP BY o.status", params)
    else:
        cursor.execute("SELECT status, COUNT(*) FROM orders GROUP BY status")
=======
    # Revenue over time (by month)
    cursor.execute("""
        SELECT strftime('%Y-%m', order_date) as ym, COALESCE(SUM(total_amount),0)
        FROM orders
        GROUP BY ym
        ORDER BY ym
    """)
    revenue_series = cursor.fetchall()

    # Order status distribution
    cursor.execute("SELECT status, COUNT(*) FROM orders GROUP BY status")
>>>>>>> 2be996ffdcd076a5c57d4031bbe9e769573d30fa
    status_dist = cursor.fetchall()

    # Inventory usage (received vs used by month)
    cursor.execute("""
        SELECT strftime('%Y-%m', date) as ym,
               COALESCE(SUM(received_kg),0),
               COALESCE(SUM(used_kg),0)
        FROM inventory
        GROUP BY ym
        ORDER BY ym
    """)
    inventory_series = cursor.fetchall()

<<<<<<< HEAD
    # Recent orders - with filters
    if where_conditions:
        cursor.execute(f'''
            SELECT o.id, c.name as client_name, o.total_amount, o.status, o.order_date
            FROM orders o
            JOIN clients c ON c.id = o.client_id
            {where_clause}
            ORDER BY o.order_date DESC
            LIMIT 10
        ''', params)
    else:
        cursor.execute('''
            SELECT o.id, c.name as client_name, o.total_amount, o.status, o.order_date
            FROM orders o
            JOIN clients c ON c.id = o.client_id
            ORDER BY o.order_date DESC
            LIMIT 10
        ''')
=======
    # Recent orders
    cursor.execute('''
        SELECT o.id, c.name as client_name, o.total_amount, o.status, o.order_date
        FROM orders o
        JOIN clients c ON c.id = o.client_id
        ORDER BY o.order_date DESC
        LIMIT 10
    ''')
>>>>>>> 2be996ffdcd076a5c57d4031bbe9e769573d30fa
    recent_orders = cursor.fetchall()

    # Low stock products
    cursor.execute('''
        SELECT id, size, current_stock, min_stock
        FROM products
        WHERE current_stock <= min_stock
        ORDER BY current_stock ASC
        LIMIT 10
    ''')
    low_stock = cursor.fetchall()
    conn.close()

    return render_template(
        'reports.html',
        summary=summary,
        revenue_series=revenue_series,
        status_dist=status_dist,
        inventory_series=inventory_series,
        recent_orders=recent_orders,
<<<<<<< HEAD
        low_stock=low_stock,
        from_date=from_date,
        to_date=to_date,
        status_filter=status_filter
    )

@app.route('/api/reports/data')
def get_reports_data():
    """API endpoint to fetch report data dynamically"""
    guard = require_login()
    if guard:
        return guard
    
    # Get filter parameters
    from_date = request.args.get('from_date', '')
    to_date = request.args.get('to_date', '')
    status_filter = request.args.get('status', '')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    summary = {}
    
    # Build where conditions for filtering
    where_conditions = []
    params = []
    
    if from_date:
        where_conditions.append("o.order_date >= ?")
        params.append(from_date)
    if to_date:
        where_conditions.append("o.order_date <= ?")
        params.append(to_date)
    if status_filter:
        where_conditions.append("o.status = ?")
        params.append(status_filter)
    
    where_clause = "WHERE " + " AND ".join(where_conditions) if where_conditions else ""
    
    # Summary cards
    cursor.execute('SELECT COUNT(*) FROM clients')
    summary['total_clients'] = cursor.fetchone()[0]
    
    # Filtered orders summary
    if where_conditions:
        cursor.execute(f"SELECT COUNT(*), COALESCE(SUM(total_amount),0) FROM orders o {where_clause}", params)
    else:
        cursor.execute('SELECT COUNT(*), COALESCE(SUM(total_amount),0) FROM orders')
    row = cursor.fetchone()
    summary['total_orders'] = row[0]
    summary['total_revenue'] = row[1]
    cursor.execute('SELECT COUNT(*) FROM inventory')
    summary['total_inventory'] = cursor.fetchone()[0]

    # Revenue over time (by month) - with filters
    if where_conditions:
        cursor.execute(f"""
            SELECT strftime('%Y-%m', o.order_date) as ym, COALESCE(SUM(o.total_amount),0)
            FROM orders o
            {where_clause}
            GROUP BY ym
            ORDER BY ym
        """, params)
    else:
        cursor.execute("""
            SELECT strftime('%Y-%m', order_date) as ym, COALESCE(SUM(total_amount),0)
            FROM orders
            GROUP BY ym
            ORDER BY ym
        """)
    revenue_series = cursor.fetchall()

    # Order status distribution - with filters
    if where_conditions:
        cursor.execute(f"SELECT o.status, COUNT(*) FROM orders o {where_clause} GROUP BY o.status", params)
    else:
        cursor.execute("SELECT status, COUNT(*) FROM orders GROUP BY status")
    status_dist = cursor.fetchall()

    # Inventory usage (received vs used by month)
    cursor.execute("""
        SELECT strftime('%Y-%m', date) as ym,
               COALESCE(SUM(received_kg),0),
               COALESCE(SUM(used_kg),0)
        FROM inventory
        GROUP BY ym
        ORDER BY ym
    """)
    inventory_series = cursor.fetchall()

    # Recent orders - with filters
    if where_conditions:
        cursor.execute(f'''
            SELECT o.id, c.name as client_name, o.total_amount, o.status, o.order_date
            FROM orders o
            JOIN clients c ON c.id = o.client_id
            {where_clause}
            ORDER BY o.order_date DESC
            LIMIT 10
        ''', params)
    else:
        cursor.execute('''
            SELECT o.id, c.name as client_name, o.total_amount, o.status, o.order_date
            FROM orders o
            JOIN clients c ON c.id = o.client_id
            ORDER BY o.order_date DESC
            LIMIT 10
        ''')
    recent_orders = cursor.fetchall()

    # Low stock products
    cursor.execute('''
        SELECT id, size, current_stock, min_stock
        FROM products
        WHERE current_stock <= min_stock
        ORDER BY current_stock ASC
        LIMIT 10
    ''')
    low_stock = cursor.fetchall()
    conn.close()

    return jsonify({
        'success': True,
        'data': {
            'summary': summary,
            'revenue_series': [list(row) for row in revenue_series],
            'status_dist': [list(row) for row in status_dist],
            'inventory_series': [list(row) for row in inventory_series],
            'recent_orders': [list(row) for row in recent_orders],
            'low_stock': [list(row) for row in low_stock]
        }
    })

=======
        low_stock=low_stock
    )

>>>>>>> 2be996ffdcd076a5c57d4031bbe9e769573d30fa
@app.route('/api/reports/export.csv')
def export_reports_csv():
    guard = require_login()
    if guard:
        return guard
    # Simple CSV export of low stock products
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, size, current_stock, min_stock FROM products WHERE current_stock <= min_stock')
    rows = cursor.fetchall()
    conn.close()
    csv_lines = ["product_id,size,current_stock,min_stock"]
    for r in rows:
        csv_lines.append(f"{r['id']},{r['size']},{r['current_stock']},{r['min_stock']}")
    csv_data = "\n".join(csv_lines)
    return app.response_class(csv_data, mimetype='text/csv', headers={'Content-Disposition': 'attachment; filename=low_stock.csv'})

<<<<<<< HEAD
@app.route('/api/reports/export.pdf')
def export_reports_pdf():
    guard = require_login()
    if guard:
        return guard
    
    # Get filter parameters
    from_date = request.args.get('from_date', '')
    to_date = request.args.get('to_date', '')
    status_filter = request.args.get('status', '')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Build query with filters
    where_conditions = []
    params = []
    
    if from_date:
        where_conditions.append("o.order_date >= ?")
        params.append(from_date)
    if to_date:
        where_conditions.append("o.order_date <= ?")
        params.append(to_date)
    if status_filter:
        where_conditions.append("o.status = ?")
        params.append(status_filter)
    
    where_clause = "WHERE " + " AND ".join(where_conditions) if where_conditions else ""
    
    # Get orders data
    query = f"""
        SELECT o.id, o.status, o.total_amount, o.order_date, o.priority,
               c.name as client_name, p.size as product_size, o.quantity
        FROM orders o
        JOIN clients c ON o.client_id = c.id
        JOIN products p ON o.product_id = p.id
        {where_clause}
        ORDER BY o.order_date DESC
    """
    cursor.execute(query, params)
    orders = cursor.fetchall()
    
    # Get summary statistics
    summary = {}
    cursor.execute('SELECT COUNT(*) FROM clients')
    summary['total_clients'] = cursor.fetchone()[0]
    cursor.execute('SELECT COUNT(*), COALESCE(SUM(total_amount),0) FROM orders')
    row = cursor.fetchone()
    summary['total_orders'] = row[0]
    summary['total_revenue'] = row[1]
    cursor.execute('SELECT COUNT(*) FROM inventory')
    summary['total_inventory'] = cursor.fetchone()[0]
    
    # Get low stock products
    cursor.execute('''
        SELECT id, size, current_stock, min_stock
        FROM products
        WHERE current_stock <= min_stock
        ORDER BY current_stock ASC
        LIMIT 10
    ''')
    low_stock = cursor.fetchall()
    
    conn.close()
    
    # Create PDF
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
    
    # Define styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        alignment=TA_CENTER,
        textColor=colors.darkblue
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        spaceAfter=12,
        textColor=colors.darkblue
    )
    
    # Build PDF content
    story = []
    
    # Company Header
    story.append(Paragraph("DOWEL PIN MANAGEMENT SYSTEM", title_style))
    story.append(Paragraph("Comprehensive Business Report", styles['Normal']))
    story.append(Spacer(1, 12))
    
    # Report Info
    current_date = datetime.now().strftime("%B %d, %Y")
    story.append(Paragraph(f"Report Generated: {current_date}", styles['Normal']))
    if from_date or to_date:
        date_range = f"Date Range: {from_date or 'All'} to {to_date or 'All'}"
        story.append(Paragraph(date_range, styles['Normal']))
    if status_filter:
        story.append(Paragraph(f"Status Filter: {status_filter}", styles['Normal']))
    story.append(Spacer(1, 20))
    
    # Summary Statistics
    story.append(Paragraph("SUMMARY STATISTICS", heading_style))
    summary_data = [
        ['Metric', 'Value'],
        ['Total Clients', str(summary['total_clients'])],
        ['Total Orders', str(summary['total_orders'])],
        ['Total Revenue', f"₹{summary['total_revenue']:,.2f}"],
        ['Inventory Records', str(summary['total_inventory'])]
    ]
    
    summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 20))
    
    # Orders Table
    if orders:
        story.append(Paragraph("ORDERS DETAILS", heading_style))
        orders_data = [['Order ID', 'Client', 'Product', 'Quantity', 'Amount', 'Status', 'Date', 'Priority']]
        
        for order in orders:
            orders_data.append([
                order['id'],
                order['client_name'][:20] + '...' if len(order['client_name']) > 20 else order['client_name'],
                order['product_size'],
                str(order['quantity']),
                f"₹{order['total_amount']:,.2f}",
                order['status'],
                order['order_date'],
                order['priority']
            ])
        
        orders_table = Table(orders_data, colWidths=[0.8*inch, 1.2*inch, 0.8*inch, 0.6*inch, 1*inch, 0.8*inch, 0.8*inch, 0.6*inch])
        orders_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8)
        ]))
        story.append(orders_table)
        story.append(Spacer(1, 20))
    
    # Low Stock Products
    if low_stock:
        story.append(Paragraph("LOW STOCK ALERTS", heading_style))
        low_stock_data = [['Product ID', 'Size', 'Current Stock', 'Min Stock', 'Status']]
        
        for product in low_stock:
            status = "CRITICAL" if product['current_stock'] == 0 else "LOW"
            low_stock_data.append([
                product['id'],
                product['size'],
                str(product['current_stock']),
                str(product['min_stock']),
                status
            ])
        
        low_stock_table = Table(low_stock_data, colWidths=[1*inch, 1*inch, 1*inch, 1*inch, 1*inch])
        low_stock_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
        ]))
        story.append(low_stock_table)
    
    # Footer
    story.append(Spacer(1, 30))
    story.append(Paragraph("Generated by Dowel Pin Management System", styles['Normal']))
    story.append(Paragraph(f"Report ID: {datetime.now().strftime('%Y%m%d%H%M%S')}", styles['Normal']))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    
    # Return PDF
    return app.response_class(
        buffer.getvalue(),
        mimetype='application/pdf',
        headers={'Content-Disposition': 'attachment; filename=business_report.pdf'}
    )

=======
>>>>>>> 2be996ffdcd076a5c57d4031bbe9e769573d30fa
@app.route('/api/add_worker', methods=['POST'])
def add_worker():
    try:
        data = request.get_json()
        # Validation
        name = (data.get('name') or '').strip()
        address = (data.get('address') or '').strip()
        phone = (data.get('phone') or '').strip()
        email = (data.get('email') or '').strip()
        if not name:
            return jsonify({'success': False, 'message': 'Name is required'}), 400
        if len(name) > 250:
            return jsonify({'success': False, 'message': 'Name must be at most 250 characters'}), 400
        # Address required
        if not address:
            return jsonify({'success': False, 'message': 'Address is required'}), 400
        if phone and (not phone.isdigit() or len(phone) != 10):
            return jsonify({'success': False, 'message': 'Phone number must be exactly 10 digits'}), 400
        # Email must contain '@' (if provided)
        if email and ('@' not in email):
            return jsonify({'success': False, 'message': "Email must contain '@'"}), 400
        worker_id = get_next_id('W', 3)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO workers (id, name, phone, email, address, hourly_rate, join_date, department)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (worker_id, name, phone, email, address, 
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
        product_id = get_next_id('P', 3)
        # Required fields
        size = (data.get('size') or '').strip()
        supplier = (data.get('supplier') or '').strip()
        material = (data.get('material') or '').strip()
        if not size:
            return jsonify({'success': False, 'message': 'Size is required'}), 400
        if not supplier:
            return jsonify({'success': False, 'message': 'Supplier is required'}), 400
        if not material:
            return jsonify({'success': False, 'message': 'Material is required'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO products (id, size, weight_per_piece, price_per_kg, min_stock, current_stock, supplier, material, created_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (product_id, size, data['weight_per_piece'], data['price_per_kg'], 
              data['min_stock'], 0, supplier, material, date.today().isoformat()))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Product added successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/add_order', methods=['POST'])
def add_order():
    try:
        data = request.get_json()
        order_id = get_next_id('O', 3)
        # Required validations
        client_id = (data.get('client_id') or '').strip()
        product_id = (data.get('product_id') or '').strip()
        quantity = data.get('quantity')
        order_date = (data.get('order_date') or '').strip()
        due_date = (data.get('due_date') or '').strip() if data.get('due_date') else None
        priority = (data.get('priority') or 'Normal').strip()

        if not client_id:
            return jsonify({'success': False, 'message': 'Client is required'}), 400
        if not product_id:
            return jsonify({'success': False, 'message': 'Product is required'}), 400
        try:
            quantity = int(quantity)
        except Exception:
            return jsonify({'success': False, 'message': 'Quantity must be a number'}), 400
        if quantity <= 0:
            return jsonify({'success': False, 'message': 'Quantity must be greater than 0'}), 400
        if not order_date:
            return jsonify({'success': False, 'message': 'Order date is required'}), 400
        # Normalize priority
        allowed_priorities = {'Low','Normal','High','Urgent'}
        if priority not in allowed_priorities:
            priority = 'Normal'
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get product details
        cursor.execute("SELECT weight_per_piece, price_per_kg FROM products WHERE id = ?", (product_id,))
        product_data = cursor.fetchone()
        if product_data:
            weight_per_piece, price_per_kg = product_data
            weight_kg = weight_per_piece * quantity
            total_amount = weight_kg * price_per_kg
            
            cursor.execute('''
                INSERT INTO orders (id, client_id, product_id, quantity, weight_kg, price_per_kg, 
                                 total_amount, status, order_date, due_date, priority)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (order_id, client_id, product_id, quantity, 
                  weight_kg, price_per_kg, total_amount, 'Pending', order_date, 
                  due_date, priority))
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
        inventory_id = get_next_id('I', 3)
        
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

<<<<<<< HEAD
@app.route('/api/update_order_status/<order_id>', methods=['PUT'])
def update_order_status(order_id):
    try:
        data = request.get_json()
        new_status = data.get('status', '').strip()
        
        # Validate status
        valid_statuses = ['Pending', 'In Progress', 'Completed', 'Cancelled']
        if new_status not in valid_statuses:
            return jsonify({'success': False, 'message': 'Invalid status'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Update order status
        cursor.execute("UPDATE orders SET status = ? WHERE id = ?", (new_status, order_id))
        
        if cursor.rowcount == 0:
            conn.close()
            return jsonify({'success': False, 'message': 'Order not found'}), 404
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': f'Order status updated to {new_status}'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/update_order/<order_id>', methods=['PUT'])
def update_order(order_id):
    try:
        data = request.get_json()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check if order exists
        cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
        order = cursor.fetchone()
        if not order:
            conn.close()
            return jsonify({'success': False, 'message': 'Order not found'}), 404
        
        # Update order fields
        updates = []
        params = []
        
        if 'quantity' in data:
            quantity = int(data['quantity'])
            if quantity <= 0:
                return jsonify({'success': False, 'message': 'Quantity must be greater than 0'}), 400
            
            # Recalculate weight and total
            cursor.execute("SELECT weight_per_piece, price_per_kg FROM products WHERE id = ?", (order['product_id'],))
            product_data = cursor.fetchone()
            if product_data:
                weight_per_piece, price_per_kg = product_data
                weight_kg = weight_per_piece * quantity
                total_amount = weight_kg * price_per_kg
                
                updates.extend(['quantity = ?', 'weight_kg = ?', 'total_amount = ?'])
                params.extend([quantity, weight_kg, total_amount])
        
        if 'status' in data:
            valid_statuses = ['Pending', 'In Progress', 'Completed', 'Cancelled']
            if data['status'] in valid_statuses:
                updates.append('status = ?')
                params.append(data['status'])
        
        if 'due_date' in data:
            updates.append('due_date = ?')
            params.append(data['due_date'])
        
        if 'priority' in data:
            valid_priorities = ['Low', 'Normal', 'High', 'Urgent']
            if data['priority'] in valid_priorities:
                updates.append('priority = ?')
                params.append(data['priority'])
        
        if updates:
            params.append(order_id)
            query = f"UPDATE orders SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(query, params)
            conn.commit()
        
        conn.close()
        
        return jsonify({'success': True, 'message': 'Order updated successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

=======
>>>>>>> 2be996ffdcd076a5c57d4031bbe9e769573d30fa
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

<<<<<<< HEAD
@app.route('/api/get_order/<order_id>')
def get_order(order_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM orders WHERE id = ?', (order_id,))
        order = cursor.fetchone()
        conn.close()
        
        if order:
            return jsonify({'success': True, 'order': dict(order)})
        else:
            return jsonify({'success': False, 'message': 'Order not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

=======
>>>>>>> 2be996ffdcd076a5c57d4031bbe9e769573d30fa
if __name__ == '__main__':
    init_db()
    ensure_schema_upgrades()
    insert_sample_data()
    port = int(os.environ.get('FLASK_PORT', '5000'))
    debug = os.environ.get('FLASK_DEBUG', '1') == '1' and not os.environ.get('ELECTRON')
    app.run(host='127.0.0.1', port=port, debug=debug)
