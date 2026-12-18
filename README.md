# difpy

**difpy** is a lightweight, zero-dependency Python GUI diff tool with a modern Dark Mode interface, inspired by Git Diff and Beyond Compare. It allows you to compare two files or pasted text snippets side-by-side, including custom line-range comparisons (`[A:B]` vs `[X:Y]`).

---

## Features

- **Dark Mode UI**: Clean VS Code / JetBrains-inspired dark theme easy on the eyes.
- **Zero External Dependencies**: Built purely with Python's standard library (`tkinter`, `difflib`, `os`).
- **Files & Raw Text**: Open files directly or paste text snippets into either pane.
- **Git Diff & Inline Highlighting**:
  - Red background (`-`) for deleted lines, green background (`+`) for added lines.
  - Character/word-level inline highlighting inside modified lines.
  - Automatic filler lines to keep both panes perfectly aligned.
- **Line-Range Selection (`[A:B]` vs `[X:Y]`)**:
  - Compare specific line ranges between Side A and Side B while preserving original line numbers in the gutter.
  - Highlight text in Edit Mode and click **Use Sel** to auto-fill the line range.
- **Synchronized Scrolling & Navigation**:
  - Scroll both panes and line gutters together seamlessly.
  - Jump between differences using **▲ Prev** / **▼ Next**.
- **Utilities**: Toggle **Ignore Space**, **⇄ Swap** sides, and copy text directly from diff view.

---

## Requirements

- Python 3.8 or higher
- Tkinter (included by default with Python on Windows/macOS; on some Linux distros install via `sudo apt install python3-tk`)

---

## Quick Start

1. Clone the repository or download `difpy.py`:

   ```bash
   git clone https://github.com/<your-username>/difpy.git
   cd difpy
   ```

2. Run the application:

   ```bash
   python difpy.py
   ```

---

## Usage

1. **Load Content**:
   - Click **Open File A** / **Open File B** to load files, or paste text directly into the left and right panels.
2. **Select Line Ranges (Optional)**:
   - Enter start/end line numbers in `Lines A [ start : end ]` and `Lines B [ start : end ]`.
   - Leave empty to compare the entire content.
   - Or highlight lines in either panel while in Edit Mode and click **Use Sel**.
3. **Compare**:
   - Click **▶ Compare (F5)** or press `F5` to view the side-by-side diff.
4. **Navigate & Edit**:
   - Use **▲ Prev** / **▼ Next** to jump between diff blocks.
   - Click **✎ Edit Mode (Esc)** or press `Esc` to return to editing.

---

## Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `F5` | Run comparison (Compare Diff) |
| `Esc` | Switch back to Edit Mode |

---

## License

GNU General Public License v3.0 (GPL-3.0)
