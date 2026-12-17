zimport io
import math
import os
import random
import struct
import sys
import wave
import pygame

# Initialize pygame & mixer safely
pygame.init()
audio_enabled = False
try:
    pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
    audio_enabled = True
except pygame.error:
    audio_enabled = False

# Screen Constants
WIDTH, HEIGHT = 800, 600
WORLD_WIDTH = 2400
MAX_LEVELS = 100
STUDIO_NAME = "AF iona Gaming"

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(f"{STUDIO_NAME} - Rescue the Princess")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 22, bold=True)
small_font = pygame.font.SysFont("arial", 16, bold=True)
title_font = pygame.font.SysFont("arial", 28, bold=True)
studio_font = pygame.font.SysFont("arial", 42, bold=True)

# Colors
COIN_COLOR = (255, 215, 0)
COIN_BORDER = (218, 165, 32)
GOAL_POLE = (235, 235, 235)
GOAL_FLAG = (16, 185, 129)
PRINCESS_DRESS = (255, 105, 180)
PRINCESS_CROWN = (255, 215, 0)

WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
PANEL_BG = (22, 30, 46)

# Environment & Physics
ground_y = 500
player_w, player_h = 40, 56
speed_x = 6.5
gravity = 0.8
jump_strength = -14.5
double_jump_strength = -13.0
stomp_bounce = -12.0
max_jumps = 2

# Themes for varied level designs with 3D-like depth
THEMES = [
    {
        "name": "Sunny Meadow",
        "sky": (125, 200, 235),
        "hill_far": (105, 175, 145),
        "hill_near": (75, 150, 105),
        "cloud": (245, 250, 255),
        "ground": (34, 139, 34),
        "ground_dark": (20, 92, 22),
        "plat": (139, 69, 19),
        "plat_side": (92, 44, 12),
        "plat_top": (175, 95, 52),
        "plat_style": "wood",
        "monster": (156, 39, 176),
    },
    {
        "name": "Sunset Canyon",
        "sky": (242, 138, 88),
        "hill_far": (185, 92, 78),
        "hill_near": (140, 62, 52),
        "cloud": (255, 214, 170),
        "ground": (185, 95, 45),
        "ground_dark": (120, 55, 22),
        "plat": (98, 54, 42),
        "plat_side": (62, 32, 24),
        "plat_top": (245, 175, 75),
        "plat_style": "stone",
        "monster": (211, 47, 47),
    },
    {
        "name": "Midnight Neon",
        "sky": (20, 26, 56),
        "hill_far": (34, 44, 88),
        "hill_near": (26, 34, 70),
        "cloud": (65, 82, 140),
        "ground": (42, 52, 96),
        "ground_dark": (16, 20, 42),
        "plat": (68, 48, 122),
        "plat_side": (40, 26, 78),
        "plat_top": (0, 229, 255),
        "plat_style": "tech",
        "monster": (233, 30, 99),
    },
    {
        "name": "Frozen Peaks",
        "sky": (168, 220, 245),
        "hill_far": (130, 185, 215),
        "hill_near": (95, 155, 190),
        "cloud": (255, 255, 255),
        "ground": (205, 236, 250),
        "ground_dark": (125, 180, 210),
        "plat": (78, 134, 180),
        "plat_side": (48, 88, 126),
        "plat_top": (235, 250, 255),
        "plat_style": "ice",
        "monster": (63, 81, 181),
    },
]

# Shop Catalog
CHARACTERS = {
    "hero": {
        "name": "Classic Hero",
        "price": 0,
        "body": (255, 127, 80),
        "hat": (220, 20, 60),
    },
    "ninja": {
        "name": "Shadow Ninja",
        "price": 120,
        "body": (235, 190, 155),
        "hat": (35, 35, 45),
    },
    "gold": {
        "name": "Royal Gold",
        "price": 250,
        "body": (255, 210, 120),
        "hat": (138, 43, 226),
    },
}

OUTFITS = {
    "blue": {"name": "Sky Shirt", "price": 0, "shirt": (70, 130, 180)},
    "emerald": {"name": "Forest Suit", "price": 100, "shirt": (24, 155, 105)},
    "crimson": {"name": "Crimson Jacket", "price": 180, "shirt": (195, 45, 65)},
}

WEAPONS = {
    "none": {"name": "No Weapon", "price": 0, "cooldown": 0, "color": WHITE, "dmg": 0},
    "blaster": {"name": "Pulse Blaster", "price": 140, "cooldown": 18, "color": (0, 220, 255), "dmg": 1},
    "cannon": {"name": "Super Cannon", "price": 280, "cooldown": 26, "color": (255, 140, 0), "dmg": 2},
}

owned_characters = {"hero"}
owned_outfits = {"blue"}
owned_weapons = {"none"}

equipped_character = "hero"
equipped_outfit = "blue"
equipped_weapon = "none"

clouds = [
    (120, 75, 95),
    (450, 115, 115),
    (880, 70, 105),
    (1320, 105, 125),
    (1760, 80, 100),
    (2150, 110, 120),
]


