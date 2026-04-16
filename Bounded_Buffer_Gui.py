import tkinter as tk
from tkinter import messagebox
import threading
import queue
import time
import math

# Define colors
PRODUCER_COLOR = "#3498db"  # Blue
CONSUMER_COLOR = "#e74c3c"  # Red
BUFFER_COLOR = "#f39c12"  # Yellow
EMPTY_COLOR = "#ecf0f1"  # Light Gray
ITEM_COLOR = "#2ecc71"  # Green (item in buffer)
MOVING_ITEM_COLOR = "#e67e22"  # Orange
LINE_COLOR = "#2c3e50"  # Dark Gray


class BoundedBufferApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Bounded Buffer Simulation")

        # Input UI
        self.input_frame = tk.Frame(root)
        self.input_frame.pack(pady=10)

        # Explicit input fields
        self.buffer_label = tk.Label(self.input_frame, text="Buffer Size:")
        self.buffer_label.grid(row=0, column=0)
        self.buffer_entry = tk.Entry(self.input_frame, width=5)
        self.buffer_entry.grid(row=0, column=1)

        self.producers_label = tk.Label(self.input_frame, text="Producers:")
        self.producers_label.grid(row=0, column=2)
        self.producers_entry = tk.Entry(self.input_frame, width=5)
        self.producers_entry.grid(row=0, column=3)

        self.consumers_label = tk.Label(self.input_frame, text="Consumers:")
        self.consumers_label.grid(row=0, column=4)
        self.consumers_entry = tk.Entry(self.input_frame, width=5)
        self.consumers_entry.grid(row=0, column=5)

        self.items_label = tk.Label(self.input_frame, text="Items/Producer:")
        self.items_label.grid(row=0, column=6)
        self.items_entry = tk.Entry(self.input_frame, width=5)
        self.items_entry.grid(row=0, column=7)

        self.start_button = tk.Button(root, text="Start Simulation", command=self.start_simulation)
        self.start_button.pack(pady=10)


        self.canvas = tk.Canvas(root, width=600, height=600, bg="white")
        self.canvas.pack(pady=20)

        self.buffer_slots = []
        self.chairs = []
        self.buffer = None
        self.action_queue = queue.Queue()

    def create_round_table(self, num_producers, num_consumers, buffer_size):
        self.canvas.delete("all")
        self.buffer_slots.clear()
        self.chairs.clear()

        # Draw table circle
        self.canvas.create_oval(80, 80, 520, 520, outline="black", width=2)

        # Draw buffer in center
        buffer_radius = 50
        self.canvas.create_oval(275 - buffer_radius, 275 - buffer_radius, 275 + buffer_radius, 275 + buffer_radius,
                                fill=BUFFER_COLOR, outline="black")
        self.canvas.create_text(275, 275, text="Buffer", fill="black", font=("Helvetica", 10))

        # Position chairs
        radius = 220
        total = num_producers + num_consumers
        angle_step = 360 / total
        positions = []
        for i in range(total):
            angle = math.radians(i * angle_step)
            x = 300 + radius * math.cos(angle)
            y = 300 + radius * math.sin(angle)
            positions.append((x, y))

        for i in range(num_producers):
            x, y = positions[i]
            chair = self.canvas.create_oval(x - 15, y - 15, x + 15, y + 15, fill=PRODUCER_COLOR)
            self.canvas.create_text(x, y, text=f"P{i + 1}", fill="white")
            self.chairs.append(("producer", chair, x, y))

        for i in range(num_consumers):
            x, y = positions[num_producers + i]
            chair = self.canvas.create_oval(x - 15, y - 15, x + 15, y + 15, fill=CONSUMER_COLOR)
            self.canvas.create_text(x, y, text=f"C{i + 1}", fill="white")
            self.chairs.append(("consumer", chair, x, y))

        # Draw buffer slots
        for i in range(buffer_size):
            angle = math.radians(i * 360 / buffer_size)
            x = 275 + buffer_radius * math.cos(angle)
            y = 275 + buffer_radius * math.sin(angle)
            slot = self.canvas.create_oval(x - 10, y - 10, x + 10, y + 10, fill=EMPTY_COLOR, outline="black")
            self.buffer_slots.append(slot)

    def start_simulation(self):
        try:
            buffer_size = int(self.buffer_entry.get())
            num_producers = int(self.producers_entry.get())
            num_consumers = int(self.consumers_entry.get())
            items_per_producer = int(self.items_entry.get())
        except ValueError:
            self.show_error("Invalid input. Please enter integers.")
            return

        if min(buffer_size, num_producers, num_consumers, items_per_producer) <= 0:
            self.show_error("All values must be > 0")
            return

        self.create_round_table(num_producers, num_consumers, buffer_size)
        self.buffer = queue.Queue(maxsize=buffer_size)
        self.start_button.config(state='disabled')

        threads = []

        # Start producer threads
        for pid in range(1, num_producers + 1):
            t = threading.Thread(target=self.producer_task, args=(pid, items_per_producer))
            t.start()
            threads.append(t)

        # Correctly distribute consumer tasks
        total_items = num_producers * items_per_producer
        items_per_consumer = total_items // num_consumers
        extra = total_items % num_consumers

        for cid in range(1, num_consumers + 1):
            count = items_per_consumer + (1 if cid <= extra else 0)
            t = threading.Thread(target=self.consumer_task, args=(cid, count))
            t.start()
            threads.append(t)

        self.process_actions()

        def check_finish():
            if all(not t.is_alive() for t in threads):
                self.start_button.config(state='normal')
                self.show_message("Simulation Complete", "All producers and consumers are done.")
            else:
                self.root.after(500, check_finish)

        check_finish()

    def producer_task(self, pid, count):
        for _ in range(count):
            item = f"P{pid}"
            self.buffer.put(item)
            self.action_queue.put(("produce", item, pid))
            time.sleep(0.5)

    def consumer_task(self, cid, count):
        for _ in range(count):
            item = self.buffer.get()
            self.action_queue.put(("consume", cid))
            time.sleep(0.5)

    def process_actions(self):
        try:
            action, *args = self.action_queue.get_nowait()
            if action == "produce":
                item, pid = args
                self.move_item_producer_to_buffer(item, pid)
            elif action == "consume":
                cid = args[0]
                self.move_item_buffer_to_consumer(cid)
        except queue.Empty:
            pass
        self.root.after(50, self.process_actions)

    def move_item_producer_to_buffer(self, item, pid):
        for slot in self.buffer_slots:
            if self.canvas.itemcget(slot, "fill") == EMPTY_COLOR:
                self.canvas.itemconfig(slot, fill=ITEM_COLOR)

                chair = self.chairs[pid - 1]
                _, _, x1, y1 = chair
                self.animate_item_with_line(x1, y1, 275, 275)
                break

    def move_item_buffer_to_consumer(self, cid):
        for slot in self.buffer_slots:
            if self.canvas.itemcget(slot, "fill") == ITEM_COLOR:
                self.canvas.itemconfig(slot, fill=EMPTY_COLOR)

                consumer_chairs = [c for c in self.chairs if c[0] == "consumer"]
                chair = consumer_chairs[cid - 1]
                _, _, x2, y2 = chair
                self.animate_item_with_line(275, 275, x2, y2)
                break

    def animate_item_with_line(self, x1, y1, x2, y2):
        line = self.canvas.create_line(x1, y1, x1, y1, fill=LINE_COLOR, width=2)
        item = self.canvas.create_oval(x1 - 8, y1 - 8, x1 + 8, y1 + 8, fill=MOVING_ITEM_COLOR, outline="black")

        steps = 30
        for step in range(1, steps + 1):
            nx = x1 + (x2 - x1) * step / steps
            ny = y1 + (y2 - y1) * step / steps
            self.canvas.coords(line, x1, y1, nx, ny)
            self.canvas.coords(item, nx - 8, ny - 8, nx + 8, ny + 8)
            self.canvas.update()
            time.sleep(0.015)

        time.sleep(0.15)
        self.canvas.delete(line)
        self.canvas.delete(item)

    def show_error(self, msg):
        messagebox.showerror("Error", msg)

    def show_message(self, title, msg):
        messagebox.showinfo(title, msg)


if __name__ == "__main__":
    root = tk.Tk()
    app = BoundedBufferApp(root)
    root.mainloop()
