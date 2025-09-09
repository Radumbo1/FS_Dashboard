import tkinter as tk
from tkinter import simpledialog
import time
import can
import subprocess
import threading
import RPi.GPIO as GPIO
import random


def instantRunThread(function_name):
    thread = threading.Thread(target=function_name)
    thread.start()
    thread.join(0.001)
    return thread


class CANread:
    """ Continuously read MCP values to array (can_buffer) for quick and easy access """
    can_buffer = {}
    can_bus = 0
    readThread = 0
    channel = 'can0'
    last_message = ''

    def __init__(self, channel='can0', interface='socketcan', baud=125000):
        print("Init CAN " + channel)
        ip_status_can = subprocess.check_output(['ip', 'addr'], text=True)
        if ip_status_can.find(
                channel + ': <NOARP,UP,LOWER_UP,ECHO> mtu 16 qdisc pfifo_fast state UP') == -1:
            try:
                subprocess.call(['sudo', 'ip', 'link', 'set', channel, 'up', 'type', 'can', 'bitrate', int(baud)])
            except:
                time.sleep(5)
                ip_status_can = subprocess.check_output(['ip', 'addr'], text=True)
                if ip_status_can.find(
                        channel + ': <NOARP,UP,LOWER_UP,ECHO> mtu 16 qdisc pfifo_fast state UP') == -1:
                    try:
                        subprocess.call(['sudo', 'ip', 'link', 'set', channel, 'up', 'type', 'can', 'bitrate', int(baud)])
                    except:
                        pass
        self.can_bus = can.Bus(bustype=interface, channel=channel, bitrate=baud)
        self.readThread = instantRunThread(self.Read_CAN)
        self.channel = channel

    def Read_CAN(self):
        global data
        while True:
            for msg in self.can_bus:
                hexdata = msg.data.hex()
                self.can_buffer[hex(msg.arbitration_id).replace('0x', '')] = {'timestamp': msg.timestamp,
                                                                              'data': [hexdata[i:i + 2] for i in
                                                                                       range(0, len(hexdata), 2)],
                                                                              'msg': msg.data,
                                                                              'aid': msg.arbitration_id}
                self.last_message = msg.timestamp
                if hex(msg.arbitration_id) == '0x100':
                    data['Acceleration1'] = str(msg.data[0])
                    data['SoCHV'] = str(msg.data[2])
                    data['SoCLv'] = str(msg.data[3])
                    data['Temperature1'] = str(msg.data[4])
                    data['Temperature2'] = str(msg.data[5])
                    data['Temperature3'] = str(msg.data[6])
                    data['Temperature4'] = str(msg.data[7])
                elif hex(msg.arbitration_id) == '0x101':
                    data['Flow1'] = str(msg.data[0])
                    data['Flow2'] = str(msg.data[1])
                    data['Steer'] = str(msg.data[2])
                    data['Break'] = str(msg.data[3])
                    data['Curent'] = str(msg.data[4])
                    data['R2D'] = 1 if msg.data[5] & 1 << 7 else 0  # bit 1
                    data['Fan1'] = 1 if msg.data[5] & 1 << 6 else 0
                    data['Fan2'] = 1 if msg.data[5] & 1 << 5 else 0
                    data['Pompa1'] = 1 if msg.data[5] & 1 << 4 else 0
                    data['Pompa2'] = 1 if msg.data[5] & 1 << 3 else 0
                    data['AIR+'] = 1 if msg.data[5] & 1 << 2 else 0
                    data['AIR-'] = 1 if msg.data[5] & 1 << 1 else 0
                    data['PreChg'] =  1 if msg.data[5] & 1 << 0 else 0  # bit 8
                    data['Pompa1Pvm'] = str(msg.data[6])
                    data['Pompa2Pvm'] = str(msg.data[7])

            time.sleep(0.005)

    def canSend(self, can_id, can_data):
        message = can.Message()
        message.arbitration_id = can_id
        message.data = can_data
        self.can_bus.send(msg=message)


