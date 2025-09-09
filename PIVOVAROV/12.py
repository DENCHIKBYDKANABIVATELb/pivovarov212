import tkinter as tk
import random
import time

# Константы
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 400
GROUND_Y = SCREEN_HEIGHT - 70
STEVE_X = 150  # Стив всегда слева, смотрит вправо — мир движется влево
STEVE_WIDTH = 50
STEVE_HEIGHT = 60
INITIAL_SPEED = 4
SPEED_INCREMENT = 0.002  # Ускорение сильнее, чем раньше — будет ощущаться
SPAWN_DELAY = 90
GRAVITY = 1
JUMP_STRENGTH = -15

class Game:
    def __init__(self, root):
        self.root = root
        self.root.title("Minecraft Steve Runner — Side View")
        self.canvas = tk.Canvas(root, width=SCREEN_WIDTH, height=SCREEN_HEIGHT, bg="#87CEEB")
        self.canvas.pack()

        # Привязка клавиш
        self.root.bind("<KeyPress>", self.on_key_press)
        self.root.bind("<KeyRelease>", self.on_key_release)
        self.keys_pressed = set()

        # Инициализация
        self.reset_game()
        self.game_loop()

    def reset_game(self):
        self.steve_y = GROUND_Y - STEVE_HEIGHT
        self.steve_vel_y = 0
        self.is_jumping = False
        self.on_ground = True
        self.lives = 1
        self.score = 0
        self.game_speed = INITIAL_SPEED
        self.obstacles = []
        self.spawn_timer = 0
        self.animation_step = 0
        self.game_over = False
        self.last_time = time.time()

        # Земля
        self.canvas.create_rectangle(0, GROUND_Y, SCREEN_WIDTH, SCREEN_HEIGHT, fill="#8B4513", tags="ground")

    def on_key_press(self, event):
        self.keys_pressed.add(event.keysym)

    def on_key_release(self, event):
        self.keys_pressed.discard(event.keysym)

    def update_steve(self):
        # Гравитация
        if self.is_jumping:
            self.steve_vel_y += GRAVITY
            self.steve_y += self.steve_vel_y
            if self.steve_y >= GROUND_Y - STEVE_HEIGHT:
                self.steve_y = GROUND_Y - STEVE_HEIGHT
                self.steve_vel_y = 0
                self.is_jumping = False
                self.on_ground = True

        # Прыжок на SPACE
        if "space" in self.keys_pressed and self.on_ground:
            self.steve_vel_y = JUMP_STRENGTH
            self.is_jumping = True
            self.on_ground = False
            self.keys_pressed.discard("space")

        # Анимация бега (если на земле)
        if not self.is_jumping:
            self.animation_step = (self.animation_step + 1) % 20

    def spawn_obstacle(self):
        obs_type = random.choices(["block", "creeper", "tree"], weights=[0.5, 0.3, 0.2])[0]
        obstacle = {
            "type": obs_type,
            "x": SCREEN_WIDTH + random.randint(50, 200),  # спавн справа за экраном
            "passed": False
        }
        if obs_type == "block":
            obstacle["y"] = GROUND_Y - 50
            obstacle["height"] = 50
            obstacle["width"] = 50
        elif obs_type == "creeper":
            obstacle["y"] = GROUND_Y - 70
            obstacle["height"] = 70
            obstacle["width"] = 40
        else:  # tree
            obstacle["y"] = GROUND_Y - 100
            obstacle["height"] = 100
            obstacle["width"] = 40
        self.obstacles.append(obstacle)

    def update_obstacles(self):
        for obs in self.obstacles[:]:
            # Двигаем препятствия ВЛЕВО (Стив "бежит вправо")
            obs["x"] -= self.game_speed
            if obs["x"] < -100:
                self.obstacles.remove(obs)
                self.score += 1
            elif not obs["passed"] and obs["x"] < STEVE_X:
                obs["passed"] = True
                self.score += 1

            # Коллизия
            steve_rect = (STEVE_X, self.steve_y, STEVE_WIDTH, STEVE_HEIGHT)
            obs_rect = (obs["x"] - obs["width"]//2, obs["y"], obs["width"], obs["height"])

            if self.check_collision(steve_rect, obs_rect):
                self.lives -= 1
                self.obstacles.remove(obs)
                if self.lives <= 0:
                    self.game_over = True

    def check_collision(self, rect1, rect2):
        x1, y1, w1, h1 = rect1
        x2, y2, w2, h2 = rect2
        return not (x1 + w1 <= x2 or x2 + w2 <= x1 or y1 + h1 <= y2 or y2 + h2 <= y1)

    def draw_steve(self):
        is_left_step = self.animation_step < 10  # фаза анимации
        leg_offset = 5

        # Тело (вид сбоку)
        # Рубашка
        self.canvas.create_rectangle(
            STEVE_X + 5, self.steve_y + 10,
            STEVE_X + 25, self.steve_y + 35,
            fill="#7BA05B", outline="black", tags="player"
        )
        # Штаны
        self.canvas.create_rectangle(
            STEVE_X + 5, self.steve_y + 35,
            STEVE_X + 25, self.steve_y + 60,
            fill="#4C77AB", outline="black", tags="player"
        )
        # Голова
        self.canvas.create_rectangle(
            STEVE_X + 15, self.steve_y - 20,
            STEVE_X + 40, self.steve_y,
            fill="#D8A070", outline="black", tags="player"
        )
        # Волосы
        self.canvas.create_rectangle(
            STEVE_X + 15, self.steve_y - 20,
            STEVE_X + 40, self.steve_y - 15,
            fill="#4A3329", outline="black", tags="player"
        )
        # Глаз (вид сбоку — один)
        self.canvas.create_rectangle(
            STEVE_X + 32, self.steve_y - 15,
            STEVE_X + 36, self.steve_y - 10,
            fill="black", tags="player"
        )
        # Рот
        self.canvas.create_rectangle(
            STEVE_X + 30, self.steve_y - 5,
            STEVE_X + 36, self.steve_y,
            fill="#333", tags="player"
        )

        # Руки (в профиль)
        arm_offset = 5 if is_left_step else -5
        # Верхняя рука (в движении)
        self.canvas.create_rectangle(
            STEVE_X + 25, self.steve_y + 10 + arm_offset,
            STEVE_X + 32, self.steve_y + 30 + arm_offset,
            fill="#D8A070", outline="black", tags="player"
        )

        # Ноги — анимация шага
        left_leg_offset = -leg_offset if is_left_step else 0
        right_leg_offset = -leg_offset if not is_left_step else 0

        # Задняя нога
        self.canvas.create_rectangle(
            STEVE_X + 10, self.steve_y + 35 + left_leg_offset,
            STEVE_X + 18, self.steve_y + 60 + left_leg_offset,
            fill="#4C77AB", outline="black", tags="player"
        )
        # Передняя нога
        self.canvas.create_rectangle(
            STEVE_X + 18, self.steve_y + 35 + right_leg_offset,
            STEVE_X + 26, self.steve_y + 60 + right_leg_offset,
            fill="#4C77AB", outline="black", tags="player"
        )

    def draw_obstacles(self):
        for obs in self.obstacles:
            x, y, w, h = obs["x"], obs["y"], obs["width"], obs["height"]
            if obs["type"] == "block":
                self.canvas.create_rectangle(
                    x - w//2, y,
                    x + w//2, y + h,
                    fill="#8B4513", outline="black", tags="obstacle"
                )
                # Текстура
                cx = x
                self.canvas.create_line(cx-20, y+5, cx+20, y+45, fill="#5C3317", tags="obstacle")
                self.canvas.create_line(cx+20, y+5, cx-20, y+45, fill="#5C3317", tags="obstacle")
            elif obs["type"] == "creeper":
                self.canvas.create_rectangle(
                    x - w//2, y,
                    x + w//2, y + h,
                    fill="#5D7C3D", outline="black", tags="obstacle"
                )
                # Глаз и рот (вид сбоку)
                self.canvas.create_rectangle(x-5, y+10, x+5, y+20, fill="black", tags="obstacle")  # глаз
                self.canvas.create_rectangle(x-10, y+30, x+10, y+40, fill="black", tags="obstacle") # рот
            else:  # tree
                # Ствол
                self.canvas.create_rectangle(
                    x - 10, y,
                    x + 10, y + 100,
                    fill="#8B4513", outline="black", tags="obstacle"
                )
                # Крона
                self.canvas.create_oval(
                    x - 30, y - 60,
                    x + 30, y,
                    fill="#228B22", outline="darkgreen", tags="obstacle"
                )

    def draw_background(self):
        # Облака плывут влево (в обратную сторону движения — для атмосферы)
        cloud_positions = [(900, 60), (1100, 40), (1300, 70)]
        for i, (cx, cy) in enumerate(cloud_positions):
            offset = (int(self.score * 0.2) + i * 200) % 1600 - 800
            self.canvas.create_oval(cx + offset - 40, cy, cx + offset + 40, cy + 30, fill="white", outline="", tags="bg")
            self.canvas.create_oval(cx + offset - 20, cy - 15, cx + offset + 20, cy + 20, fill="white", outline="", tags="bg")

    def draw_game(self):
        self.canvas.delete("player", "obstacle", "hud", "gameover", "bg")

        # Фон
        self.draw_background()
        self.canvas.create_rectangle(0, GROUND_Y, SCREEN_WIDTH, SCREEN_HEIGHT, fill="#8B4513", tags="ground")

        # Стив (всегда на одном месте, смотрит вправо)
        self.draw_steve()

        # Препятствия
        self.draw_obstacles()

        # Счёт
        self.canvas.create_text(SCREEN_WIDTH - 20, 20, text=f"{int(self.score)}", anchor="ne", fill="black", font=("Courier", 20, "bold"), tags="hud")

        # Game Over
        if self.game_over:
            self.canvas.create_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, fill="black", stipple="gray50", tags="gameover")
            self.canvas.create_text(SCREEN_WIDTH//2, 130, text="GAME OVER", fill="red", font=("Arial", 40, "bold"), tags="gameover")
            self.canvas.create_text(SCREEN_WIDTH//2, 200, text=f"Score: {int(self.score)}", fill="white", font=("Arial", 24), tags="gameover")
            self.canvas.create_text(SCREEN_WIDTH//2, 250, text="Press SPACE to restart", fill="white", font=("Arial", 18), tags="gameover")

    def game_loop(self):
        if not self.game_over:
            current_time = time.time()
            self.last_time = current_time

            self.update_steve()
            self.spawn_timer += 1
            if self.spawn_timer >= SPAWN_DELAY:
                self.spawn_timer = 0
                self.spawn_obstacle()

            self.update_obstacles()
            self.game_speed += SPEED_INCREMENT  # ускоряем игру
            self.score += 0.05  # счёт за выживание

        self.draw_game()

        # Перезапуск
        if self.game_over and "space" in self.keys_pressed:
            self.reset_game()
            self.keys_pressed.discard("space")

        self.root.after(50, self.game_loop)  # ~20 FPS — для плавной анимации шагов

# Запуск
if __name__ == "__main__":
    root = tk.Tk()
    game = Game(root)
    root.mainloop()