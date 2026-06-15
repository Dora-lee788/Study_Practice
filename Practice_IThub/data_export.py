import json
import xml.etree.ElementTree as ET
from typing import List, Dict
from datetime import datetime
from logger_config import get_logger

logger = get_logger(__name__)

class DataExport:
    @staticmethod
    def export_to_json(orders: List[Dict], filename: str):
        data = {
            "export_date": datetime.now().isoformat(),
            "orders": orders
        }
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        logger.info(f"Экспортировано {len(orders)} заказов в JSON: {filename}")

    @staticmethod
    def import_from_json(filename: str) -> List[Dict]:
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        orders = data.get('orders', [])
        logger.info(f"Импортировано {len(orders)} заказов из JSON: {filename}")
        return orders

    @staticmethod
    def export_to_xml(orders: List[Dict], filename: str):
        root = ET.Element("orders")
        root.set("export_date", datetime.now().isoformat())

        for order in orders:
            order_elem = ET.SubElement(root, "order")
            ET.SubElement(order_elem, "id").text = str(order.get("id", ""))
            ET.SubElement(order_elem, "customer_id").text = str(order.get("customer_id", ""))
            ET.SubElement(order_elem, "customer_name").text = order.get("customer_name", "")
            ET.SubElement(order_elem, "order_date").text = order.get("order_date", "")
            ET.SubElement(order_elem, "status").text = order.get("status", "")
            ET.SubElement(order_elem, "total").text = str(order.get("total", 0))

            if "items" in order:
                items_elem = ET.SubElement(order_elem, "items")
                for item in order["items"]:
                    item_elem = ET.SubElement(items_elem, "item")
                    ET.SubElement(item_elem, "product_name").text = item.get("product_name", "")
                    ET.SubElement(item_elem, "quantity").text = str(item.get("quantity", 0))
                    ET.SubElement(item_elem, "price").text = str(item.get("price", 0))

        tree = ET.ElementTree(root)
        tree.write(filename, encoding='utf-8', xml_declaration=True)
        logger.info(f"Экспортировано {len(orders)} заказов в XML: {filename}")

    @staticmethod
    def import_from_xml(filename: str) -> List[Dict]:
        tree = ET.parse(filename)
        root = tree.getroot()
        orders = []

        for order_elem in root.findall("order"):
            order = {
                "id": int(order_elem.find("id").text) if order_elem.find("id") is not None else None,
                "customer_id": int(order_elem.find("customer_id").text) if order_elem.find("customer_id") is not None else None,
                "customer_name": order_elem.find("customer_name").text if order_elem.find("customer_name") is not None else "",
                "order_date": order_elem.find("order_date").text if order_elem.find("order_date") is not None else "",
                "status": order_elem.find("status").text if order_elem.find("status") is not None else "",
                "total": float(order_elem.find("total").text) if order_elem.find("total") is not None else 0,
            }

            items_elem = order_elem.find("items")
            if items_elem is not None:
                items = []
                for item_elem in items_elem.findall("item"):
                    item = {
                        "product_name": item_elem.find("product_name").text if item_elem.find("product_name") is not None else "",
                        "quantity": int(item_elem.find("quantity").text) if item_elem.find("quantity") is not None else 0,
                        "price": float(item_elem.find("price").text) if item_elem.find("price") is not None else 0,
                    }
                    items.append(item)
                order["items"] = items

            orders.append(order)

        logger.info(f"Импортировано {len(orders)} заказов из XML: {filename}")
        return orders