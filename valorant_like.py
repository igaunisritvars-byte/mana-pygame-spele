
import pygame
import math
import random

pygame.init()

WIDTH, HEIGHT = 1000, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("1v1 Shooter - Hard Bot")
clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 30)

BLUE = (50, 120, 255)
RED = (230, 60, 60)
WHITE = (255, 255, 255)
BG = (20, 20, 30)
GREY = (80, 80, 90)
GREEN = (50, 220, 100)

# Players
player = pygame.Rect(100, 300, 30, 30)
bot = pygame.Rect(850, 300, 30, 30)

player_hp = 100
bot_hp = 100

bullets = []

# Settings
PLAYER_SPEED = 240
BOT_SPEED = 210
BULLET_SPEED = 650
DAMAGE = 25

player_cooldown = 0
bot_cooldown = 0

# Bot movement
bot_direction = [0, 0]
bot_move_timer = 0

# Walls
walls = [
    pygame.Rect(400, 100, 40, 200),
    pygame.Rect(400, 400, 40, 150),
    pygame.Rect(200, 250, 100, 40),
    pygame.Rect(700, 350, 100, 40)
]


# Check wall collision
def blocked(rect):
    return any(rect.colliderect(w) for w in walls)


# Move player or bot
def move(rect, dx, dy):
    new_rect = rect.copy()
    new_rect.x += round(dx)

    if not blocked(new_rect):
        rect.x = new_rect.x

    new_rect = rect.copy()
    new_rect.y += round(dy)

    if not blocked(new_rect):
        rect.y = new_rect.y

    rect.clamp_ip(screen.get_rect())


# Check clear shot
def clear_shot(x1, y1, x2, y2):
    distance = math.hypot(x2-x1, y2-y1)
    steps = max(1, int(distance / 8))

    for i in range(steps):
        t = i / steps
        x = x1 + (x2-x1) * t
        y = y1 + (y2-y1) * t

        point = pygame.Rect(int(x), int(y), 2, 2)

        if any(point.colliderect(w) for w in walls):
            return False

    return True


# Shoot
def shoot(x, y, target_x, target_y, owner, accuracy=0):
    angle = math.atan2(target_y-y, target_x-x)
    angle += random.uniform(-accuracy, accuracy)

    bullets.append([
        x, y,
        math.cos(angle) * BULLET_SPEED,
        math.sin(angle) * BULLET_SPEED,
        owner
    ])


# Hard bot AI
def bot_ai(dt):
    global bot_cooldown
    global bot_direction, bot_move_timer

    bx, by = bot.center
    px, py = player.center

    dx = px - bx
    dy = py - by

    distance = math.hypot(dx, dy)

    if distance == 0:
        return

    # Aim and shoot
    if clear_shot(bx, by, px, py):
        bot_cooldown -= dt

        if bot_cooldown <= 0:
            predicted_x = px + player_velocity[0] * 0.15
            predicted_y = py + player_velocity[1] * 0.15

            shoot(
                bx, by,
                predicted_x, predicted_y,
                "bot", accuracy=0.035
            )

            bot_cooldown = 0.3

    # Random movement direction
    bot_move_timer -= dt

    if bot_move_timer <= 0:
        angle = random.uniform(0, math.pi * 2)

        bot_direction = [
            math.cos(angle),
            math.sin(angle)
        ]

        bot_move_timer = random.uniform(0.5, 1.5)

    move_x = bot_direction[0]
    move_y = bot_direction[1]

    # Dodge incoming bullets
    for b in bullets:
        if b[4] == "player":
            bullet_distance = math.hypot(
                bx - b[0],
                by - b[1]
            )

            if bullet_distance < 100:
                move_x += random.choice([-2, 2])
                move_y += random.choice([-2, 2])

    # Occasionally change movement
    if random.random() < 0.02:
        move_x += random.uniform(-1, 1)
        move_y += random.uniform(-1, 1)

    # Normalize movement
    length = math.hypot(move_x, move_y)

    if length > 0:
        move_x /= length
        move_y /= length

    move(
        bot,
        move_x * BOT_SPEED * dt,
        move_y * BOT_SPEED * dt
    )


