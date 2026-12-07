import socket
import threading
import queue
import tkinter as tk


class Client:
    def __init__(self):
        self.sock = None
        self.messages = queue.Queue()

        self.window = tk.Tk()
        self.window.title("Tic-Tac-Toe")

        self.name_box = tk.Entry(self.window)
        self.name_box.pack()
        tk.Button(self.window, text="Connect", command=self.connect).pack()
        tk.Button(self.window, text="Find match", command=lambda: self.send("JOIN")).pack()
        tk.Button(self.window, text="Who's online", command=lambda: self.send("LIST")).pack()
        tk.Button(self.window, text="Quit", command=self.quit).pack()

        board = tk.Frame(self.window)
        board.pack()
        self.cells = []
        for i in range(9):
            cell = tk.Button(board, text="", width=4, height=2,
                             command=lambda n=i + 1: self.send("MOVE " + str(n)))
            cell.grid(row=i // 3, column=i % 3)
            self.cells.append(cell)

        self.status = tk.Label(self.window, text="Not connected")
        self.status.pack()

        self.window.after(100, self.check_messages)
        self.window.mainloop()

    def connect(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.connect(("127.0.0.1", 5050))
        threading.Thread(target=self.receive, daemon=True).start()
        self.send("LOGIN " + self.name_box.get())

    def receive(self):
        try:
            for line in self.sock.makefile("r"):
                self.messages.put(line.strip())
        except OSError:
            pass
        self.messages.put("DISCONNECTED")

    def send(self, text):
        if self.sock is not None:
            self.sock.sendall((text + "\n").encode())

    def quit(self):
        if self.sock is not None:
            self.send("QUIT")
            self.sock.close()
        self.window.destroy()

    def check_messages(self):
        while not self.messages.empty():
            self.show(self.messages.get())
        self.window.after(100, self.check_messages)

    def show(self, message):
        words = message.split()
        if words[0] == "BOARD":
            for i in range(9):
                mark = words[1][i]
                if mark == "-":
                    mark = ""
                self.cells[i].config(text=mark)
        elif words[0] == "MATCH":
            for cell in self.cells:
                cell.config(text="")
            self.status.config(text="Playing against " + words[1] + ", you are " + words[2])
        elif words[0] == "YOUR_TURN":
            self.status.config(text="Your turn")
        elif words[0] == "RESULT":
            self.status.config(text="Game over: " + words[1])
        else:
            self.status.config(text=message)


Client()
