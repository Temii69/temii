import socket
import threading

class websocketServer:
    def __inti__(self, host='localhost', port= 8080):
        self.host = host
        self.port = port
        self.clients = []
        self.running = False

    def start(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind((self.host, self.port))
        self.sock.listen(5)
        self.running = True


        print(f"web socket have started on {self.host} on port:{self.port}")
        while self.running:
            try:
                client_socket, address = self.sock.accept()
                print(f"New connection from{address}")
                client_thread = threading.Thread(target= self.handle_clients, args=(client_socket, address))
                client_thread.daemon = True
                client_thread.start()
            except Exception as re:
                if self.running:
                    print(f"Error accepting connections {re}")
                    break

    def handle_clients(self, client_socket, address):
        try:
            if self.websocket_handshake(client_socket):
                self.clients.append(client_socket)
                print(f"websocket handshake completed for {address}")
        except Exception as he:
            

    def handshake():
        pass

    def handle_message():
        pass