class SampleApp(tk.Tk):
    def __init__(self):
        tk.Tk.__init__(self)
        self._frame = None
        self.aux = tk.IntVar()
        self.aux.trace('w', self.change_screen)  # Monitor changes in the variable aux
        self.frames = [StartPage]  # List to hold all pages
        self.current_page_index = 0  # Current index in the list of pages
        self.switch_frame(StartPage)
        self.attributes('-fullscreen', True)  # Start in fullscreen mode
        self.bind("<Escape>", self.exit_fullscreen)  # Exit fullscreen on pressing Escape
        self.input_thread = threading.Thread(target=self.read_input)
        self.input_thread.daemon = True
        self.input_thread.start()

    def switch_frame(self, frame_class):
        new_frame = frame_class(self)
        if self._frame is not None:
            self._frame.destroy()
        self._frame = new_frame
        self._frame.pack(fill="both", expand=True)

    def change_screen(self, *args):
        ''' Add more aux states, classes, and elif(s) to add and switch to more screens '''
        if self.aux.get() == 0:
            self.switch_frame(StartPage)
        else:
            self.current_page_index = (self.current_page_index + 1) % len(self.frames)
            self.switch_frame(self.frames[self.current_page_index])
            if self.current_page_index == 0:
                self.aux.set(0)

    def read_input(self):
        ''' Loop reads the button state (BOARD 10) and changes the aux variable based on the count value
         aux variable changes the screen '''
        previous_value = -1
        count = 0
        while True:
            try:
                value = GPIO.input(10)
                if value != previous_value:
                    if previous_value == 0 and value == 1:
                        count += 1
                        if count % len(self.frames) == 0:
                            self.safe_set_aux(0)
                        else:
                            self.safe_set_aux(1)
                previous_value = value
                time.sleep(0.1)
            except ValueError:
                print("Invalid input. Please enter an integer.")

    def safe_set_aux(self, value):
        self.after(0, self.aux.set, value)

    def exit_fullscreen(self, event=None):
        self.attributes('-fullscreen', False)


