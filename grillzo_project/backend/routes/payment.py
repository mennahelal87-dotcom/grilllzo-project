from flask import Blueprint, request, jsonify
from db import get_db

payment_routes = Blueprint('payment', __name__)

@payment_routes.route('/payment', methods=['POST'])
def pay():
    data = request.json
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        INSERT INTO payment (order_id, payment_method, payment_status)
        VALUES (%s, %s, 'paid')
    """, (data['order_id'], data['method']))

    cursor.execute("""
        UPDATE `order` SET status='paid' WHERE order_id=%s
    """, (data['order_id'],))

    cursor.execute("""
        INSERT INTO invoice (order_id, issue_date) VALUES (%s, NOW())
    """, (data['order_id'],))

    db.commit()
    db.close()
    return jsonify({"message": "paid"})