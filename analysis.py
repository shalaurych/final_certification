import pandas as pd
import matplotlib.pyplot as plt

def operations_to_df(operations: list) -> pd.DataFrame:
    """Преобразование операций в DataFrame"""
    df = pd.DataFrame([op.to_dict() for op in operations])
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
    return df

def group_by_category(df: pd.DataFrame, op_type: str) -> pd.Series:
    """Группировка по категории для заданного типа операций"""
    filtered = df[df["op_type"] == op_type]
    return filtered.groupby("category")["amount"].sum()

def plot_pie_by_category(df: pd.DataFrame, op_type: str):
    """Диаграмма расходов или доходов"""
    data = group_by_category(df, op_type)
    if data.empty:
        print(f"Нет данных для {op_type}")
        return
    
    colors = ['#FF9999', '#66B3FF', '#99FF99', '#FFCC99', '#FFD700']  # Цвета для различных категорий
    data.plot(kind="pie", autopct="%1.1f%%", figsize=(6,6), title=f"{op_type.capitalize()} по категориям", colors=colors)
    plt.ylabel("")
    plt.show()

def plot_income_expense_over_time(df: pd.DataFrame):
    """Линейный график доходов и расходов по датам"""
    if df.empty:
        print("Нет данных для графика")
        return

    df_grouped = df.groupby([df["date"].dt.to_period("M"), "op_type"])["amount"].sum().unstack(fill_value=0)
    df_grouped.plot(figsize=(10, 6), marker="o")
    plt.title("Динамика доходов и расходов по месяцам")
    plt.xlabel("Месяц")
    plt.ylabel("Сумма")
    plt.grid(True)
    plt.xticks(rotation=45)
    plt.legend(title="Тип операции")
    plt.tight_layout()
    plt.show()

def plot_top_expenses(df: pd.DataFrame, top_n=5):
    """Столбчатая диаграмма для самых больших расходов"""
    expenses = df[df['op_type'] == 'expense']
    top_expenses = expenses.groupby('category')['amount'].sum().nlargest(top_n)
    top_expenses.plot(kind='bar', figsize=(10, 6), color='red')
    plt.title(f"Топ {top_n} расходов по категориям")
    plt.xlabel("Категория")
    plt.ylabel("Сумма")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()


#def analyze_financial_habits(self):
#    df = operations_to_df(self.operations)
#    df['month'] = df['date'].dt.to_period('M')
#    expense_summary = df.groupby(['month', 'category'])['amount'].sum().unstack(fill_value=0)
    
#   expense_summary.plot(kind='bar', stacked=True, title='Расходы по категориям за месяцы')
#    plt.xlabel('Месяц')
#    plt.ylabel('Сумма')
#    plt.show()