def draw_studio_logo(surface, cx, cy, size=120):
    """Draw a custom emblem logo for AF iona Gaming."""
    r = size // 2
    # Outer glowing ring
    pygame.draw.circle(surface, (0, 210, 255), (cx, cy), r + 6, 3)
    pygame.draw.circle(surface, (28, 42, 72), (cx, cy), r)

    # Shield shape inside emblem
    shield_pts = [
        (cx, cy - int(r * 0.72)),
        (cx + int(r * 0.62), cy - int(r * 0.35)),
        (cx + int(r * 0.45), cy + int(r * 0.48)),
        (cx, cy + int(r * 0.78)),
        (cx - int(r * 0.45), cy + int(r * 0.48)),
        (cx - int(r * 0.62), cy - int(r * 0.35)),
    ]
    pygame.draw.polygon(surface, (220, 38, 68), shield_pts)
    pygame.draw.polygon(surface, COIN_COLOR, shield_pts, 3)

    # Golden crown / controller star motif
    crown_pts = [
        (cx - int(r * 0.34), cy + int(r * 0.14)),
        (cx - int(r * 0.34), cy - int(r * 0.22)),
        (cx - int(r * 0.12), cy),
        (cx, cy - int(r * 0.30)),
        (cx + int(r * 0.12), cy),
        (cx + int(r * 0.34), cy - int(r * 0.22)),
        (cx + int(r * 0.34), cy + int(r * 0.14)),
    ]
    pygame.draw.polygon(surface, COIN_COLOR, crown_pts)


def save_icon_file(filename="game_icon.ico"):
    """Save a multi-size .ico file next to game.py for window & desktop shortcut."""
    script_dir = os.path.dirname(os.path.abspath(_file_))
    ico_path = os.path.join(script_dir, filename)
    icon_surf = pygame.Surface((64, 64), pygame.SRCALPHA)
    draw_studio_logo(icon_surf, 32, 32, size=56)
    try:
        pygame.image.save(icon_surf, ico_path)
    except pygame.error:
        pass
    return ico_path


