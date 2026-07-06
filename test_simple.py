import tkinter as tk
from tkinter import ttk, scrolledtext

root = tk.Tk()
root.title("Test")
entry = ttk.Entry(root)
entry.pack()
out = scrolledtext.ScrolledText(root)
out.pack()

def ask():
    t = entry.get()
    if t:
        out.insert(tk.END, t + "\n")
        entry.delete(0, tk.END)

ttk.Button(root, text="OK", command=ask).pack()
root.mainloop()
