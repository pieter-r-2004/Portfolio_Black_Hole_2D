import pygame
import random
import math
import pygame_gui
pygame.init()

# setup display FIRST
info = pygame.display.Info()
screen = pygame.display.set_mode((info.current_w, info.current_h))

# THEN create UI manager
manager = pygame_gui.UIManager((info.current_w, info.current_h))

slider = pygame_gui.elements.UIHorizontalSlider(
    relative_rect=pygame.Rect(200, 10, 300, 30),
    start_value=0,
    value_range=(0, 50.0),
    manager=manager
)

slider2 = pygame_gui.elements.UIHorizontalSlider(
    relative_rect=pygame.Rect(200, 60, 300, 30),
    start_value=0,
    value_range=(0, 50000.0),
    manager=manager
)

slider3 = pygame_gui.elements.UIHorizontalSlider(
    relative_rect=pygame.Rect(200, 110, 300, 30),
    start_value=0,
    value_range=(0, 50000.0),
    manager=manager
)

# colors
BLACK = (0,0,0)
WHITE = (255, 255, 255)
ORANGE = (255, 165, 0)
YELLOW = (255, 255, 0)
BLUE = (100, 149, 237)
RED = (255, 80, 80)
GREEN = (0, 255, 0)
PURPLE = (128, 0, 128)

def random_debris_color():
    heat = random.random()

    if heat < 0.4:
        return (255, random.randint(120, 200), 0)  # bright orange
    elif heat < 0.7:
        return (255, random.randint(50, 120), 0)   # darker orange
    else:
        return (random.randint(120, 200), 0, 0)    # deep red
    
## random brightness variation for stars
def vary_brightness(color, min_factor=0.3, max_factor=1.0):
    factor = random.uniform(min_factor, max_factor)
    r, g, b = color
    return (int(r * factor), int(g * factor), int(b * factor))

# base star colors
STAR_COLORS = [WHITE, WHITE, WHITE, WHITE, ORANGE, YELLOW, BLUE, RED,
               WHITE, WHITE, WHITE, WHITE, PURPLE, ORANGE, YELLOW, BLUE, RED,WHITE,
               WHITE, WHITE, WHITE, ORANGE, YELLOW, BLUE, RED,ORANGE, YELLOW, BLUE, RED,
               PURPLE, ORANGE, YELLOW, BLUE, RED, ORANGE, YELLOW, BLUE, RED, GREEN]

# generate varied star colors
RANDOM_STAR_COLORS = [
    vary_brightness(random.choice(STAR_COLORS))
    for _ in range(100)
]

## create glowing bloom effect (used for black hole glow)
def create_bloom(radius, color):
    surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
    center = radius

    for r in range(radius, 0, -1):
        # smooth falloff glow
        alpha = int(180 * (r / radius) ** 2)
        pygame.draw.circle(surf, (*color, alpha), (center, center), r)

    return surf

# setup display
info = pygame.display.Info()
screen = pygame.display.set_mode((info.current_w, info.current_h))
pygame.display.set_caption("black hole")

## draw black hole core
def black_hole(screen, x, y):
    pygame.draw.circle(screen, BLACK, (x, y), 75)

## update display
def update():
    pygame.display.flip()

# create orange glow around black hole
orange_bloom = create_bloom(80, (255, 120, 40))

# create stars list
stars = []
for _ in range(1000): # amount of stars
    x = random.randint(0, info.current_w)
    y = random.randint(0, info.current_h)
    color = random.choice(RANDOM_STAR_COLORS)
    size = random.randint(1, 2)
    stars.append((x, y, color, size))

# pre-render stars onto surface for performance
star_surface = pygame.Surface((info.current_w, info.current_h))
star_surface.fill(BLACK)

# draw all stars once
for star in stars:
    x, y, color, size = star

    glow_radius = size * 6
    glow_surface = pygame.Surface((glow_radius*2, glow_radius*2), pygame.SRCALPHA)
    center = glow_radius

    # fading glow layers
    for i in range(3):
        radius = size + i * 3
        alpha = max(150 - i * 60, 0)
        pygame.draw.circle(glow_surface, (*color, alpha), (center, center), radius)

    # bright core of star
    pygame.draw.circle(glow_surface, (*color, 255), (center, center), size)

    star_surface.blit(glow_surface, (x - glow_radius, y - glow_radius))

### debris defs
debris = []

