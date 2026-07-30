import pygame
import math
import sys

# Window setup
WIDTH, HEIGHT = 1950, 1500
FPS = 60

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Physics Visualiser — by Reyansh Parab")
clock = pygame.time.Clock()

# Fonts
font_large = pygame.font.SysFont("Arial", 32, bold=True)
font_med   = pygame.font.SysFont("Arial", 22)
font_small = pygame.font.SysFont("Arial", 16)

# Colours
BLACK  = (0, 0, 0)
WHITE  = (255, 255, 255)
GRAY   = (40, 40, 40)
YELLOW = (255, 220, 50)
CYAN   = (50, 220, 255)
RED    = (220, 60, 60)
GREEN  = (60, 220, 100)
def scene_fma(t):
    screen.fill(GRAY)
    #Change from here if needed
    F = 400   # same force for both balls (Newtons)
    m1 = 2    # light ball mass (kg)
    m2 = 8    # heavy ball mass (kg)

    a1 = F / m1   # acceleration of light ball
    a2 = F / m2   # acceleration of heavy ball

    # Distance travelled: s = 0.5 * a * t^2
    # Scale t down so animation isn't too fast
    t_scaled = t * 0.04
    s1 = min(0.5 * a1 * t_scaled**2, WIDTH - 120)
    s2 = min(0.5 * a2 * t_scaled**2, WIDTH - 120)

    # Draw tracks
    pygame.draw.line(screen, WHITE, (80, 220), (WIDTH-80, 220), 2)
    pygame.draw.line(screen, WHITE, (80, 380), (WIDTH-80, 380), 2)

    # Draw balls
    pygame.draw.circle(screen, CYAN,   (80 + int(s1), 220), 22)  # light
    pygame.draw.circle(screen, RED,    (80 + int(s2), 380), 32)  # heavy (bigger)

    # Labels
    screen.blit(font_med.render(f"Light ball: m = {m1} kg   a = {a1:.1f} m/s²", True, CYAN),  (90, 170))
    screen.blit(font_med.render(f"Heavy ball: m = {m2} kg   a = {a2:.1f} m/s²", True, RED),   (90, 330))

    # Formula display
    screen.blit(font_large.render("F = ma", True, YELLOW), (WIDTH//2 - 60, 30))
    screen.blit(font_med.render(f"Force applied to both: F = {F} N", True, WHITE), (WIDTH//2 - 160, 80))
    screen.blit(font_small.render("Same force, different mass = different acceleration", True, WHITE), (WIDTH//2 - 200, 460))
    screen.blit(font_small.render("Press R to reset • Press M for menu", True, GRAY), (20, HEIGHT-30))


def freq_to_colour(f):
    """
    Map frequency (1-10 arbitrary units) to visible spectrum colour.
    1 = red, 5 = green, 10 = violet
    """
    if f <= 3:
        r = 220
        g = int(f / 3 * 100)
        b = 0
    elif f <= 6:
        r = int((6 - f) / 3 * 220)
        g = 200
        b = int((f - 3) / 3 * 150)
    else:
        r = 0
        g = int((10 - f) / 4 * 100)
        b = int(150 + (f - 6) / 4 * 105)
    return (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))


def scene_ehf(t, freq):
    screen.fill(GRAY)

    h = 6.63e-34   # Planck's constant
    f_real = freq * 1e14  # scale to real Hz
    E = h * f_real

    colour = freq_to_colour(freq)

    # Draw wave
    points = []
    wavelength_px = max(10, int(300 / freq))  # pixels per cycle
    amplitude = 80
    for x in range(80, WIDTH - 80):
        y = HEIGHT//2 + int(amplitude * math.sin(2 * math.pi * (x - t*2) / wavelength_px))
        points.append((x, y))

    if len(points) > 1:
        pygame.draw.lines(screen, colour, False, points, 3)

    # Labels
    screen.blit(font_large.render("E = hf", True, YELLOW), (WIDTH//2 - 55, 30))
    screen.blit(font_med.render(f"Frequency: {freq:.1f} × 10¹⁴ Hz", True, WHITE),  (30, 80))
    screen.blit(font_med.render(f"Energy:    {E:.2e} J", True, colour), (30, 115))

    # Spectrum bar
    for i in range(200):
        c = freq_to_colour(1 + i * 9/200)
        pygame.draw.rect(screen, c, (WIDTH//2 - 100 + i, HEIGHT - 80, 1, 30))
    pygame.draw.rect(screen, WHITE, (WIDTH//2 - 100 + int((freq-1)/9*200) - 2, HEIGHT - 85, 4, 40), 2)

    screen.blit(font_small.render("← RED (low energy)    VIOLET (high energy) →", True, WHITE), (WIDTH//2 - 140, HEIGHT - 45))
    screen.blit(font_small.render("←→ Arrow keys to change frequency • M for menu", True, GRAY), (20, HEIGHT-25))


def scene_interference(t, phase_offset):
    screen.fill(GRAY)

    amplitude = 60
    wavelength = 120
    y1_base = 180
    y2_base = 330
    y3_base = 490

    points1, points2, points3 = [], [], []

    for x in range(80, WIDTH - 80):
        # Wave 1
        w1 = amplitude * math.sin(2*math.pi*(x - t*2)/wavelength)
        # Wave 2 with phase offset
        w2 = amplitude * math.sin(2*math.pi*(x - t*2)/wavelength + phase_offset)
        # Combined
        combined = w1 + w2

        points1.append((x, y1_base + int(w1)))
        points2.append((x, y2_base + int(w2)))
        points3.append((x, y3_base + int(combined * 0.5)))

    if len(points1) > 1:
        pygame.draw.lines(screen, CYAN,  False, points1, 2)
        pygame.draw.lines(screen, RED,   False, points2, 2)
        pygame.draw.lines(screen, WHITE, False, points3, 3)

    # Determine interference type
    phase_norm = abs(phase_offset % (2*math.pi))
    if phase_norm < 0.5 or phase_norm > 5.8:
        interference_type = "CONSTRUCTIVE — waves add together"
        type_colour = GREEN
    elif 2.6 < phase_norm < 3.7:
        interference_type = "DESTRUCTIVE — waves cancel out"
        type_colour = RED
    else:
        interference_type = "Partial interference"
        type_colour = YELLOW

    # Labels
    screen.blit(font_large.render("Wave Interference", True, YELLOW), (WIDTH//2 - 130, 15))
    screen.blit(font_med.render("Wave 1", True, CYAN),  (20, y1_base - 30))
    screen.blit(font_med.render("Wave 2", True, RED),   (20, y2_base - 30))
    screen.blit(font_med.render("Combined", True, WHITE),(20, y3_base - 30))
    screen.blit(font_med.render(interference_type, True, type_colour), (WIDTH//2 - 160, y3_base + 45))
    screen.blit(font_small.render(f"Phase offset: {math.degrees(phase_offset):.0f}°", True, WHITE), (WIDTH - 220, 20))
    screen.blit(font_small.render("←→ Arrow keys to shift phase • M for menu", True, GRAY), (20, HEIGHT-25))


def main():
    running = True
    current_scene = "fma"
    t = 0.0
    freq = 4.0
    phase_offset = 0.0

    while running:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_1:
                    current_scene = "fma"
                elif event.key == pygame.K_2:
                    current_scene = "ehf"
                elif event.key == pygame.K_3:
                    current_scene = "interference"
                elif event.key == pygame.K_LEFT:
                    if current_scene == "ehf":
                        freq = max(1.0, freq - 0.5)
                    elif current_scene == "interference":
                        phase_offset = max(-(2 * math.pi), phase_offset - 0.2)
                elif event.key == pygame.K_RIGHT:
                    if current_scene == "ehf":
                        freq = min(10.0, freq + 0.5)
                    elif current_scene == "interference":
                        phase_offset = min(2 * math.pi, phase_offset + 0.2)
                elif event.key == pygame.K_r:
                    t = 0.0
                    freq = 4.0
                    phase_offset = 0.0

        if current_scene == "fma":
            scene_fma(t)
        elif current_scene == "ehf":
            scene_ehf(t, freq)
        else:
            scene_interference(t, phase_offset)

        pygame.display.flip()
        t += 1.0

    pygame.quit()


if __name__ == "__main__":
    main()