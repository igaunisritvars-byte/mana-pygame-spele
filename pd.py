import pygame
import random

pygame.init()

WIDTH = 600
HEIGHT = 600

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dodge the Blocks")

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 40)

# Player
player = pygame.Rect(275, 520, 50, 50)
player_speed = 7

# Enemies
enemies = []
score = 0

running = True
game_over = False

while running:
    clock.tick(60)
    screen.fill((25, 25, 35))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and game_over:
                enemies.clear()
                score = 0
                player.x = 275
                game_over = False

    if not game_over:
        # Player movement
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player.x -= player_speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player.x += player_speed

        player.x = max(0, min(WIDTH - 50, player.x))

        # Create enemies
        if random.randint(1, 25) == 1:
            x = random.randint(0, WIDTH - 40)
            enemies.append(pygame.Rect(x, -40, 40, 40))

        # Move enemies
        for enemy in enemies[:]:
            enemy.y += 5

            if enemy.y > HEIGHT:
                enemies.remove(enemy)
                score += 1

            if player.colliderect(enemy):
                game_over = True

        # Draw player
        pygame.draw.rect(screen, (50, 150, 255), player)

        # Draw enemies
        for enemy in enemies:
            pygame.draw.rect(screen, (255, 65, 65), enemy)

        # Score
        text = font.render("Score: " + str(score), True, (255, 255, 255))
        screen.blit(text, (15, 15))

    else:
        text = font.render("GAME OVER", True, (255, 70, 70))
        restart = font.render("Press R to restart", True, (255, 255, 255))

        screen.blit(text, (210, 250))
        screen.blit(restart, (170, 310))

    pygame.display.update()

pygame.quit()