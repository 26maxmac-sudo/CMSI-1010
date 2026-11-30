from dataclasses import dataclass
import pygame


@dataclass
class UFO:
    x: int
    y: int
    width: int = 100
    height: int = 30
    color: tuple = (128, 128, 128)
    speed: int = 1

    
    def move(self):
        self.x += self.speed
        if self.x > WIDTH:
            self.x = -self.width

    def draw(self):
        pygame.draw.ellipse(
            screen, self.color, (self.x, self.y, self.width, self.height))
        pygame.draw.ellipse(
            screen, self.color,
            (self.x + self.width//4, self.y-self.height//3, self.width//2, self.height))


WIDTH, HEIGHT = 800, 600
SKY_COLOR = (0, 255, 255)
SUN_COLOR = (255, 200, 0)
SUN_POSITION = (WIDTH - 100, 100)
SUN_RADIUS = 150
GRASS_COLOR = (0, 128, 0)
GRASS_HEIGHT = 100
GRASS_TOP = HEIGHT - GRASS_HEIGHT
GRASS_RECTANGLE = (0, GRASS_TOP, WIDTH, GRASS_HEIGHT)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Alien Invasion")
clock = pygame.time.Clock()

ufos = [
    UFO(x=0, y=50),
    UFO(x=200, y=100, speed=3.5, width=80, height=20),
    UFO(x=400, y=150, color=(255, 16, 26), width=120, speed=3),
    UFO(x=600, y=200, speed=4),
    UFO(x=800, y=250, color=(0, 255, 0), width=90, height=25, speed=2.5),
    UFO(x=1000, y=300, color=(140, 32, 205), width=110, height=35, speed=3.2),
    UFO(x=1200, y=350, color=(255, 255, 0), width=70, height=15, speed=4.5),
    UFO(x=1800, y=400, color=(255, 0, 255), width=400, height=100, speed=2.8),
    UFO(x=15, y=8, color=(0, 135, 200), width=130, height=40, speed=2.8)
]

def draw_scene():
    screen.fill(SKY_COLOR)
    pygame.draw.circle(screen, SUN_COLOR, SUN_POSITION, SUN_RADIUS)
    pygame.draw.rect(screen, GRASS_COLOR, GRASS_RECTANGLE)
    for ufo in ufos:
        ufo.draw()
        ufo.move()
        clock.tick(60)
    pygame.display.flip()


clock = pygame.time.Clock()

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.display.quit()
            raise SystemExit
    draw_scene()
    clock.tick(60)