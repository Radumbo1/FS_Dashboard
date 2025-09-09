import tkinter as tk
from start_page import StartPage
from next_page import NextPage


class SampleApp(tk.Tk):
    def __init__(self, data):
        super().__init__()
        self.data = data
        self._frame = None
        self.aux = tk.IntVar()
        self.aux.trace('w', self.change_screen)
        self.switch_frame(StartPage)
        self.geometry("800x480")  # Adjusted window size to fit new layout

        # Simulate button input for screen change
        self.button = tk.Button(self, text="Switch Screen", command=self.on_button_press)
        self.button.pack()

    def on_button_press(self):
        self.aux.set((self.aux.get() + 1) % 2)

    def switch_frame(self, frame_class):
        new_frame = frame_class(self, self.data)
        if self._frame is not None:
            self._frame.destroy()
        self._frame = new_frame
        self._frame.pack()

    def change_screen(self, *args):
        if self.aux.get() == 0:
            self.switch_frame(StartPage)
        else:
            self.switch_frame(NextPage)
