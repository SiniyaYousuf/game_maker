"""pytest tests for tic_tac_toe.game — no tkinter required."""

import pytest

from tic_tac_toe.game import Board, GameState, TicTacToeGame


# ===========================================================================
# Board tests
# ===========================================================================


class TestBoardInitialState:
    """Board should start empty."""

    def test_all_cells_none(self) -> None:
        """All nine cells are None after construction."""
        board = Board()
        assert board.cells == [None] * 9

    def test_is_not_full_initially(self) -> None:
        """A fresh board is not full."""
        board = Board()
        assert board.is_full() is False

    def test_all_cells_empty_initially(self) -> None:
        """Every cell reports empty on a fresh board."""
        board = Board()
        for index in range(9):
            assert board.is_cell_empty(index) is True


class TestBoardReset:
    """reset() should clear all markers."""

    def test_reset_clears_markers(self) -> None:
        """After placing markers and resetting, all cells are None."""
        board = Board()
        board.place_marker(0, "X")
        board.place_marker(4, "O")
        board.reset()
        assert board.cells == [None] * 9

    def test_reset_not_full(self) -> None:
        """Board is not full after reset."""
        board = Board()
        for index in range(9):
            board.place_marker(index, "X" if index % 2 == 0 else "O")
        board.reset()
        assert board.is_full() is False


class TestBoardPlaceMarker:
    """place_marker should accept valid moves and reject invalid ones."""

    def test_place_x_returns_true(self) -> None:
        """Placing X on an empty cell returns True."""
        board = Board()
        assert board.place_marker(0, "X") is True

    def test_place_o_returns_true(self) -> None:
        """Placing O on an empty cell returns True."""
        board = Board()
        assert board.place_marker(8, "O") is True

    def test_cell_stores_marker(self) -> None:
        """Cell contains the placed marker after placement."""
        board = Board()
        board.place_marker(3, "X")
        assert board.cells[3] == "X"

    def test_occupied_cell_returns_false(self) -> None:
        """Placing on an occupied cell returns False."""
        board = Board()
        board.place_marker(5, "X")
        assert board.place_marker(5, "O") is False

    def test_occupied_cell_unchanged(self) -> None:
        """The original marker is preserved when placement is rejected."""
        board = Board()
        board.place_marker(5, "X")
        board.place_marker(5, "O")
        assert board.cells[5] == "X"

    def test_negative_index_returns_false(self) -> None:
        """A negative index is rejected without raising."""
        board = Board()
        assert board.place_marker(-1, "X") is False

    def test_index_too_large_returns_false(self) -> None:
        """An index above 8 is rejected without raising."""
        board = Board()
        assert board.place_marker(9, "X") is False

    def test_invalid_marker_raises_value_error(self) -> None:
        """An invalid marker string raises ValueError."""
        board = Board()
        with pytest.raises(ValueError, match="Invalid marker"):
            board.place_marker(0, "Z")


class TestBoardGetWinner:
    """get_winner should detect all eight winning lines and guard against None==None."""

    def _fill_line(self, board: Board, indices: tuple[int, int, int], marker: str) -> None:
        """Helper: place *marker* on each index in *indices*."""
        for index in indices:
            board.place_marker(index, marker)

    def test_empty_board_no_winner(self) -> None:
        """An empty board should return None (not a false positive from None==None)."""
        board = Board()
        assert board.get_winner() is None

    def test_row_0_winner(self) -> None:
        """X wins along the top row."""
        board = Board()
        self._fill_line(board, (0, 1, 2), "X")
        assert board.get_winner() == "X"

    def test_row_1_winner(self) -> None:
        """O wins along the middle row."""
        board = Board()
        self._fill_line(board, (3, 4, 5), "O")
        assert board.get_winner() == "O"

    def test_row_2_winner(self) -> None:
        """X wins along the bottom row."""
        board = Board()
        self._fill_line(board, (6, 7, 8), "X")
        assert board.get_winner() == "X"

    def test_col_0_winner(self) -> None:
        """O wins down the left column."""
        board = Board()
        self._fill_line(board, (0, 3, 6), "O")
        assert board.get_winner() == "O"

    def test_col_1_winner(self) -> None:
        """X wins down the centre column."""
        board = Board()
        self._fill_line(board, (1, 4, 7), "X")
        assert board.get_winner() == "X"

    def test_col_2_winner(self) -> None:
        """O wins down the right column."""
        board = Board()
        self._fill_line(board, (2, 5, 8), "O")
        assert board.get_winner() == "O"

    def test_diagonal_main_winner(self) -> None:
        """X wins along the main diagonal (0-4-8)."""
        board = Board()
        self._fill_line(board, (0, 4, 8), "X")
        assert board.get_winner() == "X"

    def test_diagonal_anti_winner(self) -> None:
        """O wins along the anti-diagonal (2-4-6)."""
        board = Board()
        self._fill_line(board, (2, 4, 6), "O")
        assert board.get_winner() == "O"


class TestBoardIsFull:
    """is_full should return True only when all cells are filled."""

    def test_not_full_with_one_empty(self) -> None:
        """Board with one empty cell is not full."""
        board = Board()
        for index in range(8):
            board.place_marker(index, "X" if index % 2 == 0 else "O")
        assert board.is_full() is False

    def test_full_when_all_cells_filled(self) -> None:
        """Board with all cells filled reports full."""
        board = Board()
        for index in range(9):
            board.cells[index] = "X"
        assert board.is_full() is True


