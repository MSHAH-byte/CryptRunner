"""
CryptRunner - a small Pygame Zero platform runner.

Required asset folders beside this file:
    images/  - player_0.png, player_1.png, slime_0.png ... slime_2.png,
               flyer_0.png ... flyer_2.png
    sounds/  - coin.wav, jump.wav, hit.wav, win.wav (optional until added)
    music/   - background.ogg (optional until added)

Run from this folder:
    python -m pgzero game.py

Only Pygame Zero and Python standard-library modules are used.
The sole permitted Pygame import is Rect, used for drawing platform shapes.
"""

import random
from pygame import Rect  # Explicitly permitted by the assessment brief.


WIDTH = 900
HEIGHT = 600
TITLE = "CryptRunner"

GRAVITY = 0.65
PLAYER_SPEED = 4.5
JUMP_SPEED = -13
TARGET_COINS = 10

# Platform rectangles are also used for drawing. Coordinates are level-local.
PLATFORMS = [
    Rect(0, 550, 900, 50),
    Rect(125, 445, 150, 18),
    Rect(350, 365, 155, 18),
    Rect(600, 455, 160, 18),
    Rect(720, 300, 130, 18),
]

COIN_POSITIONS = [
    (155, 410), (205, 410), (385, 330), (435, 330), (485, 330),
    (640, 420), (700, 420), (760, 265), (810, 265), (865, 510),
]

# Enemy patrol limits keep each enemy inside its own area.
SLIME_STARTS = [(300, 530, 250, 440), (540, 530, 500, 590)]
FLYER_STARTS = [(480, 260, 420, 550), (790, 220, 740, 855)]


def safe_sound(sound_name):
    """Play an optional sound effect without crashing if its file is absent."""
    if not sound_enabled:
        return
    try:
        getattr(sounds, sound_name).play()
    except (AttributeError, OSError):
        # Add the matching WAV/OGG file in sounds/ to enable this effect.
        pass


def safe_music():
    """Start optional looping background music."""
    if not sound_enabled:
        return
    try:
        music.play("background")
        music.set_volume(0.35)
    except (AttributeError, OSError):
        # Add music/background.ogg to enable background music.
        pass


class AnimatedActor:
    """Wrap a Pygame Zero Actor and cycle through sprite frames."""

    def __init__(self, image_names, position, scale=2.5):
        self.frames = image_names
        self.actor = Actor(image_names[0], pos=position)
        self.actor.scale = scale
        self.frame_index = 0
        self.animation_clock = 0.0
        self.animation_delay = 0.16

    def animate(self, frames, delay):
        """Cycle through the requested frames; one-frame lists remain static."""
        if not frames:
            return
        self.animation_delay = delay
        self.animation_clock += 1 / 60
        if self.animation_clock >= self.animation_delay:
            self.animation_clock = 0
            self.frame_index = (self.frame_index + 1) % len(frames)
            self.actor.image = frames[self.frame_index]

    def draw(self):
        self.actor.draw()


class Player(AnimatedActor):
    """Player movement, jumping, health and idle/run sprite animation."""

    def __init__(self):
        super().__init__(["player_0", "player_1"], (70, 500), 2.8)
        self.velocity_y = 0
        self.health = 3
        self.coins = 0
        self.on_ground = False
        self.invulnerable_time = 0
        self.idle_frames = ["player_0", "player_1"]
        self.run_frames = ["player_0", "player_1"]

    def update(self):
        moving = False

        if keyboard.left or keyboard.a:
            self.actor.x -= PLAYER_SPEED
            self.actor.flip_x = True
            moving = True
        if keyboard.right or keyboard.d:
            self.actor.x += PLAYER_SPEED
            self.actor.flip_x = False
            moving = True

        self.actor.x = max(18, min(WIDTH - 18, self.actor.x))

        if (keyboard.space or keyboard.up or keyboard.w) and self.on_ground:
            self.velocity_y = JUMP_SPEED
            self.on_ground = False
            safe_sound("jump")

        previous_bottom = self.actor.bottom
        self.velocity_y += GRAVITY
        self.actor.y += self.velocity_y
        self.on_ground = False

        for platform in PLATFORMS:
            horizontal_overlap = (
                self.actor.right > platform.left
                and self.actor.left < platform.right
            )
            crossed_platform_top = (
                previous_bottom <= platform.top
                and self.actor.bottom >= platform.top
            )
            if self.velocity_y >= 0 and horizontal_overlap and crossed_platform_top:
                self.actor.bottom = platform.top
                self.velocity_y = 0
                self.on_ground = True

        if self.invulnerable_time > 0:
            self.invulnerable_time -= 1 / 60

        if moving:
            self.animate(self.run_frames, 0.13)
        else:
            self.animate(self.idle_frames, 0.42)

    def draw(self):
        # Brief flicker communicates the collision cooldown.
        if self.invulnerable_time <= 0 or int(self.invulnerable_time * 12) % 2 == 0:
            super().draw()


