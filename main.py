import tkinter as tk
from gui import FinanceApp
from models import Operation


if __name__ == "__main__":
    root = tk.Tk()
    app = FinanceApp(root)
    root.mainloop()

