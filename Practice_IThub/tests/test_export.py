import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
import tempfile
import json
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_export import DataExport

class TestDataExport(unittest.TestCase):
    
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.sample_orders = [
            {
                "id": 1,
                "customer_id": 1,
                "customer_name": "Иван Петров",
                "order_date": "2026-06-10",
                "status": "выполнен",
                "total": 1500,
                "items": [
                    {"product_name": "Пицца", "quantity": 2, "price": 750}
                ]
            },
            {
                "id": 2,
                "customer_id": 2,
                "customer_name": "Мария Сидорова",
                "order_date": "2026-06-12",
                "status": "в доставке",
                "total": 3200,
                "items": [
                    {"product_name": "Суши-сет", "quantity": 1, "price": 3200}
                ]
            }
        ]
    
    def tearDown(self):
        import shutil
        shutil.rmtree(self.test_dir)
    
    def test_export_to_json(self):
        filename = os.path.join(self.test_dir, "orders.json")
        DataExport.export_to_json(self.sample_orders, filename)
        
        self.assertTrue(os.path.exists(filename))
        
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.assertIn("export_date", data)
        self.assertIn("orders", data)
        self.assertEqual(len(data["orders"]), 2)
        self.assertEqual(data["orders"][0]["id"], 1)
    
    def test_import_from_json(self):
        filename = os.path.join(self.test_dir, "orders.json")
        DataExport.export_to_json(self.sample_orders, filename)
        
        imported = DataExport.import_from_json(filename)
        
        self.assertEqual(len(imported), 2)
        self.assertEqual(imported[0]["id"], 1)
        self.assertEqual(imported[0]["customer_name"], "Иван Петров")
        self.assertEqual(imported[1]["total"], 3200)
    
    def test_export_to_xml(self):
        filename = os.path.join(self.test_dir, "orders.xml")
        DataExport.export_to_xml(self.sample_orders, filename)
        
        self.assertTrue(os.path.exists(filename))
        
        tree = ET.parse(filename)
        root = tree.getroot()
        
        self.assertEqual(root.tag, "orders")
        self.assertIn("export_date", root.attrib)
        
        orders = root.findall("order")
        self.assertEqual(len(orders), 2)
    
    def test_import_from_xml(self):
        filename = os.path.join(self.test_dir, "orders.xml")
        DataExport.export_to_xml(self.sample_orders, filename)
        
        imported = DataExport.import_from_xml(filename)
        
        self.assertEqual(len(imported), 2)
        self.assertEqual(imported[0]["id"], 1)
        self.assertEqual(imported[0]["customer_name"], "Иван Петров")
        self.assertEqual(imported[0]["status"], "выполнен")
    
    def test_export_import_json_consistency(self):
        filename = os.path.join(self.test_dir, "orders.json")
        DataExport.export_to_json(self.sample_orders, filename)
        imported = DataExport.import_from_json(filename)
        
        self.assertEqual(imported[0]["id"], self.sample_orders[0]["id"])
        self.assertEqual(imported[0]["customer_id"], self.sample_orders[0]["customer_id"])
        self.assertEqual(imported[0]["total"], self.sample_orders[0]["total"])
    
    def test_export_import_xml_consistency(self):
        filename = os.path.join(self.test_dir, "orders.xml")
        DataExport.export_to_xml(self.sample_orders, filename)
        imported = DataExport.import_from_xml(filename)
        
        self.assertEqual(imported[0]["id"], self.sample_orders[0]["id"])
        self.assertEqual(imported[0]["customer_name"], self.sample_orders[0]["customer_name"])
        self.assertEqual(imported[0]["status"], self.sample_orders[0]["status"])
    
    def test_export_empty_orders_to_json(self):
        filename = os.path.join(self.test_dir, "empty.json")
        DataExport.export_to_json([], filename)
        
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.assertEqual(len(data["orders"]), 0)
    
    def test_export_empty_orders_to_xml(self):
        filename = os.path.join(self.test_dir, "empty.xml")
        DataExport.export_to_xml([], filename)
        
        tree = ET.parse(filename)
        root = tree.getroot()
        
        orders = root.findall("order")
        self.assertEqual(len(orders), 0)

if __name__ == "__main__":
    unittest.main()