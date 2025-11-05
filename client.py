import socket, threading, tkinter, time, datetime, random, os
from tkinter import scrolledtext, simpledialog, filedialog

HOST = '127.0.0.1'
PORT = 55555

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))

root = tkinter.Tk()
root.withdraw()
username = simpledialog.askstring("Username", "Enter your username:", parent=root)
if not username or username.strip() == "":
    username = "Anonymous"
root.deiconify()
client.send(username.encode())

root.title(f"WhatsApp Chat - {username}")
root.geometry("600x540")

chat_box = scrolledtext.ScrolledText(root, state='disabled', wrap='word', font=("Segoe UI", 10))
chat_box.pack(padx=10, pady=10, fill='both', expand=True)

my_color = "#34B7F1"
other_color = "#075E54"
system_color = "gray"
private_color = "#FF69B4"

chat_box.tag_config("self", foreground=my_color, justify="right")
chat_box.tag_config("other", foreground=other_color, justify="left")
chat_box.tag_config("system", foreground=system_color, justify="center")
chat_box.tag_config("private", foreground=private_color, justify="center")

msg_entry = tkinter.Entry(root, width=45)
msg_entry.pack(side=tkinter.LEFT, padx=10, pady=5)

send_btn = tkinter.Button(root, text="Send", command=lambda: send_message())
send_btn.pack(side=tkinter.LEFT, padx=5)

file_btn = tkinter.Button(root, text="Send File", command=lambda: send_file())
file_btn.pack(side=tkinter.LEFT, padx=5)

time_label = tkinter.Label(root, text="Local: -- | Server: --", anchor="e")
time_label.pack(pady=5, fill="x")

local_time = datetime.datetime.now()
drift_per_second = random.uniform(-0.02, 0.02)

def get_local_time():
    global local_time
    local_time += datetime.timedelta(seconds=(1 + drift_per_second))
    return local_time.strftime("%H:%M:%S")

def adjust_local_time(server_time_str):
    global local_time
    try:
        server_time = datetime.datetime.strptime(server_time_str, "%H:%M:%S")
        now = datetime.datetime.now()
        local_time = now + (server_time - now) * 0.5
    except:
        pass

def format_message(sender, msg):
    timestamp = get_local_time()
    return f"{sender}: {msg}  [{timestamp}]"

def send_message():
    msg = msg_entry.get().strip()
    if not msg:
        return
    msg_entry.delete(0, 'end')

    # Detect private format
    if msg.startswith("@") and ":" in msg:
        try:
            target, content = msg[1:].split(":", 1)
            packet = f"[PRIVATE]:{target.strip()}:{content.strip()}"
            client.send(packet.encode())
        except:
            chat_box.config(state='normal')
            chat_box.insert('end', "[System]: Invalid private format. Use @username: message\n\n", "system")
            chat_box.config(state='disabled')
    else:
        full_msg = format_message(username, msg)
        client.send(full_msg.encode())

def send_file():
    filepath = filedialog.askopenfilename()
    if filepath:
        try:
            filename = os.path.basename(filepath)
            client.send(f"[FILE_START]{filename}".encode())
            time.sleep(0.2)
            with open(filepath, "rb") as f:
                while True:
                    data = f.read(1024)
                    if not data: break
                    client.send(data)
                    time.sleep(0.02)
            client.send(b"[FILE_END]")
            chat_box.config(state='normal')
            chat_box.insert('end', f"You sent a file: {filename}\n\n", "self")
            chat_box.config(state='disabled')
        except Exception as e:
            chat_box.config(state='normal')
            chat_box.insert('end', f"Error sending file: {e}\n\n", "system")
            chat_box.config(state='disabled')

def receive_messages():
    while True:
        try:
            msg = client.recv(2048)
            if not msg:
                break
            if msg.startswith(b"[FILE_START]"):
                filename = msg.decode().replace("[FILE_START]", "")
                with open(f"received_{filename}", "wb") as f:
                    while True:
                        data = client.recv(1024)
                        if b"[FILE_END]" in data:
                            f.write(data.replace(b"[FILE_END]", b""))
                            break
                        f.write(data)
                chat_box.config(state='normal')
                chat_box.insert('end', f"📁 File received: received_{filename}\n\n", "other")
                chat_box.config(state='disabled')
                chat_box.yview('end')
                continue

            decoded = msg.decode()
            if decoded.startswith("SERVER_TIME:"):
                server_time = decoded.split(":")[1]
                adjust_local_time(server_time)
                time_label.config(text=f"Local: {get_local_time()} | Server: {server_time}")
                continue

            chat_box.config(state='normal')
            if decoded.startswith("---"):
                chat_box.insert('end', decoded + "\n\n", "system")
            elif decoded.startswith("[Private]") or decoded.startswith("[Private to"):
                chat_box.insert('end', decoded + "\n\n", "private")
            elif decoded.startswith(username + ":"):
                chat_box.insert('end', decoded + "\n\n", "self")
            else:
                chat_box.insert('end', decoded + "\n\n", "other")
            chat_box.config(state='disabled')
            chat_box.yview('end')
        except:
            break

def sync_clock():
    while True:
        time.sleep(5)
        try:
            client.send("TIME_REQUEST".encode())
        except:
            break

threading.Thread(target=receive_messages, daemon=True).start()
threading.Thread(target=sync_clock, daemon=True).start()

root.mainloop()
