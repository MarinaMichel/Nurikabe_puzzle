# import streamlit as st

# st.title("AI Nurikabe Solver")

# st.subheader("Puzzle Configuration")

# rows = st.number_input(
#     "Number of Rows",
#     min_value=2,
#     max_value=20,
#     value=5
# )

# cols = st.number_input(
#     "Number of Columns",
#     min_value=2,
#     max_value=20,
#     value=5
# )

# algorithm = st.selectbox(
#     "Choose Algorithm",
#     ["Backtracking", "Genetic Algorithm", "Memetic Algorithm"]
# )

# if st.button("Solve Puzzle"):
#     st.write("Selected Algorithm:", algorithm)
#     st.write("Grid Size:", rows, "x", cols)
"""
Nurikabe Solver - Streamlit GUI
================================
Run:  streamlit run app.py
Keep this file next to grid.py and backtracking.py.
"""

import copy

import streamlit as st

from grid import create_grid, place_clues, water
from backtracking import solve_puzzle
from genetic_algorithm import genetic_algorithm
from memetic_algorithm import memetic_algorithm


MIN_SIZE = 2
MAX_SIZE = 9
DEFAULT_SIZE = 4

st.set_page_config(page_title="Nurikabe", page_icon="◼", layout="wide")


# ==========================================
# Static styling  (60% stone / 30% ink / 10% warm grey)
# ==========================================
STATIC_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@800&family=Jost:wght@400;500;600&display=swap');

:root {
    --bg:    #E6E4E0;   /* 60% - page */
    --card:  #F5F4F2;   /* 60% - surfaces */
    --ink:   #111111;   /* 30% - text, buttons, classic water */
    --line:  #C9C6C0;   /* 10% - borders */
    --muted: #8A8782;
}

.stApp { background: var(--bg); font-family: 'Jost', sans-serif; }
footer, #MainMenu, [data-testid="stToolbar"], [data-testid="stDecoration"] { display: none; }
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 3rem; max-width: 1000px; }

/* ---------- Title ---------- */
.brand {
    font-family: 'Syne', sans-serif;
    font-weight: 800;
    font-size: clamp(1.3rem, 7.2vw, 4.4rem);
    line-height: 1.05;
    letter-spacing: .02em;
    white-space: nowrap;
    text-align: center;
    color: var(--ink);
    margin: 0 0 2.2rem;
}

/* ---------- Labels / number inputs ---------- */
.stApp label p { color: var(--ink); font-weight: 500; font-size: .95rem; }
.st-key-controls { max-width: 340px; margin: 0 auto 1.6rem; }
.st-key-controls [data-baseweb="input"],
.st-key-controls [data-baseweb="base-input"] { background: var(--card); border-radius: 6px; }
.st-key-controls [data-baseweb="input"] { border: 1.5px solid var(--line); }
.st-key-controls [data-baseweb="input"]:focus-within { border-color: var(--ink); }
.st-key-controls input { color: var(--ink) !important; font-weight: 600; -webkit-text-fill-color: var(--ink); }
.st-key-controls button { background: var(--bg); color: var(--ink); }

