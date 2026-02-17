"""
Interactive SQL Analytics Demo
Web interface to demonstrate SQL queries and results
"""

from flask import Flask, render_template, jsonify, request
import sqlite3
import pandas as pd
from pathlib import Path
import os

app = Flask(__name__)

# Database setup
DB_PATH = 'data/ecommerce.db'


def init_database():
    """Initialize database with sample data"""
    if Path(DB_PATH).exists():
        return

    Path('data').mkdir(exist_ok=True)

    # Create connection
    conn = sqlite3.connect(DB_PATH)

    # Read and execute schema
    with open('schemas/create_tables.sql', 'r') as f:
        schema_sql = f.read()
        conn.executescript(schema_sql)

    # Generate sample data
    import random
    from datetime import datetime, timedelta

    # Sample customers
    customers_data = []
    for i in range(1, 501):
        customers_data.append({
            'first_name': f'Customer{i}',
            'last_name': f'Last{i}',
            'email': f'customer{i}@example.com',
            'phone': f'555-{i:04d}',
            'registration_date': (datetime.now() - timedelta(days=random.randint(0, 730))).date(),
            'customer_segment': random.choice(['Champions', 'Loyal', 'Potential', 'At Risk', 'Lost'])
        })

    df_customers = pd.DataFrame(customers_data)
    df_customers.to_sql('customers', conn, if_exists='append', index=False)

    # Sample products
    categories = ['Electronics', 'Clothing', 'Home & Garden', 'Books', 'Sports']
    products_data = []
    for i in range(1, 101):
        category = random.choice(categories)
        cost = random.uniform(10, 500)
        price = cost * random.uniform(1.3, 2.5)
        products_data.append({
            'product_name': f'{category} Product {i}',
            'category': category,
            'subcategory': f'Sub-{category}',
            'unit_price': round(price, 2),
            'cost_price': round(cost, 2),
            'stock_quantity': random.randint(0, 1000)
        })

    df_products = pd.DataFrame(products_data)
    df_products.to_sql('products', conn, if_exists='append', index=False)

    # Sample orders
    orders_data = []
    for i in range(1, 2001):
        customer_id = random.randint(1, 500)
        order_date = datetime.now() - timedelta(days=random.randint(0, 365))
        status = random.choices(
            ['pending', 'processing', 'shipped', 'completed', 'cancelled'],
            weights=[5, 10, 15, 65, 5]
        )[0]

        orders_data.append({
            'customer_id': customer_id,
            'order_date': order_date,
            'order_status': status,
            'total_amount': 0  # Will update after order_items
        })

    df_orders = pd.DataFrame(orders_data)
    df_orders.to_sql('orders', conn, if_exists='append', index=False)

    # Sample order items
    order_items_data = []
    for order_id in range(1, 2001):
        num_items = random.randint(1, 5)
        total = 0
        for _ in range(num_items):
            product_id = random.randint(1, 100)
            # Get product price
            cursor = conn.execute('SELECT unit_price FROM products WHERE product_id = ?', (product_id,))
            unit_price = cursor.fetchone()[0]
            quantity = random.randint(1, 3)
            total += unit_price * quantity

            order_items_data.append({
                'order_id': order_id,
                'product_id': product_id,
                'quantity': quantity,
                'unit_price': unit_price
            })

        # Update order total
        conn.execute('UPDATE orders SET total_amount = ? WHERE order_id = ?', (round(total, 2), order_id))

    df_order_items = pd.DataFrame(order_items_data)
    df_order_items.to_sql('order_items', conn, if_exists='append', index=False)

    conn.commit()
    conn.close()

    print(f"✓ Database initialized: {DB_PATH}")


@app.route('/')
def home():
    """Home page with query interface"""
    return render_template('index.html')


