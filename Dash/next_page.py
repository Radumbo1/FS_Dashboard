import tkinter as tk

class NextPage(tk.Frame):
    def __init__(self, master, data):
        super().__init__(master)
        self.data = data
        self.text_widget = tk.Text(self)
        self.text_widget.pack(expand=True, fill='both')
        self.update_text()

    def update_text(self):
        self.text_widget.delete(1.0, tk.END)
        for key, value in self.data.items():
            self.text_widget.insert(tk.END, f"{key}: {value}\n")
        self.after(1000, self.update_text)
