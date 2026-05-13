import socket
import os
import threading
from concurrent.futures import ThreadPoolExecutor

class FileReceiver:
    def __init__(self, host, port, save_directory, max_threads=5):
        self.host = host
        self.port = port
        self.fragment_size = 1024 * 32
        self.save_directory = save_directory
        self.fragment_data = {}
        self.lock = threading.Lock()
        self.max_threads = max_threads

        if not os.path.exists(self.save_directory):
            os.makedirs(self.save_directory)

    def start_server(self):
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.bind((self.host, self.port))
        server_socket.listen(10)
        print(f"Server listening on {self.host}:{self.port}")

        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            while True:
                client_socket, addr = server_socket.accept()
                executor.submit(self.handle_client, client_socket)

    def handle_client(self, client_socket):
        try:
            while True:
                message = client_socket.recv(1024).decode()
                if not message:
                    break
                if message.startswith("UPLOAD"):
                    self.receive_metadata(message, client_socket)
                elif message.startswith("FRAGMENT"):
                    self.receive_fragment(message, client_socket)
                elif message.startswith("DOWNLOAD"):
                    self.prepare_for_download(client_socket, message)
                elif message.startswith("REQUEST"):
                    self.send_fragment(client_socket, message)
                elif message.startswith("LIST"):
                    self.send_file_list(client_socket)
                elif message.startswith("DELETE"):
                    self.delete_files(message, client_socket)
                else:
                    raise Exception("Invalid message")
        except Exception as e:
            print(f"Error with client: {e}")
        finally:
            client_socket.close()

    def delete_files(self, message, client_socket):
        try:
            _, *filenames = message.split(' ', 1)
            if filenames:
                filenames = filenames[0].split(', ')
            else:
                filenames = []

            deleted_files = []

            for filename in filenames:
                file_path = os.path.join(self.save_directory, filename)
                if os.path.exists(file_path):
                    os.remove(file_path)
                    deleted_files.append(filename)

            if deleted_files:
                client_socket.send(f"DELETED {', '.join(deleted_files)}".encode())
            else:
                client_socket.send("NO FILES DELETED".encode())

        except Exception as e:
            print(f"Error deleting files: {e}")
            client_socket.send(f"ERROR {e}".encode())

    def send_file_list(self, client_socket):
        try:
            file_list = []
            for filename in os.listdir(self.save_directory):
                file_path = os.path.join(self.save_directory, filename)
                file_size = os.path.getsize(file_path) // 1024  # Convert bytes to KB
                file_type = os.path.splitext(filename)[-1].lower()  # Get file extension
                file_list.append(f"{filename}|{file_size}KB|{file_type}")

            response = "FILES\n" + "\n".join(file_list)
            client_socket.send(response.encode())
        except Exception as e:
            print(f"Error sending file list: {e}")
            client_socket.send(f"ERROR {e}".encode())

    def receive_metadata(self, message, client_socket):
        try:
            parts = message.split()
            if len(parts) != 4:
                raise ValueError(f"Invalid metadata format: {message}")

            _, filename, file_size, fragment_count = parts
            file_size = int(file_size)
            fragment_count = int(fragment_count)

            print(f"Receiving file: {filename}, Size: {file_size}, Fragments: {fragment_count}")

            with self.lock:
                self.fragment_data[filename] = {
                    'file_size': file_size,
                    'fragment_count': fragment_count,
                    'received_fragments': [None] * fragment_count,
                    'total_received': 0
                }

            client_socket.send("METADATA RECEIVED".encode())
        except Exception as e:
            print(f"Error receiving metadata: {e}")
            client_socket.send(f"ERROR {e}".encode())

    def receive_fragment(self, message, client_socket):
        try:
            _, fragment_info = message.split()
            fragment_number, fragment_count = map(int, fragment_info.split('/'))

            client_socket.send("READY FOR FRAGMENT".encode())
            fragment_data = client_socket.recv(self.fragment_size)

            with self.lock:
                for filename, data in self.fragment_data.items():
                    if data['fragment_count'] == fragment_count:
                        if data['received_fragments'][fragment_number] is None:
                            data['received_fragments'][fragment_number] = fragment_data
                            data['total_received'] += 1
                            print(f"Fragment {fragment_number + 1}/{fragment_count} received for {filename}")
                        
                        if data['total_received'] == fragment_count:
                            self.save_file(filename)
                            del self.fragment_data[filename]
                            break

            client_socket.send("FRAGMENT RECEIVED".encode())
        except Exception as e:
            print(f"Error receiving fragment: {e}")
            client_socket.send(f"ERROR {e}".encode())

    def save_file(self, filename):
        file_data = self.fragment_data[filename]['received_fragments']
        file_path = os.path.join(self.save_directory, filename)

        with open(file_path, 'wb') as file:
            for fragment in file_data:
                if fragment:
                    file.write(fragment)

        print(f"File {filename} saved successfully to {file_path}")
    
    def prepare_for_download(self, client_socket, message):
        try:
            _, requested_file = message.split()
            file_path = os.path.join(self.save_directory, requested_file)
            
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"{requested_file} not found on server.")

            file_size = os.path.getsize(file_path)
            fragment_count = (file_size // self.fragment_size) + (1 if file_size % self.fragment_size != 0 else 0)

            client_socket.send(f"FILE {requested_file} {file_size} {fragment_count}".encode())
        except Exception as e:
            print(f"Error preparing file for download: {e}")
            client_socket.send(f"ERROR {e}".encode())

    def send_fragment(self, client_socket, message):
        try:
            _, fragment_info, file_name = message.split()
            fragment_number, fragment_count = map(int, fragment_info.split('/'))

            file_path = os.path.join(self.save_directory, file_name)

            with open(file_path, 'rb') as file:
                file.seek(fragment_number * self.fragment_size)
                fragment = file.read(self.fragment_size)
                client_socket.send(fragment)

            print(f"Fragment {fragment_number + 1} sent for {file_name}")
        except Exception as e:
            print(f"Error sending fragment: {e}")

receiver = FileReceiver(host='localhost', port=11000, save_directory='server_files', max_threads=30)
receiver.start_server()