/* ---------- Buttons ---------- */
.st-key-actions { width: 100%; max-width: 420px; margin: 1.4rem auto 0; }
.stButton > button {
    width: 100%;
    height: 3rem;
    border-radius: 4px;
    font-family: 'Jost', sans-serif;
    font-weight: 600;
    font-size: 1rem;
    letter-spacing: .04em;
    transition: background .15s ease, color .15s ease, border-color .15s ease;
}
.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"] {
    background: var(--ink); color: var(--card); border: 1.5px solid var(--ink);
}
.stButton > button[kind="primary"] *,
.stButton > button[data-testid="stBaseButton-primary"] * { color: var(--card) !important; }
.stButton > button[kind="primary"]:hover { background: #2B2A28; }
.stButton > button[kind="secondary"],
.stButton > button[data-testid="stBaseButton-secondary"] {
    background: transparent; color: var(--ink); border: 1.5px solid var(--ink);
}
.stButton > button[kind="secondary"] *,
.stButton > button[data-testid="stBaseButton-secondary"] * { color: var(--ink) !important; }
.stButton > button[kind="secondary"]:hover { background: var(--ink); }
.stButton > button[kind="secondary"]:hover * { color: var(--card) !important; }

/* ---------- Editable board (sizes are injected per grid size) ---------- */
.st-key-board {
    margin: 0 auto;
    box-sizing: border-box;
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 6px;
    padding: 18px;
}
.st-key-board [data-testid="stVerticalBlock"] { gap: 8px; }
.st-key-board [data-testid="stHorizontalBlock"] { gap: 8px; flex-wrap: nowrap; }
.st-key-board [data-testid="InputInstructions"] { display: none; }
.st-key-board input::placeholder { color: transparent; }

/* ---------- Result card ---------- */
.sol-wrap {
    max-width: 100%;
    margin: 2rem auto 0;
    box-sizing: border-box;
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 6px;
    padding: 18px;
}
.sol-num { font-family: 'Jost', sans-serif; font-weight: 600; }

/* classic view */
.classic {
    display: grid;
    gap: 4px;
    background: var(--ink);
    border: 4px solid var(--ink);
}
.c-cell {
    aspect-ratio: 1 / 1;
    display: flex; align-items: center; justify-content: center;
    color: var(--ink);
}
.c-cell.water { background: var(--ink); }
.c-cell.land  { background: var(--card); }

/* sea & island view */
.sea {
    position: relative;
    overflow: hidden;
    border-radius: 4px;
    padding: 4%;
    background:
        radial-gradient(circle at 25% 15%, #5C98AD 0%, #35748F 45%, #1F516C 100%);
}
.sea::before, .sea::after {
    content: "";
    position: absolute;
    inset: -10%;
    pointer-events: none;
}
.sea::before {
    background:
        repeating-radial-gradient(circle at 20% 30%, rgba(255,255,255,.10) 0 2px, transparent 2px 28px);
    animation: ripple-a 9s ease-in-out infinite alternate;
}
.sea::after {
    background:
        repeating-radial-gradient(circle at 80% 70%, rgba(255,255,255,.08) 0 2px, transparent 2px 36px);
    animation: ripple-b 11s ease-in-out infinite alternate;
}
@keyframes ripple-a { from { transform: translate(-3%, -2%) scale(1.00); } to { transform: translate(3%, 2%) scale(1.06); } }
@keyframes ripple-b { from { transform: translate(3%, 2%) scale(1.05); } to { transform: translate(-3%, -2%) scale(1.00); } }
@media (prefers-reduced-motion: reduce) { .sea::before, .sea::after { animation: none; } }

.land-layer {
    position: relative;
    z-index: 1;
    display: grid;
    gap: 0;
    filter: drop-shadow(0 4px 5px rgba(0,0,0,.38));
}
.water-cell { aspect-ratio: 1 / 1; }
.beach {
    aspect-ratio: 1 / 1;
    background: #E8D5A3;
    display: flex;
}
.grass {
    flex: 1;
    display: flex; align-items: center; justify-content: center;
    background: linear-gradient(160deg, #78A862 0%, #4F8046 100%);
    color: #FFFFFF;
    text-shadow: 0 1px 3px rgba(0,0,0,.45);
}
</style>
"""


def dynamic_css(cols: int) -> str:
    cell = f"min(72px, calc((100vw - 6rem) / {cols}))"
    board_w = f"calc({cell} * {cols} + {8 * (cols - 1) + 38}px)"

    return f"""
<style>
.st-key-board {{ width: fit-content; max-width: 100%; }}

.st-key-board [data-testid="stColumn"],
.st-key-board div[data-testid="column"] {{
    flex: 0 0 {cell} !important;
    width: {cell} !important;
    min-width: 0 !important;
}}
.st-key-board [data-testid="stTextInput"],
.st-key-board [data-testid="stTextInput"] > div,
.st-key-board [data-testid="stTextInputRootElement"],
.st-key-board [data-baseweb="input"],
.st-key-board [data-baseweb="base-input"] {{
    width: {cell} !important;
    min-width: 0 !important;
}}
.st-key-board [data-testid="stTextInputRootElement"],
.st-key-board [data-baseweb="input"] {{
    height: {cell} !important;
    aspect-ratio: 1 / 1;
    box-sizing: border-box;
    border: 1.5px solid #C9C6C0 !important;
    border-radius: 4px !important;
    background: #FFFFFF !important;
    box-shadow: none !important;
}}
.st-key-board [data-baseweb="base-input"] {{
    height: 100% !important;
    background: #FFFFFF !important;
    border-radius: 4px !important;
}}
.st-key-board [data-testid="stTextInputRootElement"]:focus-within,
.st-key-board [data-baseweb="input"]:focus-within {{
    border-color: #111111 !important;
    box-shadow: 0 0 0 3px rgba(17,17,17,.12) !important;
}}
.st-key-board input {{
    text-align: center;
    font-family: 'Jost', sans-serif;
    font-weight: 600;
    font-size: calc({cell} * .4);
    padding: 0 !important;
    height: 100% !important;
    color: #111111 !important;
    -webkit-text-fill-color: #111111;
}}

.sol-wrap {{ width: {board_w}; }}
.sol-num {{ font-size: calc({cell} * .4); }}
</style>
"""


# ==========================================
# State helpers
# ==========================================
def cell_key(r: int, c: int) -> str:
    return f"cell_{r}_{c}"


def read_clues(rows: int, cols: int):
    """Read the numbers typed in the squares -> (clues dict, error list)."""
    clues, errors = {}, []

    for r in range(rows):
        for c in range(cols):
            text = str(st.session_state.get(cell_key(r, c), "")).strip()

            if not text:
                continue

            if not text.isdigit() or int(text) <= 0:
                errors.append("Clues must be positive numbers.")
                continue

            clues[(r, c)] = int(text)

    return clues, errors


def signature(rows, cols, clues):
    return (rows, cols, tuple(sorted(clues.items())))


def clear_callback() -> None:
    for key in [k for k in st.session_state if k.startswith("cell_")]:
        del st.session_state[key]
    st.session_state.pop("outcome", None)
    st.session_state["sea"] = False


def toggle_view_callback() -> None:
    st.session_state["sea"] = not st.session_state.get("sea", False)


def solve_callback() -> None:
    rows = int(st.session_state["rows"])
    cols = int(st.session_state["cols"])
    clues, errors = read_clues(rows, cols)
    sig = signature(rows, cols, clues)
    total = rows * cols

    def fail(text):
        st.session_state["outcome"] = {"sig": sig, "status": "error", "text": text}

    if errors:
        return fail(errors[0])
    if not clues:
        return fail("Add at least one clue.")
    if any(v > total for v in clues.values()):
        return fail("A clue is larger than the grid.")
    if sum(clues.values()) >= total:
        return fail("The clues leave no room for water.")

    grid = create_grid(rows, cols)
    place_clues(grid, clues)

   algorithm = st.session_state.get("algorithm", "Backtracking")
    started = __import__("time").perf_counter()
    if algorithm == "Backtracking":
        solved, elapsed = solve_puzzle(grid, clues)
        details = {}
    elif algorithm == "Genetic Algorithm":
        solved, result_grid, details = genetic_algorithm(
            grid, clues, population_size=60, generations=250
        )
        elapsed = __import__("time").perf_counter() - started
        grid = result_grid
    else:
        solved, result_grid, details = memetic_algorithm(
            grid, clues, population_size=60, generations=250
        )
        elapsed = __import__("time").perf_counter() - started
        grid = result_grid


    st.session_state["outcome"] = {
        "sig": sig,
        "status": "solved" if solved else "none",
        "text": "No solution found. Try a different algorithm or increase its search limits.",
        "time": elapsed,
        "grid": copy.deepcopy(grid),
        "clues": dict(clues),
        "algorithm": algorithm,
        "details": details,
    }
    st.session_state["sea"] = False


# ==========================================
# Rendering the solution
# ==========================================
def classic_html(grid, clues) -> str:
    cols = len(grid[0])
    cells = []

    for r, row in enumerate(grid):
        for c, value in enumerate(row):
            if (r, c) in clues:
                cells.append(f'<div class="c-cell land"><span class="sol-num">{clues[(r, c)]}</span></div>')
            elif value == water:
                cells.append('<div class="c-cell water"></div>')
            else:
                cells.append('<div class="c-cell land"></div>')

    return (
        f'<div class="sol-wrap"><div class="classic" '
        f'style="grid-template-columns:repeat({cols},1fr)">{"".join(cells)}</div></div>'
    )


def sea_html(grid, clues) -> str:
    rows, cols = len(grid), len(grid[0])

    def is_land(r, c):
        return 0 <= r < rows and 0 <= c < cols and grid[r][c] != water

    big = "42%"
    small = "34%"
    gap = "13%"

    def radii(radius, up, down, left, right):
        tl = radius if not (up or left) else "0"
        tr = radius if not (up or right) else "0"
        br = radius if not (down or right) else "0"
        bl = radius if not (down or left) else "0"
        return f"{tl} {tr} {br} {bl}"

    cells = []

    for r in range(rows):
        for c in range(cols):
            if not is_land(r, c):
                cells.append('<div class="water-cell"></div>')
                continue

            up, down = is_land(r - 1, c), is_land(r + 1, c)
            left, right = is_land(r, c - 1), is_land(r, c + 1)

            margin = " ".join(
                "0" if neighbour else gap for neighbour in (up, right, down, left)
            )
            number = f'<span class="sol-num">{clues[(r, c)]}</span>' if (r, c) in clues else ""

            cells.append(
                f'<div class="beach" style="border-radius:{radii(big, up, down, left, right)}">'
                f'<div class="grass" style="margin:{margin};'
                f'border-radius:{radii(small, up, down, left, right)}">{number}</div></div>'
            )

    return (
        f'<div class="sol-wrap"><div class="sea"><div class="land-layer" '
        f'style="grid-template-columns:repeat({cols},1fr)">{"".join(cells)}</div></div></div>'
    )


# ==========================================
# Page
# ==========================================
st.markdown(STATIC_CSS, unsafe_allow_html=True)
st.markdown('<div class="brand">NURIKABE</div>', unsafe_allow_html=True)

with st.container(key="controls"):
    c1, c2, c3 = st.columns(3)
    rows = int(c1.number_input("Rows", MIN_SIZE, MAX_SIZE, DEFAULT_SIZE, step=1, key="rows"))
    cols = int(c2.number_input("Columns", MIN_SIZE, MAX_SIZE, DEFAULT_SIZE, step=1, key="cols"))
    c3.selectbox("Algorithm", ["Backtracking", "Genetic Algorithm", "Memetic Algorithm"], key="algorithm")

st.markdown(dynamic_css(cols), unsafe_allow_html=True)

# ----- editable board -----
with st.container(key="board"):
    for r in range(rows):
        row_cols = st.columns(cols, gap="small")
        for c in range(cols):
            row_cols[c].text_input(
                f"cell {r + 1},{c + 1}",
                key=cell_key(r, c),
                max_chars=2,
                label_visibility="collapsed",
                placeholder=" ",
            )

clues, _ = read_clues(rows, cols)
outcome = st.session_state.get("outcome")
current = outcome is not None and outcome["sig"] == signature(rows, cols, clues)
solved_now = current and outcome["status"] == "solved"
sea_mode = st.session_state.get("sea", False)
# ----- buttons -----
with st.container(key="actions"):
    button_cols = st.columns(3 if solved_now else 2)
    button_cols[0].button("Solve", type="primary", on_click=solve_callback, key="solve_btn")
    button_cols[1].button("Clear", on_click=clear_callback, key="clear_btn")
    if solved_now:
        button_cols[2].button(
            "Classic view" if sea_mode else "Sea view",
            on_click=toggle_view_callback,
            key="view_btn",
        )

# ----- result -----
if current:
    if solved_now:
        st.caption(f"Algorithm: {outcome.get('algorithm', 'Backtracking')} · Execution time: {outcome['time']:.6f}s")
        if outcome.get("details"):
            st.caption(f"Fitness: {outcome['details'].get('fitness')} · Generations: {outcome['details'].get('iterations')}")
        html = sea_html(outcome["grid"], outcome["clues"]) if sea_mode else classic_html(outcome["grid"], outcome["clues"])
        st.markdown(html, unsafe_allow_html=True)
    elif outcome["status"] == "error":
        st.error(outcome["text"])
    else:
        st.warning(outcome["text"])
