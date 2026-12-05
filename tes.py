import pygame
import random
import math
import sys

# ============================================================
# PRIME: COREBOUND
# A small top-down RPG prototype based on the user's Prime lore.
# Requires: pygame  (pip install pygame)
# ============================================================

pygame.init()

WIDTH, HEIGHT = 1100, 700
FPS = 60
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("PRIME: COREBOUND")
clock = pygame.time.Clock()

# Fonts
FONT = pygame.font.SysFont("consolas", 20)
SMALL = pygame.font.SysFont("consolas", 15)
BIG = pygame.font.SysFont("consolas", 38, bold=True)
TITLE = pygame.font.SysFont("consolas", 58, bold=True)

# Colors
BLACK = (12, 14, 20)
WHITE = (240, 240, 245)
GRAY = (95, 102, 115)
LIGHT = (185, 195, 210)
RED = (220, 70, 80)
GREEN = (70, 210, 125)
BLUE = (70, 150, 245)
GOLD = (245, 195, 70)
PURPLE = (170, 90, 235)
CYAN = (70, 220, 220)
ORANGE = (245, 135, 55)

# Prime's 8 Core types from the worldbuilding
CORES = {
    "Dominion": {
        "color": (235, 80, 90),
        "desc": "Leadership and battlefield control.",
        "power": "Command Burst",
        "damage": 30
    },
    "Valor": {
        "color": (245, 150, 55),
        "desc": "Courage, strength and endurance.",
        "power": "Valor Strike",
        "damage": 38
    },
    "Insight": {
        "color": (80, 170, 245),
        "desc": "Analysis, strategy and perception.",
        "power": "Piercing Ray",
        "damage": 34
    },
    "Justice": {
        "color": (235, 225, 90),
        "desc": "Balance and punishment.",
        "power": "Judgement",
        "damage": 36
    },
    "Nature": {
        "color": (75, 210, 110),
        "desc": "Life, growth and natural forces.",
        "power": "Nature Burst",
        "damage": 32
    },
    "Devotion": {
        "color": (105, 130, 245),
        "desc": "Protection and bonds.",
        "power": "Guardian Pulse",
        "damage": 27
    },
    "Velocity": {
        "color": (80, 235, 220),
        "desc": "Speed, reflex and movement.",
        "power": "Flash Dash",
        "damage": 35
    },
    "Expression": {
        "color": (210, 95, 235),
        "desc": "Creativity and perception.",
        "power": "Prism Storm",
        "damage": 33
    }
}

REGIONS = [
    ("Matrix", "Dominion", "The Heart of Prime"),
    ("Autux", "Insight", "Traditional and intellectual"),
    ("Aeth", "Velocity", "The moving sky region"),
    ("Rakh", "Justice", "Ancient + modern discipline"),
    ("Volcania", "Nature", "Tropical islands"),
    ("Winteria", "Devotion", "Frozen northern lands"),
    ("Paradisium", "Expression", "Royal artistic region"),
    ("Desoldium", "Valor", "Eastern and Western cultures")
]

# ---------------------- helpers ----------------------

def clamp(v, a, b):
    return max(a, min(b, v))

def text(surface, msg, x, y, font=FONT, color=WHITE):
    surface.blit(font.render(str(msg), True, color), (x, y))

