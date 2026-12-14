"""A bird-and-pipes game.

The bird is an eagle that the player moves with the up and down arrow keys.
Pipes scroll in from the right, each with a gap to fly through. The score is
the number of pipes successfully passed. When the bird crashes into a pipe,
a game over screen shows the final score and a random quote fetched from a
public quotes API, and a line with the current datetime and the score is
appended to scores.txt. Press space on the game over screen to play again.

The game is Christmas themed: snow falls across a winter night sky and the
pipes are red-and-white candy canes.
"""

import json
import math
import random
import urllib.request
from dataclasses import dataclass
from functools import lru_cache
from datetime import datetime
import pygame

WIDTH, HEIGHT = 800, 600
SKY_TOP_COLOR = (10, 20, 55)        # night sky, darkest at the top
SKY_BOTTOM_COLOR = (60, 90, 150)
EAGLE_BROWN = (110, 70, 35)
EAGLE_DARK_BROWN = (75, 45, 20)
EAGLE_WHITE = (250, 250, 245)
EAGLE_LIGHT_BROWN = (140, 95, 50)
EAGLE_FEATHER_LINE = (60, 40, 25)
EAGLE_BEAK = (255, 190, 0)
EAGLE_BEAK_SHADE = (200, 130, 0)
EAGLE_EYE = (240, 200, 40)
EAGLE_TALON = (30, 30, 30)
HAT_RED = (215, 30, 40)
HAT_SHADE = (160, 15, 25)
HAT_FUR = (255, 255, 255)
EAGLE_SIZE = (68, 54)          # sprite size in screen pixels
EAGLE_CENTER = (35, 30)        # bird's center within the sprite
EAGLE_DETAIL = 4               # drawn this many times larger, then shrunk
EAGLE_SHOULDER_Y = -4          # wings pivot up and down around this height
FLAP_FRAMES = 24               # frames in one wingbeat (0.4 s at 60 fps)
CANE_RED = (210, 25, 35)
CANE_WHITE = (250, 248, 245)
CANE_STRIPE = 16             # width of each red stripe
CANE_PERIOD = 40             # distance from one red stripe to the next
CANE_END_RADIUS = 40         # rounds off the end of each cane at the gap
SNOWFLAKES = 160
SNOW_GROUND_HEIGHT = 45      # average depth of the snow along the bottom
SNOW_GROUND_TOP = (248, 251, 255)
SNOW_GROUND_BOTTOM = (195, 212, 240)
TEXT_COLOR = (255, 255, 255)
BIRD_X = 150
BIRD_RADIUS = 22
BIRD_SPEED = 6
PIPE_WIDTH = 80
PIPE_GAP = 180
PIPE_SPEED = 4               # starting speed
PIPE_SPEEDUP = 1.015         # speed grows 1.5% for each pipe passed
PIPE_SPACING = 300           # horizontal distance between pipes
PIPE_MARGIN = 60             # keep gaps away from the very top and bottom
QUOTES_URL = "https://dummyjson.com/quotes/random"
SCORES_FILE = "scores.txt"

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Bird Game")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 48)
small_font = pygame.font.SysFont(None, 28)


@dataclass
class Pipe:
    x: float
    gap_top: int
    passed: bool = False

    def rectangles(self):
        top = pygame.Rect(self.x, 0, PIPE_WIDTH, self.gap_top)
        bottom_y = self.gap_top + PIPE_GAP
        bottom = pygame.Rect(self.x, bottom_y, PIPE_WIDTH, HEIGHT - bottom_y)
        return top, bottom


def new_pipe(x):
    lowest = HEIGHT - SNOW_GROUND_HEIGHT - PIPE_MARGIN - PIPE_GAP
    gap_top = random.randint(PIPE_MARGIN, lowest)
    return Pipe(x, gap_top)


def bird_hits(rect, bird_y):
    """Circle-rectangle collision between the bird and a pipe rectangle."""
    nearest_x = max(rect.left, min(BIRD_X, rect.right))
    nearest_y = max(rect.top, min(bird_y, rect.bottom))
    dx, dy = BIRD_X - nearest_x, bird_y - nearest_y
    return dx * dx + dy * dy < BIRD_RADIUS * BIRD_RADIUS


def fetch_quote():
    try:
        # The API rejects Python's default User-Agent, so send a generic one
        request = urllib.request.Request(
            QUOTES_URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=5) as response:
            data = json.load(response)
        return f"“{data['quote']}” — {data['author']}"
    except Exception:
        return "(Could not fetch a quote right now.)"


def save_score(score):
    with open(SCORES_FILE, "a") as f:
        f.write(f"{datetime.now().isoformat(sep=' ', timespec='seconds')} "
                f"{score}\n")


