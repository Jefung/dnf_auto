import random

import pygame

# 初始化pygame
pygame.init()

# 设置窗口大小
WIDTH = 600
HEIGHT = 400
window = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("简单贪吃虫")

# 颜色定义
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)

# 玩家（Pacman）参数
player_size = 20
player_pos = [WIDTH // 2 - player_size, HEIGHT // 2 - player_size]

# 鬼魂（Ghosts）参数
ghost_size = 20
ghost_speed = 3
ghosts = [[random.randint(0, WIDTH - ghost_size), random.randint(0, HEIGHT - ghost_size)] for _ in range(5)]

# 点 pellet 参数
pellet_size = 10
pellets = []
for i in range(50):
    pellets.append([random.randint(pellet_size, WIDTH - pellet_size, ),
                    random.randint(pellet_size, HEIGHT - pellet_size)])

# 游戏循环
running = True
while running:
    # 处理事件
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # 移动玩家（Pacman）——这里暂时让玩家静止，后续可以添加键盘控制
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
        player_pos[0] -= 5
    if keys[pygame.K_RIGHT]:
        player_pos[0] += 5
    if keys[pygame.K_UP]:
        player_pos[1] -= 5
    if keys[pygame.K_DOWN]:
        player_pos[1] += 5

    # 绘制背景
    window.fill(BLUE)

    # 绘制玩家（Pacman）
    pygame.draw.rect(window, WHITE, (player_pos[0], player_pos[1], player_size, player_size))

    # 绘制鬼魂（Ghosts）
    for ghost in ghosts:
        pygame.draw.rect(window, RED, (ghost[0], ghost[1], ghost_size, ghost_size))

    # 随机移动鬼魂
    for i in range(len(ghosts)):
        if random.random() < 0.02:
            direction = random.choice([-1, 1])
            ghosts[i][0] += direction * ghost_speed
            ghosts[i][1] += random.choice([-1, 1]) * ghost_speed

    # 绘制 pellet 点
    for pellet in pellets:
        pygame.draw.circle(window, WHITE, pellet, pellet_size)

    # 检查碰撞（这里仅检查玩家和pellet的碰撞）
    for i in range(len(pellets)):
        if (player_pos[0] < pellets[i][0] + pellet_size and
                player_pos[0] + player_size > pellets[i][0] and
                player_pos[1] < pellets[i][1] + pellet_size and
                player_pos[1] + player_size > pellets[i][1]):
            pellets.pop(i)

    # 更新屏幕
    pygame.display.update()

# 退出游戏
pygame.quit()
