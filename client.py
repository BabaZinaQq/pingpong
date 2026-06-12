from pygame import *
import socket
import json
from threading import Thread

import settings

# ---ПУГАМЕ НАЛАШТУВАННЯ ---
WIDTH, HEIGHT = 800, 600
init()
screen = display.set_mode((WIDTH, HEIGHT))
clock = time.Clock()
display.set_caption("Пінг-Понг")
# ---СЕРВЕР ---
def connect_to_server():
    while True:
        try:
            client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client.connect(('localhost', 8080)) # ---- Підключення до сервера
            buffer = ""
            game_state = {}
            my_id = int(client.recv(24).decode())
            return my_id, game_state, buffer, client
        except:
            pass


def receive():
    global buffer, game_state, game_over
    while not game_over:
        try:
            data = client.recv(1024).decode()
            buffer += data
            while "\n" in buffer:
                packet, buffer = buffer.split("\n", 1)
                if packet.strip():
                    game_state = json.loads(packet)
        except:
            game_state["winner"] = -1
            break

# --- ШРИФТИ ---
font_win = font.Font(None, 72)
font_main = font.Font(None, 36)
# --- ЗОБРАЖЕННЯ ----
BG_IMG = transform.scale(image.load('images/Board.png'), (WIDTH, HEIGHT))
PLAYER1_IMG = transform.scale(image.load('images/Player1.png'), (20, 100))
PLAYER2_IMG = transform.scale(image.load('images/Player2.png'), (20, 100))
BALL_IMG = transform.scale(image.load('images/Ball.png'), (20, 20))
SCORE_BAR_LEFT = transform.scale(image.load('images/ScoreBar.png'), (350, 60))
SCORE_BAR_RIGHT = transform.flip(transform.scale(image.load('images/ScoreBar.png'), (350, 60)), True, False)
ball_motion_img = transform.scale(image.load('images/BallMotion.png'), (50, 35))
# --- ЗВУКИ ---
is_start_play_music = False
lose_sound_played = False
win_sound_played = False
mixer.init()
mixer.music.load('sounds/music.mp3')
WALL_HIT_SOUND = mixer.Sound('sounds/Fire 2.mp3')
PLATFORM_HIT_SOUND = mixer.Sound('sounds/Fire 4.mp3')
LOSE_SOUND = mixer.Sound('sounds/Game Over.mp3')
WALL_HIT_SOUND.set_volume(settings.volume)
PLATFORM_HIT_SOUND.set_volume(settings.volume)
LOSE_SOUND.set_volume(settings.volume)
# --- ГРА ---
game_over = False
winner = None
you_winner = None
my_id, game_state, buffer, client = connect_to_server()
Thread(target=receive, daemon=True).start()
while True:
    for e in event.get():
        if e.type == QUIT:
            exit()

    if "countdown" in game_state and game_state["countdown"] > 0:
        screen.fill((0, 0, 0))
        countdown_text = font.Font(None, 72).render(str(game_state["countdown"]), True, (255, 255, 255))
        screen.blit(countdown_text, (WIDTH // 2 - 20, HEIGHT // 2 - 30))
        display.update()
        continue  # Не малюємо гру до завершення відліку

    if "winner" in game_state and game_state["winner"] is not None:
        screen.fill((20, 20, 20))

        if you_winner is None:  # Встановлюємо тільки один раз
            if game_state["winner"] == my_id:
                you_winner = True
            else:
                you_winner = False

        if you_winner:
            text = "Ти переміг!"
        else:
            text = "Пощастить наступним разом!"

        win_text = font_win.render(text, True, (255, 215, 0))
        text_rect = win_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        screen.blit(win_text, text_rect)

        text = font_win.render('К - рестарт', True, (255, 215, 0))
        text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 120))
        screen.blit(text, text_rect)

        display.update()
        continue  # Блокує гру після перемоги

    if game_state:
        screen.fill((30, 30, 30))
        draw.rect(screen, (0, 255, 0), (20, game_state['paddles']['0'], 20, 100))
        draw.rect(screen, (255, 0, 255), (WIDTH - 40, game_state['paddles']['1'], 20, 100))
        draw.circle(screen, (255, 255, 255), (game_state['ball']['x'], game_state['ball']['y']), 10)
        score_text = font_main.render(f"{game_state['scores'][0]} : {game_state['scores'][1]}", True, (255, 255, 255))
        screen.blit(score_text, (WIDTH // 2 - 25, 20))

        if game_state['sound_event']:
            if game_state['sound_event'] == 'wall_hit':
                # звук відбиття м'ячика від стін
                pass
            if game_state['sound_event'] == 'platform_hit':
                # звук відбиття м'ячика від платформи
                pass

    else:
        wating_text = font_main.render(f"Очікування гравців...", True, (255, 255, 255))
        screen.blit(wating_text, (WIDTH // 2 - 25, 20))

    display.update()
    clock.tick(60)

    keys = key.get_pressed()  # (или pygame.key.get_pressed(), если ты исправил импорт)

    # Управление для левого игрока (ID = 0)
    if my_id == 0:
        if keys[K_w]:
            client.send(b"UP")
        elif keys[K_s]:
            client.send(b"DOWN")

    # Управление для правого игрока (ID = 1)
    elif my_id == 1:
        if keys[K_UP]:  # Стрелочка вверх
            client.send(b"UP")
        elif keys[K_DOWN]:  # Стрелочка вниз
            client.send(b"DOWN")

from pygame import *

WHITE = (255, 255, 255)
PURPLE = (142, 36, 108)
BLUE = (85, 118, 201)
ORANGE = (225, 108, 68)
GRAY = (30, 30, 30)


class Settings:
    def __init__(self):
        self.music_enabled = True
        self.volume = 0.5
        self.host = "localhost"
        self.port = "8081"


# --- МУЗИЧНІ ФУНКЦІЇ ---
def apply_volume(settings):
    mixer.music.set_volume(settings.volume)


def toggle_music(settings):
    settings.music_enabled = not settings.music_enabled
    if settings.music_enabled:
        mixer.music.set_volume(settings.volume)
        mixer.music.play(-1)
    else:
        mixer.music.stop()


def increase_volume(settings):
    settings.volume = max(0, min(1, settings.volume + 0.05))
    apply_volume(settings)


def decrease_volume(settings):
    settings.volume = max(0, min(1, settings.volume - 0.05))
    apply_volume(settings)


class SettingsItem:
    def __init__(self, label, kind, rect, get_value, set_value=None, set_value_up=None, set_value_down=None):
        self.label = label
        self.kind = kind  # 'slider', 'toggle', 'text', 'action'
        self.rect = rect
        self.get_value = get_value
        self.set_value = set_value
        self.set_value_up = set_value_up
        self.set_value_down = set_value_down
        self.editing = False

    def draw(self, screen, font, selected):
        bg_color = ORANGE if selected else PURPLE if self.kind != 'slider' else BLUE
        draw.rect(screen, bg_color, self.rect,
                  border_top_left_radius=20 if self.label == "Гучність" else 0,
                  border_top_right_radius=20 if self.label == "Гучність" else 0,
                  border_bottom_left_radius=20 if self.label == "Назад" else 0,
                  border_bottom_right_radius=20 if self.label == "Назад" else 0)

        value = self.get_value()
        text = f"{self.label}: {value}" if self.kind != "toggle" else f"{self.label}: {'Так' if value else 'Ні'}"
        label_surface = font.render(text, True, WHITE)
        screen.blit(label_surface, label_surface.get_rect(center=self.rect.center))


def settings_loop(screen, screen_width, screen_height, settings: Settings):
    font_obj = font.SysFont("Arial", 36)
    gap = 10
    button_height = 70
    button_width = 500
    center_x = (screen_width - button_width) // 2
    total_height = 5 * button_height + 4 * gap
    start_y = (screen_height - total_height) // 2

    input_buffer = {"host": settings.host, "port": settings.port}
    editing_field = None

    # --- ЕЛЕМЕНТИ МЕНЮ ---
    items = [
        SettingsItem(
            "Гучність", "slider",
            Rect(center_x, start_y + 0 * (button_height + gap), button_width, button_height),
            get_value=lambda: f"{int(settings.volume * 100)}%",
            set_value_up=lambda: increase_volume(settings),
            set_value_down=lambda: decrease_volume(settings)
        ),
        SettingsItem(
            "Музика", "toggle",
            Rect(center_x, start_y + 1 * (button_height + gap), button_width, button_height),
            get_value=lambda: settings.music_enabled,
            set_value=lambda: toggle_music(settings)
        ),
        SettingsItem(
            "Host", "text",
            Rect(center_x, start_y + 2 * (button_height + gap), button_width, button_height),
            get_value=lambda: input_buffer["host"],
            set_value=None
        ),
        SettingsItem(
            "Port", "text",
            Rect(center_x, start_y + 3 * (button_height + gap), button_width, button_height),
            get_value=lambda: input_buffer["port"],
            set_value=None
        ),
        SettingsItem(
            "Назад", "action",
            Rect(center_x, start_y + 4 * (button_height + gap), button_width, button_height),
            get_value=lambda: "",
            set_value=None
        )
    ]

    selected = 0
    clock_obj = time.Clock()
    MENU_CHOICE_SOUND = mixer.Sound('sounds/Menu Choice.mp3')

    while True:
        screen.fill(GRAY)