def wrap_text(text, font, max_width):
    lines, line = [], ""
    for word in text.split():
        candidate = f"{line} {word}".strip()
        if font.size(candidate)[0] <= max_width:
            line = candidate
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def make_eagle_sprite(wing_lift):
    """Draw a bald eagle facing right at EAGLE_DETAIL times its final size,
    then smoothly shrink it. Shrinking blends the edges, so the eagle looks
    sharper than shapes drawn directly at screen size. Coordinates below are
    in final screen pixels, relative to the center of the bird.

    wing_lift says where the wings are in the wingbeat: 1 is fully raised,
    0 is flat, and negative values sweep the wings down below the body."""
    S = EAGLE_DETAIL
    surface = pygame.Surface((EAGLE_SIZE[0] * S, EAGLE_SIZE[1] * S),
                             pygame.SRCALPHA)

    def p(x, y):
        return ((x + EAGLE_CENTER[0]) * S, (y + EAGLE_CENTER[1]) * S)

    def polygon(color, points):
        pygame.draw.polygon(surface, color, [p(x, y) for x, y in points])

    def line(color, a, b, width=0.7):
        pygame.draw.line(surface, color, p(*a), p(*b), round(width * S))

    def circle(color, center, radius):
        pygame.draw.circle(surface, color, p(*center), radius * S)

    def wing(points):
        """Swing wing points up or down around the shoulder."""
        return [(x, EAGLE_SHOULDER_Y + (y - EAGLE_SHOULDER_Y) * wing_lift)
                for x, y in points]

    def ellipse(color, left, top, w, h):
        x, y = p(left, top)
        pygame.draw.ellipse(surface, color, (x, y, w * S, h * S))

    # Fanned white tail with feather lines
    polygon(EAGLE_WHITE, [(-14, 0), (-30, -9), (-33, -4), (-34, 0),
                          (-33, 4), (-30, 9)])
    for end_y in (-5, 0, 5):
        line(EAGLE_FEATHER_LINE, (-18, 0), (-32, end_y), 0.5)

    # Far wing, raised behind the body
    polygon(EAGLE_DARK_BROWN, wing([(-6, -4), (6, -7), (0, -22), (-8, -29),
                                    (-12, -24)]))

    # Body with a lighter chest and darker underside
    ellipse(EAGLE_BROWN, -21, -11, 38, 22)
    ellipse(EAGLE_LIGHT_BROWN, -4, -8, 18, 14)
    ellipse(EAGLE_DARK_BROWN, -16, 2, 26, 9)

    # Yellow legs with dark talons, tucked under the body
    for x in (-4, 1):
        line(EAGLE_BEAK, (x, 8), (x - 2, 15), 1.6)
        line(EAGLE_TALON, (x - 2, 15), (x - 5, 16), 0.8)
        line(EAGLE_TALON, (x - 2, 15), (x + 1, 16.5), 0.8)

    # Near wing with layered flight feathers
    polygon(EAGLE_DARK_BROWN, wing([(-16, -2), (8, -4), (4, -12), (-2, -20),
                                    (-8, -27), (-12, -25), (-14, -18),
                                    (-20, -10)]))
    polygon(EAGLE_BROWN, wing([(-12, -4), (6, -5), (2, -11), (-4, -16),
                               (-12, -12)]))
    for a, b in [((-4, -7), (-9, -25)), ((-1, -7), (-3, -19)),
                 ((2, -6), (3, -12)), ((-8, -6), (-15, -17))]:
        line(EAGLE_FEATHER_LINE, *wing([a, b]), 0.6)

    # White neck and head
    polygon(EAGLE_WHITE, [(5, -12), (9, 1), (17, -1), (21, -11), (13, -17)])
    circle(EAGLE_WHITE, (15, -9), 9)
    line(EAGLE_FEATHER_LINE, (8, -2), (12, -4), 0.4)

    # Hooked yellow beak with a darker mouth line
    polygon(EAGLE_BEAK, [(21, -13), (27, -12), (31, -9), (32, -5), (30, -4),
                         (29, -6), (27, -6), (21, -5)])
    line(EAGLE_BEAK_SHADE, (22, -7), (28, -7), 0.5)

    # Golden eye with a pupil and a stern brow
    circle(EAGLE_EYE, (19, -11), 1.9)
    circle((0, 0, 0), (19.4, -11), 1.1)
    line(EAGLE_FEATHER_LINE, (16, -13.5), (21.5, -13), 0.8)

    # Santa hat, tilted back, with its tip flopping behind the head
    polygon(HAT_RED, [(8, -15), (22, -17), (19, -22), (13, -27), (6, -28),
                      (0, -26), (-3, -22), (1, -23), (6, -23)])
    polygon(HAT_SHADE, [(8, -15), (13, -16), (9, -22), (6, -24), (1, -23),
                        (6, -23)])
    line(HAT_FUR, (8, -14.8), (22.5, -16.8), 3.6)
    circle(HAT_FUR, (8, -14.8), 1.8)
    circle(HAT_FUR, (22.5, -16.8), 1.8)
    circle(HAT_FUR, (-3, -22), 2.6)

    return pygame.transform.smoothscale(surface, EAGLE_SIZE)


