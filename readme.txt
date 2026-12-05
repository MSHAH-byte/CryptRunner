CryptRunner
===========

Requirements
------------
- Python 3.12 (Python 3.10+ should also work)
- Pygame Zero 1.2.1

Install
-------
Open PowerShell in this project folder and run:

    python -m pip install -r requirements.txt

Run
---
From the project folder:

    python -m pgzero game.py

Controls
--------
- Left / Right arrows or A / D: move
- Space, Up arrow or W: jump
- Escape: return to the menu

How to play
-----------
Collect all 10 coins, avoid the ground slimes and flying enemies,
then reach the exit at the right edge of the level. You have 3 health
points. Losing all health ends the game.

Project structure
-----------------
game.py
requirements.txt
readme.txt
images/
    player_0.png
    player_1.png
    slime_0.png
    slime_1.png
    slime_2.png
    flyer_0.png
    flyer_1.png
    flyer_2.png
sounds/
    coin.wav       (optional asset; add a sound effect)
    jump.wav       (optional asset; add a sound effect)
    hit.wav        (optional asset; add a sound effect)
    win.wav        (optional asset; add a sound effect)
music/
    background.ogg (optional asset; add looping music)

Asset notes
-----------
The game draws its background and platforms with Pygame Zero drawing
commands, so a background image is not required. Audio is optional in
the starter package; add the named files above to enable it. The
assessment requires music and sound effects, so add and test audio
files before submitting.

The character PNG files must be in the images/ folder beside game.py.
The supplied player and enemy frame sequences are cycled by the code.
For a stronger assessment result, inspect the frames and ensure each
idle/movement sequence uses visibly different poses. If you obtain
additional genuine idle/run frames, update the frame lists in game.py.

Allowed imports
---------------
This project imports only random and pygame.Rect. The Rect import is
the explicit exception permitted by the assessment brief. Pygame Zero
provides Actor, screen, keyboard, keys, mouse, sounds and music.
Do not add imports from pygame or any other third-party library.