import tkinter as tk

class ProgressBar:
    def __init__(self, master, width=300, height=20, fill_color='green', min=0, max=100, rising=True):
        self.master = master
        self.width = width
        self.height = height
        self.fill_color = fill_color
        self.min = min
        self.max = max
        self.rising = rising
        self.canvas = tk.Canvas(master, width=width, height=height)
        self.rect = self.canvas.create_rectangle(0, 0, 0, height, fill=fill_color)

    def pack(self, **kw):
        self.canvas.pack(**kw)

    def draw_gradient(self, value):
        self.canvas.delete(tk.ALL)
        color = self.get_color(value)
        value = (value - self.min) / (self.max - self.min) * self.width
        self.canvas.create_rectangle(0, 0, value, self.height, fill=color)

    def update(self, value):
        self.draw_gradient(value)

    def get_color(self, value):
        if not self.rising:
            value = self.max - value + self.min
        return self.fill_color
