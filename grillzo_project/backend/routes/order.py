from flask import Blueprint, request, jsonify
from db import get_db

order_routes = Blueprint('order', __name__)

@order_routes.route('/order', methods=['POST'])
def create_order():
    data = request.json
    items = data.get('items', [])

    db = get_db()
    cursor = db.cursor(dictionary=True)

    # حساب التوتال
    total = 0
    for item in items:
        cursor.execute("SELECT price FROM menuitem WHERE item_id=%s", (item['item_id'],))
        row = cursor.fetchone()
        if row:
            total += row['price'] * item['quantity']

    # التحقق من المخزون قبل الأوردر
    for item in items:
        cursor.execute("""
            SELECT i.ingredient_id, i.name, i.quantity, i.min_level
            FROM ingredient i
            JOIN relation r ON i.ingredient_id = r.ingredient_id
            WHERE r.item_id = %s
        """, (item['item_id'],))
        ingredients = cursor.fetchall()
        for ing in ingredients:
            needed = 10 * item['quantity']
            if ing['quantity'] < needed:
                db.close()
                return jsonify({
                    "error": f"المخزون ناقص: {ing['name']} متاح {ing['quantity']} والمطلوب {needed}"
                }), 400

    # إنشاء الأوردر
    cursor.execute("""
        INSERT INTO `order` (customer_id, employee_id, order_date, total_amount, status)
        VALUES (1, 1, NOW(), %s, 'pending')
    """, (total,))
    order_id = cursor.lastrowid

    # إضافة الأيتمز وخصم المخزون
    for item in items:
        cursor.execute("SELECT price FROM menuitem WHERE item_id=%s", (item['item_id'],))
        row = cursor.fetchone()
        if row:
            cursor.execute("""
                INSERT INTO orderitem (order_id, item_id, quantity, price_at_order)
                VALUES (%s, %s, %s, %s)
            """, (order_id, item['item_id'], item['quantity'], row['price']))

            # خصم المخزون
            cursor.execute("""
                UPDATE ingredient i
                JOIN relation r ON i.ingredient_id = r.ingredient_id
                SET i.quantity = i.quantity - (%s * 10)
                WHERE r.item_id = %s
            """, (item['quantity'], item['item_id']))

    db.commit()
    db.close()
    return jsonify({"order_id": order_id, "total": total})


@order_routes.route('/orders', methods=['GET'])
def get_orders():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT o.order_id, o.total_amount, o.status,
               GROUP_CONCAT(CONCAT(m.name,' x',oi.quantity) SEPARATOR ', ') as items,
               p.payment_method
        FROM `order` o
        LEFT JOIN orderitem oi ON o.order_id = oi.order_id
        LEFT JOIN menuitem m ON oi.item_id = m.item_id
        LEFT JOIN payment p ON o.order_id = p.order_id
        GROUP BY o.order_id, o.total_amount, o.status, p.payment_method
        ORDER BY o.order_id DESC
    """)
    orders = cursor.fetchall()
    db.close()
    return jsonify(orders)


@order_routes.route('/orders/count', methods=['GET'])
def orders_count():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT COUNT(*) as total FROM `order`")
    result = cursor.fetchone()
    db.close()
    return jsonify(result)