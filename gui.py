import pygame

class Timer:
    def __init__(self, duration, callback):
        self.duration = duration * 1000  # Duration in seconds
        self.callback = callback         # Function to call after duration
        self.start_time = None           # Start time in milliseconds
        self.active = False              # Timer status

    def start(self):
        self.start_time = pygame.time.get_ticks()
        self.active = True

    def update(self):
        if self.active:
            elapsed_time = pygame.time.get_ticks() - self.start_time
            if elapsed_time >= self.duration:
                if self.callback is not None:
                    self.callback()  
                self.active = False  # Stop the timer

    def reset(self):
        self.start_time = None
        self.active = False


class Button(pygame.sprite.Sprite):
    def __init__(
            self,
            pos = (100, 100),
            size = (100, 40),
            
            draw_text = True,
            text = 'test',
            font_size = 30,
            text_col = (255,255,255,255),
            
            timer_duration = 1,     # in seconds
            call_func = None,
            
            top_col = (200, 100, 200, 255),
            top_col_hovered = (200, 200, 200, 255),
            bottom_col = (150, 50, 150, 255),
            bottom_col_hovered = (150, 150, 150, 255),
            top_col_pushed = (250, 150, 250, 255),
            bottom_col_pushed = (200, 100, 200, 255),
            *groups: tuple[pygame.sprite.Group]):
        
        super().__init__(*groups)

        self.top_col = top_col
        self.top_col_hovered = top_col_hovered
        self.bottom_col = bottom_col
        self.bottom_col_hovered = bottom_col_hovered
        self.top_col_pushed = top_col_pushed
        self.bottom_col_pushed = bottom_col_pushed
        
        self.timer = Timer(timer_duration, None)
        self.call_func = call_func
        
        self.draw_text = draw_text
        self.text = text
        self.text_col = text_col
        self.font_size = font_size
        if self.draw_text:
            self.font = pygame.Font(None, self.font_size)

        self.image = pygame.Surface(size, pygame.SRCALPHA)
        self.rect = self.image.get_frect(topleft=pos)

        self.pos = pos
        self.size = size        

        self.setup()

    def setup(self):
        self.bottom_rect = pygame.FRect(0, 8, self.size[0], self.size[1] - 8)
        self.top_rect = pygame.FRect(0, 0, self.size[0], self.size[1] - 8)
        self.hovering = False
        self.pushed = False

        self.draw_button()

    def draw_text_on_top(self):
        if self.draw_text:
            text_surf = self.font.render(self.text, True, self.text_col)
            text_rect = text_surf.get_frect(center = self.top_rect.center)
            self.image.blit(text_surf, text_rect)
    
    def draw_button(self):
        self.image.fill((0, 0, 0, 0))

        if self.pushed:
            self.top_rect.topleft = (0, 8)                
            pygame.draw.rect(self.image, self.bottom_col_pushed, self.bottom_rect, 0, 5)
            pygame.draw.rect(self.image, self.top_col_pushed, self.top_rect, 0, 5)
            self.draw_text_on_top()
            if not self.timer.active:
                self.timer.start()
                if self.call_func is not None: self.call_func()
            
        elif self.hovering:
            self.top_rect.topleft = (0, 0)
            pygame.draw.rect(self.image, self.bottom_col_hovered, self.bottom_rect, 0, 5)
            pygame.draw.rect(self.image, self.top_col_hovered, self.top_rect, 0, 5)
            self.draw_text_on_top()
            
        else:
            self.top_rect.topleft = (0, 0)
            pygame.draw.rect(self.image, self.bottom_col, self.bottom_rect, 0, 5)
            pygame.draw.rect(self.image, self.top_col, self.top_rect, 0, 5)
            self.draw_text_on_top()

    def update(self, *args):
        mpos = pygame.mouse.get_pos()
        mdown = pygame.mouse.get_pressed()[0]

        if self.rect.collidepoint(mpos):
            if mdown:
                self.pushed = True
                self.hovering = False
            else: 
                self.pushed = False
                self.hovering = True
        else:
            self.pushed = False
            self.hovering = False

        self.draw_button()
        self.timer.update()


