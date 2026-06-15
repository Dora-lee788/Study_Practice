import sqlite3
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from logger_config import get_logger

logger = get_logger(__name__)

DB_PATH = "data/delivery.db"
os.makedirs("data", exist_ok=True)

class Database:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self.init_db()
        self.insert_sample_data()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS customers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    phone TEXT,
                    address TEXT
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_id INTEGER NOT NULL,
                    order_date TEXT NOT NULL,
                    status TEXT CHECK(status IN ('новый', 'в доставке', 'выполнен', 'отменён')),
                    total REAL NOT NULL,
                    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE RESTRICT
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS order_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id INTEGER NOT NULL,
                    product_name TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    price REAL NOT NULL,
                    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE
                )
            """)

            conn.commit()
            logger.info("База данных инициализирована")

    def insert_sample_data(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM customers")
            if cursor.fetchone()[0] == 0:
                customers = [
                    ("Иван Петров", "+7-999-123-4567", "Москва, ул. Ленина 1"),
                    ("Мария Сидорова", "+7-999-234-5678", "Москва, ул. Пушкина 2"),
                    ("Алексей Иванов", "+7-999-345-6789", "СПб, Невский пр. 10"),
                    ("Елена Смирнова", "+7-999-456-7890", "Казань, ул. Баумана 5"),
                ]
                cursor.executemany(
                    "INSERT INTO customers (name, phone, address) VALUES (?, ?, ?)",
                    customers
                )
                
                orders = [
                    (1, "2026-06-10", "выполнен", 1500),
                    (2, "2026-06-12", "в доставке", 3200),
                    (1, "2026-06-14", "новый", 890),
                    (3, "2026-06-05", "выполнен", 4500),
                    (4, "2026-06-13", "в доставке", 2100),
                ]
                cursor.executemany(
                    "INSERT INTO orders (customer_id, order_date, status, total) VALUES (?, ?, ?, ?)",
                    orders
                )
                
                items = [
                    (1, "Пицца Маргарита", 2, 750),
                    (2, "Суши-сет", 1, 3200),
                    (3, "Кофе", 3, 150),
                    (3, "Круассан", 2, 220),
                    (4, "Торт", 1, 4500),
                    (5, "Пицца Пепперони", 1, 2100),
                ]
                cursor.executemany(
                    "INSERT INTO order_items (order_id, product_name, quantity, price) VALUES (?, ?, ?, ?)",
                    items
                )
                
                conn.commit()
                logger.info("Добавлены тестовые данные")

    def create_customer(self, name: str, phone: str, address: str) -> int:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO customers (name, phone, address) VALUES (?, ?, ?)",
                (name, phone, address)
            )
            conn.commit()
            customer_id = cursor.lastrowid
            logger.info(f"Создан клиент: {name} (ID: {customer_id})")
            return customer_id

    def get_customer(self, customer_id: int) -> Optional[Dict]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
            row = cursor.fetchone()
            if row:
                return {"id": row[0], "name": row[1], "phone": row[2], "address": row[3]}
            return None

    def get_all_customers(self) -> List[Dict]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM customers ORDER BY name")
            rows = cursor.fetchall()
            return [{"id": row[0], "name": row[1], "phone": row[2], "address": row[3]} for row in rows]

    def update_customer(self, customer_id: int, name: str, phone: str, address: str):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE customers SET name = ?, phone = ?, address = ? WHERE id = ?",
                (name, phone, address, customer_id)
            )
            conn.commit()
            logger.info(f"Обновлён клиент ID: {customer_id}")

    def delete_customer(self, customer_id: int) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM orders WHERE customer_id = ?", (customer_id,))
            count = cursor.fetchone()[0]
            if count > 0:
                logger.warning(f"Нельзя удалить клиента ID {customer_id}: есть заказы")
                return False

            cursor.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
            conn.commit()
            logger.info(f"Удалён клиент ID: {customer_id}")
            return True

    def create_order(self, customer_id: int, order_date: str, status: str, items: List[Dict]) -> int:
        total = sum(item['quantity'] * item['price'] for item in items)

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO orders (customer_id, order_date, status, total) VALUES (?, ?, ?, ?)",
                (customer_id, order_date, status, total)
            )
            order_id = cursor.lastrowid

            for item in items:
                cursor.execute(
                    "INSERT INTO order_items (order_id, product_name, quantity, price) VALUES (?, ?, ?, ?)",
                    (order_id, item['product_name'], item['quantity'], item['price'])
                )

            conn.commit()
            logger.info(f"Создан заказ ID: {order_id} на сумму {total}")
            return order_id

    def get_order(self, order_id: int) -> Optional[Dict]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
            order_row = cursor.fetchone()
            if not order_row:
                return None

            cursor.execute("SELECT product_name, quantity, price FROM order_items WHERE order_id = ?", (order_id,))
            items = [{"product_name": row[0], "quantity": row[1], "price": row[2]} for row in cursor.fetchall()]

            return {
                "id": order_row[0],
                "customer_id": order_row[1],
                "order_date": order_row[2],
                "status": order_row[3],
                "total": order_row[4],
                "items": items
            }

    def get_all_orders(self, status: str = None, start_date: str = None, end_date: str = None) -> List[Dict]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = """
                SELECT o.id, o.customer_id, c.name, o.order_date, o.status, o.total
                FROM orders o
                JOIN customers c ON o.customer_id = c.id
                WHERE 1=1
            """
            params = []

            if status:
                query += " AND o.status = ?"
                params.append(status)
            if start_date:
                query += " AND o.order_date >= ?"
                params.append(start_date)
            if end_date:
                query += " AND o.order_date <= ?"
                params.append(end_date)

            query += " ORDER BY o.order_date DESC"

            cursor.execute(query, params)
            rows = cursor.fetchall()

            orders = []
            for row in rows:
                orders.append({
                    "id": row[0],
                    "customer_id": row[1],
                    "customer_name": row[2],
                    "order_date": row[3],
                    "status": row[4],
                    "total": row[5]
                })
            return orders

    def update_order(self, order_id: int, customer_id: int, order_date: str, status: str, items: List[Dict]):
        total = sum(item['quantity'] * item['price'] for item in items)

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE orders SET customer_id = ?, order_date = ?, status = ?, total = ? WHERE id = ?",
                (customer_id, order_date, status, total, order_id)
            )

            cursor.execute("DELETE FROM order_items WHERE order_id = ?", (order_id,))

            for item in items:
                cursor.execute(
                    "INSERT INTO order_items (order_id, product_name, quantity, price) VALUES (?, ?, ?, ?)",
                    (order_id, item['product_name'], item['quantity'], item['price'])
                )

            conn.commit()
            logger.info(f"Обновлён заказ ID: {order_id}")

    def delete_order(self, order_id: int):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM orders WHERE id = ?", (order_id,))
            conn.commit()
            logger.info(f"Удалён заказ ID: {order_id}")

    def get_orders_by_status_count(self) -> Dict[str, int]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT status, COUNT(*) FROM orders GROUP BY status")
            return {row[0]: row[1] for row in cursor.fetchall()}

    def get_top_customers(self, limit: int = 3) -> List[Dict]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT c.id, c.name, SUM(o.total) as total_spent
                FROM customers c
                JOIN orders o ON c.id = o.customer_id
                GROUP BY c.id
                ORDER BY total_spent DESC
                LIMIT ?
            """, (limit,))
            return [{"id": row[0], "name": row[1], "total_spent": row[2]} for row in cursor.fetchall()]

    def get_revenue(self, period: str) -> float:
        today = datetime.now().date()
        if period == "day":
            start_date = today.isoformat()
        elif period == "week":
            start_date = (today - timedelta(days=7)).isoformat()
        elif period == "month":
            start_date = today.replace(day=1).isoformat()
        else:
            start_date = "1970-01-01"

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT SUM(total) FROM orders 
                WHERE status = 'выполнен' AND order_date >= ?
            """, (start_date,))
            result = cursor.fetchone()[0]
            return result or 0.0