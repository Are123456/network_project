import socket
import threading

PORT = 5050

clients = {}      
state = {}      
games = {}       
waiting = None   
lock = threading.Lock() 

LINES = [[0, 1, 2], [3, 4, 5], [6, 7, 8],
         [0, 3, 6], [1, 4, 7], [2, 5, 8],
         [0, 4, 8], [2, 4, 6]]


def send(conn, text):
    try:
        conn.sendall((text + "\n").encode())
    except OSError:
        pass   

def has_won(board, mark):
    for line in LINES:
        if board[line[0]] == mark and board[line[1]] == mark and board[line[2]] == mark:
            return True
    return False


def end_game(game):
    for player in [game["X"], game["O"]]:
        del games[player]
        state[player] = "idle"


def handle_client(conn):
    global waiting
    name = None
    try:
        for line in conn.makefile("r", encoding="utf-8", errors="replace"):
            words = line.split()
            if len(words) == 0:
                continue
            command = words[0].upper()

            if command == "QUIT":
                send(conn, "BYE")
                break

            with lock:
                if command == "LOGIN":
                    if name is not None:
                        send(conn, "ERROR ALREADY_LOGGED_IN")
                    elif len(words) != 2 or not words[1].isalnum():
                        send(conn, "ERROR BAD_NAME")
                    elif words[1] in clients:
                        send(conn, "ERROR NAME_TAKEN")
                    else:
                        name = words[1]
                        clients[name] = conn
                        state[name] = "idle"
                        send(conn, "OK welcome " + name)
                        print(name, "logged in")

                elif name is None:
                    send(conn, "ERROR NOT_LOGGED_IN")

                elif command == "LIST":
                    players = []
                    for player in sorted(clients):
                        players.append(player + ":" + state[player])
                    send(conn, "PLAYERS " + ",".join(players))

                elif command == "JOIN":
                    if state[name] != "idle":
                        send(conn, "ERROR ALREADY_IN_GAME")
                    elif waiting is None:
                        waiting = name
                        state[name] = "waiting"
                        send(conn, "WAITING")
                    else:
                        other = waiting
                        waiting = None
                        game = {"board": ["-"] * 9, "X": other, "O": name, "turn": other}
                        games[other] = game
                        games[name] = game
                        state[other] = "playing"
                        state[name] = "playing"
                        send(clients[other], "MATCH " + name + " X")
                        send(clients[other], "YOUR_TURN")
                        send(conn, "MATCH " + other + " O")
                        print("game started:", other, "vs", name)

                elif command == "MOVE":
                    game = games.get(name)
                    if game is None:
                        send(conn, "ERROR NOT_IN_GAME")
                    elif game["turn"] != name:
                        send(conn, "ERROR NOT_YOUR_TURN")
                    elif len(words) != 2 or words[1] not in ["1", "2", "3", "4", "5", "6", "7", "8", "9"]:
                        send(conn, "ERROR BAD_CELL")
                    elif game["board"][int(words[1]) - 1] != "-":
                        send(conn, "ERROR CELL_TAKEN")
                    else:
                        board = game["board"]
                        if game["X"] == name:
                            mark, other = "X", game["O"]
                        else:
                            mark, other = "O", game["X"]
                        board[int(words[1]) - 1] = mark

                        send(conn, "BOARD " + "".join(board))
                        send(clients[other], "BOARD " + "".join(board))

                        if has_won(board, mark):
                            send(conn, "RESULT WIN")
                            send(clients[other], "RESULT LOSE")
                            end_game(game)
                        elif "-" not in board:
                            send(conn, "RESULT DRAW")
                            send(clients[other], "RESULT DRAW")
                            end_game(game)
                        else:
                            game["turn"] = other
                            send(clients[other], "YOUR_TURN")

                else:
                    send(conn, "ERROR UNKNOWN_COMMAND")

    except OSError:
        pass  
    with lock:
        if name is not None:
            if waiting == name:
                waiting = None
            game = games.get(name)
            if game is not None:
                if game["X"] == name:
                    other = game["O"]
                else:
                    other = game["X"]
                end_game(game)
                send(clients[other], "OPPONENT_LEFT")
            del clients[name]
            del state[name]
            print(name, "left")
    conn.close()


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("0.0.0.0", PORT))
    server.listen()
    print("Server listening on port", PORT)

    while True:
        conn, address = server.accept()
        print("New connection from", address)
        thread = threading.Thread(target=handle_client, args=(conn,), daemon=True)
        thread.start()


if __name__ == "__main__":
    main()
