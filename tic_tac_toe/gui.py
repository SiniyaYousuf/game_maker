"""tkinter GUI for the 2-player Tic Tac Toe game."""

import logging
import tkinter as tk
from tkinter import messagebox
from typing import Optional

from tic_tac_toe.game import Board, GameState, TicTacToeGame

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Visual constants
# ---------------------------------------------------------------------------
PLAYER_COLORS: dict[str, str] = {
    "X": "#2563EB",  # blue
    "O": "#DC2626",  # red
}
WINNING_CELL_COLOR: str = "#FEF08A"   # yellow highlight
BACKGROUND_COLOR: str = "#1F2937"    # dark slate background
BUTTON_DEFAULT_BG: str = "#374151"   # dark grey cell background
BUTTON_HOVER_BG: str = "#4B5563"     # slightly lighter on hover
STATUS_FONT: tuple[str, int, str] = ("Helvetica", 14, "bold")
CELL_FONT: tuple[str, int, str] = ("Helvetica", 36, "bold")
CONTROL_FONT: tuple[str, int] = ("Helvetica", 12)
CELL_SIZE: int = 120


class TicTacToeGUI:
    """Renders the Tic Tac Toe board and wires it to :class:`TicTacToeGame`.

    Args:
        root: The root :class:`tk.Tk` window to attach widgets to.
    """

    def __init__(self, root: tk.Tk) -> None:
        """Configure the window, create all widgets, and start a fresh game."""
        self.root = root
        self.root.configure(bg=BACKGROUND_COLOR)
        self.root.resizable(False, False)

        self.game = TicTacToeGame()
        self.buttons: list[tk.Button] = []

        self._build_status_bar()
        self._build_board_grid()
        self._build_controls()

        self._refresh_status()
        logger.info("TicTacToeGUI initialised.")

    # ------------------------------------------------------------------
    # Widget builders
    # ------------------------------------------------------------------

    def _build_status_bar(self) -> None:
        """Create the label at the top of the window showing whose turn it is."""
        self.status_label = tk.Label(
            self.root,
            text="",
            font=STATUS_FONT,
            bg=BACKGROUND_COLOR,
            fg="#F9FAFB",
            pady=12,
        )
        self.status_label.pack(fill=tk.X)

    def _build_board_grid(self) -> None:
        """Create the 3×3 grid of cell buttons."""
        grid_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR)
        grid_frame.pack(padx=10, pady=4)

        for index in range(9):
            row, col = divmod(index, 3)
            button = tk.Button(
                grid_frame,
                text="",
                font=CELL_FONT,
                width=4,
                height=2,
                bg=BUTTON_DEFAULT_BG,
                fg="#F9FAFB",
                activebackground=BUTTON_HOVER_BG,
                activeforeground="#F9FAFB",
                relief=tk.FLAT,
                bd=2,
                cursor="hand2",
                command=lambda i=index: self._on_cell_clicked(i),
            )
            button.grid(row=row, column=col, padx=4, pady=4)
            self.buttons.append(button)

    def _build_controls(self) -> None:
        """Create the 'New Game' button below the board grid."""
        controls_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR)
        controls_frame.pack(pady=12)

        new_game_button = tk.Button(
            controls_frame,
            text="New Game",
            font=CONTROL_FONT,
            bg="#059669",   # green
            fg="#F9FAFB",
            activebackground="#047857",
            activeforeground="#F9FAFB",
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor="hand2",
            command=self._on_new_game,
        )
        new_game_button.pack()

    # ------------------------------------------------------------------
    # Event handlers
    # ------------------------------------------------------------------

    def _on_cell_clicked(self, cell_index: int) -> None:
        """Handle a click on the cell at *cell_index*.

        Attempts to make a move; if accepted, updates the button appearance
        and triggers end-of-game handling when appropriate.

        Args:
            cell_index: Index 0–8 of the clicked board cell.
        """
        accepted = self.game.make_move(cell_index)
        if not accepted:
            logger.debug("Move on cell %d rejected.", cell_index)
            return

        marker = self.game.board.cells[cell_index]
        button = self.buttons[cell_index]
        button.configure(
            text=marker,
            fg=PLAYER_COLORS.get(marker, "#F9FAFB"),
            state=tk.DISABLED,
            disabledforeground=PLAYER_COLORS.get(marker, "#F9FAFB"),
        )

        self._refresh_status()

        if self.game.state is not GameState.IN_PROGRESS:
            self._handle_game_over()

    def _handle_game_over(self) -> None:
        """Highlight the winning cells (if any), disable all buttons, and
        show an informational dialog announcing the result.
        """
        self._highlight_winning_cells()
        self._disable_all_buttons()

        state = self.game.state
        if state is GameState.X_WINS:
            title, message = "Game Over", "Player X wins! 🎉"
        elif state is GameState.O_WINS:
            title, message = "Game Over", "Player O wins! 🎉"
        else:
            title, message = "Game Over", "It's a draw!"

        logger.info("Game over: %s", state)
        messagebox.showinfo(title, message, parent=self.root)

    def _highlight_winning_cells(self) -> None:
        """Set the background of every cell in the winning line to yellow.

        Does nothing if the game ended in a draw (no winning line).
        """
        winner: Optional[str] = self.game.board.get_winner()
        if winner is None:
            return

        for line in Board.WINNING_LINES:
            a, b, c = line
            cells = self.game.board.cells
            if (
                cells[a] is not None
                and cells[a] == cells[b]
                and cells[a] == cells[c]
            ):
                for index in (a, b, c):
                    self.buttons[index].configure(bg=WINNING_CELL_COLOR)
                break

    def _refresh_status(self) -> None:
        """Update the status label to reflect the current game state."""
        state = self.game.state

        if state is GameState.IN_PROGRESS:
            player = self.game.current_player
            text = self.game.get_current_player_label()
            color = PLAYER_COLORS.get(player, "#F9FAFB")
        elif state is GameState.X_WINS:
            text = "Player X wins!"
            color = PLAYER_COLORS["X"]
        elif state is GameState.O_WINS:
            text = "Player O wins!"
            color = PLAYER_COLORS["O"]
        else:  # DRAW
            text = "It's a draw!"
            color = "#D1D5DB"

        self.status_label.configure(text=text, fg=color)

    def _disable_all_buttons(self) -> None:
        """Disable every cell button to prevent further interaction."""
        for button in self.buttons:
            button.configure(state=tk.DISABLED)

    def _reset_board_ui(self) -> None:
        """Clear text, restore default colours, and re-enable all cell buttons."""
        for button in self.buttons:
            button.configure(
                text="",
                bg=BUTTON_DEFAULT_BG,
                fg="#F9FAFB",
                disabledforeground="#F9FAFB",
                state=tk.NORMAL,
            )

    # ------------------------------------------------------------------
    # New-game flow
    # ------------------------------------------------------------------

    def _on_new_game(self) -> None:
        """Reset both the game logic and the board UI, then refresh the status."""
        self.game.reset()
        self._reset_board_ui()
        self._refresh_status()
        logger.info("New game started.")
