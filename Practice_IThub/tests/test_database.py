import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
import tempfile
import shutil
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import Database

class TestDatabase(unittest.TestCase):
    
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.test_db_path = os.path.join(self.test_dir, "test.db")
        self.db = Database(self.test_db_path)
        
    def tearDown(self):
        shutil.rmtree(self.test_dir)
    
    def test_create_customer(self):
        customer_id = self.db.create_customer("Тест Клиент", "+7-999-000-0000", "Тест адрес")
        self.assertIsNotNone(customer_id)
        
        customer = self.db.get_customer(customer_id)
        self.assertEqual(customer["name"], "Тест Клиент")
        self.assertEqual(customer["phone"], "+7-999-000-0000")
        self.assertEqual(customer["address"], "Тест адрес")
    
    def test_get_all_customers(self):
        self.db.create_customer("Клиент 1", "111", "Адрес 1")
        self.db.create_customer("Клиент 2", "222", "Адрес 2")
        
        customers = self.db.get_all_customers()
        self.assertGreaterEqual(len(customers), 2)
    
    def test_update_customer(self):
        customer_id = self.db.create_customer("Старое имя", "777", "Старый адрес")
        self.db.update_customer(customer_id, "Новое имя", "888", "Новый адрес")
        
        customer = self.db.get_customer(customer_id)
        self.assertEqual(customer["name"], "Новое имя")
        self.assertEqual(customer["phone"], "888")
        self.assertEqual(customer["address"], "Новый адрес")
    
    def test_delete_customer_without_orders(self):
        customer_id = self.db.create_customer("Клиент без заказов", "999", "Адрес")
        result = self.db.delete_customer(customer_id)
        self.assertTrue(result)
        
        customer = self.db.get_customer(customer_id)
        self.assertIsNone(customer)
    
    def test_create_order(self):
        customer_id = self.db.create_customer("Клиент для заказа", "111", "Адрес")
        
        items = [
            {"product_name": "Товар 1", "quantity": 2, "price": 100},
            {"product_name": "Товар 2", "quantity": 1, "price": 300}
        ]
        
        order_id = self.db.create_order(customer_id, "2026-06-15", "новый", items)
        self.assertIsNotNone(order_id)
        
        order = self.db.get_order(order_id)
        self.assertEqual(order["status"], "новый")
        self.assertEqual(order["total"], 500)
        self.assertEqual(len(order["items"]), 2)
    
    def test_get_all_orders(self):
        customer_id = self.db.create_customer("Клиент", "111", "Адрес")
        
        items = [{"product_name": "Товар", "quantity": 1, "price": 100}]
        self.db.create_order(customer_id, "2026-06-10", "новый", items)
        self.db.create_order(customer_id, "2026-06-12", "выполнен", items)
        
        orders = self.db.get_all_orders()
        self.assertGreaterEqual(len(orders), 2)
    
    def test_filter_orders_by_status(self):
        customer_id = self.db.create_customer("Клиент", "111", "Адрес")
        
        items = [{"product_name": "Товар", "quantity": 1, "price": 100}]
        self.db.create_order(customer_id, "2026-06-10", "новый", items)
        self.db.create_order(customer_id, "2026-06-11", "выполнен", items)
        self.db.create_order(customer_id, "2026-06-12", "в доставке", items)
        
        new_orders = self.db.get_all_orders(status="новый")
        for order in new_orders:
            self.assertEqual(order["status"], "новый")
    
    def test_update_order(self):
        customer_id = self.db.create_customer("Клиент", "111", "Адрес")
        
        old_items = [{"product_name": "Старый товар", "quantity": 1, "price": 100}]
        order_id = self.db.create_order(customer_id, "2026-06-10", "новый", old_items)
        
        new_items = [{"product_name": "Новый товар", "quantity": 2, "price": 200}]
        self.db.update_order(order_id, customer_id, "2026-06-15", "выполнен", new_items)
        
        order = self.db.get_order(order_id)
        self.assertEqual(order["status"], "выполнен")
        self.assertEqual(order["total"], 400)
        self.assertEqual(order["items"][0]["product_name"], "Новый товар")
    
    def test_delete_order(self):
        customer_id = self.db.create_customer("Клиент", "111", "Адрес")
        
        items = [{"product_name": "Товар", "quantity": 1, "price": 100}]
        order_id = self.db.create_order(customer_id, "2026-06-10", "новый", items)
        
        self.db.delete_order(order_id)
        order = self.db.get_order(order_id)
        self.assertIsNone(order)
    
    def test_get_orders_by_status_count(self):
        customer_id = self.db.create_customer("Клиент", "111", "Адрес")
        
        items = [{"product_name": "Товар", "quantity": 1, "price": 100}]
        self.db.create_order(customer_id, "2026-06-10", "новый", items)
        self.db.create_order(customer_id, "2026-06-11", "новый", items)
        self.db.create_order(customer_id, "2026-06-12", "выполнен", items)
        
        stats = self.db.get_orders_by_status_count()
        self.assertIn("новый", stats)
        self.assertIn("выполнен", stats)
    
    def test_get_top_customers(self):
        customer1 = self.db.create_customer("Клиент 1", "111", "Адрес")
        customer2 = self.db.create_customer("Клиент 2", "222", "Адрес")
        
        items = [{"product_name": "Товар", "quantity": 1, "price": 100}]
        self.db.create_order(customer1, "2026-06-10", "выполнен", items)  # 100
        self.db.create_order(customer1, "2026-06-11", "выполнен", items)  # 100
        self.db.create_order(customer2, "2026-06-12", "выполнен", items)  # 100
        
        top = self.db.get_top_customers(2)
        self.assertEqual(len(top), 2)
        self.assertEqual(top[0]["total_spent"], 200)
    
    def test_get_revenue(self):
        customer_id = self.db.create_customer("Клиент", "111", "Адрес")
        
        items = [{"product_name": "Товар", "quantity": 1, "price": 100}]
        self.db.create_order(customer_id, "2026-06-10", "выполнен", items)
        self.db.create_order(customer_id, "2026-06-11", "выполнен", items)
        self.db.create_order(customer_id, "2026-06-12", "новый", items)  # не учитывается
        
        revenue = self.db.get_revenue("day")
        self.assertIsInstance(revenue, float)
        self.assertGreaterEqual(revenue, 0)

if __name__ == "__main__":
    unittest.main()