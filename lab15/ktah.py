from dataclasses import dataclass
import math
import random
import pygame

pygame.init()
WIDTH, HEIGHT = 1024, 768
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("K'tah")
clock = pygame.time.Clock()

frozen = False
UNFREEZE = pygame.USEREVENT + 1

NUMBER_OF_ZOMBIES = 8
ZOMBIE_MIN_RADIUS, ZOMBIE_MAX_RADIUS = 8, 60
ZOMBIE_MIN_SPEED, ZOMBIE_MAX_SPEED = 0.5, 3.0
ZOMBIE_ACCELERATION = 0.002     # added to each zombie's speed every frame
SAFE_DISTANCE = 200             # zombies never start this close to the player


@dataclass
class Agent:
    x: int
    y: int
    radius: int
    speed: int
    color: tuple

    def draw(self):
        pygame.draw.circle(screen, self.color, (self.x, self.y), self.radius)

    def move_towards(self, target):
        dx = target[0] - self.x
        dy = target[1] - self.y
        distance = math.hypot(dx, dy)
        if distance > 3.0:
            # Allow three pixels of leeway to avoid jittering
            self.x += (dx / distance) * self.speed
            self.y += (dy / distance) * self.speed

    def is_collided_with(self, other):
        distance = math.hypot(self.x - other.x, self.y - other.y)
        return distance < (self.radius + other.radius)


@dataclass
class Player(Agent):
    x: int = WIDTH // 2
    y: int = HEIGHT // 2
    radius: int = 20
    speed: int = 5
    color: tuple = (200, 200, 255)

    def teleport(self, pos):
        self.x, self.y = pos

    def is_caught_by_any_of(self, zombies):
        for zombie in zombies:
            if self.is_collided_with(zombie):
                return True
        return False


@dataclass
class Zombie(Agent):
    speed: int = 2
    radius: int = 20
    color: tuple = (80, 255, 0)


def random_zombie():
    """A zombie with a random size, color, speed, and position, placed far
    enough from the player that the game doesn't end immediately."""
    radius = random.randint(ZOMBIE_MIN_RADIUS, ZOMBIE_MAX_RADIUS)
    while True:
        x = random.randint(radius, WIDTH - radius)
        y = random.randint(radius, HEIGHT - radius)
        if math.hypot(x - player.x, y - player.y) > SAFE_DISTANCE:
            break
    # Keep colors bright enough to stand out against the dark green background
    color = tuple(random.randint(60, 255) for _ in range(3))
    speed = random.uniform(ZOMBIE_MIN_SPEED, ZOMBIE_MAX_SPEED)
    return Zombie(x=x, y=y, radius=radius, speed=speed, color=color)


player = Player()
zombies = [random_zombie() for _ in range(NUMBER_OF_ZOMBIES)]


def draw_scene():
    if player.is_caught_by_any_of(zombies):
        return

    player.move_towards(pygame.mouse.get_pos())
    if not frozen:
        for zombie in zombies:
            zombie.move_towards((player.x, player.y))
            zombie.speed += ZOMBIE_ACCELERATION

    screen.fill((0, 100, 0))     # paint the whole background
    player.draw()                # paint the things in the scene
    for zombie in zombies:
        zombie.draw()
    clock.tick(60)               # slow things down
    pygame.display.flip()        # MAKE IT VISIBLE


while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        if event.type == pygame.MOUSEBUTTONDOWN:
            player.teleport(event.pos)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_f:
                if not frozen:
                    frozen = True
                    pygame.time.set_timer(UNFREEZE, 5000, loops=1)
        elif event.type == UNFREEZE:
            frozen = False
    clock.tick(60)
    draw_scene()