def play_studio_intro():
    """Show the AF iona Gaming studio intro with logo and smooth fade."""
    intro_frames = 150  # ~2.5 seconds at 60 FPS
    play_sfx("win")

    for frame in range(intro_frames):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_ESCAPE):
                return

        screen.fill((12, 18, 32))

        # Subtle animated background grid/circles
        pulse = math.sin(frame * 0.08) * 6
        pygame.draw.circle(screen, (22, 34, 58), (WIDTH // 2, HEIGHT // 2 - 35), int(120 + pulse))

        # Logo & Studio Name
        draw_studio_logo(screen, WIDTH // 2, HEIGHT // 2 - 55, size=124)

        name_surf = studio_font.render(STUDIO_NAME, True, WHITE)
        tag_surf = font.render("PRESENTS", True, COIN_COLOR)
        skip_surf = small_font.render("Press Space or Enter to skip", True, (150, 175, 205))

        screen.blit(tag_surf, (WIDTH // 2 - tag_surf.get_width() // 2, HEIGHT // 2 + 22))
        screen.blit(name_surf, (WIDTH // 2 - name_surf.get_width() // 2, HEIGHT // 2 + 52))
        screen.blit(skip_surf, (WIDTH // 2 - skip_surf.get_width() // 2, HEIGHT - 42))

        # Fade out in the last 25 frames
        if frame > intro_frames - 25:
            alpha = int(((frame - (intro_frames - 25)) / 25) * 255)
            fade = pygame.Surface((WIDTH, HEIGHT))
            fade.fill((12, 18, 32))
            fade.set_alpha(max(0, min(255, alpha)))
            screen.blit(fade, (0, 0))

        pygame.display.flip()
        clock.tick(60)


def make_tone_sound(freq_start, freq_end, duration_sec, volume=0.22):
    if not audio_enabled:
        return None
    sample_rate = 22050
    n_samples = int(sample_rate * duration_sec)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for i in range(n_samples):
            t = i / max(1, n_samples - 1)
            freq = freq_start + (freq_end - freq_start) * t
            envelope = (1.0 - t) ** 1.4
            val = math.sin(2.0 * math.pi * freq * (i / sample_rate)) * volume * envelope
            sample_int = max(-32767, min(32767, int(val * 32767)))
            frames.extend(struct.pack("<h", sample_int))
        wf.writeframes(bytes(frames))
    buf.seek(0)
    try:
        return pygame.mixer.Sound(file=buf)
    except pygame.error:
        return None


sounds = {
    "jump": make_tone_sound(280, 560, 0.12, 0.18),
    "djump": make_tone_sound(420, 820, 0.13, 0.20),
    "shoot": make_tone_sound(740, 220, 0.10, 0.16),
    "coin": make_tone_sound(880, 1320, 0.11, 0.16),
    "hit": make_tone_sound(220, 95, 0.16, 0.22),
    "win": make_tone_sound(523, 1046, 0.30, 0.22),
}
sound_muted = False


def play_sfx(name):
    if audio_enabled and not sound_muted and sounds.get(name) is not None:
        sounds[name].play()


def spawn_particles(particles_list, x, y, color, count=10, speed=4.2):
    for _ in range(count):
        ang = random.uniform(0, math.tau)
        spd = random.uniform(1.0, speed)
        particles_list.append(
            {
                "x": float(x),
                "y": float(y),
                "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd - 1.2,
                "life": random.randint(14, 26),
                "max_life": 26,
                "size": random.randint(3, 6),
                "color": color,
            }
        )


def make_monster(x, y, w, h, vx, min_x, max_x, hp, color, is_boss=False):
    return {
        "rect": pygame.Rect(int(x), int(y), int(w), int(h)),
        "vx": vx,
        "min_x": min_x,
        "max_x": max_x,
        "hp": hp,
        "max_hp": hp,
        "color": color,
        "is_boss": is_boss,
        "anim": random.uniform(0, 6.28),
        "flash": 0,
    }


def build_level(level_num):
    """Generate a unique level with distinct themes, monsters, and a boss every 5 levels."""
    rng = random.Random(level_num * 7919)
    difficulty = (level_num - 1) / (MAX_LEVELS - 1)
    theme = THEMES[(level_num - 1) % len(THEMES)]
    is_boss_level = (level_num % 5 == 0)

    platforms = []
    coins = []
    monsters = []

    x = 220
    last_y = ground_y - 90
    while x < WORLD_WIDTH - 420:
        plat_w = rng.randint(115, 195)
        step_y = rng.randint(-65, 65)
        plat_y = max(210, min(ground_y - 75, last_y + step_y))
        last_y = plat_y

        plat_rect = pygame.Rect(x, plat_y, plat_w, 22)
        platforms.append(plat_rect)

        if rng.random() < 0.85:
            coin_count = rng.randint(1, 3)
            for i in range(coin_count):
                coins.append(pygame.Rect(x + 22 + i * 32, plat_y - 34, 18, 18))

        if plat_w >= 135 and rng.random() < (0.35 + difficulty * 0.35):
            mw, mh = 34, 34
            m_vx = rng.choice([-1, 1]) * (1.5 + difficulty * 1.8)
            monsters.append(
                make_monster(
                    x + 12,
                    plat_y - mh,
                    mw,
                    mh,
                    m_vx,
                    x + 4,
                    x + plat_w - mw - 4,
                    hp=1 + int(difficulty * 2),
                    color=theme["monster"],
                    is_boss=False,
                )
            )

        gap = rng.randint(95, int(135 + difficulty * 60))
        x += plat_w + gap

    gx = 420
    while gx < WORLD_WIDTH - 460:
        span = rng.randint(180, 280)
        mw, mh = 38, 38
        m_vx = rng.choice([-1, 1]) * (2.0 + difficulty * 2.2)
        monsters.append(
            make_monster(
                gx,
                ground_y - mh,
                mw,
                mh,
                m_vx,
                max(220, gx - span // 2),
                min(WORLD_WIDTH - 360, gx + span // 2),
                hp=1 + int(difficulty * 2),
                color=theme["monster"],
                is_boss=False,
            )
        )
        gx += rng.randint(310, max(360, int(540 - difficulty * 170)))

    for cx in range(300, WORLD_WIDTH - 320, 270):
        coins.append(pygame.Rect(cx, ground_y - 36, 18, 18))

    boss = None
    if is_boss_level:
        bw, bh = 76, 84
        boss_hp = 5 + (level_num // 5) * 3
        boss = make_monster(
            WORLD_WIDTH - 320,
            ground_y - bh,
            bw,
            bh,
            2.4 + difficulty * 2.0,
            WORLD_WIDTH - 560,
            WORLD_WIDTH - 210,
            hp=boss_hp,
            color=(185, 28, 28),
            is_boss=True,
        )

    goal_rect = pygame.Rect(WORLD_WIDTH - 125, ground_y - 110, 44, 110)
    princess_pos = (WORLD_WIDTH - 165, ground_y - 48)

    return {
        "theme": theme,
        "is_boss_level": is_boss_level,
        "platforms": platforms,
        "coins": coins,
        "monsters": monsters,
        "boss": boss,
        "goal": goal_rect,
        "princess": princess_pos,
    }


def draw_3d_shadow(surface, center_x, surface_y, width, height_above):
    ratio = max(0.35, 1.0 - max(0.0, height_above) / 260.0)
    sw = max(10, int(width * ratio))
    sh = max(4, int(9 * ratio))
    shadow_surf = pygame.Surface((sw, sh), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow_surf, (0, 0, 0, int(95 * ratio)), (0, 0, sw, sh))
    surface.blit(shadow_surf, (int(center_x - sw / 2), int(surface_y - sh / 2)))


def find_shadow_surface_y(x_center, foot_y, platforms):
    best_y = ground_y
    for plat in platforms:
        if plat.left - 8 <= x_center <= plat.right + 8 and plat.top >= foot_y - 4:
            if plat.top < best_y:
                best_y = plat.top
    return best_y


def draw_player(surface, x, y, facing_right, walking, timer):
    char_info = CHARACTERS[equipped_character]
    outfit_info = OUTFITS[equipped_outfit]
    weapon_info = WEAPONS[equipped_weapon]

    body_color = char_info["body"]
    shirt_color = outfit_info["shirt"]
    hat_color = char_info["hat"]

    swing = math.sin(timer * 0.4) * 6 if walking else 0

    back_arm_y = y + 25 - (swing * 0.6 if facing_right else -swing * 0.6)
    back_arm_x = x + (8 if facing_right else player_w - 16)
    pygame.draw.rect(surface, shirt_color, (back_arm_x, back_arm_y, 8, 16), border_radius=4)

    left_foot_y = y + player_h - 8 + (swing if facing_right else -swing)
    right_foot_y = y + player_h - 8 + (-swing if facing_right else swing)
    pygame.draw.ellipse(surface, BLACK, (x + 6, left_foot_y, 12, 10))
    pygame.draw.ellipse(surface, BLACK, (x + player_w - 18, right_foot_y, 12, 10))

    pygame.draw.rect(surface, shirt_color, (x + 4, y + 22, player_w - 8, 26), border_radius=6)
    pygame.draw.line(surface, WHITE, (x + 7, y + 24), (x + player_w - 9, y + 24), 1)

    head_rect = pygame.Rect(x + 5, y + 6, player_w - 10, 20)
    pygame.draw.ellipse(surface, body_color, head_rect)

    if facing_right:
        pygame.draw.circle(surface, WHITE, (x + player_w - 14, y + 14), 5)
        pygame.draw.circle(surface, BLACK, (x + player_w - 12, y + 14), 2)
        pygame.draw.arc(surface, BLACK, (x + player_w - 18, y + 17, 8, 6), 3.14, 0, 2)
    else:
        pygame.draw.circle(surface, WHITE, (x + 14, y + 14), 5)
        pygame.draw.circle(surface, BLACK, (x + 12, y + 14), 2)
        pygame.draw.arc(surface, BLACK, (x + 10, y + 17, 8, 6), 3.14, 0, 2)

    pygame.draw.ellipse(surface, hat_color, (x + 2, y + 2, player_w - 4, 8))
    pygame.draw.rect(surface, hat_color, (x + 8, y - 4, player_w - 16, 8), border_radius=3)

    front_arm_y = y + 25 + (swing * 0.6 if facing_right else -swing * 0.6)
    if facing_right:
        front_arm_x = x + player_w - 12
        pygame.draw.rect(surface, shirt_color, (front_arm_x, front_arm_y, 10, 14), border_radius=4)
        pygame.draw.circle(surface, body_color, (front_arm_x + 5, int(front_arm_y + 14)), 4)
        if equipped_weapon != "none":
            pygame.draw.rect(surface, weapon_info["color"], (front_arm_x + 6, int(front_arm_y + 4), 14, 7), border_radius=2)
    else:
        front_arm_x = x + 2
        pygame.draw.rect(surface, shirt_color, (front_arm_x, front_arm_y, 10, 14), border_radius=4)
        pygame.draw.circle(surface, body_color, (front_arm_x + 5, int(front_arm_y + 14)), 4)
        if equipped_weapon != "none":
            pygame.draw.rect(surface, weapon_info["color"], (front_arm_x - 10, int(front_arm_y + 4), 14, 7), border_radius=2)


def draw_monster(surface, m, cam_x):
    r = m["rect"]
    mx = r.x - cam_x
    my = r.y
    w, h = r.width, r.height
    bob = math.sin(m["anim"]) * 3

    draw_3d_shadow(surface, mx + w / 2, ground_y, w + (12 if m["is_boss"] else 4), max(0.0, ground_y - (my + h)))

    body_col = WHITE if m["flash"] > 0 else m["color"]
    depth_shift = 5 if m["is_boss"] else 3

    pygame.draw.rect(surface, BLACK, (mx + depth_shift, my + bob + depth_shift, w, h - 8), border_radius=10 if m["is_boss"] else 7)
    pygame.draw.rect(surface, body_col, (mx, my + bob, w, h - 8), border_radius=10 if m["is_boss"] else 7)

    if m["is_boss"]:
        pygame.draw.polygon(surface, COIN_COLOR, [(mx + 8, my + bob), (mx + 16, my - 14 + bob), (mx + 24, my + bob)])
        pygame.draw.polygon(surface, COIN_COLOR, [(mx + w - 24, my + bob), (mx + w - 16, my - 14 + bob), (mx + w - 8, my + bob)])
    else:
        pygame.draw.circle(surface, body_col, (mx + 8, int(my + 4 + bob)), 5)
        pygame.draw.circle(surface, body_col, (mx + w - 8, int(my + 4 + bob)), 5)

    eye_y = int(my + h * 0.34 + bob)
    pygame.draw.circle(surface, WHITE, (mx + int(w * 0.3), eye_y), 5 if m["is_boss"] else 4)
    pygame.draw.circle(surface, WHITE, (mx + int(w * 0.7), eye_y), 5 if m["is_boss"] else 4)
    pupil_shift = 2 if m["vx"] >= 0 else -2
    pygame.draw.circle(surface, BLACK, (mx + int(w * 0.3) + pupil_shift, eye_y), 2)
    pygame.draw.circle(surface, BLACK, (mx + int(w * 0.7) + pupil_shift, eye_y), 2)

    foot_shift = math.sin(m["anim"] * 2.2) * 4
    pygame.draw.ellipse(surface, BLACK, (mx + 5 + foot_shift, my + h - 9, 12, 9))
    pygame.draw.ellipse(surface, BLACK, (mx + w - 17 - foot_shift, my + h - 9, 12, 9))

    if m["is_boss"] and m["hp"] > 0:
        bar_w = w + 16
        bar_x = mx - 8
        bar_y = my - 26
        pygame.draw.rect(surface, BLACK, (bar_x, bar_y, bar_w, 8), border_radius=3)
        hp_ratio = max(0.0, m["hp"] / m["max_hp"])
        pygame.draw.rect(surface, (239, 68, 68), (bar_x + 1, bar_y + 1, int((bar_w - 2) * hp_ratio), 6), border_radius=2)


def draw_princess(surface, px, py):
    draw_3d_shadow(surface, px + 14, ground_y, 28, max(0.0, ground_y - (py + 48)))
    pygame.draw.polygon(surface, PRINCESS_DRESS, [(px + 14, py + 16), (px + 2, py + 48), (px + 26, py + 48)])
    pygame.draw.circle(surface, (255, 218, 185), (px + 14, py + 12), 8)
    pygame.draw.polygon(
        surface,
        PRINCESS_CROWN,
        [(px + 7, py + 5), (px + 10, py - 3), (px + 14, py + 2), (px + 18, py - 3), (px + 21, py + 5)],
    )
    pygame.draw.circle(surface, BLACK, (px + 11, py + 12), 1.5)
    pygame.draw.circle(surface, BLACK, (px + 17, py + 12), 1.5)
    pygame.draw.arc(surface, BLACK, (px + 10, py + 12, 8, 5), 3.14, 0, 1)


def draw_3d_background(surface, cam_x, theme):
    surface.fill(theme["sky"])

    far_shift = int(cam_x * 0.18) % 400
    for hx in range(-400 - far_shift, WIDTH + 400, 400):
        pygame.draw.ellipse(surface, theme["hill_far"], (hx, ground_y - 135, 440, 170))

    near_shift = int(cam_x * 0.32) % 320
    for hx in range(-320 - near_shift, WIDTH + 320, 320):
        pygame.draw.ellipse(surface, theme["hill_near"], (hx + 60, ground_y - 85, 360, 120))

    for cx, cy, cw in clouds:
        draw_x = cx - int(cam_x * 0.45)
        if -160 < draw_x < WIDTH + 160:
            pygame.draw.ellipse(surface, theme["cloud"], (draw_x, cy, cw, 34))
            pygame.draw.ellipse(surface, theme["cloud"], (draw_x + cw * 0.25, cy - 12, cw * 0.55, 32))


def draw_platform(surface, plat, cam_x, theme):
    px = plat.x - cam_x
    py = plat.y
    w, h = plat.width, plat.height
    style = theme["plat_style"]

    pygame.draw.rect(surface, theme["plat_side"], (px + 4, py + 5, w, h), border_radius=4)
    pygame.draw.rect(surface, theme["plat"], (px, py, w, h), border_radius=4)
    pygame.draw.rect(surface, theme["plat_top"], (px, py, w, 6), border_radius=3)

    if style == "stone":
        for sx in range(px + 22, px + w - 10, 28):
            pygame.draw.line(surface, theme["plat_top"], (sx, py + 6), (sx, py + h), 2)
    elif style == "tech":
        for sx in range(px + 14, px + w - 10, 24):
            pygame.draw.circle(surface, theme["plat_top"], (sx, py + h // 2 + 2), 2)
    elif style == "ice":
        pygame.draw.line(surface, WHITE, (px + 6, py + 2), (px + w - 6, py + 2), 2)


def draw_goal_flagpole(surface, gx, gy, gw, gh):
    draw_3d_shadow(surface, gx + gw / 2, ground_y, gw + 18, 0)
    pygame.draw.rect(surface, (110, 75, 45), (gx - 6, gy + gh - 18, gw + 12, 18), border_radius=3)
    pole_x = gx + gw // 2 - 3
    pygame.draw.rect(surface, GOAL_POLE, (pole_x, gy, 6, gh - 18))
    pygame.draw.circle(surface, COIN_COLOR, (pole_x + 3, gy), 7)
    flag_points = [
        (pole_x + 6, gy + 8),
        (pole_x + 34, gy + 18),
        (pole_x + 6, gy + 28),
    ]
    pygame.draw.polygon(surface, GOAL_FLAG, flag_points)


def reset_player():
    return {
        "x": 70.0,
        "y": float(ground_y - player_h),
        "vel_y": 0.0,
        "on_ground": True,
        "jumps_used": 0,
        "facing_right": True,
        "walk_timer": 0,
        "shoot_cd": 0,
    }


def draw_shop_overlay(surface, current_score, status_msg):
    dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    dim.fill((0, 0, 0, 175))
    surface.blit(dim, (0, 0))

    panel = pygame.Rect(60, 45, WIDTH - 120, HEIGHT - 90)
    pygame.draw.rect(surface, PANEL_BG, panel, border_radius=12)
    pygame.draw.rect(surface, COIN_COLOR, panel, 2, border_radius=12)

    title = title_font.render("GAME SHOP (Press B to Close)", True, COIN_COLOR)
    coins_lbl = font.render(f"Score / Coins: {current_score}", True, WHITE)
    surface.blit(title, (panel.x + 24, panel.y + 16))
    surface.blit(coins_lbl, (panel.right - coins_lbl.get_width() - 24, panel.y + 22))

    y_cursor = panel.y + 66

    surface.blit(font.render("Characters [Keys 1 - 3]:", True, (125, 211, 252)), (panel.x + 24, y_cursor))
    y_cursor += 28
    for idx, (key_id, item) in enumerate(CHARACTERS.items(), start=1):
        owned = key_id in owned_characters
        active = equipped_character == key_id
        state_str = "EQUIPPED" if active else ("OWNED" if owned else f"{item['price']} pts")
        line = small_font.render(f"  [{idx}] {item['name']}  -->  {state_str}", True, WHITE)
        surface.blit(line, (panel.x + 28, y_cursor))
        y_cursor += 23

    y_cursor += 8
    surface.blit(font.render("Outfits [Keys 4 - 6]:", True, (134, 239, 172)), (panel.x + 24, y_cursor))
    y_cursor += 28
    for idx, (key_id, item) in enumerate(OUTFITS.items(), start=4):
        owned = key_id in owned_outfits
        active = equipped_outfit == key_id
        state_str = "EQUIPPED" if active else ("OWNED" if owned else f"{item['price']} pts")
        line = small_font.render(f"  [{idx}] {item['name']}  -->  {state_str}", True, WHITE)
        surface.blit(line, (panel.x + 28, y_cursor))
        y_cursor += 23

    y_cursor += 8
    surface.blit(font.render("Weapons [Keys 7 - 9] (Shoot with F | Double Jump Space):", True, (253, 186, 116)), (panel.x + 24, y_cursor))
    y_cursor += 28
    for idx, (key_id, item) in enumerate(WEAPONS.items(), start=7):
        owned = key_id in owned_weapons
        active = equipped_weapon == key_id
        state_str = "EQUIPPED" if active else ("OWNED" if owned else f"{item['price']} pts")
        line = small_font.render(f"  [{idx}] {item['name']}  -->  {state_str}", True, WHITE)
        surface.blit(line, (panel.x + 28, y_cursor))
        y_cursor += 23

    if status_msg:
        msg_surf = small_font.render(status_msg, True, COIN_COLOR)
        surface.blit(msg_surf, (panel.x + 24, panel.bottom - 30))


def handle_shop_key(key):
    global score, equipped_character, equipped_outfit, equipped_weapon

    char_keys = {pygame.K_1: "hero", pygame.K_2: "ninja", pygame.K_3: "gold"}
    outfit_keys = {pygame.K_4: "blue", pygame.K_5: "emerald", pygame.K_6: "crimson"}
    weapon_keys = {pygame.K_7: "none", pygame.K_8: "blaster", pygame.K_9: "cannon"}

    if key in char_keys:
        cid = char_keys[key]
        item = CHARACTERS[cid]
        if cid in owned_characters:
            equipped_character = cid
            return f"Equipped character: {item['name']}"
        if score >= item["price"]:
            score -= item["price"]
            owned_characters.add(cid)
            equipped_character = cid
            return f"Bought & equipped {item['name']}!"
        return f"Need {item['price']} pts for {item['name']}"

    if key in outfit_keys:
        oid = outfit_keys[key]
        item = OUTFITS[oid]
        if oid in owned_outfits:
            equipped_outfit = oid
            return f"Equipped outfit: {item['name']}"
        if score >= item["price"]:
            score -= item["price"]
            owned_outfits.add(oid)
            equipped_outfit = oid
            return f"Bought & equipped {item['name']}!"
        return f"Need {item['price']} pts for {item['name']}"

    if key in weapon_keys:
        wid = weapon_keys[key]
        item = WEAPONS[wid]
        if wid in owned_weapons:
            equipped_weapon = wid
            return f"Equipped weapon: {item['name']}"
        if score >= item["price"]:
            score -= item["price"]
            owned_weapons.add(wid)
            equipped_weapon = wid
            return f"Bought & equipped {item['name']}!"
        return f"Need {item['price']} pts for {item['name']}"

    return None


def restart_level(lvl):
    return build_level(lvl), reset_player(), [], []


# Generate icon file & play studio intro
icon_file_path = save_icon_file("game_icon.ico")
try:
    win_icon = pygame.image.load(icon_file_path)
    pygame.display.set_icon(win_icon)
except pygame.error:
    pass

play_studio_intro()

current_level = 1
score = 0
shop_open = False
shop_status = ""
level_data, player, bullets, particles = restart_level(current_level)
camera_x = 0.0
status_message = ""
status_timer = 0

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_m:
                sound_muted = not sound_muted
                status_message = "Audio Muted" if sound_muted else "Audio Unmuted"
                status_timer = 60
                continue

            if event.key == pygame.K_b:
                shop_open = not shop_open
                shop_status = ""
                continue

            if shop_open:
                res = handle_shop_key(event.key)
                if res:
                    shop_status = res
                continue

            if event.key == pygame.K_SPACE and player["jumps_used"] < max_jumps:
                is_second_jump = player["jumps_used"] > 0
                player["vel_y"] = double_jump_strength if is_second_jump else jump_strength
                player["on_ground"] = False
                player["jumps_used"] += 1
                if is_second_jump:
                    play_sfx("djump")
                    spawn_particles(particles, player["x"] + player_w / 2, player["y"] + player_h, WHITE, count=9, speed=3.2)
                else:
                    play_sfx("jump")
            elif event.key == pygame.K_f and equipped_weapon != "none" and player["shoot_cd"] == 0:
                w_info = WEAPONS[equipped_weapon]
                dir_x = 1 if player["facing_right"] else -1
                bx = player["x"] + (player_w + 8 if dir_x == 1 else -14)
                by = player["y"] + 28
                speed_b = 12 if equipped_weapon == "blaster" else 15
                size_b = (12, 6) if equipped_weapon == "blaster" else (18, 10)
                bullets.append({
                    "rect": pygame.Rect(int(bx), int(by), size_b[0], size_b[1]),
                    "vx": dir_x * speed_b,
                    "dmg": w_info["dmg"],
                    "color": w_info["color"],
                })
                player["shoot_cd"] = w_info["cooldown"]
                play_sfx("shoot")
            elif event.key == pygame.K_r:
                level_data, player, bullets, particles = restart_level(current_level)
            elif event.key == pygame.K_n and current_level < MAX_LEVELS:
                current_level += 1
                level_data, player, bullets, particles = restart_level(current_level)
            elif event.key == pygame.K_p and current_level > 1:
                current_level -= 1
                level_data, player, bullets, particles = restart_level(current_level)

    if not shop_open:
        if player["shoot_cd"] > 0:
            player["shoot_cd"] -= 1

        keys = pygame.key.get_pressed()
        is_walking = False
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player["x"] -= speed_x
            player["facing_right"] = False
            is_walking = True
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player["x"] += speed_x
            player["facing_right"] = True
            is_walking = True

        player["x"] = max(0.0, min(float(WORLD_WIDTH - player_w), player["x"]))

        if is_walking and player["on_ground"]:
            player["walk_timer"] += 1
        else:
            player["walk_timer"] = 0

        prev_bottom = player["y"] + player_h
        player["vel_y"] += gravity
        player["y"] += player["vel_y"]
        player["on_ground"] = False

        player_rect = pygame.Rect(int(player["x"]), int(player["y"]), player_w, player_h)

        if player["vel_y"] >= 0:
            for plat in level_data["platforms"]:
                horizontal_overlap = (player["x"] + player_w - 6 > plat.x) and (player["x"] + 6 < plat.right)
                crossed_top = prev_bottom <= plat.top + 12 and (player["y"] + player_h) >= plat.top
                if horizontal_overlap and crossed_top:
                    player["y"] = float(plat.top - player_h)
                    player["vel_y"] = 0.0
                    player["on_ground"] = True
                    player["jumps_used"] = 0
                    player_rect.topleft = (int(player["x"]), int(player["y"]))
                    break

        if player["y"] >= ground_y - player_h:
            player["y"] = float(ground_y - player_h)
            player["vel_y"] = 0.0
            player["on_ground"] = True
            player["jumps_used"] = 0
            player_rect.topleft = (int(player["x"]), int(player["y"]))

        all_enemies = list(level_data["monsters"])
        if level_data["boss"] is not None:
            all_enemies.append(level_data["boss"])

        for m in all_enemies:
            m["anim"] += 0.12
            if m["flash"] > 0:
                m["flash"] -= 1
            m["rect"].x += int(round(m["vx"]))
            if m["rect"].x <= m["min_x"]:
                m["rect"].x = m["min_x"]
                m["vx"] = abs(m["vx"])
            elif m["rect"].right >= m["max_x"]:
                m["rect"].right = m["max_x"]
                m["vx"] = -abs(m["vx"])

        active_bullets = []
        for b in bullets:
            b["rect"].x += b["vx"]
            if b["rect"].right < 0 or b["rect"].left > WORLD_WIDTH:
                continue

            hit_any = False
            for m in level_data["monsters"]:
                if b["rect"].colliderect(m["rect"]):
                    m["hp"] -= b["dmg"]
                    m["flash"] = 6
                    hit_any = True
                    play_sfx("hit")
                    spawn_particles(particles, m["rect"].centerx, m["rect"].centery, m["color"], count=8)
                    if m["hp"] <= 0:
                        level_data["monsters"].remove(m)
                        score += 15
                    break

            if not hit_any and level_data["boss"] is not None:
                boss = level_data["boss"]
                if b["rect"].colliderect(boss["rect"]):
                    boss["hp"] -= b["dmg"]
                    boss["flash"] = 6
                    hit_any = True
                    play_sfx("hit")
                    spawn_particles(particles, b["rect"].centerx, b["rect"].centery, COIN_COLOR, count=10)
                    if boss["hp"] <= 0:
                        spawn_particles(particles, boss["rect"].centerx, boss["rect"].centery, (239, 68, 68), count=22, speed=6.0)
                        level_data["boss"] = None
                        score += 100
                        status_message = "Boss defeated! Rescue the princess & reach the flag!"
                        status_timer = 110

            if not hit_any:
                active_bullets.append(b)
        bullets = active_bullets

        player_hit = False
        surviving_monsters = []
        for m in level_data["monsters"]:
            if player_rect.colliderect(m["rect"]):
                stomping = (player["vel_y"] > 0) and (prev_bottom <= m["rect"].top + 16)
                if stomping:
                    m["hp"] -= 1
                    m["flash"] = 6
                    player["vel_y"] = stomp_bounce
                    player["on_ground"] = False
                    player["jumps_used"] = 1
                    play_sfx("hit")
                    spawn_particles(particles, m["rect"].centerx, m["rect"].top, m["color"], count=9)
                    if m["hp"] <= 0:
                        score += 15
                        continue
                else:
                    player_hit = True
            surviving_monsters.append(m)
        level_data["monsters"] = surviving_monsters

        if not player_hit and level_data["boss"] is not None:
            boss = level_data["boss"]
            if player_rect.colliderect(boss["rect"]):
                stomping = (player["vel_y"] > 0) and (prev_bottom <= boss["rect"].top + 20)
                if stomping:
                    boss["hp"] -= 1
                    boss["flash"] = 6
                    player["vel_y"] = jump_strength * 0.85
                    player["on_ground"] = False
                    player["jumps_used"] = 1
                    score += 20
                    play_sfx("hit")
                    spawn_particles(particles, player["x"] + player_w / 2, boss["rect"].top, COIN_COLOR, count=10)
                    if boss["hp"] <= 0:
                        spawn_particles(particles, boss["rect"].centerx, boss["rect"].centery, (239, 68, 68), count=22, speed=6.0)
                        level_data["boss"] = None
                        score += 100
                        status_message = "Boss stomped! Rescue the princess & reach the flag!"
                        status_timer = 110
                else:
                    player_hit = True

        if player_hit:
            play_sfx("hit")
            status_message = f"Caught by a monster! Restarting Level {current_level}"
            status_timer = 75
            level_data, player, bullets, particles = restart_level(current_level)

        remaining_coins = []
        for coin in level_data["coins"]:
            if player_rect.colliderect(coin):
                score += 10
                play_sfx("coin")
                spawn_particles(particles, coin.centerx, coin.centery, COIN_COLOR, count=6, speed=2.8)
            else:
                remaining_coins.append(coin)
        level_data["coins"] = remaining_coins

        if player_rect.colliderect(level_data["goal"]):
            if level_data["boss"] is not None:
                status_message = "Defeat the Boss first to rescue the princess!"
                status_timer = 80
            else:
                score += 60
                play_sfx("win")
                spawn_particles(particles, level_data["goal"].centerx, level_data["goal"].top + 20, COIN_COLOR, count=18, speed=5.0)
                if current_level < MAX_LEVELS:
                    current_level += 1
                    status_message = f"Princess safe! Level {current_level}"
                    status_timer = 90
                    level_data, player, bullets, particles = restart_level(current_level)
                else:
                    status_message = "You defeated the final boss & rescued the princess! All 100 levels complete!"
                    status_timer = 180
                    level_data, player, bullets, particles = restart_level(current_level)

        alive_particles = []
        for pt in particles:
            pt["x"] += pt["vx"]
            pt["y"] += pt["vy"]
            pt["vy"] += 0.22
            pt["life"] -= 1
            if pt["life"] > 0:
                alive_particles.append(pt)
        particles = alive_particles

        target_cam_x = player["x"] + player_w / 2 - WIDTH / 2
        target_cam_x = max(0.0, min(float(WORLD_WIDTH - WIDTH), target_cam_x))
        camera_x += (target_cam_x - camera_x) * 0.12

    cam_int = int(camera_x)
    theme = level_data["theme"]

    # --- Draw 3D-feel Scene ---
    draw_3d_background(screen, cam_int, theme)

    pygame.draw.rect(screen, theme["ground"], (0, ground_y, WIDTH, HEIGHT - ground_y))
    pygame.draw.rect(screen, theme["ground_dark"], (0, ground_y, WIDTH, 10))
    for gx in range(-(cam_int % 64), WIDTH + 64, 64):
        pygame.draw.line(screen, theme["ground_dark"], (gx, ground_y + 10), (gx - 12, HEIGHT), 2)

    for plat in level_data["platforms"]:
        if -plat.width < plat.x - cam_int < WIDTH + plat.width:
            draw_platform(surface=screen, plat=plat, cam_x=cam_int, theme=theme)

    for coin in level_data["coins"]:
        cx = coin.x - cam_int
        if -30 < cx < WIDTH + 30:
            draw_3d_shadow(screen, cx + coin.width / 2, ground_y, 16, max(0.0, ground_y - coin.bottom))
            pygame.draw.ellipse(screen, COIN_COLOR, (cx, coin.y, coin.width, coin.height))
            pygame.draw.ellipse(screen, COIN_BORDER, (cx, coin.y, coin.width, coin.height), 2)

    for m in level_data["monsters"]:
        if -80 < m["rect"].x - cam_int < WIDTH + 80:
            draw_monster(screen, m, cam_int)

    if level_data["boss"] is not None:
        draw_monster(screen, level_data["boss"], cam_int)

    pr_x, pr_y = level_data["princess"]
    if -80 < pr_x - cam_int < WIDTH + 80:
        draw_princess(screen, pr_x - cam_int, pr_y)

    goal = level_data["goal"]
    gx = goal.x - cam_int
    if -90 < gx < WIDTH + 90:
        draw_goal_flagpole(screen, gx, goal.y, goal.width, goal.height)

    p_screen_x = int(player["x"]) - cam_int
    p_screen_y = int(player["y"])
    shadow_y = find_shadow_surface_y(player["x"] + player_w / 2, player["y"] + player_h, level_data["platforms"])
    draw_3d_shadow(screen, p_screen_x + player_w / 2, shadow_y, player_w, max(0.0, shadow_y - (player["y"] + player_h)))

    draw_player(
        screen,
        p_screen_x,
        p_screen_y,
        player["facing_right"],
        is_walking if not shop_open else False,
        player["walk_timer"],
    )

    for b in bullets:
        bx = b["rect"].x - cam_int
        pygame.draw.rect(screen, b["color"], (bx, b["rect"].y, b["rect"].width, b["rect"].height), border_radius=3)

    for pt in particles:
        px = int(pt["x"]) - cam_int
        py = int(pt["y"])
        pygame.draw.circle(screen, pt["color"], (px, py), pt["size"])

    # HUD + small Studio Logo badge
    hud_bar = pygame.Rect(12, 10, 325, 84)
    pygame.draw.rect(screen, (20, 30, 45), hud_bar, border_radius=8)
    screen.blit(font.render(f"Level: {current_level} / {MAX_LEVELS}", True, WHITE), (22, 15))
    screen.blit(font.render(f"Score: {score}", True, COIN_COLOR), (22, 40))
    boss_tag = " [BOSS STAGE]" if level_data["is_boss_level"] else ""
    audio_tag = " | Muted" if sound_muted else ""
    screen.blit(small_font.render(f"{theme['name']}{boss_tag}{audio_tag}", True, (180, 220, 255)), (22, 66))

    draw_studio_logo(screen, WIDTH - 38, 62, size=40)
    studio_badge = small_font.render(STUDIO_NAME, True, BLACK)
    screen.blit(studio_badge, (WIDTH - studio_badge.get_width() - 62, 54))

    help_text = small_font.render("Move: A/D | 2xJump: Space | Shoot: F | Shop: B | Mute: M", True, BLACK)
    screen.blit(help_text, (WIDTH - help_text.get_width() - 14, 14))

    if status_timer > 0:
        status_timer -= 1
        banner = font.render(status_message, True, WHITE)
        banner_bg = pygame.Rect(WIDTH // 2 - banner.get_width() // 2 - 14, 98, banner.get_width() + 28, 36)
        pygame.draw.rect(screen, (25, 25, 35), banner_bg, border_radius=8)
        screen.blit(banner, (WIDTH // 2 - banner.get_width() // 2, 104))

    if shop_open:
        draw_shop_overlay(screen, score, shop_status)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()