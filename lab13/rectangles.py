import pygame

WIDTH = 1200
HEIGHT = 600
SHAPE_WIDTH = 500
SHAPE_HEIGHT = 150
BORDER_THICKNESS = 3
SHAPE_FILL_COLOR = (255, 0, 200)
SHAPE_BORDER_COLOR = (0, 0, 0)
BACKGROUND_COLOR = (255, 128, 120)


pygame.init()
screen = pygame.display.set_mode((WIDTH , HEIGHT))
pygame.display.set_caption('Just a Simple Reactangle')


WHITE = (255, 255, 255 )
RED = (255, 0, 0)
BLACK = (0, 0, 0)


def draw_scene():
    screen.fill(WHITE)
    the_rectangle = (WIDTH - SHAPE_WIDTH) // 2, (HEIGHT - SHAPE_HEIGHT) // 2, SHAPE_WIDTH, SHAPE_HEIGHT
    pygame.draw.rect(screen, SHAPE_FILL_COLOR, the_rectangle)
    pygame.draw.rect(screen, SHAPE_BORDER_COLOR, the_rectangle, BORDER_THICKNESS)
    pygame.display.flip()


draw_scene()
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit