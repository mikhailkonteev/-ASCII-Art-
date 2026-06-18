"""Simple Tkinter viewer for generated ASCII-art files."""

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox


def load_text_file(path):
    """Read a UTF-8 text file for display in the viewer."""
    return Path(path).read_text(encoding="utf-8")


def show_ascii_viewer(path=None):
    """Open a graphical viewer for an ASCII-art text file."""
    root = tk.Tk()
    root.title("ASCII Art Viewer")
    root.geometry("900x650")

    toolbar = tk.Frame(root)
    toolbar.pack(fill=tk.X, padx=8, pady=8)

    font_size = tk.IntVar(value=8)
    text = tk.Text(
        root,
        wrap=tk.NONE,
        font=("Consolas", font_size.get()),
        bg="#111111",
        fg="#f2f2f2",
    )
    text.pack(fill=tk.BOTH, expand=True)

    y_scroll = tk.Scrollbar(text, orient=tk.VERTICAL, command=text.yview)
    x_scroll = tk.Scrollbar(root, orient=tk.HORIZONTAL, command=text.xview)
    text.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)
    y_scroll.pack(side=tk.RIGHT, fill=tk.Y)
    x_scroll.pack(fill=tk.X)

    current_file = {"path": None}

    def set_content(file_path):
        try:
            content = load_text_file(file_path)
        except OSError as error:
            messagebox.showerror("Open failed", str(error))
            return

        current_file["path"] = Path(file_path)
        root.title(f"ASCII Art Viewer - {current_file['path'].name}")
        text.configure(state=tk.NORMAL)
        text.delete("1.0", tk.END)
        text.insert(tk.END, content)
        text.configure(state=tk.DISABLED)

    def choose_file():
        file_path = filedialog.askopenfilename(
            title="Open ASCII art",
            filetypes=(
                ("Text files", "*.txt *.asc *.ans"),
                ("All files", "*.*"),
            ),
        )
        if file_path:
            set_content(file_path)

    def change_font_size(delta):
        next_size = max(4, min(32, font_size.get() + delta))
        font_size.set(next_size)
        text.configure(font=("Consolas", next_size))

    tk.Button(toolbar, text="Open", command=choose_file).pack(side=tk.LEFT)
    tk.Button(
        toolbar,
        text="-",
        width=3,
        command=lambda: change_font_size(-1),
    ).pack(side=tk.LEFT, padx=(8, 0))
    tk.Button(
        toolbar,
        text="+",
        width=3,
        command=lambda: change_font_size(1),
    ).pack(side=tk.LEFT, padx=(4, 0))

    if path:
        set_content(path)
    else:
        choose_file()

    root.mainloop()
