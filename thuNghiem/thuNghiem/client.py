# import socket
# import threading
# import os
# import time
# import tkinter as tk
# from tkinter import filedialog, messagebox

# class startPage(tk.Frame):
#     def __init__(self, parent, appController):
#         tk.Frame.__init__(self, parent)
#         self.appController = appController
#         self.configure(background="#1a1f36")

#         # Image
#         canvas = tk.Canvas(self, width=450, height=300, bg="#1a1f36", highlightthickness=0)
#         canvas.pack(pady=10)
#         try:
#             self.image = tk.PhotoImage(file="image.png")
#             canvas.create_image(0, 0, anchor="nw", image=self.image)
#         except Exception as e:
#             print("Image not found:", e)

#         # Labels and entries
#         username = tk.Label(self, text="username", background="#1a1f36", fg="white", font=("Arial", 20))
#         password = tk.Label(self, text="password", background="#1a1f36", fg="white", font=("Arial", 20))
#         self.entry_username = tk.Entry(self, font=("Arial", 20), fg="#696969")
#         self.entry_password = tk.Entry(self, show="*", font=("Arial", 20), fg="#696969")
#         self.space = tk.Label(self, text="", background="#1a1f36", fg="white", font=("Arial", 20))
#         button = tk.Button(self, text="LOG IN", font=("Arial", 15), background="#f5a623", command=lambda: appController.logIn(self))

#         # Pack widgets
#         username.pack(pady=5)
#         self.entry_username.pack(pady=5)
#         password.pack(pady=5)
#         self.entry_password.pack(pady=5)
#         self.space.pack()
#         button.pack()

# class homePage(tk.Frame):
#     def __init__(self, parent, appController):
#         tk.Frame.__init__(self, parent)
#         self.configure(background="#1a1f36")

#         upload_button = tk.Button(self, text="Upload File", font=("Arial", 15), background="#f5a623", command=lambda: appController.uploadFile())
#         download_button = tk.Button(self, text="Download File", font=("Arial", 15), background="#f5a623", command=lambda: appController.downloadFile())
#         logout_button = tk.Button(self, text="LOG OUT", font=("Arial", 15), background="#f5a623", command=lambda: appController.showPage(startPage))

#         upload_button.pack(pady=10)
#         download_button.pack(pady=10)
#         logout_button.pack(pady=10)

# class App(tk.Tk):
#     def __init__(self):
#         tk.Tk.__init__(self)

#         self.title("Huy's App")
#         self.geometry("500x600")
#         self.resizable(height=False, width=False)

#         frame = tk.Frame(self, background="#1a1f36")
#         frame.pack(side="top", fill="both", expand=True)
#         frame.grid_rowconfigure(0, weight=1)
#         frame.grid_columnconfigure(0, weight=1)

#         self.frames = {}
#         for F in (startPage, homePage):
#             tem = F(frame, self)
#             tem.grid(row=0, column=0, sticky="nsew")
#             self.frames[F] = tem

#         self.frames[startPage].tkraise()

#     def showPage(self, frameClass):
#         current_frame = self.frames[startPage] if self.frames[startPage].winfo_ismapped() else self.frames[homePage]
#         new_frame = self.frames[frameClass]

#         self.fade_effect(current_frame, new_frame)

#     def fade_effect(self, current_frame, new_frame):
#         for i in range(0, 101, 5):  # Fade out current frame
#             alpha = (100 - i) / 100
#             self.attributes("-alpha", alpha)
#             self.update()
#             time.sleep(0.01)

#         new_frame.tkraise()  # Raise the new frame

#         for i in range(0, 101, 5):  # Fade in new frame
#             alpha = i / 100
#             self.attributes("-alpha", alpha)
#             self.update()
#             time.sleep(0.01)

#     def logIn(self, currentFrame):
#         user = currentFrame.entry_username.get()
#         psw = currentFrame.entry_password.get()
#         if user == "" or psw == "":
#             currentFrame.space["text"] = "Fields cannot be empty"
#             return
#         # Example validation logic
#         if user == "admin" and psw == "password":
#             self.showPage(homePage)
#         else:
#             currentFrame.space["text"] = "Invalid credentials"

#     def uploadFile(self):
#         filename = filedialog.askopenfilename(title="Select file to upload")
#         if filename:
#             threading.Thread(target=self.send_file, args=(filename,)).start()

#     def downloadFile(self):
#         filename = filedialog.asksaveasfilename(title="Save file as")
#         if filename:
#             threading.Thread(target=self.download_file, args=(filename,)).start()

#     def send_file(self, filename):
#         try:
#             client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
#             client_socket.connect(('127.0.0.1', 9999))

#             file_size = os.path.getsize(filename)
#             client_socket.send(f"UPLOAD {filename} {file_size}".encode())
#             with open(filename, 'rb') as f:
#                 while chunk := f.read(4096):
#                     client_socket.send(chunk)
#             print(f"Sent file: {filename}")
#             client_socket.close()
#         except Exception as e:
#             messagebox.showerror("Error", f"Failed to upload file: {e}")

#     def download_file(self, filename):
#         try:
#             client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
#             client_socket.connect(('127.0.0.1', 9999))

#             client_socket.send(f"DOWNLOAD {filename}".encode())
#             file_size = int(client_socket.recv(1024).decode())
#             with open(filename, 'wb') as f:
#                 remaining = file_size
#                 while remaining:
#                     chunk_size = 4096 if remaining >= 4096 else remaining
#                     chunk = client_socket.recv(chunk_size)
#                     if not chunk: break
#                     f.write(chunk)
#                     remaining -= len(chunk)
#             print(f"Received file: {filename}")
#             client_socket.close()
#         except Exception as e:
#             messagebox.showerror("Error", f"Failed to download file: {e}")