# One sprite per step of the wingbeat, from fully raised down to well below
# the body and back up again
EAGLE_FRAMES = [
    make_eagle_sprite(0.05 + 0.95 * math.cos(2 * math.pi * i / FLAP_FRAMES))
    for i in range(FLAP_FRAMES)]


def draw_eagle(y, frame_count):
    screen.blit(EAGLE_FRAMES[frame_count % FLAP_FRAMES],
                (BIRD_X - EAGLE_CENTER[0], y - EAGLE_CENTER[1]))


def make_sky():
    sky = pygame.Surface((WIDTH, HEIGHT))
    for y in range(HEIGHT):
        t = y / (HEIGHT - 1)
        color = [round(a + (b - a) * t)
                 for a, b in zip(SKY_TOP_COLOR, SKY_BOTTOM_COLOR)]
        pygame.draw.line(sky, color, (0, y), (WIDTH, y))
    return sky


def make_cane_texture():
    """A tall red-and-white striped column, shaded so it looks round."""
    texture = pygame.Surface((PIPE_WIDTH, HEIGHT), pygame.SRCALPHA)
    texture.fill(CANE_WHITE)
    # Diagonal red stripes
    for y in range(-PIPE_WIDTH, HEIGHT + PIPE_WIDTH, CANE_PERIOD):
        pygame.draw.polygon(texture, CANE_RED, [
            (0, y), (PIPE_WIDTH, y - PIPE_WIDTH * 0.6),
            (PIPE_WIDTH, y - PIPE_WIDTH * 0.6 + CANE_STRIPE),
            (0, y + CANE_STRIPE)])
    # Shade each column: a shine on the left, shadow toward the right
    for x in range(PIPE_WIDTH):
        t = (x + 0.5) / PIPE_WIDTH * 2 - 1      # -1 at left edge, 1 at right
        shadow = round(110 * max(0, t) ** 1.5 + 40 * max(0, -t) ** 3)
        shine = round(120 * max(0, 1 - abs(t + 0.45) * 4))
        line = pygame.Surface((1, HEIGHT), pygame.SRCALPHA)
        line.fill((0, 0, 0, shadow))
        texture.blit(line, (x, 0))
        line.fill((255, 255, 255, shine))
        texture.blit(line, (x, 0))
    return texture


@lru_cache(maxsize=None)
def candy_cane(height, rounded_top):
    """A candy cane piece of the given height, rounded at the end that
    faces the gap."""
    if rounded_top:
        piece = CANE_TEXTURE.subsurface((0, 0, PIPE_WIDTH, height)).copy()
    else:
        piece = CANE_TEXTURE.subsurface(
            (0, HEIGHT - height, PIPE_WIDTH, height)).copy()
    mask = pygame.Surface((PIPE_WIDTH, height), pygame.SRCALPHA)
    radius = min(CANE_END_RADIUS, height)
    if rounded_top:
        pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(),
                         border_top_left_radius=radius,
                         border_top_right_radius=radius)
    else:
        pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(),
                         border_bottom_left_radius=radius,
                         border_bottom_right_radius=radius)
    piece.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return piece


def draw_pipe(pipe):
    top, bottom = pipe.rectangles()
    if top.height > 0:
        screen.blit(candy_cane(top.height, False), top.topleft)
    if bottom.height > 0:
        screen.blit(candy_cane(bottom.height, True), bottom.topleft)


def make_snow_ground():
    """Rolling snowdrifts as wide as the screen. The hills repeat exactly
    every WIDTH pixels, so two copies side by side scroll seamlessly. Drawn
    at 4x and shrunk for smooth edges."""
    S = 4
    height = SNOW_GROUND_HEIGHT + 20
    ground = pygame.Surface((WIDTH * S, height * S), pygame.SRCALPHA)
    for x in range(WIDTH * S):
        a = 2 * math.pi * x / (WIDTH * S)
        hill = 7 * math.sin(2 * a) + 4 * math.sin(5 * a + 1) \
            + 2 * math.sin(11 * a + 2)
        top = (20 - hill) * S        # 20 px of headroom for the tallest hill
        for y in range(int(top), height * S, S):
            t = (y - top) / (height * S - top)
            color = [round(c1 + (c2 - c1) * t) for c1, c2 in
                     zip(SNOW_GROUND_TOP, SNOW_GROUND_BOTTOM)]
            pygame.draw.line(ground, color, (x, y), (x, y + S))
    random.seed(7)                   # same sparkles every game
    for _ in range(90):
        x = random.uniform(0, WIDTH * S)
        y = random.uniform(24 * S, height * S)
        pygame.draw.circle(ground, (170, 200, 245), (x, y), S * 0.8)
    random.seed()
    return pygame.transform.smoothscale(ground, (WIDTH, height))


