import argparse
import sys
import os
from database import Database
from data_export import DataExport
from logger_config import get_logger

logger = get_logger(__name__)


def import_orders_to_db(db, orders):
    """Импортирует заказы из списка в БД"""
    imported_count = 0
    skipped_count = 0
    
    for order in orders:
        try:
            # Проверяем, существует ли клиент
            customer = db.get_customer(order.get('customer_id'))
            if not customer:
                logger.warning(f"Клиент {order.get('customer_id')} не найден, заказ {order.get('id')} пропущен")
                skipped_count += 1
                continue
            
            items = order.get('items', [])
            if not items:
                logger.warning(f"Заказ {order.get('id')} не содержит товаров, пропущен")
                skipped_count += 1
                continue
            
            # Проверяем статус
            valid_statuses = ['новый', 'в доставке', 'выполнен', 'отменён']
            status = order.get('status', 'новый')
            if status not in valid_statuses:
                logger.warning(f"Неверный статус '{status}' у заказа {order.get('id')}, установлен 'новый'")
                status = 'новый'
            
            db.create_order(
                customer_id=order['customer_id'],
                order_date=order.get('order_date', '2026-01-01'),
                status=status,
                items=items
            )
            imported_count += 1
            logger.info(f"Импортирован заказ {order.get('id')}")
        except Exception as e:
            logger.error(f"Ошибка импорта заказа {order.get('id')}: {e}")
            skipped_count += 1
    
    return imported_count, skipped_count


def main():
    parser = argparse.ArgumentParser(description="Система управления заказами 'Быстрая доставка'")
    subparsers = parser.add_subparsers(dest="command", help="Доступные команды")

    report_parser = subparsers.add_parser("report", help="Показать отчёт")
    report_parser.add_argument("--period", choices=["day", "week", "month"], required=True)

    export_parser = subparsers.add_parser("export", help="Экспорт заказов")
    export_parser.add_argument("--file", required=True)

    import_parser = subparsers.add_parser("import", help="Импорт заказов")
    import_parser.add_argument("--file", required=True)

    list_parser = subparsers.add_parser("list", help="Список заказов")
    list_parser.add_argument("--status", choices=["новый", "в доставке", "выполнен", "отменён"])

    args = parser.parse_args()
    db = Database()

    if args.command == "report":
        print("\n" + "="*50)
        print("ОТЧЁТ ПО ЗАКАЗАМ")
        print("="*50)

        status_stats = db.get_orders_by_status_count()
        print("\nЗаказы по статусам:")
        if status_stats:
            for status, count in status_stats.items():
                print(f"  {status}: {count}")
        else:
            print("  Нет заказов")

        top_customers = db.get_top_customers(3)
        print("\nТоп-3 клиента по сумме заказов:")
        if top_customers:
            for i, customer in enumerate(top_customers, 1):
                print(f"  {i}. {customer['name']}: {customer['total_spent']:.2f} руб.")
        else:
            print("  Нет данных")

        revenue = db.get_revenue(args.period)
        period_names = {"day": "день", "week": "неделю", "month": "месяц"}
        print(f"\nВыручка за {period_names[args.period]}: {revenue:.2f} руб.")
        print("="*50 + "\n")

    elif args.command == "export":
        orders = db.get_all_orders()
        if not orders:
            print("Нет заказов для экспорта")
            sys.exit(0)
            
        if args.file.endswith('.json'):
            DataExport.export_to_json(orders, args.file)
        elif args.file.endswith('.xml'):
            DataExport.export_to_xml(orders, args.file)
        else:
            print("Ошибка: файл должен иметь расширение .json или .xml")
            sys.exit(1)
        print(f"Экспорт завершён: {args.file}")

    elif args.command == "import":
        if not os.path.exists(args.file):
            print(f"Ошибка: файл {args.file} не найден")
            sys.exit(1)
            
        try:
            if args.file.endswith('.json'):
                orders = DataExport.import_from_json(args.file)
            elif args.file.endswith('.xml'):
                orders = DataExport.import_from_xml(args.file)
            else:
                print("Ошибка: файл должен иметь расширение .json или .xml")
                sys.exit(1)
            
            print(f"Прочитано {len(orders)} заказов из {args.file}")
            
            # Сохраняем в БД
            imported, skipped = import_orders_to_db(db, orders)
            print(f"Импортировано: {imported} заказов")
            if skipped > 0:
                print(f"Пропущено: {skipped} заказов (см. лог для деталей)")
            
        except Exception as e:
            print(f"Ошибка при импорте: {e}")
            logger.error(f"Ошибка импорта: {e}")
            sys.exit(1)

    elif args.command == "list":
        orders = db.get_all_orders(status=args.status)
        print(f"\nСписок заказов{' (фильтр: ' + args.status + ')' if args.status else ''}:")
        print("-" * 80)
        if orders:
            for order in orders:
                print(f"ID: {order['id']} | Клиент: {order['customer_name']} | Дата: {order['order_date']} | Статус: {order['status']} | Сумма: {order['total']:.2f} руб.")
        else:
            print("Нет заказов")
        print("-" * 80)
        print(f"Всего: {len(orders)} заказов\n")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()