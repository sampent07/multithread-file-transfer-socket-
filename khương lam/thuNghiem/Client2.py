import socket
import os
import threading
from queue import Queue
from concurrent.futures import ThreadPoolExecutor
from tkinter import ttk, Tk, Button, Scrollbar, filedialog, messagebox, IntVar, Canvas, Frame, Checkbutton, VERTICAL, Listbox, END
from datetime import datetime
from functools import partial

class Client:
    def __init__(self, host, port, threads=5):
        self.host = host
        self.port = port
        self.fragment_size = 1024 * 32
        self.threads = threads
        self.socket_pool = Queue(maxsize=threads)
        self.files_list = []
        self.file_vars = []
        self.filtered_files = []
        self.history = []
        self.create_gui()

    def create_socket(self):
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((self.host, self.port))
        return client_socket

    def get_socket(self):
        if self.socket_pool.empty():
            return self.create_socket()
        else:
            return self.socket_pool.get()

    def release_socket(self, client_socket):
        if not self.socket_pool.full():
            self.socket_pool.put(client_socket)
        else:
            client_socket.close()

    def create_gui(self):
        self.root = Tk()
        self.root.title("File Management")
        self.root.geometry("800x600")
        self.root.configure(bg="#f0f0f0")
        self.root.resizable(False, False)
        
        style = ttk.Style()
        style.configure('TButton', font=('Arial', 12))
        style.configure('TLabel', font=('Times New Roman', 15, 'bold'))
        style.configure('TCheckbutton', font=('Courier', 12))

        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True)

        file_management_frame = ttk.Frame(notebook)
        help_frame = ttk.Frame(notebook)
        history_frame = ttk.Frame(notebook)
        
        notebook.add(file_management_frame, text="File Management")
        notebook.add(help_frame, text="Help")
        notebook.add(history_frame, text="History")
        
        notebook.bind("<<NotebookTabChanged>>", self.on_tab_change)

        self.create_file_management_tab(file_management_frame)
        self.create_help_tab(help_frame)
        self.create_history_tab(history_frame)
        
        self.root.mainloop()

    def on_tab_change(self, event):
        notebook = event.widget
        if notebook.index(notebook.select()) == 2:
            self.update_history_tab()

    def create_file_management_tab(self, frame):
        main_frame = ttk.Frame(frame)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        search_frame = ttk.Frame(main_frame)
        search_frame.pack(fill="x")

        self.search_entry = ttk.Entry(search_frame, font=("Arial", 12))
        self.search_entry.pack(side='left', fill='x', expand=True, padx=5)

        search_button = ttk.Button(search_frame, text="Search", command=self.search_files)
        search_button.pack(side='right', padx=5)

        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill="x", pady=10)

        ttk.Label(header_frame, text="Select", width=8, anchor="w").pack(side='left')
        ttk.Label(header_frame, text="File Name", width=40, anchor="w").pack(side='left')
        ttk.Label(header_frame, text="File Size", width=15, anchor="w").pack(side='left')
        ttk.Label(header_frame, text="File Type", width=9, anchor="w").pack(side='left')

        separator = ttk.Separator(main_frame, orient='horizontal')
        separator.pack(fill='x', pady=5)

        listbox_frame = ttk.Frame(main_frame)
        listbox_frame.pack(fill="both", expand=True)

        canvas = Canvas(listbox_frame, bg="#f0f0f0")
        self.file_listbox = ttk.Frame(canvas)
        scrollbar = ttk.Scrollbar(listbox_frame, orient=VERTICAL, command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)
        canvas.create_window((0, 0), window=self.file_listbox, anchor='nw')

        self.file_listbox.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        button_frame = ttk.Frame(main_frame)
        button_frame.pack(side='bottom', pady=10)

        upload_button = ttk.Button(button_frame, text="Upload", command=lambda: threading.Thread(target=self.upload_file).start())
        upload_button.pack(side='left', padx=5)

        download_button = ttk.Button(button_frame, text="Download", command=lambda: threading.Thread(target=self.download_selected_files).start())
        download_button.pack(side='left', padx=5)

        delete_button = ttk.Button(button_frame, text="Delete", command=lambda: threading.Thread(target=self.delete_selected_files).start())
        delete_button.pack(side='left', padx=5)

        self.file_count_label = ttk.Label(main_frame, text="", anchor='e')
        self.file_count_label.pack(side='bottom', anchor='e', padx=5, pady=5)

        threading.Thread(target=self.fetch_file_list).start()

    def create_help_tab(self, frame):
        style = ttk.Style()
        style.configure("Red.TLabel", font=("Arial", 15, 'bold'), foreground="red")

        features_label = ttk.Label(frame, text="Features", style="Red.TLabel")
        features_label.pack(pady=(10, 5))
        features_text = (
            "- Upload files to the server: Select and upload files to server.\n"
            "- Download files from the server: Download files from server to your device.\n"
            "- Delete files on the server: Delete files on server."
        )
        features_info = ttk.Label(frame, text=features_text, wraplength=700, justify="left")
        features_info.pack(padx=20, pady=(0, 20))

        how_to_use_label = ttk.Label(frame, text="How to Use", style="Red.TLabel")
        how_to_use_label.pack(pady=(10, 5))

        steps_text = (
            "1. Upload Files\n"
            "   - Press the 'Upload' button.\n"
            "   - Choose a file to be uploaded.\n"
            "   - Wait untill the system announces for successful upload.\n"
            "2. Download Files\n"
            "   - Select files by clicking on file displayed on screen.\n"
            "   - Press the 'Download' button.\n"
            "   - Choose a save path to be downloaded.\n"
            "   - Wait untill the system announces for successful download.\n"
            "3. Delete Files\n"
            "   - Select files by clicking on file displayed on screen.\n"
            "   - Press the 'Delete' button.\n"
            "   - Check files for deletion again and confirm with the system\n"
            "   - Wait untill the system announces for successful deletion.\n"
        )
        steps_info = ttk.Label(frame, text=steps_text, wraplength=700, justify="left")
        steps_info.pack(padx=20, pady=(0, 20))

        contact_info = ttk.Label(frame, text="For further assistance, contact support: 0000-8888-9999")
        contact_info.pack(pady=(10, 20))

    def create_history_tab(self, frame):
        header = ttk.Label(frame, text="Time\t\tProcess\tFilename\tFilesize\tFiletype", font=("Courier", 12, "bold"))
        header.pack(anchor="w", padx=10, pady=5)

        self.history_listbox = Listbox(frame, font=("Courier", 11), bg="#f0f0f0", activestyle="none")
        self.history_listbox.pack(fill="both", expand=True, padx=10, pady=5)

    def add_to_history(self, process, filename, filesize, filetype):
        time_stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        record = f"{time_stamp}\t{process}\t{filename}\t{filesize}\t{filetype}"
        self.history.append(record)

    def update_history_tab(self):
        self.history_listbox.delete(0, END)
        for record in self.history:
            self.history_listbox.insert(END, record)

    def clear_file_selections(self):
        for var, widget in zip(self.file_vars, self.file_listbox.winfo_children()):
            var.set(0)
            widget.config(bg="#f0f0f0")

    def clear_file_list(self):
        for widget in self.file_listbox.winfo_children():
            widget.destroy()
        self.file_vars.clear()

    def fetch_file_list(self):
        try:
            client_socket = self.get_socket()
            client_socket.send("LIST".encode())

            response = client_socket.recv(4096).decode()
            if response.startswith("FILES"):
                _, *files = response.split("\n")
                self.files_list = [tuple(file_info.split('|')) for file_info in files if file_info]
                self.display_files(self.files_list)
            else:
                messagebox.showerror("Error", "Failed to fetch file list from server.")
        finally:
            self.release_socket(client_socket)

    def display_files(self, files):
        self.clear_file_list()
        for filename, filesize, filetype in files:
            truncated_filename = filename if len(filename) <= 38 else filename[:38] + '...'
            display_text = f"{'':<5}{truncated_filename:<42}{filesize:<15}{filetype:<10}"
            
            var = IntVar()

            def on_check(var, chk):
                if var.get() == 1:
                    chk.config(bg="#d0e0ff")
                else:
                    chk.config(bg="#f0f0f0")

            chk = Checkbutton(
                self.file_listbox, text=display_text, variable=var,
                bg="#f0f0f0", font=("Courier", 12), anchor="w", width=80
            )
            chk.config(command=partial(on_check, var, chk))
            chk.pack(fill="x")
            self.file_vars.append(var)
        
        self.file_count_label.config(text=f"Total Files: {len(files)}")

    def search_files(self):
        query = self.search_entry.get().strip()
        if query:
            self.filtered_files = [f for f in self.files_list if f[0].startswith(query)]
        else:
            self.filtered_files = self.files_list
        self.display_files(self.filtered_files)

    def upload_file(self):
        file_name = filedialog.askopenfilename(title="Select file to upload")
        if file_name:
            with ThreadPoolExecutor(max_workers=self.threads) as executor:
                executor.submit(self.send_file, file_name)

        self.fetch_file_list()

    def send_file(self, filename):
        try:
            file_size = os.path.getsize(filename)
            fragment_count = (file_size // self.fragment_size) + (1 if file_size % self.fragment_size != 0 else 0)

            if not self.send_metadata(filename, file_size, fragment_count):
                raise Exception("Failed to send metadata.")

            with open(filename, 'rb') as file:
                with ThreadPoolExecutor(max_workers=self.threads) as executor:
                    futures = []
                    for fragment_number in range(fragment_count):
                        fragment = file.read(self.fragment_size)
                        futures.append(executor.submit(self.send_fragment, fragment, fragment_number, fragment_count))

                    for future in futures:
                        future.result()

            self.add_to_history("UPLOAD", os.path.basename(filename), file_size, os.path.splitext(filename)[1])
        except Exception as e:
            messagebox.showerror("Error", f"Failed to upload file: {e}")

    def send_metadata(self, file_name, file_size, fragment_count):
        try:
            client_socket = self.get_socket()

            safe_filename = os.path.basename(file_name).replace(' ', '_')
            client_socket.send(f"UPLOAD {safe_filename} {file_size} {fragment_count}".encode())
            response = client_socket.recv(1024).decode()

            self.release_socket(client_socket)

            return response == "METADATA RECEIVED"
        except Exception as e:
            messagebox.showerror("Error", f"Failed to send metadata: {e}")
            return False

    def send_fragment(self, fragment, fragment_number, fragment_count):
        try:
            client_socket = self.get_socket()

            client_socket.send(f"FRAGMENT {fragment_number}/{fragment_count}".encode())
            response = client_socket.recv(1024).decode()

            if response != "READY FOR FRAGMENT":
                raise Exception("Server not ready for fragment.")

            client_socket.send(fragment)
            self.release_socket(client_socket)

            response = client_socket.recv(1024).decode()
            if response != "FRAGMENT RECEIVED":
                raise Exception(f"Failed to send fragment {fragment_number}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to send fragment {fragment_number}: {e}")

    def download_selected_files(self):
        selected_files = []
        for i, var in enumerate(self.file_vars):
            if var.get() == 1:
                if self.filtered_files:
                    selected_files.append(self.filtered_files[i])
                else:
                    selected_files.append(self.files_list[i])

        if not selected_files:
            messagebox.showwarning("Warning", "Please select one or more files to download.")
            return

        save_dir = filedialog.askdirectory(title="Select download directory")
        if save_dir:
            try:
                with ThreadPoolExecutor(max_workers=self.threads) as executor:
                    for file_info in selected_files:
                        file_name, file_size, file_type = file_info
                        save_path = f"{save_dir}/{file_name}"
                        executor.submit(self.request_file, file_name, save_path)
                        self.add_to_history("DOWNLOAD", file_name, file_size, file_type)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to download files: {e}")

            messagebox.showinfo("Success", f"Files {selected_files} downloaded successfully.")

            if self.files_list != self.filtered_files:
                self.filtered_files = []
                self.display_files(self.files_list)
        
        self.clear_file_selections()

    def request_file(self, file_name, save_as):
        client_socket = self.get_socket()
        try:
            client_socket.send(f"DOWNLOAD {file_name}".encode())

            response = client_socket.recv(1024).decode()
            if response.startswith("FILE"):
                _, _, file_size, fragment_count = response.split()
                file_size = int(file_size)
                fragment_count = int(fragment_count)

                fragments = [None] * fragment_count

                with ThreadPoolExecutor(max_workers=self.threads) as executor:
                    futures = []
                    for fragment_number in range(fragment_count):
                        futures.append(executor.submit(self.request_fragment, fragment_number, fragment_count, file_name, fragments))

                    for future in futures:
                        future.result()

                print(f"File {file_name} downloaded successfully.")
                self.save_file(save_as, fragments)
            else:
                messagebox.showerror("Error", "Failed to receive file info.")
        finally:
            self.release_socket(client_socket)

    def request_fragment(self, fragment_number, fragment_count, file_name, fragments):
        client_socket = self.get_socket()
        try:
            client_socket.send(f"REQUEST {fragment_number}/{fragment_count} {file_name}".encode())

            fragment = client_socket.recv(self.fragment_size)
            if fragment:
                fragments[fragment_number] = fragment
            else:
                raise Exception(f"Fragment {fragment_number} is empty.")
        finally:
            self.release_socket(client_socket)

    def save_file(self, save_as, fragments):
        with open(save_as, 'wb') as file:
            for index, fragment in enumerate(fragments):
                if fragment:
                    file.write(fragment)
                else:
                    messagebox.showerror("Error", f"Missing fragment {index}. The file may be incomplete.")

    def delete_selected_files(self):
        selected_files = []
        for i, var in enumerate(self.file_vars):
            if var.get() == 1:
                if self.filtered_files:
                    selected_files.append(self.filtered_files[i])
                else:
                    selected_files.append(self.files_list[i])

        if not selected_files:
            messagebox.showwarning("Warning", "Please select one or more files to delete.")
            return

        filenames = ", ".join([file[0] for file in selected_files])
        confirm = messagebox.askyesno("Confirm Deletion", f"Are you sure you want to delete the following files?\n{filenames}")

        if not confirm:
            self.clear_file_selections()
            return

        try:
            client_socket = self.get_socket()

            client_socket.send(f"DELETE {filenames}".encode())
            response = client_socket.recv(1024).decode()

            if response.startswith("DELETED"):
                messagebox.showinfo("Success", "Files deleted successfully.")
                for file in selected_files:
                    self.files_list.remove(file)
                    self.add_to_history("DELETE", file[0], file[1], file[2])
                    
            elif response == "NO FILES DELETED":
                messagebox.showwarning("Warning", "No files were deleted.")
            else:
                messagebox.showerror("Error", f"Failed to delete files: {response}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete files: {e}")
        finally:
            self.release_socket(client_socket)
        
        self.filtered_files = []
        self.display_files(self.files_list)

Client = Client(host='localhost', port=11000, threads=5)