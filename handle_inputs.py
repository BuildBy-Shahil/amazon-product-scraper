import tkinter as tk
from tkinter import filedialog
from tkinter import ttk
from scraper import Scraper
import threading
import csv

count_options = ["15", "20", "30"]
class UserInputs:
    def __init__(self, manager):
        self.data = manager

        self.window = tk.Tk()
        self.window.title("Search Option")
        self.window.geometry("550x300")
        self.window.configure(bg="#EAEAEA")

        self.status_label = tk.Label(text="Status Window", width=60, height=5, bd=1, highlightthickness=2, highlightcolor="#8A7A63", highlightbackground="#8A7A63", relief="solid", font=("courier", 15), background="#F3E8D2")
        self.status_label.pack(padx=10, pady=10)

        self.search_frame = tk.Frame(self.window, width=200)
        self.search_label = tk.Label(self.search_frame, text="Search", bd=1, highlightthickness=1, highlightcolor="#8A7A63", highlightbackground="#8A7A63")
        self.search_entry = tk.Entry(self.search_frame, width=50, background="#FFFDF7")
        self.search_entry.focus()
        self.search_entry.insert(0, "keyboard")

        self.search_frame.pack(pady=10, padx=10)
        self.search_label.grid(row=0, column=0)
        self.search_entry.grid(row=0, column=1, padx=5)

        # Data count list
        self.count_list = ttk.Combobox(self.search_frame, values=count_options, state="readonly")
        self.count_list.set("Select Result Count")
        self.count_list.grid(row=0, column=2)

        self.button_frame = tk.Frame(self.window, width=100, relief="groove", bd=1, highlightthickness=1, highlightcolor="#8A7A63", highlightbackground="#8A7A63")
        self.button_frame.pack()

        # Submit button
        self.search_button = tk.Button(self.button_frame,  text="Submit", command=self.get_input, background="#C79A5B")
        self.search_button.grid(row=0, column=0, sticky="w", pady=5, padx=5)

        # Extract Button frame
        self.extract_button_frame = tk.Frame(self.button_frame, width=50, relief="groove", bd=1, highlightthickness=1, highlightcolor="#8A7A63", highlightbackground="#8A7A63" )
        self.extract_button_frame.grid(row=0, column=1, padx=5, pady=5)

        # Extract button search bar
        self.extract_search = tk.Entry(self.extract_button_frame, width=50, background="#FFFDF7")
        self.extract_search.grid(row=0, column=0, padx=5, pady=5)
        # Extract Button
        self.extract = tk.Button(self.extract_button_frame, text="Extract", command=self.extract_data, background="#C79A5B")
        self.extract.grid(row=0, column=1, padx=5, pady=5)

    def get_input(self):
        search_string = self.search_entry.get()
        search_count = self.count_list.get()

        # Scraper object
        scraper = Scraper(self.data, self.status_label)

        # Thread
        scraper_thread = threading.Thread(target=scraper.get_site_url, args=(search_string, search_count))
        scraper_thread.daemon = True
        scraper_thread.start()

    def extract_data(self):
        data_search_kw = self.extract_search.get()
        found = self.data.fetch_item(data_search_kw.lower())
        if not found:
            self.status_label.config(text="No Product Found")
        else:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                title="Save CSV file As"
            )

            if file_path:
                with open(file_path, "w", newline="", encoding="utf-8") as file:
                    field_name = ["Type", "Name", "Price", "Delivery_Time", "Link", "Time"]
                    writer = csv.DictWriter(file, field_name)

                    writer.writeheader()
                    writer.writerows(found)
            self.status_label.config(text="Success...")