def center_text(surface, msg, y, font=FONT, color=WHITE):
    img = font.render(msg, True, color)
    surface.blit(img, ((WIDTH - img.get_width()) // 2, y))

def circle_hit(a, b, radius):
    return math.hypot(a[0] - b[0], a[1] - b[1]) <= radius

# ---------------------- particles ----------------------

particles = []

def burst(x, y, color, amount=14):
    for _ in range(amount):
        angle = random.random() * math.tau
        speed = random.uniform(1.5, 5)
        particles.append({
            "x": x, "y": y,
            "vx": math.cos(angle) * speed,
            "vy": math.sin(angle) * speed,
            "life": random.randint(20, 40),
            "color": color
        })

def update_particles():
    for p in particles[:]:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        p["life"] -= 1
        if p["life"] <= 0:
            particles.remove(p)

def draw_particles():
    for p in particles:
        r = max(1, p["life"] // 8)
        pygame.draw.circle(screen, p["color"], (int(p["x"]), int(p["y"])), r)

# ---------------------- game objects ----------------------

class Enemy:
    def __init__(self, x, y, kind="VI Subject"):
        self.x = x
        self.y = y
        self.kind = kind
        self.max_hp = random.randint(60, 90)
        self.hp = self.max_hp
        self.speed = random.uniform(1.0, 1.45)
        self.attack_cd = random.randint(0, 50)
        self.hit_flash = 0
        self.dead = False

    def update(self, player):
        if self.dead:
            return

        dx = player.x - self.x
        dy = player.y - self.y
        dist = max(0.01, math.hypot(dx, dy))

        if dist > 55:
            self.x += dx / dist * self.speed
            self.y += dy / dist * self.speed

        self.x = clamp(self.x, 30, WIDTH - 30)
        self.y = clamp(self.y, 95, HEIGHT - 35)

        self.attack_cd -= 1
        if dist < 52 and self.attack_cd <= 0:
            player.hp -= random.randint(5, 9)
            player.damage_flash = 8
            self.attack_cd = 45
            burst(player.x, player.y, RED, 5)

        if self.hit_flash > 0:
            self.hit_flash -= 1

    def draw(self):
        if self.dead:
            return
        col = WHITE if self.hit_flash else RED
        pygame.draw.circle(screen, (30, 35, 45), (int(self.x), int(self.y)), 21)
        pygame.draw.circle(screen, col, (int(self.x), int(self.y)), 16)
        pygame.draw.circle(screen, BLACK, (int(self.x - 6), int(self.y - 3)), 3)
        pygame.draw.circle(screen, BLACK, (int(self.x + 6), int(self.y - 3)), 3)

        # HP bar
        w = 44
        ratio = max(0, self.hp / self.max_hp)
        pygame.draw.rect(screen, BLACK, (self.x - w/2, self.y - 30, w, 6))
        pygame.draw.rect(screen, RED, (self.x - w/2, self.y - 30, w * ratio, 6))
        text(screen, "VI", self.x - 10, self.y + 22, SMALL, LIGHT)

class Projectile:
    def __init__(self, x, y, tx, ty, damage, color):
        self.x, self.y = x, y
        dx, dy = tx - x, ty - y
        dist = max(1, math.hypot(dx, dy))
        self.vx, self.vy = dx / dist * 10, dy / dist * 10
        self.damage = damage
        self.color = color
        self.life = 65

    def update(self, enemies):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

        for e in enemies:
            if not e.dead and circle_hit((self.x, self.y), (e.x, e.y), 22):
                e.hp -= self.damage
                e.hit_flash = 5
                burst(e.x, e.y, self.color, 8)
                if e.hp <= 0:
                    e.dead = True
                self.life = 0
                break

    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), 7)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), 3)