class StartPage(tk.Frame):
    def __init__(self, master):
        tk.Frame.__init__(self, master, bg='white')
        global data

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
            },
            'r2d': {
                'red': tk.PhotoImage(file="icons/r2d_red.png"),
                'green': tk.PhotoImage(file="icons/r2d_green.png")
            }
        }

        # Create frames for layout
        top_frame = tk.Frame(self, bg='white')
        top_frame.pack(side=tk.TOP, pady=10, fill=tk.X)

        middle_frame = tk.Frame(self, bg='white')
        middle_frame.pack(side=tk.TOP, pady=20, fill=tk.BOTH, expand=True)

        bottom_frame = tk.Frame(self, bg='white')
        bottom_frame.pack(side=tk.BOTTOM, pady=10, fill=tk.X)

        # Top frame icons
        self.air_icon = tk.Label(top_frame, image=self.icons['air']['red'], bg='white')
        self.air_icon.pack(side=tk.LEFT, padx=10)

        self.prechg_icon = tk.Label(top_frame, image=self.icons['prechg']['red'], bg='white')
        self.prechg_icon.pack(side=tk.LEFT, padx=10, expand=True)

        self.sdc_icon = tk.Label(top_frame, image=self.icons['sdc']['red'], bg='white')
        self.sdc_icon.pack(side=tk.RIGHT, padx=10)

        # Middle frame: Speed
        self.speed_label = tk.Label(middle_frame, text="Waiting for Data", font=("Helvetica", 100), bg='white')
        self.speed_label.pack(expand=True)

        # Bottom frame: SoC and Battery Temp
        self.soc_label_frame = tk.Frame(bottom_frame, bg='white')
        self.soc_label_frame.pack(side=tk.LEFT, padx=20, expand=True)
        self.soc_text_label = tk.Label(self.soc_label_frame, text="SoC", font=("Helvetica", 20), bg='white')
        self.soc_text_label.pack(side=tk.TOP)
        self.soc_label = tk.Label(self.soc_label_frame, text="0%", font=("Helvetica", 50), bg='white')
        self.soc_label.pack(side=tk.BOTTOM)

        self.battery_temp_label_frame = tk.Frame(bottom_frame, bg='white')
        self.battery_temp_label_frame.pack(side=tk.RIGHT, padx=20, expand=True)
        self.battery_temp_text_label = tk.Label(self.battery_temp_label_frame, text="Battery Temp", font=("Helvetica", 20), bg='white')
        self.battery_temp_text_label.pack(side=tk.TOP)
        self.battery_temp_label = tk.Label(self.battery_temp_label_frame, text="0°C", font=("Helvetica", 50), bg='white')
        self.battery_temp_label.pack(side=tk.BOTTOM)

        self.update_values()

    def update_values(self):
        global data
        soc_hv = int(data['SoCHV'])
        soc_lv = int(data['SoCLv'])
        soc = min(soc_hv, soc_lv)
        self.soc_label.config(text=f"{soc}%")

        battery_temp = max(
            int(data['Temperature1']),
            int(data['Temperature2']),
            int(data['Temperature3']),
            int(data['Temperature4'])
        )
        self.battery_temp_label.config(text=f"{battery_temp}°C")

        if data['AIR+'] == 1 and data['AIR-'] == 1:
            self.air_icon.config(image=self.icons['air']['green'])
        elif data['AIR+'] == 1 or data['AIR-'] == 1:
            self.air_icon.config(image=self.icons['air']['yellow'])
        else:
            self.air_icon.config(image=self.icons['air']['red'])

        if data['PreChg'] == 1:
            self.prechg_icon.config(image=self.icons['prechg']['yellow'])
        elif data['PreChg'] == 2:
            self.prechg_icon.config(image=self.icons['prechg']['green'])
        else:
            self.prechg_icon.config(image=self.icons['prechg']['red'])

        self.sdc_icon.config(image=self.icons['sdc']['green'] if data['AIR+'] == 1 and data['AIR-'] == 1 else self.icons['sdc']['red'])
        self.speed_label.config(text=f"{int(data['Acceleration1'])} km/h")
        self.after(500, self.update_values)


class PageTemplate(tk.Frame):
    def __init__(self, master, title, data_key):
        tk.Frame.__init__(self, master, bg='white')
        self.title = title
        self.data_key = data_key
        self.label = tk.Label(self, text=self.title, font=("Helvetica", 100), bg='white')
        self.label.pack(expand=True)
        self.update_values()

    def update_values(self):
        global data
        self.label.config(text=f"{self.title}: {data.get(self.data_key, 'N/A')}")
        self.after(500, self.update_values)


def create_dynamic_page_class(title, data_key):
    """Dynamically create a page class with a specific title and data key"""
    return type(title + "Page", (PageTemplate,), {"__init__": lambda self, master: PageTemplate.__init__(self, master, title, data_key)})


# Global data dictionary
data = {
    'Acceleration1': '0',
    'SoCHV': '0',
    'SoCLv': '0',
    'Temperature1': '0',
    'Temperature2': '0',
    'Temperature3': '0',
    'Temperature4': '0',
    'Flow1': '0',
    'Flow2': '0',
    'Steer': '0',
    'Break': '0',
    'Curent': '0',
    'R2D': '0',
    'Fan1': '0',
    'Fan2': '0',
    'Pompa1': '0',
    'Pompa2': '0',
    'AIR+': '0',
    'AIR-': '0',
    'PreChg': '0',
    'Pompa1Pvm': '0',
    'Pompa2Pvm': '0'
}

def setup_gpio():
    GPIO.setmode(GPIO.BOARD)
    GPIO.setup(10, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)


if __name__ == "__main__":
    setup_gpio()
    can0 = CANread(channel='can0', interface='socketcan', baud=125000)
    app = SampleApp()

    # Dynamically create pages and add them to the app's frames list
    for i in range(1, 4):
        page_class = create_dynamic_page_class(f"Dynamic Page {i}", f"DynamicDataKey{i}")
        app.frames.append(page_class)

    app.mainloop()