# ===========================================================================
# TicTacToeGame tests
# ===========================================================================


class TestGameInitialState:
    """Newly created game should have sane defaults."""

    def test_initial_player_is_x(self) -> None:
        """X goes first."""
        game = TicTacToeGame()
        assert game.current_player == "X"

    def test_initial_state_in_progress(self) -> None:
        """State is IN_PROGRESS at start."""
        game = TicTacToeGame()
        assert game.state is GameState.IN_PROGRESS

    def test_initial_move_count_zero(self) -> None:
        """No moves have been made yet."""
        game = TicTacToeGame()
        assert game.move_count == 0


class TestGamePlayerAlternation:
    """Players should alternate on every accepted move."""

    def test_second_move_is_o(self) -> None:
        """After X's first move, current player switches to O."""
        game = TicTacToeGame()
        game.make_move(0)
        assert game.current_player == "O"

    def test_third_move_is_x(self) -> None:
        """After X and O move, current player switches back to X."""
        game = TicTacToeGame()
        game.make_move(0)
        game.make_move(1)
        assert game.current_player == "X"


class TestGameMoveRejection:
    """Illegal moves should be rejected and return False."""

    def test_occupied_cell_rejected(self) -> None:
        """Moving to an already-occupied cell returns False."""
        game = TicTacToeGame()
        game.make_move(0)
        assert game.make_move(0) is False

    def test_player_unchanged_after_rejection(self) -> None:
        """Current player does not change after a rejected move."""
        game = TicTacToeGame()
        game.make_move(0)
        current = game.current_player
        game.make_move(0)
        assert game.current_player == current

    def test_move_after_win_rejected(self) -> None:
        """Once a winner is determined, further moves are rejected."""
        game = TicTacToeGame()
        # X wins: 0,1,2  O plays 3,4
        for cell in (0, 3, 1, 4, 2):
            game.make_move(cell)
        assert game.make_move(5) is False

    def test_move_after_draw_rejected(self) -> None:
        """Once a draw is reached, further moves are rejected."""
        game = TicTacToeGame()
        # Draw sequence — X:0,2,3,5,7  O:1,4,6,8 (verified: no winner)
        draw_order = [0, 1, 2, 4, 3, 6, 5, 8, 7]
        for cell in draw_order:
            game.make_move(cell)
        assert game.state is GameState.DRAW
        assert game.make_move(0) is False


class TestGameOutcomes:
    """Game should correctly identify X wins, O wins, draws, and 9th-move wins."""

    def test_x_wins(self) -> None:
        """X wins along the top row."""
        game = TicTacToeGame()
        for cell in (0, 3, 1, 4, 2):  # X:0,1,2  O:3,4
            game.make_move(cell)
        assert game.state is GameState.X_WINS

    def test_o_wins(self) -> None:
        """O wins along the middle row."""
        game = TicTacToeGame()
        for cell in (0, 3, 1, 4, 8, 5):  # X:0,1,8  O:3,4,5
            game.make_move(cell)
        assert game.state is GameState.O_WINS

    def test_draw(self) -> None:
        """A full board with no winner is a draw."""
        game = TicTacToeGame()
        # X:0,2,3,5,7  O:1,4,6,8 — verified no winning line for either player
        draw_order = [0, 1, 2, 4, 3, 6, 5, 8, 7]
        for cell in draw_order:
            game.make_move(cell)
        assert game.state is GameState.DRAW

    def test_win_on_ninth_move_is_win_not_draw(self) -> None:
        """A win on the very last cell is recorded as X_WINS, not DRAW.

        Sequence: X:0,8,6,2,4  O:1,3,5,7
        X wins on the anti-diagonal (2,4,6) on the 9th total move.
        Neither player wins on any earlier move (verified by hand).
        """
        game = TicTacToeGame()
        seq = [0, 1, 8, 3, 6, 5, 2, 7, 4]
        for cell in seq:
            game.make_move(cell)
        assert game.state is GameState.X_WINS
        assert game.move_count == 9


class TestGameReset:
    """reset() should restore the game to its initial state."""

    def test_reset_after_win(self) -> None:
        """After resetting a completed game, state is IN_PROGRESS."""
        game = TicTacToeGame()
        for cell in (0, 3, 1, 4, 2):
            game.make_move(cell)
        game.reset()
        assert game.state is GameState.IN_PROGRESS

    def test_reset_clears_move_count(self) -> None:
        """move_count is zero after reset."""
        game = TicTacToeGame()
        game.make_move(0)
        game.make_move(1)
        game.reset()
        assert game.move_count == 0

    def test_reset_sets_player_to_x(self) -> None:
        """current_player is X after reset, regardless of whose turn it was."""
        game = TicTacToeGame()
        game.make_move(0)  # now O's turn
        game.reset()
        assert game.current_player == "X"


class TestGameLabels:
    """get_current_player_label should return correctly formatted strings."""

    def test_label_for_x(self) -> None:
        """Returns 'Player X's turn' when X is current player."""
        game = TicTacToeGame()
        assert game.get_current_player_label() == "Player X's turn"

    def test_label_for_o(self) -> None:
        """Returns 'Player O's turn' when O is current player."""
        game = TicTacToeGame()
        game.make_move(0)
        assert game.get_current_player_label() == "Player O's turn"