class Player:
    def __init__(self, core):
        self.x = WIDTH // 2
        self.y = HEIGHT // 2
        self.core = core
        self.max_hp = 150
        self.hp = self.max_hp
        self.speed = 4
        self.cooldown = 0
        self.awaken = 0
        self.damage_flash = 0
        self.kills = 0
        self.charge = 0

    def update(self, keys):
        dx = keys[pygame.K_d] - keys[pygame.K_a]
        dy = keys[pygame.K_s] - keys[pygame.K_w]
        if dx or dy:
            length = max(1, math.hypot(dx, dy))
            self.x += dx / length * self.speed
            self.y += dy / length * self.speed

        self.x = clamp(self.x, 25, WIDTH - 25)
        self.y = clamp(self.y, 90, HEIGHT - 25)

        self.cooldown = max(0, self.cooldown - 1)
        self.damage_flash = max(0, self.damage_flash - 1)
        self.charge = min(100, self.charge + 0.05)

        if self.awaken > 0:
            self.awaken -= 1

    def attack(self, target_x, target_y, projectiles):
        if self.cooldown > 0:
            return
        data = CORES[self.core]
        projectiles.append(
            Projectile(self.x, self.y, target_x, target_y,
                       data["damage"], data["color"])
        )
        self.cooldown = 18
        self.charge = min(100, self.charge + 8)

    def use_awaken(self, enemies):
        if self.charge < 100 or self.awaken > 0:
            return False

        self.charge = 0
        self.awaken = 120
        data = CORES[self.core]

        # Area attack
        for e in enemies:
            if not e.dead and math.hypot(e.x - self.x, e.y - self.y) < 190:
                e.hp -= data["damage"] + 25
                e.hit_flash = 10
                burst(e.x, e.y, data["color"], 12)
                if e.hp <= 0:
                    e.dead = True

        burst(self.x, self.y, data["color"], 45)
        return True

    def draw(self):
        data = CORES[self.core]
        col = data["color"]

        if self.awaken:
            pygame.draw.circle(screen, col, (int(self.x), int(self.y)), 42, 3)
            pygame.draw.circle(screen, col, (int(self.x), int(self.y)), 55, 2)

        body = WHITE if self.damage_flash else col
        pygame.draw.circle(screen, (25, 30, 40), (int(self.x), int(self.y)), 22)
        pygame.draw.circle(screen, body, (int(self.x), int(self.y)), 17)

        # Core
        pygame.draw.polygon(screen, col, [
            (self.x, self.y - 11),
            (self.x + 8, self.y),
            (self.x, self.y + 11),
            (self.x - 8, self.y)
        ])

# ---------------------- menu ----------------------

def core_menu():
    selected = 0
    names = list(CORES.keys())

    while True:
        screen.fill(BLACK)
        center_text(screen, "PRIME", 45, TITLE, WHITE)
        center_text(screen, "COREBOUND", 112, BIG, LIGHT)
        center_text(screen, "Choose the Core that will answer your Ascension.", 165, FONT, GRAY)

        for i, name in enumerate(names):
            col = CORES[name]["color"]
            x = 110 + (i % 4) * 245
            y = 235 + (i // 4) * 145
            rect = pygame.Rect(x, y, 210, 110)

            if i == selected:
                pygame.draw.rect(screen, col, rect, 3)
                pygame.draw.rect(screen, (30, 34, 45), rect.inflate(-8, -8))
            else:
                pygame.draw.rect(screen, (45, 48, 60), rect, 2)

            text(screen, f"{i+1}. {name}", x + 15, y + 12, FONT, col)
            text(screen, CORES[name]["desc"], x + 15, y + 45, SMALL, LIGHT)
            text(screen, f"Power: {CORES[name]['power']}", x + 15, y + 70, SMALL, WHITE)

        text(screen, "WASD = move    ENTER = select", 360, 625, FONT, LIGHT)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    selected = (selected - 1) % 8
                elif event.key == pygame.K_RIGHT:
                    selected = (selected + 1) % 8
                elif event.key == pygame.K_UP:
                    selected = (selected - 4) % 8
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 4) % 8
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return names[selected]
                elif pygame.K_1 <= event.key <= pygame.K_8:
                    return names[event.key - pygame.K_1]

        clock.tick(FPS)

# ---------------------- game ----------------------