for _ in range(20000):  # amount of debris
    radius = random.randint(1,2)  
    angle = random.uniform(0, 2 * math.pi)
    speed = random.uniform(0.002, 0.01)
    size = random.randint(0, 2)

    debris.append({
        "radius": radius,
        "angle": angle,
        "speed": speed,
        "size": size,
        "color": random_debris_color()
    })

def debris_loop(width, height):
    cx, cy = width // 2, height // 2

    for d in debris:
        # update orbit
        d["angle"] += d["speed"] / (d["radius"] ** 0.02)

        # inward spiral 
        d["radius"] *= 0.99

        # reset if too close
        if d["radius"] < 80:
            d["radius"] = random.randint(80, 1800)
            d["angle"] = random.uniform(0, 2 * math.pi)
            d["color"] = random_debris_color()

        # calculate position
        x = cx + math.cos(d["angle"]) * d["radius"]
        y = cy + math.sin(d["angle"]) * d["radius"]

        # heating effect
        heat = 1 - (d["radius"] / 320)
        r, g, b = d["color"]

        color = (
            max(0, min(255, int(r + 120 * heat))),
            max(0, min(255, int(g + 80 * heat))),
            max(0, min(255, int(b)))
        )
        # draw with modified color
        pygame.draw.circle(screen, color, (int(x), int(y)), d["size"])

## gravity calculation
def gravity(x, y, G, M, k):
    # look for distance
    r = math.sqrt(x**2 + y**2) + 0.0001  #  avoids division by zero
    
    # Compute accelerations
    ax = -(G * M / r**3) * x + (k / r**3) * (-y)
    ay = -(G * M / r**3) * y + (k / r**3) * x
    
    return ax, ay

#### sphere object spawner
spheres = [] #sphere storage

#### green sphere (test object dont forget to remove)
spheres = []

def update_spheres(width, height):
    cx, cy = width // 2, height // 2

    G = slider.get_current_value()
    M = slider3.get_current_value()
    k = slider2.get_current_value()

    for s in spheres[:]:  # iterate over a copy
        dx = s["x"] - cx
        dy = s["y"] - cy

        ax, ay = gravity(dx, dy, G, M, k)

        s["vx"] += ax
        s["vy"] += ay

        s["x"] += s["vx"]
        s["y"] += s["vy"]

        # remove if too close
        if dx*dx + dy*dy < 80*80:
            spheres.remove(s)
        
def draw_spheres():
    for s in spheres:
        pygame.draw.circle(
            screen,
            (0, 255, 0),
            (int(s["x"]), int(s["y"])),
            s["radius"]
        )



### text display

### game loop setup
clock = pygame.time.Clock()
running = True
time_delta = 0



### main game loop
while running:
    ### text display and draw
    font = pygame.font.Font(None, 74)
    text = font.render(str(int(slider.get_current_value())), True, (255, 255, 255)) ##gravity
    text2 = font.render(str(int(slider2.get_current_value())), True, (255, 255, 255)) ##rotation
    text3 = font.render(str(int(slider3.get_current_value())), True, (255, 255, 255)) ##mass
    font = pygame.font.Font(None, 30)
    text4 = font.render("gravity", True, (255, 255, 255))
    text5 = font.render("rotation", True, (255, 255, 255))
    text6 = font.render("mass", True, (255, 255, 255))
    ### handle events (quit, input, etc.)
    for event in pygame.event.get():
        manager.process_events(event)

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = pygame.mouse.get_pos()

            spheres.append({
                "x": mx,
                "y": my,
                "vx": random.uniform(-2, 2),
                "vy": random.uniform(-2, 2),
                "radius": 6
            })

    manager.update(time_delta)

    ### get current screen size
    width, height = screen.get_size()

    ### draw background stars (pre-rendered)
    screen.blit(star_surface, (0, 0))

    ### draw glowing orange bloom (additive blending)
    screen.blit(
        orange_bloom,
        (width // 2 - 80, height // 2 - 80),  
        special_flags=pygame.BLEND_ADD
    )

    ### draw ui
    manager.draw_ui(screen)

    ### draw black hole on top of glow
    black_hole(screen, width // 2, height // 2)

    ### debris around black hole
    debris_loop(width, height)

    ### gravity stuff
    update_spheres(width, height)
    draw_spheres()

    ### update display + control FPS
    screen.blit(text, (10, 10))
    screen.blit(text2, (10, 60))
    screen.blit(text3, (10, 110))
    screen.blit(text4, (550,10))
    screen.blit(text5,(550,60))
    screen.blit(text6,(550,110))
    update()
    time_delta = clock.tick(60) / 1000.0

pygame.quit()
