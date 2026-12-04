import tkinter as tk
from gui.main_window import SudokuApp


def main():
    root = tk.Tk()
    app = SudokuApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()