# Reset game
def restart():
    global player_hp, bot_hp, bullets
    global player_cooldown, bot_cooldown
    global winner, player_velocity, old_player_pos
    global bot_direction, bot_move_timer

    player.topleft = (100, 300)
    bot.topleft = (850, 300)

    player_hp = 100
    bot_hp = 100

    bullets = []

    player_cooldown = 0
    bot_cooldown = 0

    bot_direction = [0, 0]
    bot_move_timer = 0

    winner = None
    player_velocity = [0, 0]
    old_player_pos = player.center


winner = None
player_velocity = [0, 0]
old_player_pos = player.center

running = True

while running:
    dt = min(clock.tick(60) / 1000, 0.05)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                restart()

    keys = pygame.key.get_pressed()
    mouse = pygame.mouse.get_pos()

    if winner is None:

        # PLAYER MOVEMENT
        dx = keys[pygame.K_d] - keys[pygame.K_a]
        dy = keys[pygame.K_s] - keys[pygame.K_w]

        length = math.hypot(dx, dy)

        if length > 0:
            dx /= length
            dy /= length

        move(
            player,
            dx * PLAYER_SPEED * dt,
            dy * PLAYER_SPEED * dt
        )

        # Player movement prediction
        player_velocity = [
            (player.centerx - old_player_pos[0]) / dt,
            (player.centery - old_player_pos[1]) / dt
        ] if dt > 0 else [0, 0]

        old_player_pos = player.center

        # PLAYER SHOOTING
        player_cooldown -= dt

        if keys[pygame.K_SPACE] and player_cooldown <= 0:
            shoot(
                player.centerx,
                player.centery,
                mouse[0],
                mouse[1],
                "player"
            )

            player_cooldown = 0.16

        # BOT AI
        if bot_hp > 0:
            bot_ai(dt)

        # BULLETS
        for b in bullets[:]:
            b[0] += b[2] * dt
            b[1] += b[3] * dt

            bullet_rect = pygame.Rect(
                int(b[0]), int(b[1]), 8, 8
            )

            # Wall collision
            if blocked(bullet_rect):
                bullets.remove(b)
                continue

            # Hit bot
            if b[4] == "player" and bullet_rect.colliderect(bot):
                bot_hp = max(0, bot_hp - DAMAGE)
                bullets.remove(b)
                continue

            # Hit player
            if b[4] == "bot" and bullet_rect.colliderect(player):
                player_hp = max(0, player_hp - DAMAGE)
                bullets.remove(b)
                continue

            # Outside screen
            if not screen.get_rect().colliderect(bullet_rect):
                bullets.remove(b)

        # Winner
        if bot_hp <= 0:
            winner = "YOU WIN!"

        elif player_hp <= 0:
            winner = "BOT WINS!"

    # DRAW
    screen.fill(BG)

    # Walls
    for wall in walls:
        pygame.draw.rect(screen, GREY, wall)

    # Players
    pygame.draw.rect(screen, BLUE, player)
    pygame.draw.rect(screen, RED, bot)

    # Bullets
    for b in bullets:
        pygame.draw.circle(
            screen,
            WHITE,
            (int(b[0]), int(b[1])),
            5
        )

    # Health bars
    pygame.draw.rect(screen, GREY, (20, 20, 200, 18))
    pygame.draw.rect(screen, GREEN, (20, 20, player_hp * 2, 18))

    pygame.draw.rect(screen, GREY, (780, 20, 200, 18))
    pygame.draw.rect(screen, RED, (780, 20, bot_hp * 2, 18))

    screen.blit(font.render("YOU", True, WHITE), (20, 45))
    screen.blit(font.render("HARD BOT", True, WHITE), (780, 45))

    # Winner screen
    if winner:
        text = font.render(winner, True, WHITE)

        screen.blit(
            text,
            (WIDTH//2 - text.get_width()//2, 290)
        )

        restart_text = font.render(
            "Press R to restart",
            True,
            WHITE
        )

        screen.blit(
            restart_text,
            (WIDTH//2 - restart_text.get_width()//2, 340)
        )

    pygame.display.flip()

pygame.quit()
