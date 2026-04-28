from flask import Blueprint, jsonify
from db import get_db

menu_routes = Blueprint('menu', __name__)

@menu_routes.route('/menu', methods=['GET'])
def get_menu():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM menuitem")
    items = cursor.fetchall()
    db.close()
    return jsonify(items)