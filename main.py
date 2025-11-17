from pygame_template import *
from gui import Button
import socket, threading

HEADER = 64
PORT = 5050
SERVER = socket.gethostbyname(socket.gethostname())
ADDR = SERVER, PORT
FORMAT = 'utf-8'
DISCONNECT_MESSAGE = '!DISCONNECT'


FONT = get_Font(90)
FONT_small = get_Font(50)


class Game_Board(Sprite):
    def __init__(self, tile_size, parent, *groups):
        super().__init__(*groups)
        self.tile_size = tile_size
        self.parent = parent
        self.image = pygame.Surface((self.tile_size*3,)*2, pygame.SRCALPHA)
        self.rect = self.image.get_frect(topleft = (0,0))

        self.symbol_layer = pygame.Surface((self.tile_size*3,)*2, pygame.SRCALPHA)

        # draw grid
        self.image.fill(Color.lightgray)

        pygame.draw.line(self.image, Color.white, (self.tile_size,0), (self.tile_size,self.tile_size*3), 8)
        pygame.draw.line(self.image, Color.white, (self.tile_size*2,0), (self.tile_size*2,self.tile_size*3), 8)
        pygame.draw.line(self.image, Color.white, (0,self.tile_size), (self.tile_size*3,self.tile_size), 8)
        pygame.draw.line(self.image, Color.white, (0,self.tile_size*2), (self.tile_size*3,self.tile_size*2), 8)

        pygame.draw.line(self.image, Color.black, (self.tile_size,0), (self.tile_size,self.tile_size*3), 5)
        pygame.draw.line(self.image, Color.black, (self.tile_size*2,0), (self.tile_size*2,self.tile_size*3), 5)
        pygame.draw.line(self.image, Color.black, (0,self.tile_size), (self.tile_size*3,self.tile_size), 5)
        pygame.draw.line(self.image, Color.black, (0,self.tile_size*2), (self.tile_size*3,self.tile_size*2), 5)


        self.tiles = [' ']*9
        self.state_changed = True
        self.game_started = False
        self.player_symbol = 'O'
        self.is_server = False
        self.turn = 'server'
        self.add_win_screen = False
        self.add_lose_screen = False

    def change_state(self):
        self.symbol_layer.fill((0,0,0,0))
        for i, c in enumerate(self.tiles):
            
            x = int(i % 3) * self.tile_size + self.tile_size / 2 
            y = int(i // 3) * self.tile_size + self.tile_size / 2

            font_img = FONT.render(c, True, Color.black)
            font_rect = font_img.get_frect(center=(x,y))
            self.symbol_layer.blit(font_img, font_rect)

        self.state_changed = False

    def draw(self,screen):
        screen.blit(self.image,self.rect)
        screen.blit(self.symbol_layer,self.rect)

    def register_inputs(self):
        if pygame.mouse.get_just_pressed()[0]:
            mpos = V2(pygame.mouse.get_pos())
            if not self.rect.collidepoint(mpos): return

            tile_x = int(mpos.x // self.tile_size)
            tile_y = int(mpos.y // self.tile_size)
            index = tile_y * 3 + tile_x

            if self.tiles[index] == ' ':
                self.tiles[index] = 'X' if self.is_server else 'O'
                self.state_changed = True

                if self.is_server: self.parent.send_message_to_client(f'move:{index}:X')
                else: self.parent.send_message_to_server(f'move:{index}:O')

                self.turn = 'client' if self.turn == 'server' else 'server'

            if self.is_server:
                match self.parent.check_winner(self.tiles):     # can be X, O, draw, None
                    case 'X':
                        self.parent.send_message_to_client('status:X_won')
                        self.parent.win = True
                        self.add_win_screen = True
                    case 'O':
                        self.parent.send_message_to_client('status:O_won')
                        self.parent.win = False
                        self.add_lose_screen = True

                    case 'draw':
                        self.parent.send_message_to_client('status:draw')
                        self.parent.win = False
                        self.add_lose_screen = True



    def update(self, dt):
        if self.state_changed: self.change_state()
        if self.game_started and not self.parent.win: 
            if self.turn == 'server':
                if self.is_server:
                    self.register_inputs()
            elif self.turn == 'client':
                if not self.is_server:
                    self.register_inputs()
        if not self.game_started:
            if self.parent.win and self.add_win_screen:
                self.groups()[0].add(Text(pos=(720 + 15, 270), text='You Win!', color=Color.gold))
                self.add_win_screen = False
            elif not self.parent.win and self.add_lose_screen:
                self.groups()[0].add(Text(pos=(720 + 15, 270), text='You Lose!', color=Color.maroon))
                self.add_lose_screen = False



class Text(Sprite):
    def __init__(self,pos=(100,100), text='test', color=Color.white, *groups):
        super().__init__(*groups)
        self.text = text
        self.pos = pos
        self.color = color

    def draw(self, screen):
        img = FONT_small.render(self.text() if callable(self.text) else self.text, True, self.color)
        rect = img.get_frect(topleft=self.pos)
        screen.blit(img, rect)



class run(APP):
    def setup(self):
        
        #   G A M E   S T U F F

        right_side_width = 1280 - 720 
        buttons_x = 720 + 15
        button_width = right_side_width - 30

        half_button_width = button_width / 2 - 7.5
        half_button_x_left = buttons_x 
        half_button_x_right = buttons_x + half_button_width + 15

        self.game_board = Game_Board(720/3, self)
        self.group = Group(
            # left side
            self.game_board,
            
            # right side
            Text(pos=(buttons_x, 20), text=lambda: 'Status: ' + ('Connected' if self.other_player_joined else 'Disconnected')),
            Text(pos=(buttons_x, 70), text=lambda: 'Mode: ' + ('Server' if self.is_server else 'Client')),
            Text(pos=(buttons_x, 120), text=lambda: 'Game: ' + ('Started' if self.game_board.game_started else 'Stopped')),
            Text(pos=(buttons_x, 170), text=lambda: 'Playing as: ' + ('X' if self.is_server else 'O')),
            Text(pos=(buttons_x, 220), text=lambda: 'Turn: ' + self.game_board.turn),

            Button(
                call_func=self.change_mode, 
                text='Change Mode',
                size=(button_width, 50), 
                pos=(buttons_x, 380), 
                top_col=(255, 143, 186, 255),
                bottom_col=(199, 111, 145, 255),
                timer_duration=0.3
            ),
            Button(
                call_func=self.setup_network_connection, 
                text='Connect', 
                size=(button_width, 50), 
                pos=(buttons_x, 450), 
                top_col=(255, 143, 186, 255),
                bottom_col=(199, 111, 145, 255),
                timer_duration=0.5
            ),
            Button(
                call_func=self.start_game, 
                text='Play', 
                size=(half_button_width, 50), 
                pos=(half_button_x_left, 520), 
                top_col=(255, 143, 186, 255),
                bottom_col=(199, 111, 145, 255),
                timer_duration=0.5
            ),
            Button(
                call_func=self.restart_game, 
                text='Restart', 
                size=(half_button_width, 50), 
                pos=(half_button_x_right, 520), 
                top_col=(255, 143, 186, 255),
                bottom_col=(199, 111, 145, 255),
                timer_duration=0.5
            ),
            Button(
                call_func=self.quit_both_games, 
                size=(button_width, 50), 
                pos=(buttons_x, APP.H - 100), 
                text='Quit', 
                top_col=(255, 122, 122, 255),
                bottom_col=(191, 92, 92, 255),
                top_col_hovered=(255, 0, 0, 255),
                bottom_col_hovered=(191, 0, 0, 255),
                top_col_pushed=(255, 122, 122, 255),
                bottom_col_pushed=(191, 92, 92, 255),
                timer_duration=0.5
            ),
        )
        
        self.win = False

        #   N E T W O R K I N G   S T U F F

        self.multiplayer_started = False      
        self.other_player_joined = False  
        self.is_server = False

    def draw(self):
        self.group.draw()

    def update(self):
        self.group.update(self.dt)

    def evaluate_message(self, msg):
        if msg.startswith('move:'):
            index, symbol = msg.split(':')[1:]
            index = int(index)

            if self.is_server:
                self.game_board.tiles[index] = symbol
                self.game_board.state_changed = True
                match self.check_winner(self.game_board.tiles):     # can be X, O, draw, None
                    case 'X':
                        self.send_message_to_client('status:X_won')
                        self.win = True
                        self.game_board.add_win_screen = True
                    case 'O':
                        self.send_message_to_client('status:O_won')
                        self.win = False
                        self.game_board.add_lose_screen = True
                    case 'draw':
                        self.send_message_to_client('status:draw')
                        self.win = False
                        self.game_board.add_lose_screen = True
                    case _:
                        self.game_board.turn = 'client' if self.game_board.turn == 'server' else 'server'

            else:
                self.game_board.tiles[index] = symbol
                self.game_board.state_changed = True
                self.game_board.turn = 'client' if self.game_board.turn == 'server' else 'server'
        elif msg.startswith('status:'):
            status = msg.split(':')[1]
            match status:
                case 'X_won':
                    self.win = False
                    self.game_board.add_lose_screen = True
                case 'O_won':
                    self.win = True
                    self.game_board.add_win_screen = True

                case 'draw':
                    self.win = False
                    self.game_board.add_lose_screen = True
                    

    def check_winner(self, tiles):
        win_combinations = [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]]
        for combo in win_combinations:
            a, b, c = combo
            if tiles[a] != ' ' and tiles[a] == tiles[b] == tiles[c]: return tiles[a]  # Return the winning symbol ('X' or 'O')
        if ' ' not in tiles: return 'draw'
        return None

    def start_game_other(self):
        self.game_board.game_started = True

    def restart_other(self):
        self.game_board.tiles = [' '] * 9
        self.game_board.state_changed = True
        self.game_board.turn = 'server'
        self.win = False
        self.game_board.add_win_screen = False
        self.game_board.add_lose_screen = False
        self.game_board.game_started = False

        for spr in self.group.sprites():
            if isinstance(spr, Text) and spr.text in ['You Win!', 'You Lose!']:
                spr.kill()
                break

        self.start_game_other()



    # |<================ B U T T   S T U F F ================>|

    def quit_both_games(self):
        if self.other_player_joined:
            if not self.is_server: self.send_message_to_server('_quit_')
            else: self.send_message_to_client('_quit_')
        self.quit()

    def change_mode(self):
        if not self.multiplayer_started:
            self.is_server = not self.is_server
            self.game_board.is_server = self.is_server
    
    def start_game(self):
        if not self.game_board.game_started:
            self.game_board.game_started = True
            if self.is_server:
                self.send_message_to_client('_game_started_')
            else:
                self.send_message_to_server('_game_started_')

    def restart_game(self):
        if self.multiplayer_started:
            if self.is_server: self.send_message_to_client('_restart_')
            else: self.send_message_to_server('_restart_')
            self.restart_other()
            self.start_game()


    # |<================ N E T W O R K I N G   S T U F F ================>|

    def quit(self):
        self.running = False

    def setup_network_connection(self):
        if not self.multiplayer_started:
            self.multiplayer_started = True
            if self.is_server:
                threading.Thread(target=self.start_server, daemon=True).start()
            else:
                threading.Thread(target=self.connect_to_server, daemon=True).start()

    def start_server(self):
        if self.multiplayer_started:
            self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server.bind(ADDR)
            self.server.listen()
            print('SERVER RUNNING, ADDR:', ADDR)
            conn, addr = self.server.accept()
            print('CLIENT CONNECTED:', addr)
            self.other_player_joined = True
            self.conn = conn
            threading.Thread(target=self.handle_client, args=(conn, addr), daemon=True).start()

    def connect_to_server(self):
        if self.multiplayer_started:
            self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client.connect(ADDR)
            print('CLIENT CONNECTED TO SERVER')
            self.other_player_joined = True
            threading.Thread(target=self.listen_to_server, daemon=True).start()

    def send_message_to_server(self, msg='heyya bitches'):
        if self.multiplayer_started:
            message = msg.encode(FORMAT)
            msg_len = len(msg)
            send_len = str(msg_len).encode(FORMAT)
            send_len += b' ' * (HEADER - len(send_len))
            self.client.send(send_len)
            self.client.send(message)

    def send_message_to_client(self, msg='heyya bitches'):
        if self.multiplayer_started:
            message = msg.encode(FORMAT)
            msg_len = len(msg)
            send_len = str(msg_len).encode(FORMAT)
            send_len += b' ' * (HEADER - len(send_len))
            self.conn.send(send_len)
            self.conn.send(message)

    def listen_to_server(self):
        if self.multiplayer_started:
            try:
                while True:
                    msg_len = self.client.recv(HEADER).decode(FORMAT)
                    if msg_len:
                        msg_len = int(msg_len)
                        msg = self.client.recv(msg_len).decode(FORMAT)
                        print(f"[SERVER] {msg}")

                        if msg in [DISCONNECT_MESSAGE, '_quit_']:
                            print("[CLIENT] Quit signal received.")
                            self.quit()
                            break

                        if self.game_board.game_started:
                            self.evaluate_message(msg)
                        elif msg == '_game_started_':
                            self.start_game_other()
                        elif msg == '_restart_':
                            self.restart_other()
                            print('restarted client')


            except Exception as e:
                print("[CLIENT ERROR]", e)
                self.quit()

    def handle_client(self, conn, addr):
        if self.multiplayer_started:
            try:
                connected = True
                while connected:
                    msg_len = conn.recv(HEADER).decode(FORMAT)
                    if msg_len:
                        msg_len = int(msg_len)    
                        msg = conn.recv(msg_len).decode(FORMAT)
                        if msg == DISCONNECT_MESSAGE or msg == '_quit_': 
                            connected = False
                            self.quit()
                        print(f"[CLIENT] {msg}")
                        if self.game_board.game_started:
                            self.evaluate_message(msg)
                        elif msg == '_game_started_':
                            self.start_game_other()
                        elif msg == '_restart_':
                            self.restart_other()
                            print('restarted server')


            except Exception as e:
                print('Server disconnected:', e)
                conn.close()

run()
