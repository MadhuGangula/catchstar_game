"""
Catch the Falling Stars!
A fun interactive game for kids!

Features:
- Power-ups: Magnet, Slow Motion, Shield, Extra Life
- Kid-favorite themes: Peppa Pig, Bluey, and more!
- Player profiles and Leaderboard
- Background music and sound effects
"""

import pygame
import random
import math
import array
import json
import os

pygame.init()
pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)

SAVE_DIR = os.path.dirname(os.path.abspath(__file__))
PROFILE_FILE = os.path.join(SAVE_DIR, "player_profile.json")
LEADERBOARD_FILE = os.path.join(SAVE_DIR, "leaderboard.json")

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Catch the Falling Stars!")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
GOLD = (255, 215, 0)
PINK = (255, 182, 193)
CYAN = (0, 255, 255)
ORANGE = (255, 165, 0)
PURPLE = (186, 85, 211)
GREEN = (50, 205, 50)
RED = (255, 99, 71)
LIGHT_BLUE = (135, 206, 250)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)


# ============== THEME SYSTEM ==============
class Theme:
    def __init__(self, name, display_name, sky_top, sky_bottom, ground_colors,
                 star_colors, special_color, basket_color, basket_accent,
                 decoration_type, ui_accent):
        self.name = name
        self.display_name = display_name
        self.sky_top = sky_top
        self.sky_bottom = sky_bottom
        self.ground_colors = ground_colors
        self.star_colors = star_colors
        self.special_color = special_color
        self.basket_color = basket_color
        self.basket_accent = basket_accent
        self.decoration_type = decoration_type
        self.ui_accent = ui_accent


THEMES = {
    'night_sky': Theme('night_sky', 'Night Sky', (15, 15, 60), (40, 40, 100),
        ((34, 139, 34), (50, 205, 50)), [YELLOW, GOLD, PINK, CYAN, ORANGE, PURPLE],
        GOLD, (139, 69, 19), (160, 82, 45), 'stars_moon', LIGHT_BLUE),

    'peppa_pig': Theme('peppa_pig', 'Peppa Pig', (135, 206, 250), (200, 230, 255),
        ((139, 90, 43), (160, 110, 60)), [(255, 105, 180), (255, 182, 193), (255, 160, 122), (255, 218, 185)],
        (255, 215, 0), (255, 105, 180), (255, 150, 200), 'peppa', (255, 105, 180)),

    'bluey': Theme('bluey', 'Bluey', (135, 206, 235), (176, 224, 230),
        ((124, 252, 0), (144, 238, 144)), [(100, 149, 237), (255, 165, 0), (255, 182, 193), (152, 251, 152)],
        (255, 215, 0), (100, 149, 237), (135, 206, 250), 'bluey', (100, 149, 237)),

    'ocean': Theme('ocean', 'Ocean', (0, 80, 120), (0, 120, 180),
        ((194, 178, 128), (210, 190, 140)), [(255, 127, 80), (127, 255, 212), (255, 182, 193)],
        (255, 215, 0), (139, 90, 43), (160, 110, 60), 'underwater', (64, 224, 208)),

    'candy': Theme('candy', 'Candy Land', (255, 200, 220), (255, 150, 180),
        ((150, 255, 150), (180, 255, 180)), [(255, 105, 180), (255, 255, 100), (150, 255, 150), (150, 200, 255)],
        (255, 215, 0), (255, 105, 180), (255, 150, 200), 'candy', (255, 105, 180)),

    'space': Theme('space', 'Space', (5, 5, 30), (20, 10, 50),
        ((60, 60, 80), (80, 80, 100)), [(255, 100, 100), (100, 255, 100), (100, 100, 255), (255, 255, 100)],
        (255, 215, 0), (100, 100, 120), (140, 140, 160), 'space', (150, 150, 255)),
}

THEME_ORDER = ['peppa_pig', 'bluey', 'night_sky', 'ocean', 'candy', 'space']


# ============== SOUND SYSTEM ==============
class SoundGenerator:
    SAMPLE_RATE = 44100

    @staticmethod
    def create_sound(freq_start, freq_end, duration, volume=0.3):
        samples = array.array('h')
        num_samples = int(SoundGenerator.SAMPLE_RATE * duration)
        for i in range(num_samples):
            t = i / SoundGenerator.SAMPLE_RATE
            freq = freq_start + (freq_end - freq_start) * (t / duration)
            value = math.sin(2 * math.pi * freq * t)
            envelope = 1.0 - (t / duration) ** 0.5
            if t < 0.01:
                envelope *= t / 0.01
            sample = int(value * volume * 32767 * envelope)
            samples.append(sample)
            samples.append(sample)
        return pygame.mixer.Sound(buffer=samples)

    @staticmethod
    def create_powerup_sound():
        samples = array.array('h')
        duration = 0.3
        num_samples = int(SoundGenerator.SAMPLE_RATE * duration)
        for i in range(num_samples):
            t = i / SoundGenerator.SAMPLE_RATE
            freq = 400 + t * 800
            value = math.sin(2 * math.pi * freq * t) * 0.5
            value += math.sin(2 * math.pi * freq * 1.5 * t) * 0.3
            envelope = 1.0 - (t / duration) ** 0.3
            sample = int(value * 0.3 * 32767 * envelope)
            samples.append(sample)
            samples.append(sample)
        return pygame.mixer.Sound(buffer=samples)

    @staticmethod
    def create_music():
        samples = array.array('h')
        duration = 8.0
        num_samples = int(SoundGenerator.SAMPLE_RATE * duration)
        melody = [(523, 0.0), (587, 0.5), (659, 1.0), (784, 1.5), (659, 2.0), (587, 2.5),
                  (523, 3.0), (659, 3.5), (784, 4.0), (880, 4.5), (784, 5.0), (659, 5.5),
                  (523, 6.0), (587, 6.5), (659, 7.0), (523, 7.5)]
        for i in range(num_samples):
            t = i / SoundGenerator.SAMPLE_RATE
            value = 0
            for freq, start in melody:
                if t >= start and t < start + 0.4:
                    local_t = t - start
                    env = math.exp(-local_t * 3) * 0.25
                    value += math.sin(2 * math.pi * freq * t) * env
            value += math.sin(2 * math.pi * 262 * t) * 0.08
            sample = int(value * 0.5 * 32767)
            sample = max(-32767, min(32767, sample))
            samples.append(sample)
            samples.append(sample)
        return pygame.mixer.Sound(buffer=samples)


sounds = {
    'catch': SoundGenerator.create_sound(800, 1200, 0.15, 0.3),
    'special': SoundGenerator.create_sound(523, 1047, 0.3, 0.25),
    'miss': SoundGenerator.create_sound(300, 150, 0.3, 0.2),
    'gameover': SoundGenerator.create_sound(400, 200, 0.8, 0.2),
    'levelup': SoundGenerator.create_sound(523, 1047, 0.4, 0.25),
    'start': SoundGenerator.create_sound(392, 784, 0.5, 0.25),
    'powerup': SoundGenerator.create_powerup_sound(),
    'music': SoundGenerator.create_music(),
}

for name, sound in sounds.items():
    sound.set_volume(0.4 if name == 'music' else 0.5)

