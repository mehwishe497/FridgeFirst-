"""Desktop window for the FridgeFirst meal planner.

This file only collects input and shows results. It has no search logic.
Run it from the project folder with:  python -m src.gui
"""

import tkinter as tk
from tkinter import ttk


# Column headings of the comparison table
TABLE_COLUMNS = ("Algorithm", "Waste", "Nodes", "Time (ms)", "Max frontier")


class FridgeFirstApp:
    """The main FridgeFirst window."""

    def __init__(self, root):
        self.root = root
        self.root.title("FridgeFirst")
        self.root.geometry("1000x600")   # starting width x height in pixels
        self.root.minsize(800, 500)      # smallest size the user can shrink it to

        # Row 1 (fridge and results) takes any extra height.
        # The result column is wider than the fridge column (3 parts to 2).
        self.root.rowconfigure(1, weight=1)
        self.root.columnconfigure(0, weight=2, uniform="main")
        self.root.columnconfigure(1, weight=3, uniform="main")

        self.build_top_bar()
        self.build_fridge_section()
        self.build_result_section()
        self.build_bottom_section()

    def build_top_bar(self):
        """Top row: app name now, meals box and test case list in phase 2."""
        self.top_frame = ttk.Frame(self.root, padding=10)
        self.top_frame.grid(row=0, column=0, columnspan=2, sticky="ew")

        title = ttk.Label(self.top_frame, text="FridgeFirst", font=("Segoe UI", 16, "bold"))
        title.pack(side="left")

    def build_fridge_section(self):
        """Left side: the ingredient list goes here in phase 2."""
        self.fridge_frame = ttk.LabelFrame(self.root, text="Fridge", padding=10)
        self.fridge_frame.grid(row=1, column=0, sticky="nsew", padx=(10, 5))

    def build_result_section(self):
        """Right side: one text area that will show a block per algorithm."""
        self.result_frame = ttk.LabelFrame(self.root, text="Result", padding=10)
        self.result_frame.grid(row=1, column=1, sticky="nsew", padx=(5, 10))

        scrollbar = ttk.Scrollbar(self.result_frame)
        scrollbar.pack(side="right", fill="y")

        # state="disabled" means the user can read the text but not type in it
        self.result_text = tk.Text(self.result_frame, wrap="word", width=1, height=1,
                                   state="disabled", yscrollcommand=scrollbar.set)
        self.result_text.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.result_text.yview)

    def build_bottom_section(self):
        """Bottom row: space for ticks and buttons, then the comparison table."""
        self.bottom_frame = ttk.LabelFrame(self.root, text="Compare algorithms", padding=10)
        self.bottom_frame.grid(row=2, column=0, columnspan=2, sticky="ew", padx=10, pady=10)

        # The algorithm ticks, Run and Clear go in this frame in phase 2
        self.control_frame = ttk.Frame(self.bottom_frame)
        self.control_frame.pack(fill="x")

        # height=3 gives one row each for DFS, UCS and A*
        self.table = ttk.Treeview(self.bottom_frame, columns=TABLE_COLUMNS,
                                  show="headings", height=3)
        for name in TABLE_COLUMNS:
            self.table.heading(name, text=name)
            self.table.column(name, width=120, anchor="center")
        self.table.pack(fill="x")


def main():
    """Create the window and keep it open until the user closes it."""
    root = tk.Tk()
    FridgeFirstApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
