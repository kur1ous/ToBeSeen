"""Entry point for the ToBeSeen demo game."""

from __future__ import annotations

from to_be_seen import GameApp


def main() -> None:
    app = GameApp()
    app.initialize()
    app.run()


if __name__ == "__main__":
    main()
