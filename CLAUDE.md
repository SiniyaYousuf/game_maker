# CLAUDE.md — game_maker project instructions

## Project Overview
2-player Tic Tac Toe built with Python + tkinter. Separates pure game logic from GUI for
testability. No external runtime dependencies beyond the Python standard library.

---

## Architecture

```
game_maker/
├── tic_tac_toe/
│   ├── __init__.py       # Package exports: Board, GameState, TicTacToeGame, TicTacToeGUI
│   ├── game.py           # Pure logic — no tkinter imports
│   └── gui.py            # All tkinter code, imports from game.py only
├── tests/
│   ├── __init__.py
│   └── test_game.py      # 42 pytest tests — game.py only, no GUI
└── main.py               # Entry point
```

### Key classes
| Class | File | Responsibility |
|---|---|---|
| `GameState` | `game.py` | Enum: `IN_PROGRESS`, `X_WINS`, `O_WINS`, `DRAW` |
| `Board` | `game.py` | 9-cell flat list, win detection, marker placement |
| `TicTacToeGame` | `game.py` | Turn management, move validation, state transitions |
| `TicTacToeGUI` | `gui.py` | tkinter window, buttons, status label, dialogs |

---

## Code Standards
- Type hints on **all** functions
- Docstrings on every class and function (PEP 257)
- Follow PEP 8
- Tests with pytest — run `python -m pytest tests/ -v`

---

## Critical Implementation Details
| Rule | Reason |
|---|---|
| Guard `cells[a] is not None` in `Board.get_winner()` | Prevents `None == None` false positive on empty board |
| Check `get_winner()` BEFORE `is_full()` in `_update_state()` | A win on the 9th move fills the board AND wins — must not record as draw |
| Disable button immediately on click in GUI | Prevents double-click on same cell |
| Disable ALL buttons before `messagebox.showinfo()` | No clicks accepted while dialog is open |

---

## Running the Project
```bash
# Play the game
python main.py

# Run tests
python -m pytest tests/ -v
```

---

## Git Workflow
- **Branch**: `main`
- **Remote**: `https://github.com/<user>/game_maker`
- Commit whenever changes are made; always push to `main`
- Commit message format: imperative, present tense (e.g. "Add score tracking")

---

## Memory / Persistence
- Claude project memory lives in:
  `C:\Users\Siniya\.claude\projects\C--Users-Siniya-Desktop-Individual-projects-game-maker\memory\MEMORY.md`
- Update `MEMORY.md` after any architectural change, new pattern, or resolved bug

---

## Skills available in Claude Code
| Skill | Trigger |
|---|---|
| `/commit` | Create a git commit with a well-formatted message |
| `/simplify` | Review changed code for quality and fix issues |
| `/claude-developer-platform` | When code imports `anthropic` or uses Claude API |
| `/frontend-design` | Build web components or pages |
| `/keybindings-help` | Customise Claude Code keyboard shortcuts |

---

## Planning & Memory Guidelines
- Use **plan mode** (`EnterPlanMode`) before any non-trivial multi-file change
- Save plans and architectural decisions to `memory/MEMORY.md`
- Use topic files (e.g. `memory/debugging.md`) for detailed notes, link from `MEMORY.md`
- Do **not** duplicate info already in this file into memory