# if __name__ == "__main__":
#     window = App()
#     window.mainloop()





import socket
import threading
import os
import time
import tkinter as tk
from tkinter import filedialog, messagebox

class startPage(tk.Frame):
    def __init__(self, parent, appController):
        tk.Frame.__init__(self, parent)
        self.appController = appController
        self.configure(background="#1a1f36")

        # Image
        canvas = tk.Canvas(self, width=450, height=300, bg="#1a1f36", highlightthickness=0)
        canvas.pack(pady=10)
        try:
            self.image = tk.PhotoImage(file="image.png")
            canvas.create_image(0, 0, anchor="nw", image=self.image)
        except Exception as e:
            print("Image not found:", e)

        # Labels and entries
        username = tk.Label(self, text="username", background="#1a1f36", fg="white", font=("Arial", 20))
        password = tk.Label(self, text="password", background="#1a1f36", fg="white", font=("Arial", 20))
        self.entry_username = tk.Entry(self, font=("Arial", 20), fg="#696969")
        self.entry_password = tk.Entry(self, show="*", font=("Arial", 20), fg="#696969")
        self.space = tk.Label(self, text="", background="#1a1f36", fg="white", font=("Arial", 20))
        button = tk.Button(self, text="LOG IN", font=("Arial", 15), background="#f5a623", command=lambda: appController.logIn(self))

        # Pack widgets
        username.pack(pady=5)
        self.entry_username.pack(pady=5)
        password.pack(pady=5)
        self.entry_password.pack(pady=5)
        self.space.pack()
        button.pack()

class homePage(tk.Frame):
    def __init__(self, parent, appController):
        tk.Frame.__init__(self, parent)
        self.configure(background="#1a1f36")

        upload_button = tk.Button(self, text="Upload File", font=("Arial", 15), background="#f5a623", command=lambda: appController.uploadFile())
        download_button = tk.Button(self, text="Download File", font=("Arial", 15), background="#f5a623", command=lambda: appController.downloadFile())
        logout_button = tk.Button(self, text="LOG OUT", font=("Arial", 15), background="#f5a623", command=lambda: appController.showPage(startPage))

        upload_button.pack(pady=10)
        download_button.pack(pady=10)
        logout_button.pack(pady=10)

class App(tk.Tk):
    def __init__(self):
        tk.Tk.__init__(self)

        self.title("Huy's App")
        self.geometry("500x600")
        self.resizable(height=False, width=False)

        frame = tk.Frame(self, background="#1a1f36")
        frame.pack(side="top", fill="both", expand=True)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for F in (startPage, homePage):
            tem = F(frame, self)
            tem.grid(row=0, column=0, sticky="nsew")
            self.frames[F] = tem

        self.frames[startPage].tkraise()

    def showPage(self, frameClass):
        current_frame = self.frames[startPage] if self.frames[startPage].winfo_ismapped() else self.frames[homePage]
        new_frame = self.frames[frameClass]

        self.fade_effect(current_frame, new_frame)

    def fade_effect(self, current_frame, new_frame):
        for i in range(0, 101, 5):  # Fade out current frame
            alpha = (100 - i) / 100
            self.attributes("-alpha", alpha)
            self.update()
            time.sleep(0.01)

        new_frame.tkraise()  # Raise the new frame

        for i in range(0, 101, 5):  # Fade in new frame
            alpha = i / 100
            self.attributes("-alpha", alpha)
            self.update()
            time.sleep(0.01)

    def logIn(self, currentFrame):
        user = currentFrame.entry_username.get()
        psw = currentFrame.entry_password.get()
        if user == "" or psw == "":
            currentFrame.space["text"] = "Fields cannot be empty"
            return
        # Example validation logic
        if user == "admin" and psw == "password":
            self.showPage(homePage)
        else:
            currentFrame.space["text"] = "Invalid credentials"

    def uploadFile(self):
        filename = filedialog.askopenfilename(title="Select file to upload")
        if filename:
            threading.Thread(target=self.send_file, args=(filename,)).start()

    def downloadFile(self):
        filename = filedialog.asksaveasfilename(title="Save file as")
        if filename:
            threading.Thread(target=self.download_file, args=(filename,)).start()

    def send_file(self, filename):
        try:
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_socket.connect(('127.0.0.1', 9999))

            file_size = os.path.getsize(filename)
            client_socket.send(f"UPLOAD {os.path.basename(filename)} {file_size}".encode())

            response = client_socket.recv(1024).decode()
            if response == "METADATA RECEIVED":
                with open(filename, 'rb') as f:
                    while chunk := f.read(4096):
                        client_socket.send(chunk)
                print(f"Sent file: {filename}")
            client_socket.close()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to upload file: {e}")

    def download_file(self, filename):
        try:
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_socket.connect(('127.0.0.1', 9999))

            client_socket.send(f"DOWNLOAD {os.path.basename(filename)}".encode())
            file_size = int(client_socket.recv(1024).decode())
            if file_size == 0:
                messagebox.showinfo("Info", "File not found on server")
                return
            with open(filename, 'wb') as f:
                remaining = file_size
                while remaining:
                    chunk_size = 4096 if remaining >= 4096 else remaining
                    chunk = client_socket.recv(chunk_size)
                    if not chunk: break
                    f.write(chunk)
                    remaining -= len(chunk)
            print(f"Received file: {filename}")
            client_socket.close()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to download file: {e}")

if __name__ == "__main__":
    window = App()
    window.mainloop()
