import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import Customer, OrderItem, Order

class TestModels(unittest.TestCase):
    
    def test_customer_creation(self):
        customer = Customer(id=1, name="Иван Петров", phone="+7-999-123-4567", address="Москва, ул. Ленина 1")
        
        self.assertEqual(customer.id, 1)
        self.assertEqual(customer.name, "Иван Петров")
        self.assertEqual(customer.phone, "+7-999-123-4567")
        self.assertEqual(customer.address, "Москва, ул. Ленина 1")
    
    def test_customer_to_dict(self):
        customer = Customer(id=2, name="Мария Сидорова", phone="+7-999-234-5678", address="Москва, ул. Пушкина 2")
        
        expected = {"id": 2, "name": "Мария Сидорова", "phone": "+7-999-234-5678", "address": "Москва, ул. Пушкина 2"}
        self.assertEqual(customer.to_dict(), expected)
    
    def test_order_item_creation(self):
        item = OrderItem(product_name="Пицца", quantity=2, price=750)
        
        self.assertEqual(item.product_name, "Пицца")
        self.assertEqual(item.quantity, 2)
        self.assertEqual(item.price, 750)
    
    def test_order_item_total(self):
        item = OrderItem(product_name="Пицца", quantity=2, price=750)
        
        self.assertEqual(item.total, 1500)
    
    def test_order_item_total_zero_quantity(self):
        item = OrderItem(product_name="Товар", quantity=0, price=100)
        
        self.assertEqual(item.total, 0)
    
    def test_order_creation(self):
        items = [
            OrderItem(product_name="Пицца", quantity=2, price=750),
            OrderItem(product_name="Кола", quantity=3, price=100)
        ]
        
        order = Order(id=1, customer_id=1, order_date="2026-06-15", status="новый", total=1800, items=items)
        
        self.assertEqual(order.id, 1)
        self.assertEqual(order.customer_id, 1)
        self.assertEqual(order.order_date, "2026-06-15")
        self.assertEqual(order.status, "новый")
        self.assertEqual(order.total, 1800)
        self.assertEqual(len(order.items), 2)
    
    def test_order_to_dict(self):
        items = [
            OrderItem(product_name="Пицца", quantity=2, price=750),
            OrderItem(product_name="Кола", quantity=3, price=100)
        ]
        
        order = Order(id=1, customer_id=1, order_date="2026-06-15", status="новый", total=1800, items=items)
        
        expected = {
            "id": 1,
            "customer_id": 1,
            "order_date": "2026-06-15",
            "status": "новый",
            "total": 1800,
            "items": [
                {"product_name": "Пицца", "quantity": 2, "price": 750},
                {"product_name": "Кола", "quantity": 3, "price": 100}
            ]
        }
        self.assertEqual(order.to_dict(), expected)
    
    def test_order_empty_items(self):
        order = Order(id=1, customer_id=1, order_date="2026-06-15", status="новый", total=0, items=[])
        
        self.assertEqual(len(order.items), 0)
        self.assertEqual(order.total, 0)

if __name__ == "__main__":
    unittest.main()