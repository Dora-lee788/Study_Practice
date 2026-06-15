import tkinter as tk
from tkinter import ttk, messagebox, Toplevel
from database import Database
from data_export import DataExport
from logger_config import get_logger
from datetime import date

logger = get_logger(__name__)

class DeliveryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Быстрая доставка - Система управления заказами")
        self.root.geometry("1200x700")
        self.db = Database()
        self.create_widgets()
        self.refresh_orders_list()

    def create_widgets(self):
        filter_frame = ttk.LabelFrame(self.root, text="Фильтры", padding=10)
        filter_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(filter_frame, text="Статус:").grid(row=0, column=0, padx=5)
        self.status_filter = ttk.Combobox(filter_frame, values=["все", "новый", "в доставке", "выполнен", "отменён"], state="readonly")
        self.status_filter.set("все")
        self.status_filter.grid(row=0, column=1, padx=5)
        self.status_filter.bind("<<ComboboxSelected>>", lambda e: self.refresh_orders_list())

        ttk.Label(filter_frame, text="Дата от:").grid(row=0, column=2, padx=5)
        self.date_from = ttk.Entry(filter_frame, width=12)
        self.date_from.grid(row=0, column=3, padx=5)

        ttk.Label(filter_frame, text="Дата до:").grid(row=0, column=4, padx=5)
        self.date_to = ttk.Entry(filter_frame, width=12)
        self.date_to.grid(row=0, column=5, padx=5)

        ttk.Button(filter_frame, text="Применить", command=self.refresh_orders_list).grid(row=0, column=6, padx=10)

        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(btn_frame, text="Добавить заказ", command=self.add_order).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Редактировать", command=self.edit_order).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Удалить", command=self.delete_order).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Показать отчёт", command=self.show_report).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Управление клиентами", command=self.manage_customers).pack(side=tk.LEFT, padx=5)

        export_frame = ttk.Frame(btn_frame)
        export_frame.pack(side=tk.RIGHT, padx=5)
        ttk.Label(export_frame, text="Экспорт в:").pack(side=tk.LEFT)
        self.export_format = ttk.Combobox(export_frame, values=["JSON", "XML"], width=8, state="readonly")
        self.export_format.set("JSON")
        self.export_format.pack(side=tk.LEFT, padx=5)
        ttk.Button(export_frame, text="Экспорт", command=self.export_orders).pack(side=tk.LEFT)

        columns = ("ID", "Клиент", "Дата", "Статус", "Сумма")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=20)
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        scrollbar = ttk.Scrollbar(self.root, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scrollbar.set)

    def refresh_orders_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        status = self.status_filter.get()
        if status == "все":
            status = None

        orders = self.db.get_all_orders(
            status=status,
            start_date=self.date_from.get() or None,
            end_date=self.date_to.get() or None
        )

        for order in orders:
            self.tree.insert("", tk.END, values=(
                order['id'], order['customer_name'], order['order_date'],
                order['status'], f"{order['total']:.2f} руб."
            ))

    def add_order(self):
        OrderDialog(self.root, self.db, self.refresh_orders_list)

    def edit_order(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите заказ для редактирования")
            return
        order_id = self.tree.item(selected[0])['values'][0]
        OrderDialog(self.root, self.db, self.refresh_orders_list, order_id)

    def delete_order(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите заказ для удаления")
            return
        if messagebox.askyesno("Подтверждение", "Удалить выбранный заказ?"):
            order_id = self.tree.item(selected[0])['values'][0]
            self.db.delete_order(order_id)
            self.refresh_orders_list()
            messagebox.showinfo("Успех", "Заказ удалён")

    def show_report(self):
        ReportWindow(self.root, self.db)

    def manage_customers(self):
        CustomerManager(self.root, self.db, self.refresh_orders_list)

    def export_orders(self):
        orders = self.db.get_all_orders()
        if not orders:
            messagebox.showwarning("Предупреждение", "Нет заказов для экспорта")
            return
        fmt = self.export_format.get().lower()
        filename = f"orders_export.{fmt}"
        if fmt == "json":
            DataExport.export_to_json(orders, filename)
        else:
            DataExport.export_to_xml(orders, filename)
        messagebox.showinfo("Успех", f"Экспорт завершён: {filename}")


class CustomerManager:
    def __init__(self, parent, db, refresh_callback):
        self.db = db
        self.refresh_callback = refresh_callback
        self.window = Toplevel(parent)
        self.window.title("Управление клиентами")
        self.window.geometry("600x400")
        self.create_widgets()
        self.refresh_list()

    def create_widgets(self):
        columns = ("ID", "Имя", "Телефон", "Адрес")
        self.tree = ttk.Treeview(self.window, columns=columns, show="headings", height=15)
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=130)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        btn_frame = ttk.Frame(self.window)
        btn_frame.pack(fill=tk.X, padx=10, pady=5)
        ttk.Button(btn_frame, text="Добавить", command=self.add_customer).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Редактировать", command=self.edit_customer).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Удалить", command=self.delete_customer).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Закрыть", command=self.window.destroy).pack(side=tk.RIGHT, padx=5)

    def refresh_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for cust in self.db.get_all_customers():
            self.tree.insert("", tk.END, values=(cust['id'], cust['name'], cust['phone'], cust['address']))

    def add_customer(self):
        CustomerDialog(self.window, self.db, self.refresh_list)

    def edit_customer(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите клиента")
            return
        customer_id = self.tree.item(selected[0])['values'][0]
        CustomerDialog(self.window, self.db, self.refresh_list, customer_id)

    def delete_customer(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите клиента")
            return
        customer_id = self.tree.item(selected[0])['values'][0]
        if messagebox.askyesno("Подтверждение", "Удалить клиента?"):
            if self.db.delete_customer(customer_id):
                messagebox.showinfo("Успех", "Клиент удалён")
                self.refresh_list()
                self.refresh_callback()
            else:
                messagebox.showerror("Ошибка", "Нельзя удалить клиента с заказами")


class CustomerDialog:
    def __init__(self, parent, db, refresh_callback, customer_id=None):
        self.db = db
        self.refresh_callback = refresh_callback
        self.customer_id = customer_id
        self.window = Toplevel(parent)
        self.window.title("Редактирование клиента" if customer_id else "Новый клиент")
        self.window.geometry("400x300")
        self.create_widgets()
        if customer_id:
            self.load_customer()

    def create_widgets(self):
        row = 0
        ttk.Label(self.window, text="Имя:").grid(row=row, column=0, padx=10, pady=5, sticky=tk.W)
        self.name_entry = ttk.Entry(self.window, width=40)
        self.name_entry.grid(row=row, column=1, padx=10, pady=5)
        row += 1

        ttk.Label(self.window, text="Телефон:").grid(row=row, column=0, padx=10, pady=5, sticky=tk.W)
        self.phone_entry = ttk.Entry(self.window, width=40)
        self.phone_entry.grid(row=row, column=1, padx=10, pady=5)
        row += 1

        ttk.Label(self.window, text="Адрес:").grid(row=row, column=0, padx=10, pady=5, sticky=tk.W)
        self.address_entry = ttk.Entry(self.window, width=40)
        self.address_entry.grid(row=row, column=1, padx=10, pady=5)
        row += 1

        btn_frame = ttk.Frame(self.window)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=20)
        ttk.Button(btn_frame, text="Сохранить", command=self.save).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Отмена", command=self.window.destroy).pack(side=tk.LEFT, padx=5)

    def load_customer(self):
        customer = self.db.get_customer(self.customer_id)
        if customer:
            self.name_entry.insert(0, customer['name'])
            self.phone_entry.insert(0, customer['phone'])
            self.address_entry.insert(0, customer['address'])

    def save(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror("Ошибка", "Введите имя")
            return
        if self.customer_id:
            self.db.update_customer(self.customer_id, name, self.phone_entry.get(), self.address_entry.get())
        else:
            self.db.create_customer(name, self.phone_entry.get(), self.address_entry.get())
        self.refresh_callback()
        self.window.destroy()
        messagebox.showinfo("Успех", "Клиент сохранён")


class OrderDialog:
    def __init__(self, parent, db, refresh_callback, order_id=None):
        self.db = db
        self.refresh_callback = refresh_callback
        self.order_id = order_id
        self.items_data = []
        self.window = Toplevel(parent)
        self.window.title("Редактирование заказа" if order_id else "Новый заказ")
        self.window.geometry("650x550")
        self.create_widgets()
        if order_id:
            self.load_order()

    def create_widgets(self):
        row = 0
        
        # Клиент
        ttk.Label(self.window, text="Клиент:").grid(row=row, column=0, padx=10, pady=5, sticky=tk.W)
        self.customer_combo = ttk.Combobox(self.window, width=40, state="readonly")
        self.customer_combo.grid(row=row, column=1, padx=10, pady=5, columnspan=2)
        row += 1
        
        # Загрузка клиентов
        customers = self.db.get_all_customers()
        customer_names = [c['name'] for c in customers]
        self.customer_combo['values'] = customer_names
        
        # Дата
        ttk.Label(self.window, text="Дата заказа:").grid(row=row, column=0, padx=10, pady=5, sticky=tk.W)
        self.date_entry = ttk.Entry(self.window, width=15)
        self.date_entry.insert(0, date.today().isoformat())
        self.date_entry.grid(row=row, column=1, padx=10, pady=5, sticky=tk.W)
        row += 1
        
        # Статус
        ttk.Label(self.window, text="Статус:").grid(row=row, column=0, padx=10, pady=5, sticky=tk.W)
        self.status_combo = ttk.Combobox(self.window, values=["новый", "в доставке", "выполнен", "отменён"], width=15, state="readonly")
        self.status_combo.set("новый")
        self.status_combo.grid(row=row, column=1, padx=10, pady=5, sticky=tk.W)
        row += 1
        
        # Товары
        ttk.Label(self.window, text="Товары:").grid(row=row, column=0, padx=10, pady=5, sticky=tk.NW)
        
        items_frame = ttk.Frame(self.window)
        items_frame.grid(row=row, column=1, columnspan=2, padx=10, pady=5, sticky=tk.W)
        
        self.items_listbox = tk.Listbox(items_frame, width=50, height=8)
        self.items_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        items_buttons = ttk.Frame(items_frame)
        items_buttons.pack(side=tk.RIGHT, padx=5)
        ttk.Button(items_buttons, text="Добавить", command=self.add_item).pack(pady=2)
        ttk.Button(items_buttons, text="Удалить", command=self.remove_item).pack(pady=2)
        row += 1
        
        # Итого
        self.total_label = ttk.Label(self.window, text="Итого: 0.00 руб.", font=('Arial', 10, 'bold'))
        self.total_label.grid(row=row, column=1, padx=10, pady=10, sticky=tk.W)
        row += 1
        
        # Кнопки
        btn_frame = ttk.Frame(self.window)
        btn_frame.grid(row=row, column=0, columnspan=3, pady=20)
        ttk.Button(btn_frame, text="Сохранить", command=self.save).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Отмена", command=self.window.destroy).pack(side=tk.LEFT, padx=5)

    def load_order(self):
        order = self.db.get_order(self.order_id)
        if not order:
            return
            
        # Загрузка клиента
        customer = self.db.get_customer(order['customer_id'])
        if customer:
            self.customer_combo.set(customer['name'])
        
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, order['order_date'])
        self.status_combo.set(order['status'])
        
        # Загрузка товаров
        for item in order.get('items', []):
            self.items_data.append(item)
            self.items_listbox.insert(tk.END, f"{item['product_name']} x{item['quantity']} = {item['price']*item['quantity']:.2f} руб.")
        
        self.update_total()

    def add_item(self):
        dialog = Toplevel(self.window)
        dialog.title("Добавить товар")
        dialog.geometry("400x250")
        dialog.transient(self.window)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Товар:").grid(row=0, column=0, padx=10, pady=5)
        name_entry = ttk.Entry(dialog, width=30)
        name_entry.grid(row=0, column=1, padx=10, pady=5)
        
        ttk.Label(dialog, text="Кол-во:").grid(row=1, column=0, padx=10, pady=5)
        quantity_entry = ttk.Entry(dialog, width=10)
        quantity_entry.grid(row=1, column=1, padx=10, pady=5, sticky=tk.W)
        
        ttk.Label(dialog, text="Цена:").grid(row=2, column=0, padx=10, pady=5)
        price_entry = ttk.Entry(dialog, width=10)
        price_entry.grid(row=2, column=1, padx=10, pady=5, sticky=tk.W)
        
        def save_item():
            name = name_entry.get().strip()
            if not name:
                messagebox.showerror("Ошибка", "Введите название товара")
                return
            try:
                quantity = int(quantity_entry.get())
                if quantity <= 0:
                    raise ValueError
                price = float(price_entry.get())
                if price <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Ошибка", "Кол-во и цена должны быть положительными числами")
                return
            
            item = {"product_name": name, "quantity": quantity, "price": price}
            self.items_data.append(item)
            self.items_listbox.insert(tk.END, f"{name} x{quantity} = {price*quantity:.2f} руб.")
            self.update_total()
            dialog.destroy()
        
        ttk.Button(dialog, text="Сохранить", command=save_item).grid(row=3, column=0, pady=20)
        ttk.Button(dialog, text="Отмена", command=dialog.destroy).grid(row=3, column=1, pady=20)

    def remove_item(self):
        selection = self.items_listbox.curselection()
        if selection:
            index = selection[0]
            self.items_listbox.delete(index)
            del self.items_data[index]
            self.update_total()

    def update_total(self):
        total = sum(item['quantity'] * item['price'] for item in self.items_data)
        self.total_label.config(text=f"Итого: {total:.2f} руб.")

    def save(self):
        customer_name = self.customer_combo.get()
        if not customer_name:
            messagebox.showerror("Ошибка", "Выберите клиента")
            return
        
        customers = self.db.get_all_customers()
        customer_id = None
        for c in customers:
            if c['name'] == customer_name:
                customer_id = c['id']
                break
        
        if not customer_id:
            messagebox.showerror("Ошибка", "Клиент не найден")
            return
        
        order_date = self.date_entry.get().strip()
        if not order_date:
            messagebox.showerror("Ошибка", "Введите дату")
            return
        
        status = self.status_combo.get()
        if not self.items_data:
            messagebox.showerror("Ошибка", "Добавьте хотя бы один товар")
            return
        
        try:
            if self.order_id:
                self.db.update_order(self.order_id, customer_id, order_date, status, self.items_data)
            else:
                self.db.create_order(customer_id, order_date, status, self.items_data)
            
            self.refresh_callback()
            self.window.destroy()
            messagebox.showinfo("Успех", "Заказ сохранён")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить заказ: {e}")


class ReportWindow:
    def __init__(self, parent, db):
        self.db = db
        self.window = Toplevel(parent)
        self.window.title("Отчёт по заказам")
        self.window.geometry("500x450")
        self.window.transient(parent)
        self.window.grab_set()
        self.create_widgets()
        self.load_report()

    def create_widgets(self):
        # Статусы
        ttk.Label(self.window, text="Заказы по статусам:", font=('Arial', 12, 'bold')).pack(pady=(10,5))
        self.status_text = tk.Text(self.window, height=6, width=50)
        self.status_text.pack(pady=5)
        
        # Топ клиенты
        ttk.Label(self.window, text="Топ-3 клиента по сумме заказов:", font=('Arial', 12, 'bold')).pack(pady=(10,5))
        self.top_text = tk.Text(self.window, height=5, width=50)
        self.top_text.pack(pady=5)
        
        # Выручка
        ttk.Label(self.window, text="Выручка за период:", font=('Arial', 12, 'bold')).pack(pady=(10,5))
        period_frame = ttk.Frame(self.window)
        period_frame.pack()
        
        self.period_var = tk.StringVar(value="day")
        ttk.Radiobutton(period_frame, text="День", variable=self.period_var, value="day", command=self.load_report).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(period_frame, text="Неделя", variable=self.period_var, value="week", command=self.load_report).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(period_frame, text="Месяц", variable=self.period_var, value="month", command=self.load_report).pack(side=tk.LEFT, padx=5)
        
        self.revenue_label = ttk.Label(self.window, text="", font=('Arial', 11))
        self.revenue_label.pack(pady=10)
        
        ttk.Button(self.window, text="Закрыть", command=self.window.destroy).pack(pady=20)

    def load_report(self):
        # Очистка
        self.status_text.delete(1.0, tk.END)
        self.top_text.delete(1.0, tk.END)
        
        # Статусы
        stats = self.db.get_orders_by_status_count()
        if stats:
            for status, count in stats.items():
                self.status_text.insert(tk.END, f"  {status}: {count}\n")
        else:
            self.status_text.insert(tk.END, "  Нет заказов\n")
        
        # Топ клиенты
        top = self.db.get_top_customers(3)
        if top:
            for i, cust in enumerate(top, 1):
                self.top_text.insert(tk.END, f"  {i}. {cust['name']}: {cust['total_spent']:.2f} руб.\n")
        else:
            self.top_text.insert(tk.END, "  Нет данных\n")
        
        # Выручка
        revenue = self.db.get_revenue(self.period_var.get())
        period_names = {"day": "день", "week": "неделю", "month": "месяц"}
        self.revenue_label.config(text=f"Выручка за {period_names[self.period_var.get()]}: {revenue:.2f} руб.")


if __name__ == "__main__":
    root = tk.Tk()
    app = DeliveryApp(root)
    root.mainloop()