import pygame
import random
import math

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

SPEED_RED = 4
SPEED_BLUE = 2
CATCH_RADIUS = 15
FOLLOW_FACTOR = 0.1
RED_DELAY = 120

#images
house_img = pygame.image.load("house.png").convert_alpha()
car_img = pygame.image.load("car.png").convert_alpha()
baby_img = pygame.image.load("dog.png").convert_alpha()
mom_img = pygame.image.load("mom.png").convert_alpha()

# Scale
house_img = pygame.transform.scale(house_img, (60, 60))
car_img = pygame.transform.scale(car_img, (70, 70))
baby_img = pygame.transform.scale(baby_img, (30, 30))  # smaller for blue dots
mom_img = pygame.transform.scale(mom_img, (30, 30))

class Dot:
    def __init__(self, x, y, color, speed, image=None):
        self.x = x
        self.y = y
        self.color = color
        self.speed = speed
        self.image = image
        angle = random.uniform(0, 2*math.pi)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed

    def move_random(self):
        self.x += self.vx
        self.y += self.vy
        if self.x < 0 or self.x > WIDTH:
            self.vx *= -1
        if self.y < 0 or self.y > HEIGHT:
            self.vy *= -1

    def move_toward(self, target):
        dx = target.x - self.x
        dy = target.y - self.y
        dist = math.hypot(dx, dy)
        if dist == 0:
            return
        self.vx = dx / dist * self.speed
        self.vy = dy / dist * self.speed
        self.x += self.vx
        self.y += self.vy

    def draw(self, screen):
        if self.image:
            screen.blit(self.image, (int(self.x - self.image.get_width() / 2),
                                     int(self.y - self.image.get_height() / 2)))
        else:
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), 8)


start_x, start_y = WIDTH - 50, 50
center_x, center_y = WIDTH // 2, HEIGHT // 2
red = Dot(start_x, start_y, (255, 0, 0), SPEED_RED, mom_img)
blue1 = Dot(start_x, start_y, (0, 0, 255), SPEED_BLUE, baby_img)
blue2 = Dot(start_x, start_y, (0, 0, 255), SPEED_BLUE, baby_img)

# states
state = "wait_red"
red_wait_counter = 0

running = True
while running:
    screen.fill((88, 140, 90))
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # house and car
    screen.blit(car_img, (WIDTH - 80, 20))
    screen.blit(house_img, (center_x - 35, center_y - 35))

    # Blue movement
    if state in ["wait_red", "red_to_blue1"]:
        blue1.move_random()
        blue2.move_random()

    if state == "wait_red":
        red_wait_counter += 1
        if red_wait_counter >= RED_DELAY:
            state = "red_to_blue1"

    elif state == "red_to_blue1":
        red.move_toward(blue1)
        if math.hypot(red.x - blue1.x, red.y - blue1.y) < CATCH_RADIUS:
            state = "bring_blue1_to_blue2"

    elif state == "bring_blue1_to_blue2":
        red.move_toward(blue2)
        blue1.x += (red.x - blue1.x) * FOLLOW_FACTOR
        blue1.y += (red.y - blue1.y) * FOLLOW_FACTOR
        blue2.move_random()
        if math.hypot(blue1.x - blue2.x, blue1.y - blue2.y) < CATCH_RADIUS:
            state = "bring_both_to_center"

    elif state == "bring_both_to_center":
        dx = center_x - red.x
        dy = center_y - red.y
        dist = math.hypot(dx, dy)
        if dist != 0:
            red.vx = dx / dist * red.speed
            red.vy = dy / dist * red.speed
            red.x += red.vx
            red.y += red.vy

        blue1.x += (red.x - blue1.x) * FOLLOW_FACTOR
        blue1.y += (red.y - blue1.y) * FOLLOW_FACTOR
        blue2.x += (red.x - blue2.x) * FOLLOW_FACTOR
        blue2.y += (red.y - blue2.y) * FOLLOW_FACTOR

        if dist < CATCH_RADIUS:
            red.x, red.y = center_x, center_y
            blue1.x, blue1.y = center_x, center_y
            blue2.x, blue2.y = center_x, center_y
            state = "done"


    elif state == "done":
        red.x, red.y = center_x, center_y
        blue1.x, blue1.y = center_x, center_y
        blue2.x, blue2.y = center_x, center_y

    red.draw(screen)
    blue1.draw(screen)
    blue2.draw(screen)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