# Fonts - improved sizes and using bold where available
title_font = pygame.font.Font(None, 72)
large_font = pygame.font.Font(None, 52)
medium_font = pygame.font.Font(None, 38)
small_font = pygame.font.Font(None, 30)
tiny_font = pygame.font.Font(None, 24)
play_font = pygame.font.Font(None, 46)  # Special font for play button

clock = pygame.time.Clock()
FPS = 60

DIFFICULTY = {
    'easy': {'spawn_rate': 80, 'speed': (1.5, 3), 'lives': 7, 'multiplier': 1.0},
    'medium': {'spawn_rate': 60, 'speed': (2, 4), 'lives': 5, 'multiplier': 1.5},
    'hard': {'spawn_rate': 40, 'speed': (3, 5.5), 'lives': 3, 'multiplier': 2.0},
}


# ============== POWER-UP SYSTEM ==============
class PowerUp:
    TYPES = {
        'magnet': {'color': (255, 50, 50), 'duration': 300, 'symbol': 'M'},
        'slow': {'color': (50, 150, 255), 'duration': 360, 'symbol': 'S'},
        'shield': {'color': (50, 255, 50), 'duration': 1, 'symbol': '+'},
        'life': {'color': (255, 100, 200), 'duration': 0, 'symbol': 'L'},
    }

    def __init__(self):
        self.type = random.choice(list(self.TYPES.keys()))
        self.x = random.randint(60, SCREEN_WIDTH - 60)
        self.y = -30
        self.size = 25
        self.speed = 2
        self.rotation = 0
        self.pulse = 0

    def update(self):
        self.y += self.speed
        self.rotation += 3
        self.pulse = (self.pulse + 0.15) % (2 * math.pi)

    def draw(self, surface):
        info = self.TYPES[self.type]
        pulse_size = self.size + math.sin(self.pulse) * 4

        # Glow effect
        glow_color = tuple(min(255, c + 50) for c in info['color'])
        pygame.draw.circle(surface, glow_color, (int(self.x), int(self.y)), int(pulse_size + 5), 3)

        # Main circle
        pygame.draw.circle(surface, info['color'], (int(self.x), int(self.y)), int(pulse_size))
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), int(pulse_size), 2)

        # Symbol
        text = medium_font.render(info['symbol'], True, WHITE)
        text_rect = text.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(text, text_rect)


# ============== GAME CLASSES ==============
class PlayerProfile:
    def __init__(self):
        self.name = "Player"
        self.total_stars = 0
        self.games_played = 0
        self.best_score = 0
        self.preferred_difficulty = 'medium'
        self.preferred_theme = 'peppa_pig'
        self.load()

    def load(self):
        try:
            if os.path.exists(PROFILE_FILE):
                with open(PROFILE_FILE, 'r') as f:
                    data = json.load(f)
                    self.name = data.get('name', 'Player')
                    self.total_stars = data.get('total_stars', 0)
                    self.games_played = data.get('games_played', 0)
                    self.best_score = data.get('best_score', 0)
                    self.preferred_difficulty = data.get('preferred_difficulty', 'medium')
                    self.preferred_theme = data.get('preferred_theme', 'peppa_pig')
        except:
            pass

    def save(self):
        try:
            with open(PROFILE_FILE, 'w') as f:
                json.dump({
                    'name': self.name, 'total_stars': self.total_stars,
                    'games_played': self.games_played, 'best_score': self.best_score,
                    'preferred_difficulty': self.preferred_difficulty,
                    'preferred_theme': self.preferred_theme
                }, f, indent=2)
        except:
            pass

    def update_stats(self, score, stars):
        self.games_played += 1
        self.total_stars += stars
        self.best_score = max(self.best_score, score)
        self.save()


class Leaderboard:
    def __init__(self):
        self.scores = []
        self.load()

    def load(self):
        try:
            if os.path.exists(LEADERBOARD_FILE):
                with open(LEADERBOARD_FILE, 'r') as f:
                    self.scores = json.load(f)
        except:
            self.scores = []

    def save(self):
        try:
            with open(LEADERBOARD_FILE, 'w') as f:
                json.dump(self.scores, f)
        except:
            pass

    def add_score(self, name, score, difficulty, stars, level):
        self.scores.append({'name': name, 'score': score, 'difficulty': difficulty, 'stars': stars, 'level': level})
        self.scores.sort(key=lambda x: x['score'], reverse=True)
        self.scores = self.scores[:10]
        self.save()
        return next((i + 1 for i, s in enumerate(self.scores) if s['score'] == score), -1)


class Star:
    def __init__(self, difficulty, theme, slow_motion=False):
        settings = DIFFICULTY[difficulty]
        self.x = random.randint(50, SCREEN_WIDTH - 50)
        self.y = -30
        self.size = random.randint(20, 35)
        speed_range = settings['speed']
        self.base_speed = random.uniform(speed_range[0], speed_range[1])
        self.speed = self.base_speed * (0.4 if slow_motion else 1.0)
        self.color = random.choice(theme.star_colors)
        self.rotation = 0
        self.rotation_speed = random.uniform(-3, 3)
        self.twinkle = random.random() * math.pi * 2
        self.points = random.choice([10, 20, 30])
        self.is_special = random.random() < 0.1
        if self.is_special:
            self.color = theme.special_color
            self.size = 40
            self.points = 50

    def update(self, slow_motion=False):
        self.speed = self.base_speed * (0.4 if slow_motion else 1.0)
        self.y += self.speed
        self.rotation += self.rotation_speed
        self.twinkle = (self.twinkle + 0.2) % (2 * math.pi)

    def draw(self, surface):
        size = self.size + math.sin(self.twinkle) * 3
        points = []
        for i in range(10):
            angle = math.radians(self.rotation + i * 36 - 90)
            r = size if i % 2 == 0 else size * 0.4
            points.append((self.x + r * math.cos(angle), self.y + r * math.sin(angle)))
        pygame.draw.polygon(surface, self.color, points)
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), int(size * 0.2))

        if self.is_special:
            for angle in range(0, 360, 45):
                rad = math.radians(angle + self.rotation * 2)
                sx = self.x + math.cos(rad) * (size + 10)
                sy = self.y + math.sin(rad) * (size + 10)
                pygame.draw.circle(surface, WHITE, (int(sx), int(sy)), 3)


class Basket:
    def __init__(self, theme):
        self.width, self.height = 120, 60
        self.x = SCREEN_WIDTH // 2 - self.width // 2
        self.y = SCREEN_HEIGHT - 80
        self.speed = 8
        self.color = theme.basket_color
        self.accent = theme.basket_accent

    def move(self, direction):
        self.x = max(0, min(SCREEN_WIDTH - self.width, self.x + direction * self.speed))

    def move_to(self, target_x):
        """Move basket towards target x position (for mouse control)"""
        target = target_x - self.width // 2
        target = max(0, min(SCREEN_WIDTH - self.width, target))
        # Smooth movement towards target
        diff = target - self.x
        if abs(diff) > 2:
            self.x += diff * 0.2  # Smooth follow
        else:
            self.x = target

    def draw(self, surface, has_shield=False):
        points = [(self.x + 10, self.y), (self.x + self.width - 10, self.y),
                  (self.x + self.width, self.y + self.height), (self.x, self.y + self.height)]
        pygame.draw.polygon(surface, self.color, points)
        for i in range(3):
            y = self.y + 15 + i * 15
            pygame.draw.line(surface, self.accent, (self.x + 5, y), (self.x + self.width - 5, y), 3)

        if has_shield:
            pygame.draw.ellipse(surface, (50, 255, 50),
                              (self.x - 10, self.y - 10, self.width + 20, self.height + 20), 4)


