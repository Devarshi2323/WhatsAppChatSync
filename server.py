import socket
import threading
import datetime
import time

HOST = '127.0.0.1'
PORT = 55555

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

print(f"Server started on {HOST}:{PORT}")

clients = {}   # socket -> username
chat_history = []

def broadcast(message, sender=None, save=True):
    """Send message to all clients except sender."""
    if save and not message.startswith("[FILE_START]"):
        chat_history.append(message)
    for client in list(clients.keys()):
        try:
            if client != sender:
                client.send(message.encode())
        except:
            client.close()
            if client in clients:
                del clients[client]

def send_private(sender_client, target_username, message):
    """Send private message to target and sender only."""
    sender_name = clients[sender_client]
    found = False
    for client, uname in clients.items():
        if uname.lower() == target_username.lower():
            # Send to target and sender
            client.send(f"[Private] {sender_name}: {message}".encode())
            sender_client.send(f"[Private to {uname}]: {message}".encode())
            found = True
            break
    if not found:
        sender_client.send(f"[System]: User '{target_username}' not found.".encode())

def handle(client):
    username = client.recv(1024).decode()
    clients[client] = username
    print(f"{username} connected.")

    # Send chat history
    if chat_history:
        client.send("--- Chat History ---".encode())
        for msg in chat_history:
            time.sleep(0.05)
            client.send(msg.encode())

    broadcast(f"--- {username} joined the chat ---", save=False)

    while True:
        try:
            msg = client.recv(2048)
            if not msg:
                break

            # File transfer
            if msg.startswith(b"[FILE_START]"):
                filename = msg.decode().replace("[FILE_START]", "")
                data_chunks = b""
                while True:
                    data = client.recv(1024)
                    if b"[FILE_END]" in data:
                        data_chunks += data.replace(b"[FILE_END]", b"")
                        break
                    data_chunks += data

                chat_history.append(f"[FILE]: {filename}")

                for c in list(clients.keys()):
                    if c != client:
                        try:
                            c.send(f"[FILE_START]{filename}".encode())
                            time.sleep(0.1)
                            c.send(data_chunks)
                            c.send(b"[FILE_END]")
                        except:
                            c.close()
                            if c in clients:
                                del clients[c]
                continue

            decoded = msg.decode()

            # Handle time sync
            if decoded == "TIME_REQUEST":
                now = datetime.datetime.now().strftime("%H:%M:%S")
                client.send(f"SERVER_TIME:{now}".encode())
                continue

            # Handle private messages specially
            if decoded.startswith("[PRIVATE]"):
                try:
                    _, target, content = decoded.split(":", 2)
                    send_private(client, target.strip(), content.strip())
                    continue
                except:
                    client.send("[System]: Invalid private message format.".encode())
                    continue

            # Normal broadcast
            broadcast(decoded, sender=client)

        except:
            uname = clients.get(client, "Unknown")
            if client in clients:
                del clients[client]
            client.close()
            broadcast(f"--- {uname} left the chat ---", save=False)
            break

def receive():
    print("Server is waiting for connections...")
    while True:
        client, addr = server.accept()
        threading.Thread(target=handle, args=(client,)).start()

if __name__ == "__main__":
    receive()
