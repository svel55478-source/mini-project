from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'restaurant-secret-key-2024'

# In-memory "database"
users_db = {}
orders_db = {}
order_counter = 1

# Menu items
menu_items = {
    "Pizza": 250,
    "Burger": 150,
    "Pasta": 200,
    "Coffee": 80,
    "Ice Cream": 100
}

# Initialize admin user
def initialize_admin():
    if 'admin' not in users_db:
        users_db['admin'] = {
            'password': generate_password_hash('admin123'),
            'role': 'admin',
            'name': 'Restaurant Admin'
        }
        print("Admin account created: admin / admin123")

initialize_admin()

# Home / menu page
@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('auth'))
    # Pass necessary user info
    user_data = {
        'name': session.get('name'),
        'role': session.get('role')
    }
    return render_template('index.html', user=user_data, menu_items=menu_items)

# Auth page (login/signup)
@app.route('/auth', methods=['GET', 'POST'])
def auth():
    if 'user_id' in session:
        return redirect(url_for('index'))

    if request.method == 'POST':
        action = request.form.get('action')
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        name = request.form.get('name', '').strip()

        if action == 'login':
            if username in users_db and check_password_hash(users_db[username]['password'], password):
                session['user_id'] = username
                session['role'] = users_db[username]['role']
                session['name'] = users_db[username]['name']
                flash('Login successful!', 'success')
                return redirect(url_for('admin') if session['role']=='admin' else url_for('index'))
            else:
                flash('Invalid username or password', 'error')

        elif action == 'signup':
            if not username or not password or not name:
                flash('Please fill all fields', 'error')
            elif username in users_db:
                flash('Username already exists', 'error')
            else:
                users_db[username] = {
                    'password': generate_password_hash(password),
                    'role': 'customer',
                    'name': name
                }
                session['user_id'] = username
                session['role'] = 'customer'
                session['name'] = name
                flash('Account created successfully!', 'success')
                return redirect(url_for('index'))
        else:
            flash('Invalid action', 'error')

    return render_template('auth.html')

# Logout
@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('auth'))

# Place order
@app.route('/order', methods=['POST'])
def order():
    if 'user_id' not in session:
        return redirect(url_for('auth'))

    global order_counter
    try:
        selected_items = request.form.getlist("items")
        if not selected_items:
            flash('No items selected.', 'error')
            return redirect(url_for('index'))

        total = 0
        items_with_quantities = {}
        for item in selected_items:
            try:
                # Use item name to get the quantity field name
                quantity_field = f"{item}_quantity"
                quantity = int(request.form.get(quantity_field, 1))
            except ValueError:
                quantity = 1 # Fallback to 1 if quantity is invalid
                
            # Only add items with quantity > 0
            if quantity > 0:
                items_with_quantities[item] = quantity
                total += menu_items.get(item, 0) * quantity
            
        if not items_with_quantities:
             flash('Please select items with a quantity greater than zero.', 'error')
             return redirect(url_for('index'))

        order_id = f"ORD{order_counter:04d}"
        order_counter += 1

        order_data = {
            'id': order_id,
            'customer': session['user_id'],
            'customer_name': session['name'],
            'items': items_with_quantities,
            'total': total,
            'status': 'pending',
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        orders_db[order_id] = order_data
        flash(f'Order placed successfully! Order ID: {order_id}', 'success')
        return render_template('order_success.html', order=order_data, menu_items=menu_items)

    except Exception as e:
        print(f"[ERROR] Order placement failed: {e}")
        return redirect(url_for('index'))

# Admin panel
@app.route('/admin')
def admin():
    if session.get('role') != 'admin':
        flash('Admin access required', 'error')
        return redirect(url_for('index'))

    # Sort orders by ID for stable display, newest first
    sorted_orders = sorted(orders_db.values(), key=lambda x: x['id'], reverse=True)
    
    # Pass necessary user info
    user_data = {
        'name': session.get('name'),
        'role': session.get('role')
    }
    
    return render_template('admin.html', orders=sorted_orders, user=user_data, menu_items=menu_items)

# Update order status (Admin function)
@app.route('/update_status/<order_id>/<new_status>', methods=['POST'])
def update_status(order_id, new_status):
    if session.get('role') != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('index'))

    # Validate the status
    valid_statuses = ['pending', 'preparing', 'ready', 'delivered']
    if new_status not in valid_statuses:
        flash(f'Invalid status: {new_status}', 'error')
        return redirect(url_for('admin'))
    
    # Update the order
    if order_id in orders_db:
        orders_db[order_id]['status'] = new_status
        flash(f'Order {order_id} status updated to {new_status.title()}', 'success')
    else:
        flash(f'Order {order_id} not found', 'error')

    return redirect(url_for('admin'))

# Debug route (for development use)
@app.route('/debug')
def debug():
    return f"""
    <h1>Debug Info</h1>
    <h2>Users:</h2><pre>{users_db}</pre>
    <h2>Orders:</h2><pre>{orders_db}</pre>
    <h2>Session:</h2><pre>{dict(session)}</pre>
    """

if __name__ == "__main__":
    print("Starting Havenwood's Restaurant app...")
    initialize_admin()
    app.run(debug=True, port=5000)