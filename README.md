# Tic-Tac-Toe Network Game (SE239)

A multiplayer Tic-Tac-Toe game over TCP. One server, many clients. Players log in with a name, get matched with another player and play turn by turn.

## Requirements

Python 3.10+ with Tkinter (included with Python on Windows and macOS).

## How to run

1. Start the server:
   ```
   python3 server.py
   ```
   It prints `Server listening on port 5050`.

2. Start a client (repeat in new terminals for more players):
   ```
   python3 client_gui.py
   ```

3. In each client window: type a name, click **Connect**, then **Find match**. When two players are matched, click the board to play.

## Files

| File | Description |
|---|---|
| server.py | TCP server on port 5050, one thread per client |
| client_gui.py | Tkinter GUI client |

## Commands (client to server)

| Command | Meaning |
|---|---|
| LOGIN name | Log in with a username |
| JOIN | Find an opponent |
| MOVE 1-9 | Place your mark on a cell |
| LIST | Show online players and their status |
| QUIT | Disconnect |

## Server replies

| Reply | Meaning |
|---|---|
| OK welcome name | Login accepted |
| WAITING | Waiting for an opponent |
| MATCH opponent X/O | Game started, your mark |
| YOUR_TURN | It is your move |
| BOARD xxxxxxxxx | Current board (- means empty) |
| RESULT WIN/LOSE/DRAW | Game over |
| PLAYERS name:state,... | Answer to LIST |
| OPPONENT_LEFT | Opponent disconnected |
| ERROR reason | Request rejected |
| BYE | Answer to QUIT |
