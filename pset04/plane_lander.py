"""A animation of a plane landing, controlled by the user.

The plane begins in a flying state. The user presses the down arrow key to
start descending. When the plane is close to the ground, the user must
press the up arrow key to raise the nose, otherwise the plane will crash.
After the plane touches the ground, the user presses the down arrow key
to lower the nose. Then they must press the return key to start braking.
The plane will come to a stop. At this point, the user can press the right
arrow key to start the plane again. It will accelerate on the ground until
it is going fast enough, at which point the user presses the up arrow key
to take off. The plane will then rise to a cruising altitude and fly until
the user presses the down arrow key to start descending again.
"""

import math
import random
from dataclasses import dataclass
import pygame

WIDTH, HEIGHT = 1024, 600
SKY_COLOR = (135, 240, 255)
GRASS_COLOR = (128, 255, 100)
GRASS_HEIGHT = 100
GRASS_TOP = HEIGHT - GRASS_HEIGHT
GRASS_RECTANGLE = (0, GRASS_TOP, WIDTH, GRASS_HEIGHT)
GROUND_LEVEL = HEIGHT - (GRASS_HEIGHT // 2)
TREE_SPACING = 173
MAX_PLANE_SPEED = 23
MIN_FLYING_SPEED = 5
TAKEOFF_SPEED = 15
EXPLOSION_LENGTH = 60  # frames (1 second at 60 fps)
AIRBORNE_STATES = ("flying", "rising", "descending", "landing")
CRUISING_ALTITUDE = 50
PLANE_COLOR = (110, 120, 130)
CANOPY_COLOR = (40, 60, 90)
MISSILE_SPEED = 25
ENEMY_COLOR = (180, 40, 40)
ENEMY_SPEED = 6
ENEMY_SCALE = 3                 # enemies are a bit smaller than the player
ENEMY_SPAWN_FRAMES = 90         # a new enemy every 1.5 seconds
ENEMY_MIN_Y = 40                # highest an enemy flies
ENEMY_MAX_Y = GRASS_TOP - 170   # lowest, staying above the buildings

# Side view of a fighter jet, nose pointing right (+x), top is +y
JET_BODY = [
    (22, 0), (14, 1.5), (10, 3.5), (5, 3.5), (2, 2), (-10, 2),
    (-14, 8), (-18, 8), (-17, 2), (-20, 1.5), (-20, -1.5),
    (-8, -2), (-14, -6), (-10, -6), (4, -2), (14, -1.5)]
JET_CANOPY = [(14, 1.5), (10, 3.5), (5, 3.5), (2, 2)]

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Plane Landing")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)
pygame.key.set_repeat(200, 50)  # holding a key repeats it every 50 ms


def jet_to_screen(points, cx, cy, rotation, scale, facing=1):
    """Rotate jet points, scale them, and place them centered at (cx, cy).

    facing is 1 for a jet pointing right, -1 for one pointing left.
    """
    c, s = math.cos(rotation), math.sin(rotation)
    return [(cx + facing * scale * (x*c - y*s), cy - scale * (x*s + y*c))
            for x, y in points]


@dataclass
class Plane:
    x: int
    y: int
    state: str = "flying"
    speed: int = MAX_PLANE_SPEED
    rotation: int = 0
    color: tuple = PLANE_COLOR
    explosion_frames: int = 0

    def to_screen(self, points):
        """Rotate points by the plane's rotation and place them on screen."""
        return jet_to_screen(points, WIDTH//2, self.y, self.rotation, 4)

    def draw(self):
        pygame.draw.polygon(screen, self.color, self.to_screen(JET_BODY))
        pygame.draw.polygon(screen, CANOPY_COLOR, self.to_screen(JET_CANOPY))

    def nose(self):
        """Screen position of the tip of the nose, where missiles start."""
        return self.to_screen([(22, 0)])[0]

    # The states are:
    #
    # "flying"     : the plane is in the air at the cruising altitude,
    #                moving forward. The user can press the down arrow
    #                key to start descending.
    # "descending" : the plane is descending towards the ground, facing
    #                downwards. The user can press the up arrow key to
    #                raise the nose and start landing. If they raise the
    #                nose too early, the plane will start rising again.
    #                If they raise the nose too late, the plane will
    #                crash. Raising it just right will put the plane
    #                in the "landing" state.
    # "landing"    : the plane has just brought the nose up, right above
    #                the ground, and is still going down. When it hits
    #                the ground, it will be in the "touching" state.
    # "touching"   : the plane has just touched the ground, and is
    #                still moving forward with the nose up. The user
    #                can press the down arrow key to lower the nose,
    #                but it will still be moving forward fast.
    # "down"       : the user has just lowered the nose so all wheels
    #                are on the ground and the plane is moving
    #                forward. The user needs to press the Return key
    #                here to start braking.
    # "braking"    : the plane is on the ground, decelerating. When
    #                it comes to a stop, it will be in the "stopped"
    #                state.
    # "stopped"    : the plane has come to a stop on the ground.
    #                In the stopped state, the user can press the right
    #                arrow key to start the plane moving again.
    # "starting"   : the plane is starting to move on the ground, and
    #                the user can press the up arrow key to take off.
    # "rising"     : the plane is rising after touching down. It will
    #                keep rising until it reaches the cruising altitude
    #                in which case it will automatically level off and
    #                return to the "flying" state.
    # "crashed"    : the plane has crashed and is no longer moving.

    def move(self):
        if self.state != "stopped":
            self.x = (self.x + self.speed) % (2 * TREE_SPACING)
        if self.state == "flying":
            pass
        elif self.state == "descending":
            self.y += self.speed * 0.1
            if self.y >= GROUND_LEVEL:
                self.state = "crashed"
                self.color = (255, 0, 0)  # red for crashed
                self.explosion_frames = EXPLOSION_LENGTH
                self.speed = 0
                self.y = GROUND_LEVEL
        elif self.state == "landing":
            self.y += self.speed * 0.1
            if self.y >= GROUND_LEVEL:
                self.state = "touching"
                self.y = GROUND_LEVEL
        elif self.state == "touching":
            pass
        elif self.state == "down":
            pass
        elif self.state == "braking":
            self.speed -= 0.1
            if self.speed <= 0:
                self.speed = 0
                self.state = "stopped"
        elif self.state == "starting":
            self.y = GROUND_LEVEL
            if self.speed >= MAX_PLANE_SPEED:
                self.speed = MAX_PLANE_SPEED
        elif self.state == "rising":
            self.y -= self.speed * 0.1
            if self.y <= CRUISING_ALTITUDE:
                self.y = CRUISING_ALTITUDE
                self.state = "flying"
                self.rotation = 0


plane = Plane(0, y=CRUISING_ALTITUDE)


@dataclass
class Missile:
    x: float
    y: float
    angle: float  # same as the plane's rotation when it was fired

    def move(self):
        self.x += MISSILE_SPEED * math.cos(self.angle)
        self.y -= MISSILE_SPEED * math.sin(self.angle)

    def draw(self):
        # Body points backward from the tip, with a flame at the tail
        dx, dy = math.cos(self.angle), -math.sin(self.angle)
        tail = (self.x - 20*dx, self.y - 20*dy)
        pygame.draw.line(screen, (240, 240, 240), (self.x, self.y), tail, 4)
        pygame.draw.circle(screen, (255, 140, 0), tail, 4)

    def is_gone(self):
        return self.x > WIDTH or self.y < 0 or self.y > GROUND_LEVEL


missiles = []


def fire_missile():
    x, y = plane.nose()
    missiles.append(Missile(x, y, plane.rotation))


def update_missiles():
    for missile in missiles:
        missile.move()
        missile.draw()
    missiles[:] = [m for m in missiles if not m.is_gone()]


def draw_tree(x, y):
    pygame.draw.rect(screen, (139, 69, 19), (x-5, y-20, 10, 20))
    pygame.draw.polygon(screen, (0, 128, 0), [(x-30, y-20), (x+30, y-20), (x, y-100)])

def draw_building(x, y, scale=2):
    s = scale
    pygame.draw.rect(screen, (169, 169, 169), (x-20*s, y-60*s, 40*s, 60*s))
    pygame.draw.rect(screen, (0, 0, 0), (x-15*s, y-55*s, 10*s, 10*s))
    pygame.draw.rect(screen, (0, 0, 0), (x+5*s, y-55*s, 10*s, 10*s))
    pygame.draw.rect(screen, (0, 0, 0), (x-15*s, y-35*s, 10*s, 10*s))
    pygame.draw.rect(screen, (0, 0, 0), (x+5*s, y-35*s, 10*s, 10*s))

def draw_fireball(center, radius):
    pygame.draw.circle(screen, (255, 0, 0), center, radius)
    pygame.draw.circle(screen, (255, 140, 0), center, radius * 0.7)
    pygame.draw.circle(screen, (255, 255, 0), center, radius * 0.4)

def draw_explosion():
    if plane.explosion_frames <= 0:
        return
    # progress goes from 0 (just crashed) to 1 (explosion finished)
    progress = 1 - plane.explosion_frames / EXPLOSION_LENGTH
    draw_fireball((WIDTH // 2, plane.y), 20 + 100 * progress)
    plane.explosion_frames -= 1


@dataclass
class Enemy:
    x: float
    y: float

    def move(self):
        self.x -= ENEMY_SPEED

    def draw(self):
        # Same jet shape as the player, but red and facing left
        pygame.draw.polygon(screen, ENEMY_COLOR, jet_to_screen(
            JET_BODY, self.x, self.y, 0, ENEMY_SCALE, facing=-1))
        pygame.draw.polygon(screen, CANOPY_COLOR, jet_to_screen(
            JET_CANOPY, self.x, self.y, 0, ENEMY_SCALE, facing=-1))

    def is_hit_by(self, missile):
        return (abs(missile.x - self.x) < 20 * ENEMY_SCALE and
                abs(missile.y - self.y) < 6 * ENEMY_SCALE)

    def is_gone(self):
        return self.x < -100


@dataclass
class Explosion:
    x: float
    y: float
    frames: int = EXPLOSION_LENGTH // 2

    def draw(self):
        progress = 1 - self.frames / (EXPLOSION_LENGTH // 2)
        draw_fireball((self.x, self.y), 10 + 60 * progress)
        self.frames -= 1


enemies = []
explosions = []
score = 0
spawn_timer = 0


def update_enemies():
    global score, spawn_timer
    spawn_timer -= 1
    if spawn_timer <= 0:
        y = random.randint(ENEMY_MIN_Y, ENEMY_MAX_Y)
        enemies.append(Enemy(WIDTH + 80, y))
        spawn_timer = ENEMY_SPAWN_FRAMES
    for enemy in enemies[:]:
        enemy.move()
        for missile in missiles:
            if enemy.is_hit_by(missile):
                enemies.remove(enemy)
                missiles.remove(missile)
                explosions.append(Explosion(enemy.x, enemy.y))
                score += 1
                break
    enemies[:] = [e for e in enemies if not e.is_gone()]
    for enemy in enemies:
        enemy.draw()
    for explosion in explosions:
        explosion.draw()
    explosions[:] = [e for e in explosions if e.frames > 0]

def draw_speedometer():
    text = font.render(f"Speed: {round(plane.speed)}", True, (0, 0, 0))
    screen.blit(text, (10, 10))
    text = font.render(f"Score: {score}", True, (0, 0, 0))
    screen.blit(text, (10, 40))

def draw_scene():
    if plane.state != "stopped":
        screen.fill(SKY_COLOR)
        pygame.draw.rect(screen, GRASS_COLOR, GRASS_RECTANGLE)
        x = -plane.x
        i = 0
        while x < WIDTH + TREE_SPACING:
            if i % 2 == 0:
                draw_tree(x, GRASS_TOP)
            else:
                draw_building(x, GRASS_TOP)
            x += TREE_SPACING
            i += 1
        update_missiles()
        update_enemies()
        plane.draw()
        plane.move()
        draw_explosion()
        draw_speedometer()
    clock.tick(60)
    pygame.display.flip()


while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.display.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_DOWN and plane.state == "flying":
                plane.rotation = -0.2
                plane.state = "descending"
            elif event.key == pygame.K_UP and plane.state == "descending":
                plane.rotation = 0.2
                if plane.y < GROUND_LEVEL - 100:
                    plane.state = "rising"
                else:
                    plane.state = "landing"
            elif event.key == pygame.K_DOWN and plane.state == "touching":
                plane.rotation = 0
                plane.state = "down"
            elif event.key == pygame.K_RETURN and plane.state == "down":
                plane.state = "braking"
            elif event.key == pygame.K_RIGHT and plane.state in \
                    ("stopped", "touching", "down", "braking", "starting"):
                plane.rotation = 0
                plane.state = "starting"
                plane.speed = min(plane.speed + 1, MAX_PLANE_SPEED)
            elif event.key == pygame.K_LEFT and plane.state in \
                    ("touching", "down", "braking", "starting"):
                plane.speed = max(plane.speed - 1, 0)
            elif event.key == pygame.K_RIGHT and plane.state == "crashed":
                plane.color = PLANE_COLOR
                plane.explosion_frames = 0
                plane.rotation = 0
                plane.state = "starting"
                plane.speed = 1
            elif event.key == pygame.K_UP and plane.state == "starting" \
                    and plane.speed >= TAKEOFF_SPEED:
                plane.rotation = 0.1
                plane.state = "rising"
            elif event.key == pygame.K_RIGHT and plane.state in AIRBORNE_STATES:
                plane.speed = min(plane.speed + 1, MAX_PLANE_SPEED)
            elif event.key == pygame.K_LEFT and plane.state in AIRBORNE_STATES:
                plane.speed = max(plane.speed - 1, MIN_FLYING_SPEED)
            elif event.key == pygame.K_SPACE and \
                    plane.state not in ("stopped", "crashed"):
                fire_missile()
    draw_scene()