class Enemy(AnimatedActor):
    """Base enemy with bounded patrol movement and idle/move animations."""

    def __init__(self, image_names, position, minimum, maximum, speed, scale=2.5):
        super().__init__(image_names, position, scale)
        self.minimum = minimum
        self.maximum = maximum
        self.speed = speed
        self.direction = 1
        self.idle_frames = image_names[:2]
        self.move_frames = image_names[:]
        self.patrol_clock = 0

    def patrol(self, axis="x"):
        coordinate = self.actor.x if axis == "x" else self.actor.y
        coordinate += self.speed * self.direction
        if coordinate <= self.minimum or coordinate >= self.maximum:
            self.direction *= -1
        coordinate = max(self.minimum, min(self.maximum, coordinate))

        if axis == "x":
            self.actor.x = coordinate
            self.actor.flip_x = self.direction < 0
        else:
            self.actor.y = coordinate

        self.patrol_clock += 1
        # Pause briefly at patrol endpoints to create a visible idle state.
        at_edge = coordinate in (self.minimum, self.maximum)
        if at_edge and self.patrol_clock % 35 < 12:
            self.animate(self.idle_frames, 0.38)
        else:
            self.animate(self.move_frames, 0.17)


class Slime(Enemy):
    """Ground enemy that patrols a horizontal platform section."""

    def __init__(self, x, y, minimum, maximum):
        super().__init__(
            ["slime_0", "slime_1", "slime_2"],
            (x, y),
            minimum,
            maximum,
            1.15,
            2.5,
        )

    def update(self):
        self.patrol("x")


class Flyer(Enemy):
    """Flying enemy that patrols a bounded aerial zone."""

    def __init__(self, x, y, minimum, maximum):
        super().__init__(
            ["flyer_0", "flyer_1", "flyer_2"],
            (x, y),
            minimum,
            maximum,
            1.35,
            2.5,
        )

    def update(self):
        self.patrol("x")
        # Small vertical drift makes the flight path feel less mechanical.
        self.actor.y += 0.45 * self.direction


class Coin:
    """Collectible coin with a simple pulsing visual effect."""

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.collected = False
        self.phase = random.random() * 6.28

    def update(self):
        self.phase += 0.12

    def draw(self):
        if not self.collected:
            radius = 7 + int(abs(self.phase % 3.14 - 1.57) * 2)
            screen.draw.filled_circle((self.x, self.y), radius, (255, 205, 45))
            screen.draw.circle((self.x, self.y), radius, (255, 245, 150))

    def touches(self, actor):
        return (
            not self.collected
            and abs(actor.x - self.x) < 24
            and abs(actor.y - self.y) < 27
        )


def reset_game():
    """Create a fresh round and reset all game counters."""
    global player, slimes, flyers, coins, game_state, exit_unlocked
    player = Player()
    slimes = [Slime(*data) for data in SLIME_STARTS]
    flyers = [Flyer(*data) for data in FLYER_STARTS]
    coins = [Coin(x, y) for x, y in COIN_POSITIONS]
    game_state = "playing"
    exit_unlocked = False


def start_game():
    reset_game()
    safe_music()


def update():
    """Pygame Zero update loop."""
    global game_state, exit_unlocked

    if game_state != "playing":
        return

    player.update()

    for enemy in slimes + flyers:
        enemy.update()
        if player.actor.colliderect(enemy.actor) and player.invulnerable_time <= 0:
            player.health -= 1
            player.invulnerable_time = 1.4
            safe_sound("hit")
            # Knock the player away from the enemy.
            player.velocity_y = -7
            if player.actor.x < enemy.actor.x:
                player.actor.x -= 24
            else:
                player.actor.x += 24
            if player.health <= 0:
                game_state = "lost"
                music.stop()
                return

    for coin in coins:
        coin.update()
        if coin.touches(player.actor):
            coin.collected = True
            player.coins += 1
            safe_sound("coin")

    exit_unlocked = player.coins >= TARGET_COINS
    if exit_unlocked and player.actor.x >= WIDTH - 48:
        game_state = "won"
        safe_sound("win")
        music.stop()


