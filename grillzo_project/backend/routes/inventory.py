from flask import Blueprint, request, jsonify
from db import get_db

inventory_routes = Blueprint('inventory', __name__)

@inventory_routes.route('/inventory', methods=['GET'])
def get_inventory():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM ingredient ORDER BY ingredient_id")
    items = cursor.fetchall()
    db.close()
    return jsonify(items)

@inventory_routes.route('/low-stock', methods=['GET'])
def low_stock():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM ingredient WHERE quantity <= min_level ORDER BY ingredient_id")
    items = cursor.fetchall()
    db.close()
    return jsonify(items)

@inventory_routes.route('/update-stock', methods=['POST'])
def update_stock():
    data = request.json
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("UPDATE ingredient SET quantity=%s WHERE ingredient_id=%s",
                   (data['quantity'], data['ingredient_id']))
    db.commit()
    db.close()
    return jsonify({"ok": True})

@inventory_routes.route('/revenue', methods=['GET'])
def revenue():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT COALESCE(SUM(total_amount), 0) as total FROM `order`")
    result = cursor.fetchone()
    db.close()
    return jsonify(result)