class Particle:
    def __init__(self, x, y, color):
        self.x, self.y = x, y
        self.color = color
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-5, -1)
        self.life = 30
        self.size = random.randint(3, 8)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.2
        self.life -= 1
        self.size = max(1, self.size - 0.2)

    def draw(self, surface):
        if self.life > 0:
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), int(self.size))


class Button:
    def __init__(self, x, y, w, h, text, color, hover_color=None, icon=None):
        self.rect = pygame.Rect(x - w // 2, y - h // 2, w, h)
        self.text = text
        self.color = color
        self.hover_color = hover_color or tuple(min(255, c + 40) for c in color)
        self.dark_color = tuple(max(0, c - 60) for c in color)
        self.light_color = tuple(min(255, c + 80) for c in color)
        self.hovered = False
        self.selected = False
        self.icon = icon  # Optional icon character
        self.press_offset = 0

    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)
        # Animate press effect
        if self.hovered:
            self.press_offset = min(2, self.press_offset + 0.5)
        else:
            self.press_offset = max(0, self.press_offset - 0.5)

    def draw(self, surface):
        offset = int(self.press_offset)

        # 3D shadow (darker, offset down)
        shadow_rect = self.rect.copy()
        shadow_rect.y += 4
        pygame.draw.rect(surface, self.dark_color, shadow_rect, border_radius=10)

        # Main button body (moves down slightly when hovered)
        body_rect = self.rect.copy()
        body_rect.y += offset

        # Gradient effect - draw multiple rects
        color = self.hover_color if self.hovered or self.selected else self.color
        pygame.draw.rect(surface, color, body_rect, border_radius=10)

        # Top highlight (3D effect)
        highlight_rect = pygame.Rect(body_rect.x + 3, body_rect.y + 2, body_rect.width - 6, body_rect.height // 3)
        highlight_surface = pygame.Surface((highlight_rect.width, highlight_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(highlight_surface, (*self.light_color, 80), (0, 0, highlight_rect.width, highlight_rect.height), border_radius=8)
        surface.blit(highlight_surface, highlight_rect.topleft)

        # Border
        border_color = WHITE if self.hovered else tuple(min(255, c + 30) for c in color)
        pygame.draw.rect(surface, border_color, body_rect, 2, border_radius=10)

        # Icon and text
        text_y = body_rect.centery + offset
        # Use larger font for big buttons (height > 50)
        use_font = play_font if body_rect.height > 50 else small_font
        if self.icon:
            icon_text = medium_font.render(self.icon, True, WHITE)
            text_render = use_font.render(self.text, True, WHITE)
            total_width = icon_text.get_width() + 8 + text_render.get_width()
            icon_x = body_rect.centerx - total_width // 2
            surface.blit(icon_text, (icon_x, text_y - icon_text.get_height() // 2))
            surface.blit(text_render, (icon_x + icon_text.get_width() + 8, text_y - text_render.get_height() // 2))
        else:
            text = use_font.render(self.text, True, WHITE)
            # Add text shadow for depth
            shadow = use_font.render(self.text, True, (0, 0, 0))
            surface.blit(shadow, shadow.get_rect(center=(body_rect.centerx + 1, text_y + 1)))
            surface.blit(text, text.get_rect(center=(body_rect.centerx, text_y)))


class ThemeButton:
    def __init__(self, x, y, theme):
        self.rect = pygame.Rect(x - 60, y - 40, 120, 80)
        self.theme = theme
        self.hovered = False
        self.selected = False
        self.pulse = 0
        self.hover_offset = 0

    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)
        self.pulse = (self.pulse + 0.1) % (2 * math.pi)
        # Hover animation
        if self.hovered:
            self.hover_offset = min(2, self.hover_offset + 0.3)
        else:
            self.hover_offset = max(0, self.hover_offset - 0.3)

    def draw(self, surface):
        offset = int(self.hover_offset)

        # 3D Shadow
        shadow_rect = self.rect.copy()
        shadow_rect.y += 5
        shadow_color = tuple(max(0, c - 40) for c in self.theme.sky_bottom)
        pygame.draw.rect(surface, shadow_color, shadow_rect, border_radius=10)

        # Main rect (moves up slightly when hovered)
        draw_rect = self.rect.copy()
        draw_rect.y += offset

        # Glow when selected
        if self.selected:
            glow = draw_rect.inflate(10 + math.sin(self.pulse) * 4, 10 + math.sin(self.pulse) * 4)
            pygame.draw.rect(surface, self.theme.ui_accent, glow, 4, border_radius=12)

        # Gradient background
        for i in range(draw_rect.height):
            ratio = i / draw_rect.height
            r = int(self.theme.sky_top[0] + (self.theme.sky_bottom[0] - self.theme.sky_top[0]) * ratio)
            g = int(self.theme.sky_top[1] + (self.theme.sky_bottom[1] - self.theme.sky_top[1]) * ratio)
            b = int(self.theme.sky_top[2] + (self.theme.sky_bottom[2] - self.theme.sky_top[2]) * ratio)
            pygame.draw.line(surface, (r, g, b), (draw_rect.x, draw_rect.y + i),
                           (draw_rect.x + draw_rect.width, draw_rect.y + i))

        # Top highlight for 3D effect
        highlight_rect = pygame.Rect(draw_rect.x + 3, draw_rect.y + 2, draw_rect.width - 6, 15)
        highlight_surface = pygame.Surface((highlight_rect.width, highlight_rect.height), pygame.SRCALPHA)
        highlight_color = tuple(min(255, c + 60) for c in self.theme.sky_top)
        pygame.draw.rect(highlight_surface, (*highlight_color, 80), (0, 0, highlight_rect.width, highlight_rect.height), border_radius=6)
        surface.blit(highlight_surface, highlight_rect.topleft)

        # Ground
        pygame.draw.rect(surface, self.theme.ground_colors[0],
                        (draw_rect.x, draw_rect.bottom - 12, draw_rect.width, 12))

        # Border
        border_color = WHITE if self.selected else (self.theme.ui_accent if self.hovered else (100, 100, 100))
        pygame.draw.rect(surface, border_color, draw_rect, 3 if self.selected else 2, border_radius=10)

        # Name with shadow
        name_shadow = small_font.render(self.theme.display_name, True, (0, 0, 0))
        surface.blit(name_shadow, name_shadow.get_rect(center=(draw_rect.centerx + 1, draw_rect.bottom + 15)))
        name = small_font.render(self.theme.display_name, True, WHITE)
        surface.blit(name, name.get_rect(center=(draw_rect.centerx, draw_rect.bottom + 14)))

        # Mini star
        self.draw_star(surface, draw_rect.centerx, draw_rect.centery - 5, 12, self.theme.star_colors[0])

    def draw_star(self, surface, x, y, size, color):
        points = []
        for i in range(10):
            angle = math.radians(i * 36 - 90)
            r = size if i % 2 == 0 else size * 0.4
            points.append((x + r * math.cos(angle), y + r * math.sin(angle)))
        pygame.draw.polygon(surface, color, points)


class TextInput:
    def __init__(self, x, y, w, h, text=""):
        self.rect = pygame.Rect(x - w // 2, y - h // 2, w, h)
        self.text = text
        self.active = False
        self.cursor_visible = True
        self.cursor_timer = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        elif event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_RETURN:
                self.active = False
            elif len(self.text) < 12 and event.unicode.isprintable():
                self.text += event.unicode

    def update(self):
        self.cursor_timer = (self.cursor_timer + 1) % 60
        self.cursor_visible = self.cursor_timer < 30

    def draw(self, surface):
        pygame.draw.rect(surface, DARK_GRAY, self.rect, border_radius=5)
        pygame.draw.rect(surface, CYAN if self.active else LIGHT_BLUE, self.rect, 2, border_radius=5)
        display = self.text + ("|" if self.active and self.cursor_visible else "")
        text = medium_font.render(display, True, WHITE)
        surface.blit(text, text.get_rect(center=self.rect.center))


# ============== BACKGROUND RENDERER ==============
class BackgroundRenderer:
    @staticmethod
    def draw(surface, theme, time_offset):
        # Sky gradient
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            r = int(theme.sky_top[0] + (theme.sky_bottom[0] - theme.sky_top[0]) * ratio)
            g = int(theme.sky_top[1] + (theme.sky_bottom[1] - theme.sky_top[1]) * ratio)
            b = int(theme.sky_top[2] + (theme.sky_bottom[2] - theme.sky_top[2]) * ratio)
            pygame.draw.line(surface, (r, g, b), (0, y), (SCREEN_WIDTH, y))

        # Theme decorations
        if theme.decoration_type == 'peppa':
            BackgroundRenderer.draw_peppa(surface, time_offset)
        elif theme.decoration_type == 'bluey':
            BackgroundRenderer.draw_bluey(surface, time_offset)
        elif theme.decoration_type == 'stars_moon':
            BackgroundRenderer.draw_night(surface, time_offset)
        elif theme.decoration_type == 'underwater':
            BackgroundRenderer.draw_ocean(surface, time_offset)
        elif theme.decoration_type == 'candy':
            BackgroundRenderer.draw_candy(surface, time_offset)
        elif theme.decoration_type == 'space':
            BackgroundRenderer.draw_space(surface, time_offset)

        # Ground
        pygame.draw.rect(surface, theme.ground_colors[0], (0, SCREEN_HEIGHT - 30, SCREEN_WIDTH, 30))
        pygame.draw.rect(surface, theme.ground_colors[1], (0, SCREEN_HEIGHT - 35, SCREEN_WIDTH, 8))

    @staticmethod
    def draw_peppa(surface, time_offset):
        # Sun with face
        pygame.draw.circle(surface, (255, 255, 100), (680, 70), 50)
        pygame.draw.circle(surface, (255, 255, 200), (680, 70), 40)
        # Sun rays
        for i in range(8):
            angle = math.radians(i * 45 + time_offset / 50)
            x1, y1 = 680 + math.cos(angle) * 55, 70 + math.sin(angle) * 55
            x2, y2 = 680 + math.cos(angle) * 70, 70 + math.sin(angle) * 70
            pygame.draw.line(surface, (255, 255, 100), (x1, y1), (x2, y2), 3)

        # Clouds
        for cx, cy in [(100, 60), (350, 80), (550, 50)]:
            pygame.draw.circle(surface, WHITE, (cx, cy), 30)
            pygame.draw.circle(surface, WHITE, (cx + 25, cy - 5), 25)
            pygame.draw.circle(surface, WHITE, (cx + 50, cy), 28)

        # Peppa's house on hill
        # Hill
        pygame.draw.ellipse(surface, (100, 180, 100), (20, SCREEN_HEIGHT - 150, 200, 140))
        # House
        pygame.draw.rect(surface, (255, 200, 200), (70, SCREEN_HEIGHT - 200, 100, 80))
        pygame.draw.polygon(surface, (200, 100, 100), [(60, SCREEN_HEIGHT - 200), (120, SCREEN_HEIGHT - 260), (180, SCREEN_HEIGHT - 200)])
        # Door
        pygame.draw.rect(surface, (139, 69, 19), (105, SCREEN_HEIGHT - 150, 30, 50))
        pygame.draw.circle(surface, GOLD, (130, SCREEN_HEIGHT - 125), 4)
        # Windows
        pygame.draw.rect(surface, LIGHT_BLUE, (80, SCREEN_HEIGHT - 185, 25, 25))
        pygame.draw.rect(surface, LIGHT_BLUE, (135, SCREEN_HEIGHT - 185, 25, 25))

        # Muddy puddles
        for px, py in [(300, SCREEN_HEIGHT - 45), (500, SCREEN_HEIGHT - 40), (650, SCREEN_HEIGHT - 50)]:
            pygame.draw.ellipse(surface, (101, 67, 33), (px - 35, py - 8, 70, 20))
            # Splash
            splash = math.sin(time_offset / 200 + px) * 3
            for i in range(3):
                angle = (time_offset / 80 + i * 120 + px) % 360
                sx = px + math.cos(math.radians(angle)) * 25
                sy = py - 12 + splash
                pygame.draw.circle(surface, (139, 90, 43), (int(sx), int(sy)), 4)

        # Flowers
        random.seed(42)
        for _ in range(12):
            x = random.randint(200, SCREEN_WIDTH - 50)
            color = random.choice([(255, 100, 100), (255, 255, 100), (255, 150, 200)])
            pygame.draw.circle(surface, color, (x, SCREEN_HEIGHT - 38), 8)
            pygame.draw.circle(surface, YELLOW, (x, SCREEN_HEIGHT - 38), 4)
        random.seed()

    @staticmethod
    def draw_bluey(surface, time_offset):
        # Bright sun
        pygame.draw.circle(surface, (255, 255, 100), (650, 80), 45)
        pygame.draw.circle(surface, (255, 255, 200), (650, 80), 35)

        # Fluffy clouds
        for cx, cy in [(80, 70), (280, 50), (480, 80)]:
            for dx, dy, r in [(0, 0, 30), (25, -5, 25), (50, 0, 28), (20, 15, 22)]:
                pygame.draw.circle(surface, WHITE, (cx + dx, cy + dy), r)

        # Fence
        for x in range(0, SCREEN_WIDTH, 45):
            pygame.draw.rect(surface, (180, 140, 100), (x, SCREEN_HEIGHT - 95, 8, 65))
            pygame.draw.polygon(surface, (180, 140, 100), [(x - 2, SCREEN_HEIGHT - 95),
                               (x + 4, SCREEN_HEIGHT - 108), (x + 10, SCREEN_HEIGHT - 95)])
        pygame.draw.rect(surface, (200, 160, 120), (0, SCREEN_HEIGHT - 75, SCREEN_WIDTH, 6))
        pygame.draw.rect(surface, (200, 160, 120), (0, SCREEN_HEIGHT - 55, SCREEN_WIDTH, 6))

        # Trampoline
        pygame.draw.ellipse(surface, (50, 50, 50), (550, SCREEN_HEIGHT - 100, 120, 30))
        pygame.draw.ellipse(surface, (100, 149, 237), (555, SCREEN_HEIGHT - 95, 110, 20))
        for i in range(6):
            x = 565 + i * 18
            pygame.draw.line(surface, (50, 50, 50), (x, SCREEN_HEIGHT - 90), (x, SCREEN_HEIGHT - 70), 2)

        # Bouncing ball
        ball_y = SCREEN_HEIGHT - 120 + math.sin(time_offset / 150) * 25
        pygame.draw.circle(surface, (255, 100, 50), (200, int(ball_y)), 18)
        pygame.draw.circle(surface, (255, 150, 100), (195, int(ball_y) - 5), 6)

        # Flowers in garden
        random.seed(43)
        for _ in range(15):
            x = random.randint(30, SCREEN_WIDTH - 30)
            colors = [(255, 100, 100), (255, 200, 100), (255, 150, 200), (150, 150, 255)]
            pygame.draw.circle(surface, random.choice(colors), (x, SCREEN_HEIGHT - 38), 7)
            pygame.draw.circle(surface, YELLOW, (x, SCREEN_HEIGHT - 38), 3)
        random.seed()

    @staticmethod
    def draw_night(surface, time_offset):
        random.seed(42)
        for _ in range(50):
            x, y = random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT - 100)
            pygame.draw.circle(surface, (random.randint(150, 255),) * 3, (x, y), random.randint(1, 2))
        random.seed()
        pygame.draw.circle(surface, (255, 255, 230), (650, 80), 40)
        pygame.draw.circle(surface, (240, 240, 220), (640, 75), 35)

    @staticmethod
    def draw_ocean(surface, time_offset):
        random.seed(42)
        for i in range(25):
            x, y = random.randint(0, SCREEN_WIDTH), random.randint(50, SCREEN_HEIGHT - 100)
            y_off = math.sin(time_offset / 400 + i) * 15
            pygame.draw.circle(surface, (100, 200, 220), (x, int(y + y_off)), random.randint(5, 12), 2)
        random.seed()

        # Seaweed
        for x in range(50, SCREEN_WIDTH - 50, 70):
            wave = math.sin(time_offset / 250 + x / 40) * 8
            for i in range(3):
                pygame.draw.polygon(surface, (0, 120, 80),
                    [(x + i * 15, SCREEN_HEIGHT - 30), (x + i * 15 + wave, SCREEN_HEIGHT - 80),
                     (x + i * 15 + 5 + wave, SCREEN_HEIGHT - 80), (x + i * 15 + 5, SCREEN_HEIGHT - 30)])

    @staticmethod
    def draw_candy(surface, time_offset):
        # Rainbow
        colors = [(255, 0, 0), (255, 127, 0), (255, 255, 0), (0, 255, 0), (0, 0, 255), (148, 0, 211)]
        for i, c in enumerate(colors):
            pygame.draw.arc(surface, c, (-100, -50 + i * 10, SCREEN_WIDTH + 200, 250), 0, math.pi, 6)

        # Floating lollipops
        random.seed(44)
        for i in range(15):
            x = random.randint(50, SCREEN_WIDTH - 50)
            y = random.randint(80, SCREEN_HEIGHT - 150) + math.sin(time_offset / 300 + i) * 10
            color = random.choice([(255, 100, 150), (100, 200, 255), (255, 255, 100), (150, 255, 150)])
            pygame.draw.circle(surface, color, (x, int(y)), 12)
            pygame.draw.circle(surface, WHITE, (x - 3, int(y) - 3), 4)
        random.seed()

    @staticmethod
    def draw_space(surface, time_offset):
        random.seed(45)
        for _ in range(80):
            x, y = random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT - 80)
            pygame.draw.circle(surface, (random.randint(100, 200),) * 3, (x, y), 1)
        random.seed()

        # Planets
        pygame.draw.circle(surface, (255, 100, 50), (100, 100), 30)
        pygame.draw.circle(surface, (200, 180, 150), (650, 100), 40)
        pygame.draw.ellipse(surface, (180, 160, 130), (600, 95, 100, 12), 3)


# ============== MAIN GAME ==============
class Game:
    def __init__(self):
        self.profile = PlayerProfile()
        self.leaderboard = Leaderboard()
        self.difficulty = self.profile.preferred_difficulty
        self.theme = THEMES.get(self.profile.preferred_theme, THEMES['peppa_pig'])
        self.state = "menu"
        self.music_playing = False
        self.time_offset = 0

        # Power-up states
        self.active_powerups = {'magnet': 0, 'slow': 0, 'shield': 0}

        self.create_buttons()
        self.reset_game()

    def create_buttons(self):
        # Main menu buttons - clean layout
        self.play_btn = Button(SCREEN_WIDTH // 2, 180, 220, 55, "PLAY!", (50, 180, 50), icon=None)

        # Difficulty buttons in a row
        self.diff_btns = {
            'easy': Button(SCREEN_WIDTH // 2 - 130, 250, 115, 42, "Easy", (60, 160, 60)),
            'medium': Button(SCREEN_WIDTH // 2, 250, 115, 42, "Medium", (200, 140, 40)),
            'hard': Button(SCREEN_WIDTH // 2 + 130, 250, 115, 42, "Hard", (180, 60, 60)),
        }

        # Theme buttons - 2 rows of 3, nicely centered
        self.theme_btns = {}
        row1 = THEME_ORDER[:3]
        row2 = THEME_ORDER[3:]
        for i, name in enumerate(row1):
            self.theme_btns[name] = ThemeButton(150 + i * 250, 350, THEMES[name])
        for i, name in enumerate(row2):
            self.theme_btns[name] = ThemeButton(150 + i * 250, 460, THEMES[name])

        # Bottom buttons - with icons and better colors
        self.leaderboard_btn = Button(SCREEN_WIDTH // 2 - 210, 555, 175, 48, "Scores", (120, 80, 160))
        self.help_btn = Button(SCREEN_WIDTH // 2, 555, 175, 48, "How to Play", (180, 120, 50))
        self.profile_btn = Button(SCREEN_WIDTH // 2 + 210, 555, 175, 48, "Profile", (60, 140, 160))

        # Profile screen
        self.name_input = TextInput(SCREEN_WIDTH // 2, 200, 250, 45, self.profile.name)
        self.back_btn = Button(SCREEN_WIDTH // 2, 500, 160, 45, "Back", (100, 100, 100))

    def reset_game(self):
        self.basket = Basket(self.theme)
        self.stars = []
        self.powerups = []
        self.particles = []
        self.score = 0
        self.lives = DIFFICULTY[self.difficulty]['lives']
        self.level = 1
        self.stars_caught = 0
        self.spawn_timer = 0
        self.spawn_rate = DIFFICULTY[self.difficulty]['spawn_rate']
        self.level_timer = 0
        self.powerup_timer = 0
        self.active_powerups = {'magnet': 0, 'slow': 0, 'shield': 0}

    def start_music(self):
        if not self.music_playing:
            sounds['music'].play(-1)
            self.music_playing = True

    def stop_music(self):
        if self.music_playing:
            sounds['music'].stop()
            self.music_playing = False

    def update(self):
        self.time_offset = pygame.time.get_ticks()

        if self.state != "playing":
            return

        # Decrease power-up timers
        for key in self.active_powerups:
            if self.active_powerups[key] > 0:
                self.active_powerups[key] -= 1

        slow_active = self.active_powerups['slow'] > 0
        magnet_active = self.active_powerups['magnet'] > 0

        # Spawn stars
        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_rate:
            self.stars.append(Star(self.difficulty, self.theme, slow_active))
            self.spawn_timer = 0

        # Spawn power-ups occasionally
        self.powerup_timer += 1
        if self.powerup_timer >= 400:
            if random.random() < 0.4:
                self.powerups.append(PowerUp())
            self.powerup_timer = 0

        # Level up
        self.level_timer += 1
        if self.level_timer >= 600:
            self.level_timer = 0
            self.level += 1
            self.spawn_rate = max(20, self.spawn_rate - 5)
            sounds['levelup'].play()

        # Update stars
        basket_center = self.basket.x + self.basket.width // 2

        for star in self.stars[:]:
            star.update(slow_active)

            # Magnet effect
            if magnet_active and star.y > 0:
                dx = basket_center - star.x
                star.x += dx * 0.05

            # Catch check
            if (star.y + star.size > self.basket.y and
                star.y < self.basket.y + self.basket.height and
                star.x > self.basket.x and star.x < self.basket.x + self.basket.width):

                points = int(star.points * DIFFICULTY[self.difficulty]['multiplier'])
                self.score += points
                self.stars_caught += 1
                sounds['special' if star.is_special else 'catch'].play()

                for _ in range(12):
                    self.particles.append(Particle(star.x, star.y, star.color))
                self.stars.remove(star)
                continue

            # Miss check
            if star.y > SCREEN_HEIGHT + 20:
                if self.active_powerups['shield'] > 0:
                    self.active_powerups['shield'] = 0
                else:
                    self.lives -= 1
                    sounds['miss'].play()
                self.stars.remove(star)
                if self.lives <= 0:
                    self.end_game()

        # Update power-ups
        for pu in self.powerups[:]:
            pu.update()

            # Catch power-up
            if (pu.y + pu.size > self.basket.y and
                pu.y < self.basket.y + self.basket.height and
                pu.x > self.basket.x and pu.x < self.basket.x + self.basket.width):

                sounds['powerup'].play()
                if pu.type == 'life':
                    self.lives += 1
                elif pu.type == 'shield':
                    self.active_powerups['shield'] = 1
                else:
                    self.active_powerups[pu.type] = PowerUp.TYPES[pu.type]['duration']

                for _ in range(15):
                    self.particles.append(Particle(pu.x, pu.y, PowerUp.TYPES[pu.type]['color']))
                self.powerups.remove(pu)
                continue

            if pu.y > SCREEN_HEIGHT + 30:
                self.powerups.remove(pu)

        # Update particles
        for p in self.particles[:]:
            p.update()
            if p.life <= 0:
                self.particles.remove(p)

    def end_game(self):
        self.state = "gameover"
        self.stop_music()
        sounds['gameover'].play()
        self.profile.update_stats(self.score, self.stars_caught)
        self.leaderboard.add_score(self.profile.name, self.score, self.difficulty, self.stars_caught, self.level)

    def draw_powerup_status(self):
        x = 20
        y = 115
        for key, timer in self.active_powerups.items():
            if timer > 0:
                info = PowerUp.TYPES[key]
                pygame.draw.rect(screen, info['color'], (x, y, 80, 25), border_radius=5)
                text = tiny_font.render(f"{info['symbol']}: {timer // 60}s", True, WHITE)
                screen.blit(text, (x + 5, y + 4))
                y += 30

    def draw_control_hints(self):
        """Draw subtle control hints at the bottom of the screen"""
        # Semi-transparent background for hints
        hint_surface = pygame.Surface((SCREEN_WIDTH, 25), pygame.SRCALPHA)
        hint_surface.fill((0, 0, 0, 100))
        screen.blit(hint_surface, (0, SCREEN_HEIGHT - 25))

        # Mouse hint
        pygame.draw.circle(screen, (150, 150, 150), (30, SCREEN_HEIGHT - 12), 8, 2)
        pygame.draw.circle(screen, (150, 150, 150), (30, SCREEN_HEIGHT - 15), 3)
        mouse_text = tiny_font.render("Move mouse", True, (180, 180, 180))
        screen.blit(mouse_text, (45, SCREEN_HEIGHT - 20))

        # Arrow keys hint
        pygame.draw.rect(screen, (150, 150, 150), (170, SCREEN_HEIGHT - 20, 35, 16), 1, border_radius=3)
        arrow_text = tiny_font.render("< >", True, (180, 180, 180))
        screen.blit(arrow_text, (175, SCREEN_HEIGHT - 19))
        keys_text = tiny_font.render("or Keys", True, (180, 180, 180))
        screen.blit(keys_text, (210, SCREEN_HEIGHT - 20))

        # ESC hint (right side)
        esc_text = tiny_font.render("ESC = Menu", True, (150, 150, 150))
        screen.blit(esc_text, (SCREEN_WIDTH - 90, SCREEN_HEIGHT - 20))

    def draw_ui(self):
        # Score
        text = medium_font.render(f"Score: {self.score}", True, WHITE)
        screen.blit(text, (20, 15))

        # Level
        text = small_font.render(f"Level {self.level} | {self.difficulty.title()}", True, self.theme.ui_accent)
        screen.blit(text, (20, 50))

        # Stars caught
        text = small_font.render(f"Stars: {self.stars_caught}", True, YELLOW)
        screen.blit(text, (20, 80))

        # Lives (hearts)
        for i in range(self.lives):
            x = SCREEN_WIDTH - 35 - i * 30
            points = []
            for t in range(0, 360, 15):
                rad = math.radians(t)
                px = 12 * (math.sin(rad) ** 3)
                py = -(10 * math.cos(rad) - 4 * math.cos(2 * rad) - 1.5 * math.cos(3 * rad))
                points.append((x + px, 25 + py * 0.8))
            pygame.draw.polygon(screen, RED, points)

        # Active power-ups
        self.draw_powerup_status()

        # Control hints (subtle, at the bottom)
        self.draw_control_hints()

    def draw_menu(self):
        BackgroundRenderer.draw(screen, self.theme, self.time_offset)

        # Title with multi-layer glow effect
        title_text = "Catch the Stars!"
        title_y = 55

        # Outer glow (multiple layers for soft glow)
        for offset in [(3, 3), (-3, 3), (3, -3), (-3, -3), (0, 4), (4, 0), (-4, 0), (0, -4)]:
            glow = title_font.render(title_text, True, (80, 60, 0))
            screen.blit(glow, glow.get_rect(center=(SCREEN_WIDTH // 2 + offset[0], title_y + offset[1])))

        # Shadow
        shadow = title_font.render(title_text, True, (120, 80, 0))
        screen.blit(shadow, shadow.get_rect(center=(SCREEN_WIDTH // 2 + 2, title_y + 2)))

        # Main title
        title = title_font.render(title_text, True, GOLD)
        screen.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, title_y)))

        # Highlight on top
        highlight = title_font.render(title_text, True, (255, 255, 200))
        highlight.set_alpha(100)
        screen.blit(highlight, highlight.get_rect(center=(SCREEN_WIDTH // 2, title_y - 1)))

        # Animated stars around title
        for i in range(5):
            angle = (self.time_offset / 400 + i * 72) % 360
            x = SCREEN_WIDTH // 2 + math.cos(math.radians(angle)) * 180
            y = 60 + math.sin(math.radians(angle)) * 30
            self.draw_star(x, y, 15, self.theme.star_colors[i % len(self.theme.star_colors)])

        # Welcome
        text = small_font.render(f"Welcome, {self.profile.name}!", True, WHITE)
        screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, 120)))

        # Best score
        text = tiny_font.render(f"Best Score: {self.profile.best_score}", True, self.theme.ui_accent)
        screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, 145)))

        # Play button
        self.play_btn.draw(screen)

        # Difficulty label and buttons
        text = small_font.render("Difficulty:", True, WHITE)
        screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, 220)))
        for name, btn in self.diff_btns.items():
            btn.selected = name == self.difficulty
            btn.draw(screen)

        # Theme label and buttons
        text = small_font.render("Choose Your World:", True, WHITE)
        screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, 300)))
        for name, btn in self.theme_btns.items():
            btn.selected = name == self.theme.name
            btn.draw(screen)

        # Bottom buttons
        self.leaderboard_btn.draw(screen)
        self.help_btn.draw(screen)
        self.profile_btn.draw(screen)

    def draw_star(self, x, y, size, color):
        points = []
        rot = self.time_offset / 80
        for i in range(10):
            angle = math.radians(rot + i * 36 - 90)
            r = size if i % 2 == 0 else size * 0.4
            points.append((x + r * math.cos(angle), y + r * math.sin(angle)))
        pygame.draw.polygon(screen, color, points)

    def draw_leaderboard(self):
        BackgroundRenderer.draw(screen, self.theme, self.time_offset)

        text = large_font.render("Leaderboard", True, GOLD)
        screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, 50)))

        headers = ["#", "Name", "Score", "Level"]
        positions = [60, 180, 400, 550]
        for i, h in enumerate(headers):
            text = small_font.render(h, True, self.theme.ui_accent)
            screen.blit(text, (positions[i], 100))

        pygame.draw.line(screen, WHITE, (50, 130), (SCREEN_WIDTH - 50, 130), 2)

        scores = self.leaderboard.scores[:10]
        for i, entry in enumerate(scores):
            y = 150 + i * 35
            color = GOLD if i == 0 else (self.theme.ui_accent if i < 3 else WHITE)

            screen.blit(small_font.render(f"{i + 1}", True, color), (60, y))
            screen.blit(small_font.render(entry['name'][:10], True, color), (180, y))
            screen.blit(small_font.render(str(entry['score']), True, color), (400, y))
            screen.blit(small_font.render(str(entry['level']), True, color), (550, y))

        if not scores:
            text = medium_font.render("No scores yet!", True, GRAY)
            screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, 280)))

        self.back_btn.draw(screen)

    def draw_profile(self):
        BackgroundRenderer.draw(screen, self.theme, self.time_offset)

        text = large_font.render("Profile", True, self.theme.ui_accent)
        screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, 50)))

        # Card background
        pygame.draw.rect(screen, DARK_GRAY, (150, 100, 500, 350), border_radius=15)
        pygame.draw.rect(screen, self.theme.ui_accent, (150, 100, 500, 350), 3, border_radius=15)

        # Avatar
        pygame.draw.circle(screen, self.theme.ui_accent, (SCREEN_WIDTH // 2, 140), 35)
        initial = large_font.render(self.profile.name[0].upper() if self.profile.name else "?", True, WHITE)
        screen.blit(initial, initial.get_rect(center=(SCREEN_WIDTH // 2, 140)))

        # Name input
        text = small_font.render("Name:", True, WHITE)
        screen.blit(text, (200, 185))
        self.name_input.draw(screen)

        # Stats
        stats = [
            ("Games Played:", self.profile.games_played),
            ("Total Stars:", self.profile.total_stars),
            ("Best Score:", self.profile.best_score),
        ]
        for i, (label, value) in enumerate(stats):
            y = 260 + i * 40
            screen.blit(small_font.render(label, True, GRAY), (200, y))
            screen.blit(small_font.render(str(value), True, WHITE), (420, y))

        self.back_btn.rect.centery = 420
        self.back_btn.draw(screen)

    def draw_tutorial(self):
        BackgroundRenderer.draw(screen, self.theme, self.time_offset)

        # Title
        text = large_font.render("How to Play", True, GOLD)
        screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, 40)))

        # Main card background
        pygame.draw.rect(screen, DARK_GRAY, (40, 70, SCREEN_WIDTH - 80, 400), border_radius=15)
        pygame.draw.rect(screen, self.theme.ui_accent, (40, 70, SCREEN_WIDTH - 80, 400), 3, border_radius=15)

        # === GOAL SECTION ===
        text = medium_font.render("Goal: Catch the falling stars!", True, YELLOW)
        screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, 100)))

        # Draw a small star
        self.draw_star(SCREEN_WIDTH // 2 - 150, 100, 15, GOLD)
        self.draw_star(SCREEN_WIDTH // 2 + 150, 100, 15, GOLD)

        # === CONTROLS SECTION ===
        pygame.draw.line(screen, GRAY, (60, 130), (SCREEN_WIDTH - 60, 130), 2)
        text = small_font.render("Controls", True, self.theme.ui_accent)
        screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, 150)))

        # Mouse control (with icon)
        pygame.draw.circle(screen, WHITE, (120, 190), 20, 3)
        pygame.draw.circle(screen, WHITE, (120, 185), 5)  # Mouse button
        text = small_font.render("Move your mouse left and right", True, WHITE)
        screen.blit(text, (160, 180))

        # Keyboard control (with icon)
        pygame.draw.rect(screen, WHITE, (95, 220, 50, 30), 2, border_radius=5)
        arrow_text = small_font.render("<  >", True, WHITE)
        screen.blit(arrow_text, arrow_text.get_rect(center=(120, 235)))
        text = small_font.render("Or use Arrow Keys / A and D", True, WHITE)
        screen.blit(text, (160, 225))

        # ESC hint
        pygame.draw.rect(screen, GRAY, (95, 260, 50, 25), 2, border_radius=5)
        esc_text = tiny_font.render("ESC", True, GRAY)
        screen.blit(esc_text, esc_text.get_rect(center=(120, 272)))
        text = small_font.render("Press ESC to go back to menu", True, GRAY)
        screen.blit(text, (160, 262))

        # === POWER-UPS SECTION ===
        pygame.draw.line(screen, GRAY, (60, 300), (SCREEN_WIDTH - 60, 300), 2)
        text = small_font.render("Power-Ups (catch these for special abilities!)", True, self.theme.ui_accent)
        screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, 320)))

        powerup_info = [
            ('magnet', 'Magnet', 'Stars fly towards your basket!'),
            ('slow', 'Slow Motion', 'Stars fall slower'),
            ('shield', 'Shield', 'Protects you from missing one star'),
            ('life', 'Extra Life', 'Gives you one more heart'),
        ]

        y_pos = 350
        for i, (ptype, name, desc) in enumerate(powerup_info):
            x_offset = 80 if i < 2 else SCREEN_WIDTH // 2 + 40
            y_offset = y_pos if i % 2 == 0 else y_pos + 50

            # Draw power-up circle
            info = PowerUp.TYPES[ptype]
            pygame.draw.circle(screen, info['color'], (x_offset + 20, y_offset), 18)
            pygame.draw.circle(screen, WHITE, (x_offset + 20, y_offset), 18, 2)
            symbol = small_font.render(info['symbol'], True, WHITE)
            screen.blit(symbol, symbol.get_rect(center=(x_offset + 20, y_offset)))

            # Draw text
            name_text = small_font.render(name, True, info['color'])
            screen.blit(name_text, (x_offset + 45, y_offset - 18))
            desc_text = tiny_font.render(desc, True, WHITE)
            screen.blit(desc_text, (x_offset + 45, y_offset + 2))

        # Tips section
        pygame.draw.line(screen, GRAY, (60, 440), (SCREEN_WIDTH - 60, 440), 2)
        tip_text = tiny_font.render("Tip: Don't let stars fall past your basket - you'll lose a heart!", True, RED)
        screen.blit(tip_text, tip_text.get_rect(center=(SCREEN_WIDTH // 2, 455)))

        self.back_btn.rect.centery = 510
        self.back_btn.draw(screen)

    def draw_gameover(self):
        BackgroundRenderer.draw(screen, self.theme, self.time_offset)

        text = title_font.render("Game Over!", True, RED)
        screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, 80)))

        # Card
        pygame.draw.rect(screen, DARK_GRAY, (150, 120, 500, 280), border_radius=15)
        pygame.draw.rect(screen, GOLD, (150, 120, 500, 280), 3, border_radius=15)

        text = medium_font.render(f"Player: {self.profile.name}", True, WHITE)
        screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, 160)))

        text = large_font.render(f"Score: {self.score}", True, GOLD)
        screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, 210)))

        stats = [f"Stars: {self.stars_caught}", f"Level: {self.level}"]
        for i, s in enumerate(stats):
            text = small_font.render(s, True, WHITE)
            screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, 260 + i * 30)))

        text = small_font.render("Press SPACE to play again!", True, GREEN)
        screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, 430)))

        text = small_font.render("Press ESC for menu", True, GRAY)
        screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, 470)))

    def draw_game(self):
        BackgroundRenderer.draw(screen, self.theme, self.time_offset)

        for star in self.stars:
            star.draw(screen)
        for pu in self.powerups:
            pu.draw(screen)
        for p in self.particles:
            p.draw(screen)

        self.basket.draw(screen, self.active_powerups['shield'] > 0)
        self.draw_ui()

    def draw(self):
        if self.state == "menu":
            self.draw_menu()
        elif self.state == "leaderboard":
            self.draw_leaderboard()
        elif self.state == "profile":
            self.draw_profile()
        elif self.state == "tutorial":
            self.draw_tutorial()
        elif self.state == "gameover":
            self.draw_gameover()
        else:
            self.draw_game()

    def handle_click(self, pos):
        if self.state == "menu":
            if self.play_btn.rect.collidepoint(pos):
                sounds['start'].play()
                self.reset_game()
                self.state = "playing"
                self.start_music()
                return

            for name, btn in self.diff_btns.items():
                if btn.rect.collidepoint(pos):
                    self.difficulty = name
                    self.profile.preferred_difficulty = name
                    self.profile.save()
                    return

            for name, btn in self.theme_btns.items():
                if btn.rect.collidepoint(pos):
                    self.theme = THEMES[name]
                    self.profile.preferred_theme = name
                    self.profile.save()
                    self.basket = Basket(self.theme)
                    return

            if self.leaderboard_btn.rect.collidepoint(pos):
                self.state = "leaderboard"
            elif self.help_btn.rect.collidepoint(pos):
                self.state = "tutorial"
            elif self.profile_btn.rect.collidepoint(pos):
                self.name_input.text = self.profile.name
                self.state = "profile"

        elif self.state == "leaderboard":
            if self.back_btn.rect.collidepoint(pos):
                self.state = "menu"

        elif self.state == "profile":
            self.name_input.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos))
            if self.back_btn.rect.collidepoint(pos):
                self.profile.name = self.name_input.text or "Player"
                self.profile.save()
                self.state = "menu"

        elif self.state == "tutorial":
            if self.back_btn.rect.collidepoint(pos):
                self.state = "menu"


