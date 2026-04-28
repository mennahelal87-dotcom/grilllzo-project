from flask import Flask, request, jsonify
from flask_cors import CORS
from db import get_db
from routes.menu import menu_routes
from routes.order import order_routes
from routes.payment import payment_routes
from routes.inventory import inventory_routes

app = Flask(__name__)
CORS(app)

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username', '')
    password = data.get('password', '')
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM employee WHERE username=%s AND password=%s", (username, password))
    emp = cursor.fetchone()
    if emp:
        db.close()
        return jsonify({"role": "employee", "name": emp['name']})

    cursor.execute("SELECT * FROM manager WHERE username=%s AND password=%s", (username, password))
    mgr = cursor.fetchone()
    if mgr:
        db.close()
        return jsonify({"role": "manager", "name": mgr['name']})

    if username and password:
        db.close()
        return jsonify({"role": "customer", "name": username})

    db.close()
    return jsonify({"error": "Invalid credentials"}), 401

app.register_blueprint(menu_routes)
app.register_blueprint(order_routes)
app.register_blueprint(payment_routes)
app.register_blueprint(inventory_routes)

if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)