@app.route('/api/queries')
def get_queries():
    """Get list of predefined queries"""
    queries = {
        'revenue_by_month': {
            'name': 'Revenue by Month',
            'sql': """
                SELECT
                    strftime('%Y-%m', order_date) AS month,
                    COUNT(DISTINCT order_id) AS num_orders,
                    ROUND(SUM(total_amount), 2) AS total_revenue,
                    ROUND(AVG(total_amount), 2) AS avg_order_value
                FROM orders
                WHERE order_status = 'completed'
                GROUP BY strftime('%Y-%m', order_date)
                ORDER BY month DESC
                LIMIT 12
            """
        },
        'top_products': {
            'name': 'Top 10 Products by Revenue',
            'sql': """
                SELECT
                    p.product_name,
                    p.category,
                    COUNT(DISTINCT oi.order_id) AS num_orders,
                    SUM(oi.quantity) AS units_sold,
                    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_revenue
                FROM order_items oi
                JOIN products p ON oi.product_id = p.product_id
                JOIN orders o ON oi.order_id = o.order_id
                WHERE o.order_status = 'completed'
                GROUP BY p.product_id, p.product_name, p.category
                ORDER BY total_revenue DESC
                LIMIT 10
            """
        },
        'customer_segments': {
            'name': 'Customer Segmentation',
            'sql': """
                SELECT
                    customer_segment,
                    COUNT(*) AS num_customers,
                    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS percentage
                FROM customers
                GROUP BY customer_segment
                ORDER BY num_customers DESC
            """
        },
        'category_performance': {
            'name': 'Category Performance',
            'sql': """
                SELECT
                    p.category,
                    COUNT(DISTINCT oi.order_id) AS num_orders,
                    SUM(oi.quantity) AS units_sold,
                    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue,
                    ROUND(SUM(oi.quantity * p.cost_price), 2) AS cost,
                    ROUND(SUM(oi.quantity * oi.unit_price) - SUM(oi.quantity * p.cost_price), 2) AS profit,
                    ROUND((SUM(oi.quantity * oi.unit_price) - SUM(oi.quantity * p.cost_price)) /
                          SUM(oi.quantity * oi.unit_price) * 100, 2) AS profit_margin_pct
                FROM order_items oi
                JOIN products p ON oi.product_id = p.product_id
                JOIN orders o ON oi.order_id = o.order_id
                WHERE o.order_status = 'completed'
                GROUP BY p.category
                ORDER BY revenue DESC
            """
        }
    }
    return jsonify(queries)


@app.route('/api/execute', methods=['POST'])
def execute_query():
    """Execute a SQL query and return results"""
    try:
        data = request.get_json()
        query_key = data.get('query_key')

        # Get queries
        response = get_queries()
        queries = response.get_json()

        if query_key not in queries:
            return jsonify({'error': 'Invalid query key'}), 400

        sql = queries[query_key]['sql']

        # Execute query
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query(sql, conn)
        conn.close()

        # Convert to records
        results = df.to_dict('records')

        return jsonify({
            'success': True,
            'query_name': queries[query_key]['name'],
            'sql': sql,
            'results': results,
            'row_count': len(results)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stats')
def get_stats():
    """Get database statistics"""
    conn = sqlite3.connect(DB_PATH)

    stats = {}
    tables = ['customers', 'products', 'orders', 'order_items']

    for table in tables:
        cursor = conn.execute(f'SELECT COUNT(*) FROM {table}')
        stats[table] = cursor.fetchone()[0]

    # Additional stats
    cursor = conn.execute("SELECT SUM(total_amount) FROM orders WHERE order_status = 'completed'")
    stats['total_revenue'] = round(cursor.fetchone()[0] or 0, 2)

    cursor = conn.execute("SELECT COUNT(DISTINCT customer_id) FROM orders WHERE order_status = 'completed'")
    stats['active_customers'] = cursor.fetchone()[0]

    conn.close()

    return jsonify(stats)


if __name__ == '__main__':
    # Initialize database
    init_database()

    port = int(os.environ.get('PORT', 5001))
    debug = os.environ.get('DEBUG', 'True').lower() == 'true'

    print("\n" + "=" * 70)
    print("SQL Business Intelligence Demo")
    print("=" * 70)
    print(f"\nApp running at: http://0.0.0.0:{port}")
    print("\nPress Ctrl+C to stop")
    print("=" * 70 + "\n")

    app.run(host='0.0.0.0', port=port, debug=debug)
