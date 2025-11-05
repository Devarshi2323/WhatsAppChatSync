# WhatsApp Chat Sync (Python Tkinter + Socket Programming)

A real-time multi-client chat application built using Python, Tkinter, Socket Programming, and Threading.  
This project demonstrates client-server communication, concurrency, time synchronization using Cristian’s Algorithm, and includes private messaging and file sharing.

---

## Features

| Feature | Description |
|----------|--------------|
| Multi-Client Chat | Multiple users can join and chat simultaneously through threading. |
| Private Messaging | Use `@username:` to send a private message that only the sender and recipient can see. |
| File Sharing | Users can send files to all connected clients. Files are automatically saved with a `received_` prefix. |
| Clock Synchronization | Implements Cristian’s Algorithm to synchronize client clocks with the server every five seconds. |
| Clock Drift Simulation | Each client’s clock drifts slightly to simulate real-world network delay before being corrected. |
| Graphical User Interface | Built with Tkinter, includes a scrollable chat area, color-coded messages, and live local/server time display. |
| Threaded Architecture | Uses separate threads for receiving messages, synchronizing clocks, and managing file transfers. |

---

## How It Works

### Server (server.py)
- Listens for incoming connections using TCP sockets.  
- Creates a new thread for each client connection to enable concurrent messaging.  
- Maintains a list of connected clients and broadcasts messages or files to all except the sender.  
- Responds to clock synchronization requests by sending the current server time.  
- Detects private messages (tagged as `[PRIVATE]`) and routes them only between the sender and target client.

### Client (client.py)
- Connects to the server and allows the user to set a username.  
- Opens a Tkinter chat interface for sending and receiving messages or files.  
- Displays messages in different colors for clarity:  
  - Your messages: light blue (#34B7F1)  
  - Others’ messages: dark blue (#075E54)  
  - System notifications: gray  
  - Private messages: pink (#FF69B4)  
- Sends a `TIME_REQUEST` every five seconds to resynchronize its local clock with the server.  
- Supports file upload, private messages, and displays timestamps on all messages.

---

## Usage and Testing

### 1. Run the Server
Open a terminal and run:
```
python server.py
```
You will see:
```
Server started on 127.0.0.1:55555
Waiting for clients...
```

### 2. Start Multiple Clients
Open two or three separate terminals (or VS Code terminals) and run:
```
python client.py
```
When prompted, enter unique usernames such as:
```
Devarshi
Darsh
```

### 3. Send a Public Message
Type a message and press Enter or click Send.  
All clients will see the message instantly.

### 4. Send a Private Message
Type:
```
@Darsh: Hello, this is a private message
```
Only the sender (Devarshi) and the target (Darsh) will see the message.  
Other users will not see it.

### 5. Send a File
Click the “Send File” button and select any file from your computer.  
All clients will receive a copy of the file named:
```
received_filename.ext
```

### 6. Observe Clock Synchronization
At the bottom of the window, you will see both your local and server times displayed.  
The client clock drifts slightly but is corrected every five seconds by the server time.

---

## Architecture Overview

```
          ┌───────────────────────────┐
          │         SERVER            │
          │  - Accept clients         │
          │  - Broadcast messages     │
          │  - Handle files/time sync │
          └──────────┬────────────────┘
                     │
     ┌───────────────┼──────────────────┐
     │                                   │
┌────────────┐                   ┌────────────┐
│  CLIENT 1  │                   │  CLIENT 2  │
│  Tkinter UI│                   │  Tkinter UI│
│  Threads   │                   │  Threads   │
└────────────┘                   └────────────┘
                     │
                ┌────────────┐
                │  CLIENT 3  │
                │  Tkinter UI│
                │  Threads   │
                └────────────┘
```

---

## Technologies Used

- Python 3.10 or higher  
- Tkinter (Graphical User Interface)  
- Socket Programming (TCP)  
- Threading  
- Datetime and Time libraries

---

## Project Files

| File | Description |
|------|--------------|
| server.py | Handles client connections, broadcasting, private messaging, and time synchronization. |
| client.py | GUI chat application with messaging, file sending, and clock synchronization. |
| report.docx | One-page technical report describing design and implementation. |

---

## Authors

- Devarshi Patel  
- Darsh Patel

---

This project demonstrates reliable, concurrent, and synchronized communication between distributed clients using Python socket programming, threading, and GUI design principles. It meets all the functional and technical requirements outlined in the assignment brief.