def draw_snow_ground(offset):
    top = HEIGHT - SNOW_GROUND.get_height()
    screen.blit(SNOW_GROUND, (-offset, top))
    screen.blit(SNOW_GROUND, (WIDTH - offset, top))


SKY = make_sky()
SNOW_GROUND = make_snow_ground()
CANE_TEXTURE = make_cane_texture()


@dataclass
class Snowflake:
    x: float
    y: float
    radius: float
    speed: float
    sway: float          # where the flake is in its side-to-side drift


def new_snowflake(y):
    radius = random.uniform(1, 3.5)
    # Bigger flakes are closer, so they fall faster
    return Snowflake(random.uniform(0, WIDTH), y, radius,
                     0.5 + radius * 0.5, random.uniform(0, 2 * math.pi))


def update_snow(snow):
    for flake in snow:
        flake.y += flake.speed
        flake.sway += 0.03
        flake.x += math.sin(flake.sway) * 0.5 - flake.radius * 0.15
        if flake.y > HEIGHT + 5:
            flake.y = -5
            flake.x = random.uniform(0, WIDTH + 50)
        if flake.x < -5:
            flake.x += WIDTH + 10


def draw_snow(snow):
    for flake in snow:
        pygame.draw.circle(screen, (255, 255, 255),
                           (flake.x, flake.y), flake.radius)


def draw_centered(text, font, y):
    surface = font.render(text, True, TEXT_COLOR)
    screen.blit(surface, surface.get_rect(center=(WIDTH // 2, y)))


def draw_game_over(score, quote, snow, ground_offset):
    screen.blit(SKY, (0, 0))
    draw_snow(snow)
    draw_snow_ground(ground_offset)
    draw_centered("Game Over", font, 180)
    draw_centered(f"Final score: {score}", font, 240)
    for i, line in enumerate(wrap_text(quote, small_font, WIDTH - 100)):
        draw_centered(line, small_font, 320 + i * 32)
    draw_centered("Press space to play again", small_font, 510)


def main():
    snow = [new_snowflake(random.uniform(0, HEIGHT))
            for _ in range(SNOWFLAKES)]
    ground_offset = 0      # how far the snowdrifts have scrolled
    frame_count = 0

    while True:            # each pass through this loop is one game
        bird_y = HEIGHT / 2
        pipes = [new_pipe(WIDTH + i * PIPE_SPACING) for i in range(3)]
        pipe_speed = PIPE_SPEED
        score = 0
        game_over = False
        quote = ""
        restart = False

        while not restart:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                if (game_over and event.type == pygame.KEYDOWN
                        and event.key == pygame.K_SPACE):
                    restart = True

            if not game_over:
                keys = pygame.key.get_pressed()
                if keys[pygame.K_UP]:
                    bird_y -= BIRD_SPEED
                if keys[pygame.K_DOWN]:
                    bird_y += BIRD_SPEED
                lowest = HEIGHT - SNOW_GROUND_HEIGHT - BIRD_RADIUS
                bird_y = max(BIRD_RADIUS, min(lowest, bird_y))

                ground_offset = (ground_offset + pipe_speed) % WIDTH
                for pipe in pipes:
                    pipe.x -= pipe_speed
                    if not pipe.passed and pipe.x + PIPE_WIDTH < BIRD_X:
                        pipe.passed = True
                        score += 1
                        pipe_speed *= PIPE_SPEEDUP
                if pipes[0].x + PIPE_WIDTH < 0:
                    pipes.pop(0)
                    pipes.append(new_pipe(pipes[-1].x + PIPE_SPACING))

                if any(bird_hits(rect, bird_y)
                       for pipe in pipes for rect in pipe.rectangles()):
                    game_over = True
                    quote = fetch_quote()
                    save_score(score)
                    pygame.event.clear()   # ignore keys pressed while waiting

            update_snow(snow)
            if game_over:
                draw_game_over(score, quote, snow, ground_offset)
            else:
                screen.blit(SKY, (0, 0))
                for pipe in pipes:
                    draw_pipe(pipe)
                draw_snow_ground(ground_offset)    # canes look planted in it
                draw_eagle(int(bird_y), frame_count)
                draw_snow(snow)
                screen.blit(font.render(str(score), True, TEXT_COLOR),
                            (20, 20))

            pygame.display.flip()
            frame_count += 1
            clock.tick(60)


main()
