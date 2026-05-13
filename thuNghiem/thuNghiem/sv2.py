import socket
import threading
import os

class Server:
    def __init__(self, host='127.0.0.1', port=9999):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.bind((host, port))
        self.server_socket.listen(5)
        print(f"Server started at {host}:{port}")

    def handle_client(self, client_socket):
        try:
            request = client_socket.recv(1024).decode()
            print(f"Received request: {request}")

            parts = request.split()
            command = parts[0]

            if command == "UPLOAD":
                client_socket.send("METADATA RECEIVED".encode())
                filename = parts[1]
                file_size = parts[2]
                self.receive_file(client_socket, filename, int(file_size))
            elif command == "DOWNLOAD":
                filename = parts[1]
                self.send_file(client_socket, filename)
        except Exception as e:
            print(f"Error handling client: {e}")
        finally:
            client_socket.close()

    def receive_file(self, client_socket, filename, file_size):
        try:
            with open(f"server_files/{os.path.basename(filename)}", 'wb') as f:
                remaining = file_size
                while remaining:
                    chunk_size = 4096 if remaining >= 4096 else remaining
                    chunk = client_socket.recv(chunk_size)
                    if not chunk: break
                    f.write(chunk)
                    remaining -= len(chunk)
            print(f"Received file: {filename}")
        except Exception as e:
            print(f"Error receiving file: {e}")

    def send_file(self, client_socket, filename):
        try:
            file_path = f"server_files/{os.path.basename(filename)}"
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                client_socket.send(str(file_size).encode())
                with open(file_path, 'rb') as f:
                    while chunk := f.read(4096):
                        client_socket.send(chunk)
                print(f"Sent file: {filename}")
            else:
                client_socket.send(b"0")
                print(f"File not found: {filename}")
        except Exception as e:
            print(f"Error sending file: {e}")

    def start(self):
        print("Server is listening for connections...")
        while True:
            client_socket, addr = self.server_socket.accept()
            print(f"Connection from {addr}")
            client_handler = threading.Thread(target=self.handle_client, args=(client_socket,))
            client_handler.start()

if __name__ == "__main__":
    os.makedirs("server_files", exist_ok=True)
    server = Server()
    server.start()



# import socket
# import threading
# import os
# from PIL import Image  # For handling JPEG images

# class Server:
#     def __init__(self, host='127.0.0.1', port=9999):
#         self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
#         self.server_socket.bind((host, port))
#         self.server_socket.listen(5)
#         print(f"Server started at {host}:{port}")

#     def handle_client(self, client_socket):
#         try:
#             while True:
#                 request = client_socket.recv(1024).decode()
#                 command, filename, *file_size = request.split()
#                 if command == "UPLOAD":
#                     self.handle_upload(client_socket, filename, int(file_size[0]))
#                 elif command == "DOWNLOAD":
#                     self.handle_download(client_socket, filename)
#                 else:
#                     print(f"Unknown command: {command}")
#         except (ConnectionResetError, TimeoutError) as e:
#             print(f"Connection closed: {e}")
#         except Exception as e:
#             print(f"Error handling client: {e}")
#         finally:
#             client_socket.close()

#     def handle_upload(self, client_socket, filename, file_size):
#         try:
#             filename = os.path.basename(filename)
#             file_path = f"server_files/{filename}"
#             with open(file_path, 'wb') as f:
#                 remaining = file_size
#                 while remaining:
#                     chunk_size = min(remaining, 4096)
#                     chunk = client_socket.recv(chunk_size)
#                     if not chunk:
#                         break
#                     f.write(chunk)
#                     remaining -= len(chunk)
#             print(f"Received file: {filename}")
#             # Optional: Verify if the received file is a JPEG
#             try:
#                 with Image.open(file_path) as img:
#                     # Do something with the image (e.g., resize, convert)
#                     # ...
#                     print("Received JPEG file")
#             except OSError:
#                 print("Received file is not a JPEG")
#         except Exception as e:
#             print(f"Error receiving file: {e}")

#     def handle_download(self, client_socket, filename):
#         try:
#             file_path = f"server_files/{os.path.basename(filename)}"
#             if os.path.exists(file_path):
#                 file_size = os.path.getsize(file_path)
#                 client_socket.send(str(file_size).encode())
#                 with open(file_path, 'rb') as f:
#                     while chunk := f.read(4096):
#                         client_socket.send(chunk)
#                 print(f"Sent file: {filename}")
#             else:
#                 client_socket.send(b"0")
#                 print(f"File not found: {filename}")
#         except Exception as e:
#             print(f"Error sending file: {e}")

#     def start(self):
#         print("Server is listening for connections...")
#         while True:
#             client_socket, addr = self.server_socket.accept()
#             print(f"Connection from {addr}")
#             client_handler = threading.Thread(target=self.handle_client, args=(client_socket,))
#             client_handler.start()

# if __name__ == "__main__":
#     os.makedirs("server_files", exist_ok=True)
#     server = Server()
#     server.start()