def main():
    game = Game()
    running = True

    while running:
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                game.handle_click(event.pos)

            if event.type == pygame.KEYDOWN:
                if game.state == "profile":
                    game.name_input.handle_event(event)
                elif event.key == pygame.K_SPACE:
                    if game.state in ["menu", "gameover"]:
                        sounds['start'].play()
                        game.reset_game()
                        game.state = "playing"
                        game.start_music()

                if event.key == pygame.K_ESCAPE:
                    if game.state == "playing":
                        game.stop_music()
                        game.state = "menu"
                    elif game.state in ["leaderboard", "profile", "gameover", "tutorial"]:
                        if game.state == "profile":
                            game.profile.name = game.name_input.text or "Player"
                            game.profile.save()
                        game.state = "menu"
                    else:
                        running = False

        # Update hover states
        if game.state == "menu":
            game.play_btn.update(mouse_pos)
            for btn in game.diff_btns.values():
                btn.update(mouse_pos)
            for btn in game.theme_btns.values():
                btn.update(mouse_pos)
            game.leaderboard_btn.update(mouse_pos)
            game.help_btn.update(mouse_pos)
            game.profile_btn.update(mouse_pos)
        elif game.state in ["leaderboard", "profile", "tutorial"]:
            game.back_btn.update(mouse_pos)

        if game.state == "profile":
            game.name_input.update()

        if game.state == "playing":
            # Mouse control - basket follows mouse
            game.basket.move_to(mouse_pos[0])

            # Keyboard control still works too
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                game.basket.move(-1)
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                game.basket.move(1)

        game.update()
        game.draw()
        pygame.display.flip()
        clock.tick(FPS)

    game.profile.save()
    pygame.quit()


if __name__ == "__main__":
    print("=" * 50)
    print("   Catch the Falling Stars!")
    print("   A fun game for kids!")
    print("=" * 50)
    print("\n Controls:")
    print("   Mouse - Move basket (easiest!)")
    print("   Arrow Keys / A,D - Move basket")
    print("   SPACE - Start game")
    print("   ESC - Back to menu")
    print("\n Power-ups:")
    print("   M - Magnet: Attracts stars")
    print("   S - Slow Motion: Slows stars")
    print("   + - Shield: Block one miss")
    print("   L - Extra Life: +1 heart")
    print("\n Tip: Click 'How to Play' for help!")
    print("\n Starting game...")
    main()
