"""Pure game logic for Tic Tac Toe — no GUI dependencies."""

import logging
from enum import Enum
from typing import Optional

logger = logging.getLogger(__name__)


class GameState(Enum):
    """Represents all possible states of a Tic Tac Toe game."""

    IN_PROGRESS = "in_progress"
    X_WINS = "x_wins"
    O_WINS = "o_wins"
    DRAW = "draw"


class Board:
    """Manages the Tic Tac Toe board state.

    Cells are stored as a flat 9-element list indexed 0–8, mapping to:
        0 | 1 | 2
        ---------
        3 | 4 | 5
        ---------
        6 | 7 | 8
    """

    WINNING_LINES: list[tuple[int, int, int]] = [
        # Rows
        (0, 1, 2),
        (3, 4, 5),
        (6, 7, 8),
        # Columns
        (0, 3, 6),
        (1, 4, 7),
        (2, 5, 8),
        # Diagonals
        (0, 4, 8),
        (2, 4, 6),
    ]

    def __init__(self) -> None:
        """Initialise an empty board."""
        self.cells: list[Optional[str]] = [None] * 9

    def reset(self) -> None:
        """Clear all cells back to None."""
        self.cells = [None] * 9
        logger.debug("Board reset.")

    def place_marker(self, cell_index: int, marker: str) -> bool:
        """Place *marker* at *cell_index*.

        Args:
            cell_index: Integer 0–8 identifying the target cell.
            marker: Must be ``"X"`` or ``"O"``.

        Returns:
            ``True`` on success, ``False`` if the cell is occupied or the
            index is out of range.

        Raises:
            ValueError: If *marker* is not ``"X"`` or ``"O"``.
        """
        if marker not in ("X", "O"):
            raise ValueError(f"Invalid marker '{marker}'. Must be 'X' or 'O'.")
        if cell_index < 0 or cell_index > 8:
            logger.warning("place_marker: index %d is out of range.", cell_index)
            return False
        if self.cells[cell_index] is not None:
            logger.debug("place_marker: cell %d is already occupied.", cell_index)
            return False
        self.cells[cell_index] = marker
        logger.debug("Placed '%s' at cell %d.", marker, cell_index)
        return True

    def get_winner(self) -> Optional[str]:
        """Return the winning marker (``"X"`` or ``"O"``), or ``None``.

        Guards against ``None == None`` false positives by checking that the
        first cell in a potential winning line is not ``None`` before comparing.
        """
        for a, b, c in self.WINNING_LINES:
            if (
                self.cells[a] is not None
                and self.cells[a] == self.cells[b]
                and self.cells[a] == self.cells[c]
            ):
                return self.cells[a]
        return None

    def is_full(self) -> bool:
        """Return ``True`` when every cell has been filled."""
        return all(cell is not None for cell in self.cells)

    def is_cell_empty(self, cell_index: int) -> bool:
        """Return ``True`` if the cell at *cell_index* has no marker."""
        return self.cells[cell_index] is None


class TicTacToeGame:
    """High-level game controller coordinating turns, state, and the board.

    Attributes:
        board: The underlying :class:`Board` instance.
        current_player: ``"X"`` or ``"O"`` — whose turn it is.
        state: Current :class:`GameState`.
        move_count: Total moves made in the current game.
    """

    def __init__(self) -> None:
        """Initialise a fresh game with X going first."""
        self.board = Board()
        self.current_player: str = "X"
        self.state: GameState = GameState.IN_PROGRESS
        self.move_count: int = 0

    def make_move(self, cell_index: int) -> bool:
        """Attempt to place the current player's marker on *cell_index*.

        Args:
            cell_index: Target cell (0–8).

        Returns:
            ``True`` if the move was accepted and processed; ``False``
            otherwise (game already over, cell occupied, or index invalid).
        """
        if self.state is not GameState.IN_PROGRESS:
            logger.debug("make_move: game is not in progress; ignoring move.")
            return False

        placed = self.board.place_marker(cell_index, self.current_player)
        if not placed:
            return False

        self.move_count += 1
        self._update_state()

        if self.state is GameState.IN_PROGRESS:
            self._switch_player()

        return True

    def reset(self) -> None:
        """Reset the game to its initial state (X goes first)."""
        self.board.reset()
        self.current_player = "X"
        self.state = GameState.IN_PROGRESS
        self.move_count = 0
        logger.info("Game reset.")

    def get_current_player_label(self) -> str:
        """Return a human-readable label for the current player's turn.

        Returns:
            E.g. ``"Player X's turn"`` or ``"Player O's turn"``.
        """
        return f"Player {self.current_player}'s turn"

    def _update_state(self) -> None:
        """Determine whether the game has ended after the latest move.

        Checks for a winner *before* checking for a draw so that a winning
        move on the 9th cell is correctly recorded as a win, not a draw.
        """
        winner = self.board.get_winner()
        if winner == "X":
            self.state = GameState.X_WINS
            logger.info("X wins!")
        elif winner == "O":
            self.state = GameState.O_WINS
            logger.info("O wins!")
        elif self.board.is_full():
            self.state = GameState.DRAW
            logger.info("Game is a draw.")

    def _switch_player(self) -> None:
        """Toggle the active player between X and O."""
        self.current_player = "O" if self.current_player == "X" else "X"