def draw_background():
    screen.fill((20, 24, 32))

    # Matrix-style grid
    for x in range(0, WIDTH, 55):
        pygame.draw.line(screen, (29, 34, 45), (x, 75), (x, HEIGHT))
    for y in range(95, HEIGHT, 55):
        pygame.draw.line(screen, (29, 34, 45), (0, y), (WIDTH, y))

    # Central Core altar
    pygame.draw.circle(screen, (30, 38, 52), (WIDTH//2, HEIGHT//2), 125)
    pygame.draw.circle(screen, (50, 65, 85), (WIDTH//2, HEIGHT//2), 125, 2)
    pygame.draw.circle(screen, (50, 65, 85), (WIDTH//2, HEIGHT//2), 80, 1)

def spawn_wave(enemies, wave):
    amount = min(4 + wave, 12)
    for _ in range(amount):
        side = random.choice(["top", "bottom", "left", "right"])
        if side == "top":
            x, y = random.randint(40, WIDTH-40), 110
        elif side == "bottom":
            x, y = random.randint(40, WIDTH-40), HEIGHT-40
        elif side == "left":
            x, y = 35, random.randint(110, HEIGHT-40)
        else:
            x, y = WIDTH-35, random.randint(110, HEIGHT-40)
        enemies.append(Enemy(x, y))

def run_game(core):
    player = Player(core)
    projectiles = []
    enemies = []
    wave = 1
    score = 0
    message = "A Core has chosen you. Survive the VI assault."
    message_timer = 180

    spawn_wave(enemies, wave)

    while True:
        dt = clock.tick(FPS)
        keys = pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return
                if event.key == pygame.K_f:
                    if player.use_awaken(enemies):
                        message = f"{core} AWAKENED: {CORES[core]['power']}!"
                        message_timer = 100

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                player.attack(*pygame.mouse.get_pos(), projectiles)

        player.update(keys)

        for e in enemies:
            e.update(player)

        for p in projectiles[:]:
            p.update(enemies)
            if p.life <= 0:
                projectiles.remove(p)

        # Count defeated enemies
        for e in enemies:
            if e.dead and not getattr(e, "counted", False):
                e.counted = True
                score += 100
                player.kills += 1

        enemies = [e for e in enemies if not (e.dead and getattr(e, "death_delay", 0) > 20)]

        # Mark dead enemies for removal after particles
        for e in enemies:
            if e.dead:
                e.death_delay = getattr(e, "death_delay", 0) + 1

        living = [e for e in enemies if not e.dead]
        if not living:
            wave += 1
            player.hp = min(player.max_hp, player.hp + 18)
            spawn_wave(enemies, wave)
            message = f"WAVE {wave} — The VI subjects are increasing."
            message_timer = 120

        if player.hp <= 0:
            return game_over(score, wave)

        # Drawing
        draw_background()

        # Header
        pygame.draw.rect(screen, (13, 16, 23), (0, 0, WIDTH, 75))
        text(screen, "PRIME", 20, 16, BIG, WHITE)
        text(screen, f"Region: Matrix", 185, 19, FONT, LIGHT)
        text(screen, f"Core: {core}", 185, 44, SMALL, CORES[core]["color"])
        text(screen, f"Wave {wave}", 430, 25, FONT, GOLD)
        text(screen, f"Score {score}", 560, 25, FONT, WHITE)
        text(screen, "ESC Menu", WIDTH - 125, 25, SMALL, GRAY)

        # HP
        pygame.draw.rect(screen, BLACK, (720, 17, 240, 17))
        pygame.draw.rect(screen, RED, (720, 17, 240 * max(0, player.hp/player.max_hp), 17))
        text(screen, f"HP {max(0, int(player.hp))}/{player.max_hp}", 730, 18, SMALL, WHITE)

        # Awaken meter
        pygame.draw.rect(screen, BLACK, (720, 45, 240, 14))
        pygame.draw.rect(screen, CORES[core]["color"], (720, 45, 240 * player.charge/100, 14))
        text(screen, "AWAKEN [F]", 970, 43, SMALL, LIGHT)

        for e in enemies:
            e.draw()
        for p in projectiles:
            p.draw()

        player.draw()
        update_particles()
        draw_particles()

        # Controls / message
        text(screen, "WASD Move   |   Left Click Attack   |   F Awaken", 20, HEIGHT - 27, SMALL, LIGHT)
        if message_timer > 0:
            center_text(screen, message, HEIGHT - 58, SMALL, WHITE)
            message_timer -= 1

        pygame.display.flip()

def game_over(score, wave):
    while True:
        screen.fill(BLACK)
        center_text(screen, "CORE LOST", 180, TITLE, RED)
        center_text(screen, f"Score: {score}", 270, BIG, WHITE)
        center_text(screen, f"Reached Wave: {wave}", 320, FONT, LIGHT)
        center_text(screen, "ENTER = Return to Core Selection", 410, FONT, WHITE)

        pygame.display.flip()
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_ESCAPE):
                return

def main():
    while True:
        core = core_menu()
        run_game(core)

if __name__ == "__main__":
    main()
