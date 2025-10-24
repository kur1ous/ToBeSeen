# ToBeSeen

A modular starter project for a Pygame-based game, organized with an object-oriented scene system. Everything lives under `code/`, with assets in `audio/` and `images/`.

## Features

- Object-oriented architecture with explicit scene lifecycle hooks.
- Scene manager that keeps transitions declarative (`stay`, `switch`, `quit`).
- Narrative-driven drowning intro where the player must ration stamina to survive.
- Cinematic follow-up scene with fade transition, black bars, and a distant point-of-view.
- Interactive observation choices that branch into unique outcomes, culminating in a drowning-perspective finale followed by an oblivious bench epilogue.
- Ambient score that fades in and out during the opening struggle.
- Shared application state container for future expansion.

## Project Structure

```
code/
  main.py               # Entry point
  to_be_seen/
    app.py              # GameApp controlling the main loop
    scene_manager.py    # Scene registration and transitions
    settings.py         # Window + color configuration
    scenes/
      base.py           # Abstract Scene definition
      main_menu.py      # Main menu implementation
      gameplay.py       # Drowning prologue with stamina + fade out
      observation.py    # Cinematic aftermath with circle movement
  gameplay_finale.py  # Final drowning perspective when the observer is acknowledged
  observer_bench.py   # Detached bench epilogue back in the observer's POV
    entities/
      player.py         # Player entity logic
```

## Getting Started

1. Create and activate a virtual environment (recommended).
2. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

3. Run the game:

```powershell
python -m code.main
```

The window should open with the main menu. Use <kbd>W</kbd>/<kbd>S</kbd> or arrow keys to navigate, <kbd>Enter</kbd> to start, mash <kbd>Space</kbd> to stay afloat once the scene begins, and press <kbd>Esc</kbd> to return to the menu during gameplay. After the final story beat, the game fades into a cinematic scene—explore with <kbd>WASD</kbd>/<kbd>Arrows</kbd>, press <kbd>Space</kbd> near a choice to trigger its outcome, and choose to observe to experience the drowning perspective where stamina no longer returns, before returning to the shore for a chillingly casual bench epilogue.

## Customization Tips

- Add new scenes by subclassing `Scene` in `scenes/base.py` and registering them in `GameApp._register_scenes`.
- Use `shared_state` in the `SceneDependencies` to persist information across scenes.
- Extend `entities/` with additional gameplay objects and systems as the project grows.