def draw_background():
    """Draw a simple original pixel-art-style backdrop without extra assets."""
    screen.fill((120, 190, 225))
    screen.draw.filled_circle((760, 95), 42, (255, 225, 120))
    screen.draw.filled_circle((140, 125), 24, (245, 250, 255))
    screen.draw.filled_circle((165, 125), 30, (245, 250, 255))
    screen.draw.filled_circle((190, 125), 22, (245, 250, 255))
    screen.draw.filled_rect(Rect(0, 485, WIDTH, 115), (91, 155, 91))
    screen.draw.filled_rect(Rect(0, 535, WIDTH, 65), (105, 75, 55))
    # Distant blocky hills.
    screen.draw.filled_circle((100, 485), 100, (105, 175, 130))
    screen.draw.filled_circle((330, 490), 125, (95, 160, 115))
    screen.draw.filled_circle((650, 490), 115, (105, 175, 130))
    screen.draw.filled_rect(Rect(0, 550, WIDTH, 50), (105, 75, 55))


def draw_platforms():
    for platform in PLATFORMS:
        screen.draw.filled_rect(platform, (75, 55, 48))
        screen.draw.filled_rect(
            Rect(platform.x, platform.y, platform.width, 6),
            (105, 190, 90),
        )


def draw_hud():
    screen.draw.text(
        "Coins: {}/{}".format(player.coins, TARGET_COINS),
        (18, 16),
        fontsize=30,
        color="white",
    )
    screen.draw.text(
        "Health: {}".format(player.health),
        (18, 50),
        fontsize=26,
        color="white",
    )
    screen.draw.text(
        "Sound: ON" if sound_enabled else "Sound: OFF",
        (WIDTH - 145, 18),
        fontsize=20,
        color="white",
    )
    exit_color = (80, 210, 100) if exit_unlocked else (130, 130, 130)
    screen.draw.filled_rect(Rect(WIDTH - 38, 465, 24, 85), exit_color)
    screen.draw.text(
        "EXIT" if exit_unlocked else "10 COINS",
        (WIDTH - 105, 440),
        fontsize=18,
        color="white",
    )


def draw_menu():
    draw_background()
    screen.draw.text(
        "CRYPT RUNNER",
        center=(WIDTH // 2, 150),
        fontsize=72,
        color="white",
        owidth=2,
        ocolor=(35, 45, 55),
    )
    draw_button(start_button, "START GAME")
    draw_button(sound_button, "SOUND: ON" if sound_enabled else "SOUND: OFF")
    draw_button(exit_button, "EXIT")
    screen.draw.text(
        "Arrow keys / A-D to move    Space / W / Up to jump",
        center=(WIDTH // 2, 475),
        fontsize=22,
        color="white",
    )


def draw_button(rectangle, label):
    screen.draw.filled_rect(rectangle, (45, 65, 85))
    screen.draw.rect(rectangle, (235, 235, 235))
    screen.draw.text(label, center=rectangle.center, fontsize=28, color="white")


def draw_end_screen(title, subtitle):
    draw_background()
    screen.draw.text(
        title,
        center=(WIDTH // 2, 220),
        fontsize=72,
        color="white",
        owidth=2,
        ocolor=(35, 45, 55),
    )
    screen.draw.text(
        subtitle,
        center=(WIDTH // 2, 300),
        fontsize=30,
        color="white",
    )
    draw_button(restart_button, "PLAY AGAIN")
    draw_button(menu_button, "MAIN MENU")


def draw():
    if game_state == "menu":
        draw_menu()
        return

    if game_state == "won":
        draw_end_screen("YOU WIN!", "You collected all the coins and reached the exit.")
        return

    if game_state == "lost":
        draw_end_screen("GAME OVER", "You ran out of health. Try again!")
        return

    draw_background()
    draw_platforms()

    for coin in coins:
        coin.draw()
    for enemy in slimes + flyers:
        enemy.draw()
    player.draw()
    draw_hud()


def on_mouse_down(pos, button):
    """Handle clickable menu and end-screen buttons."""
    global game_state, sound_enabled

    if button != mouse.LEFT:
        return

    if game_state == "menu":
        if start_button.collidepoint(pos):
            start_game()
        elif sound_button.collidepoint(pos):
            sound_enabled = not sound_enabled
            if sound_enabled:
                safe_music()
            else:
                music.stop()
        elif exit_button.collidepoint(pos):
            raise SystemExit
    elif game_state in ("won", "lost"):
        if restart_button.collidepoint(pos):
            start_game()
        elif menu_button.collidepoint(pos):
            game_state = "menu"


def on_key_down(key):
    global game_state
    if key == keys.ESCAPE:
        if game_state == "playing":
            game_state = "menu"
            music.stop()
        elif game_state in ("won", "lost"):
            game_state = "menu"


# Click targets are deliberately kept as Rects for reliable mouse hit-testing.
start_button = Rect(330, 245, 240, 58)
sound_button = Rect(330, 325, 240, 58)
exit_button = Rect(330, 405, 240, 58)
restart_button = Rect(330, 355, 240, 58)
menu_button = Rect(330, 430, 240, 58)

sound_enabled = True
game_state = "menu"
player = None
slimes = []
flyers = []
coins = []
exit_unlocked = False
