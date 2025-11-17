# Tic-Tac-Toe-Multiplayer

A simple two-player Tic-Tac-Toe game using Pygame, raw TCP sockets, and a lightweight custom protocol.

# Description

This project implements a turn-based Tic-Tac-Toe game where two local game instances communicate through a TCP socket connection.
One instance acts as the server (X) and the other as the client (O).
All moves, restarts, and game states are synchronized through a small custom message protocol.

The game provides a simple GUI built with Pygame, including buttons for connecting, starting, restarting, and quitting.

# Installation
- Clone this repo.
- Install my [pygame_template](https://github.com/FINN-2005/pygame_template).
  ```bash
  pip install git+https://github.com/FINN-2005/pygame_template.git
  ```

# Usage
This game only works on localhost.
To play:

- Run two separate instances of the program:
  ```bash
  python main.py
  python main.py
  ```
- In one window, press Change Mode until it shows Server, then press Connect.
- In the other window, press Change Mode until it shows Client, then press Connect.
- Once connected, press Play to start the game.
- Take turns clicking tiles—moves are automatically synchronized.
- Use Restart or Quit to reset or exit both games.
