"""Entry point for the 2-player Tic Tac Toe game."""

import logging
import tkinter as tk

from tic_tac_toe.gui import TicTacToeGUI


def main() -> None:
    """Configure logging, create the root window, and start the event loop."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    root = tk.Tk()
    root.title("Tic Tac Toe")
    root.resizable(False, False)

    TicTacToeGUI(root)

    root.mainloop()


if __name__ == "__main__":
    main()
