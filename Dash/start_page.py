import tkinter as tk
from widgets import ProgressBar
import random
 
class StartPage(tk.Frame):
    def __init__(self, master, data):
        super().__init__(master, bg='white')  # Set background color to white
        self.data = data
 
        # Load icons
        self.icons = {
            'air': {
                'red': tk.PhotoImage(file="icons/air_red.png"),
                'yellow': tk.PhotoImage(file="icons/air_yellow.png"),
                'green': tk.PhotoImage(file="icons/air_green.png")
            },
            'prechg': {
                'red': tk.PhotoImage(file="icons/pre_red.png"),
                'yellow': tk.PhotoImage(file="icons/pre_yellow.png"),
                'green': tk.PhotoImage(file="icons/pre_green.png")
            },
            'sdc': {
                'red': tk.PhotoImage(file="icons/sdc_red.png"),
                'green': tk.PhotoImage(file="icons/sdc_green.png")
            }
        }
 
        # Create frames for layout
        top_frame = tk.Frame(self, bg='white')  # Set background color to white
        top_frame.pack(side=tk.TOP, pady=5)
 
        middle_frame = tk.Frame(self, bg='white')  # Set background color to white
        middle_frame.pack(side=tk.TOP, pady=5)
 
        bottom_frame = tk.Frame(self, bg='white')  # Set background color to white
        bottom_frame.pack(side=tk.TOP, pady=5)
 
        # Top frame icons
        self.air_icon = tk.Label(top_frame, image=self.icons['air']['red'], bg='white')  # Set background color to white
        self.air_icon.pack(side=tk.LEFT, padx=5)
 
        self.prechg_icon = tk.Label(top_frame, image=self.icons['prechg']['red'], bg='white')  # Set background color to white
        self.prechg_icon.pack(side=tk.LEFT, padx=5)
 
        self.sdc_icon = tk.Label(top_frame, image=self.icons['sdc']['red'], bg='white')  # Set background color to white
        self.sdc_icon.pack(side=tk.LEFT, padx=5)
 
        # Middle frame: SoC, Battery Temp
        self.soc_label = tk.Label(middle_frame, text=f"{self.data['socHV']}%", font=("Helvetica", 24), bg='white')  # Adjust font size and background color to white
        self.soc_label.pack(side=tk.LEFT, padx=10)
 
        self.battery_temp_label = tk.Label(middle_frame, text=f"{self.data['tempBatHV']}°C", font=("Helvetica", 24), bg='white')  # Adjust font size and background color to white
        self.battery_temp_label.pack(side=tk.LEFT, padx=10)
 
        # Bottom frame: Speed
        self.speed_label = tk.Label(bottom_frame, text=f"{self.data['viteza']}", font=("Helvetica", 48), bg='white')  # Adjust font size and background color to white
        self.speed_label.pack(side=tk.LEFT, padx=10)
 
        self.update_values()
 
    def update_values(self):
        # Mock data updates
        self.data['socHV'] = random.randint(50, 100)
        self.data['viteza'] = random.randint(0, 200)
        self.data['tempBatHV'] = random.randint(20, 40)
 
        self.soc_label.config(text=f"{self.data['socHV']}%")
        self.speed_label.config(text=f"{self.data['viteza']}")
        self.battery_temp_label.config(text=f"{self.data['tempBatHV']}°C")
 
        # Simulate icon color changes
        air_state = random.choice(['red', 'yellow', 'green'])
        self.air_icon.config(image=self.icons['air'][air_state])
 
        prechg_state = random.choice(['red', 'yellow', 'green'])
        self.prechg_icon.config(image=self.icons['prechg'][prechg_state])
 
        sdc_state = random.choice(['red', 'green'])
        self.sdc_icon.config(image=self.icons['sdc'][sdc_state])
 
        self.after(1000, self.update_values)