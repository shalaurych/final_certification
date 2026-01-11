import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
from models import Operation
from storage import load_operations, save_operations
from utils import validate_date, validate_amount
from analysis import operations_to_df, plot_pie_by_category, plot_income_expense_over_time, plot_top_expenses

class FinanceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Планер учета расходов/доходов")
        self.root.configure(bg="#f0f0f0")  # Установка цвета фона
        self.operations = load_operations()

        # --- Ввод операции ---

        self.type_var = tk.StringVar(value="expense")
        tk.Radiobutton(root, text="Расход", variable=self.type_var, value="expense", bg="#f0f0f0").grid(row=0, column=0)
        tk.Radiobutton(root, text="Доход", variable=self.type_var, value="income", bg="#f0f0f0").grid(row=0, column=1)


        tk.Label(root, text="Сумма операции",bg="#f0f0f0").grid(row=1, column=0, padx=5, pady=5)
        self.amount_entry = tk.Entry(root)
        self.amount_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(root, text="Категория расхода/дохода", bg="#f0f0f0").grid(row=2, column=0, padx=5, pady=5)
        self.category_entry = tk.Entry(root)
        self.category_entry.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(root, text="Дата в формате (YYYY-MM-DD)", bg="#f0f0f0").grid(row=3, column=0, padx=5, pady=5)
        self.date_entry = tk.Entry(root)
        self.date_entry.grid(row=3, column=1, padx=5, pady=5)

        tk.Label(root, text="Комментарий", bg="#f0f0f0").grid(row=4, column=0, padx=5, pady=5)
        self.comment_entry = tk.Entry(root)
        self.comment_entry.grid(row=4, column=1, padx=5, pady=5)

        tk.Button(root, text="Добавить операцию", command=self.add_operation, bg="#80AA81", fg="white").grid(row=5, column=0, columnspan=2, pady=5)
        tk.Button(root, text="Анализ", command=self.analyze, bg="#89C1EE", fg="white").grid(row=6, column=0, columnspan=2, pady=5)

        # Кнопки для удаления
        #self.edit_button = tk.Button(root, text="Редактировать", command=self.edit_operation, bg="#FFC107", fg="white")
        #self.edit_button.grid(row=7, column=0, columnspan=2, pady=5)

        self.delete_button = tk.Button(root, text="Удалить операцию", command=self.delete_operation, bg="#EE8179", fg="white")
        self.delete_button.grid(row=7, column=0, columnspan=2, pady=5)
        
        # Кнопка для расчета итогового баланса
        self.balance_button = tk.Button(root, text="Итоговый баланс", command=self.calculate_balance, bg="#3E99E4", fg="white")
        self.balance_button.grid(row=8, column=0, columnspan=2, pady=5)
        
        # --- Таблица для операций ---
        columns = ("date", "type", "category", "amount", "comment")
        self.tree = ttk.Treeview(root, columns=columns, show="headings", height=15)
        self.tree.grid(row=0, column=2, rowspan=9, padx=10, pady=5)

        # Заголовки таблицы
        self.tree.heading("date", text="Дата")
        self.tree.heading("type", text="Тип")
        self.tree.heading("category", text="Категория")
        self.tree.heading("amount", text="Сумма")
        self.tree.heading("comment", text="Комментарий")

        # Размер колонок
        self.tree.column("date", width=90, anchor="center")
        self.tree.column("type", width=70, anchor="center")
        self.tree.column("category", width=100)
        self.tree.column("amount", width=80, anchor="e")
        self.tree.column("comment", width=150)

        self.update_tree()

    def add_operation(self):
        amount = self.amount_entry.get()
        date = self.date_entry.get()

        if not validate_amount(amount):
            messagebox.showerror("Ошибка", "Некорректная сумма")
            return

        if not validate_date(date):
            messagebox.showerror("Ошибка", "Некорректная дата")
            return

        try:
            op = Operation(
                float(amount),
                self.category_entry.get(),
                date,
                self.comment_entry.get(),
                self.type_var.get()
            )
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))
            return

        self.operations.append(op)
        save_operations(self.operations)
        self.update_tree()
        messagebox.showinfo("Готово", "Операция добавлена")

    def update_tree(self):
        """Обновляет таблицу с текущими операциями"""
        for row in self.tree.get_children():
            self.tree.delete(row)
        for op in self.operations:
            self.tree.insert("", tk.END, values=(
                op.date.strftime("%Y-%m-%d"),
                op.op_type.upper(),
                op.category,
                f"{op.amount:.2f}",
                op.comment
            ))

    def analyze(self):
        df = operations_to_df(self.operations)
        
        # Круговая диаграмма расходов
        plot_pie_by_category(df, "expense")
        
        # Круговая диаграмма доходов
        plot_pie_by_category(df, "income")
        
        # Динамика доходов и расходов по времени
        plot_income_expense_over_time(df)  # Добавляем вызов для линейного графика

        # Топ 5 расходов
        plot_top_expenses(df)


    def edit_operation(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите операцию для редактирования")
            return
        
        item_values = self.tree.item(selected_item[0], "values")
        self.amount_entry.delete(0, tk.END)
        self.amount_entry.insert(0, item_values[3])
        self.category_entry.delete(0, tk.END)
        self.category_entry.insert(0, item_values[2])
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, item_values[0])
        self.comment_entry.delete(0, tk.END)
        self.comment_entry.insert(0, item_values[4])

        self.add_button.config(text="Сохранить изменения", command=lambda: self.save_edit(selected_item[0]))

    def save_edit(self, item_id):
        amount = self.amount_entry.get()
        date = self.date_entry.get()

        if not validate_amount(amount):
            messagebox.showerror("Ошибка", "Некорректная сумма")
            return

        if not validate_date(date):
            messagebox.showerror("Ошибка", "Некорректная дата")
            return

        try:
            op = Operation(
                float(amount),
                self.category_entry.get(),
                date,
                self.comment_entry.get(),
                self.type_var.get()
            )
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))
            return

        self.operations = [op if op.date.strftime("%Y-%m-%d") == self.tree.item(item_id, "values")[0] else op for op in self.operations]
        save_operations(self.operations)
        self.update_tree()
        self.add_button.config(text="Добавить операцию", command=self.add_operation)
        messagebox.showinfo("Готово", "Операция обновлена")

    def delete_operation(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Выберите операцию для удаления")
            return

        item_values = self.tree.item(selected_item[0], "values")
        self.operations = [op for op in self.operations if op.date.strftime("%Y-%m-%d") != item_values[0]]
        save_operations(self.operations)
        self.update_tree()
        messagebox.showinfo("Готово", "Операция удалена")       

    def calculate_balance(self):
        if not self.operations:
            messagebox.showinfo("Баланс", "Нет операций для расчета баланса")
            return

        balance = sum(op.amount if op.op_type == "income" else -op.amount for op in self.operations)
        balance_message = f"Итоговый баланс: {balance:.2f} руб."
        messagebox.showinfo("Баланс", balance_message)