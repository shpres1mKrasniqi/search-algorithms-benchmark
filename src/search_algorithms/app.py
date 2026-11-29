"""Interactive Streamlit visualization for linear and binary search."""

import time
import subprocess
import sys
from pathlib import Path

import streamlit as st

from search_algorithms.benchmark import measure_live
from search_algorithms.prepare_data import load_entities
from search_algorithms.search_visualization import (
    binary_search_steps,
    linear_search_steps,
)


def render_linear(items, states, step_index):
    state = states[step_index]
    cards = []

    for index, value in enumerate(items):
        style = "background:#1f2937;color:white;"
        if index == state["index"]:
            style = (
                "background:linear-gradient(135deg,#f97316,#fb7185);"
                "color:white;transform:scale(1.08);box-shadow:0 0 24px rgba(251,113,133,.65);"
            )
        if state["found"] and index == state["result_index"]:
            style = (
                "background:linear-gradient(135deg,#22c55e,#10b981);"
                "color:white;transform:scale(1.12);box-shadow:0 0 28px rgba(34,197,94,.72);"
            )
        cards.append(
            f'<div style="display:inline-block;width:72px;margin:5px;padding:14px '
            f'4px;text-align:center;border-radius:12px;border:1px solid rgba(255,255,255,.10);'
            f'font-weight:900;box-shadow:0 8px 20px rgba(0,0,0,.20);{style}">'
            f"{value}</div>"
        )

    st.markdown("".join(cards), unsafe_allow_html=True)
    st.write(
        f"**Step {state['step']}:** comparing index {state['index']} "
        f"`{state['value']}` with target `{state['target']}`"
    )


def render_binary(items, states, step_index):
    state = states[step_index]
    cards = []

    for index, value in enumerate(items):
        style = "background:#1f2937;color:white;"
        if state["low"] is not None and state["high"] is not None:
            if state["low"] <= index <= state["high"]:
                style = "background:#312e81;color:white;border:1px solid #818cf8;"
        if state["mid"] == index:
            style = (
                "background:linear-gradient(135deg,#06b6d4,#3b82f6);"
                "color:white;transform:scale(1.12);box-shadow:0 0 26px rgba(34,211,238,.72);"
            )
        if state["found"] and index == state["result_index"]:
            style = (
                "background:linear-gradient(135deg,#22c55e,#10b981);"
                "color:white;transform:scale(1.14);box-shadow:0 0 30px rgba(34,197,94,.75);"
            )
        cards.append(
            f'<div style="display:inline-block;width:72px;margin:5px;padding:14px '
            f'4px;text-align:center;border-radius:12px;border:1px solid rgba(255,255,255,.10);'
            f'font-weight:900;box-shadow:0 8px 20px rgba(0,0,0,.20);{style}">'
            f"{value}</div>"
        )

    st.markdown("".join(cards), unsafe_allow_html=True)
    if state["direction"] == "not_found":
        st.error("Target not found")
    elif state["found"]:
        st.success(
            f"Found target at index {state['result_index']} "
            f"after {state['comparisons']} comparisons"
        )
    else:
        st.info(
            f"Step {state['step']}: mid={state['mid']}, "
            f"value={state['value']}; search {state['direction']}"
        )


def main():
    st.set_page_config(page_title="Search Visualizer", page_icon="?", layout="wide")
    st.markdown(
        """
        <style>
        .stApp {
            background: radial-gradient(circle at top, #172554 0%, #090b18 58%, #05050a 100%);
            color: #e8edf7;
        }
        [data-testid="stHeader"] {
            background: transparent;
        }
        [data-testid="stToolbar"] {
            right: 1rem;
        }
        h1, h2, h3, p, label, span {
            color: #f8fafc !important;
        }
        .hero {
            border: 1px solid rgba(125, 211, 252, 0.25);
            background: linear-gradient(135deg, rgba(59,130,246,.18), rgba(168,85,247,.12));
            border-radius: 22px;
            padding: 22px 28px;
            margin-bottom: 18px;
            box-shadow: 0 18px 50px rgba(0,0,0,.28);
        }
        .hero h1 {
            margin: 0;
            font-size: 3rem;
            background: linear-gradient(90deg,#67e8f9,#a78bfa,#fb7185);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .hero p {
            margin: 8px 0 0;
            color: #cbd5e1 !important;
            font-size: 1.05rem;
        }
        [data-testid="stRadio"] > div {
            background: rgba(15,23,42,.72);
            border: 1px solid rgba(148,163,184,.16);
            border-radius: 14px;
            padding: 10px 12px;
        }
        [data-testid="stButton"] button {
            width: 100%;
            border-radius: 14px;
            border: 0;
            background: linear-gradient(90deg,#06b6d4,#8b5cf6);
            color: white;
            font-weight: 800;
            padding: 12px 18px;
            box-shadow: 0 10px 30px rgba(139,92,246,.28);
        }
        [data-testid="stMetric"] {
            background: rgba(15,23,42,.78);
            border: 1px solid rgba(148,163,184,.16);
            border-radius: 16px;
            padding: 14px;
        }
        [data-testid="stMetric"] [data-testid="stMetricLabel"],
        [data-testid="stMetric"] [data-testid="stMetricLabel"] p,
        [data-testid="stMetric"] [data-testid="stMetricValue"],
        [data-testid="stMetric"] [data-testid="stMetricDelta"] {
            color: #f8fafc !important;
        }
        [data-testid="stMetric"] [data-testid="stMetricDelta"] {
            background: rgba(59,130,246,.16);
            border-radius: 999px;
            padding: 5px 9px;
        }
        .winner {
            background: linear-gradient(135deg,rgba(16,185,129,.22),rgba(6,182,212,.12));
            border: 2px solid #34d399;
            border-radius: 22px;
            padding: 18px 22px;
            margin: 14px 0;
            box-shadow: 0 0 40px rgba(52,211,153,.16);
        }
        .winner h2 {
            color: #86efac !important;
            margin: 0 0 8px;
        }
        .winner p {
            color: #d1fae5 !important;
            margin: 4px 0;
        }
        .winner-card {
            font-size: 1.7rem;
            font-weight: 900;
            color: #facc15 !important;
        }
        </style>
        <div class="hero">
            <h1>Search Battle Arena</h1>
            <p>Watch linear and binary search race through the same data.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        dataset = st.radio("Dataset", ["Synthetic", "Entities"])
    with col2:
        algorithm = st.radio("Algorithm", ["Both", "Linear", "Binary"])
    with col3:
        delay = st.slider("Animation delay (seconds)", 0.05, 1.0, 0.25, 0.05)

    if dataset == "Synthetic":
        size = st.select_slider(
            "List size",
            options=[8, 16, 32, 64, 128],
            value=16,
        )
        items = list(range(size))
    else:
        try:
            entities = load_entities()
            size = st.select_slider(
                "Entity count",
                options=[500, 1000, 2000],
                value=500,
            )
            items = sorted(entities[:size])
        except (FileNotFoundError, ValueError):
            st.warning("Entity CSV unavailable; using a small synthetic fallback.")
            items = list(range(16))

    if not items:
        st.stop()

    items = sorted(items) if algorithm in ("Both", "Binary") else items
    target_found = st.checkbox("Use a target in the list", value=True)

    if target_found:
        target = st.select_slider(
            "Target",
            options=items,
            value=items[len(items) // 2],
        )
    else:
        target = items[-1] + "~" if isinstance(items[-1], str) else items[-1] + 1
        st.write(f"Absent target: `{target}`")

    placeholder = st.empty()
    if st.button("Run search", type="primary"):
        if algorithm == "Both":
            linear_states = linear_search_steps(items, target)
            binary_states = binary_search_steps(items, target)
            max_steps = max(len(linear_states), len(binary_states))

            for step_index in range(max_steps):
                left, right = placeholder.columns(2, gap="large")
                with left:
                    st.subheader("Linear search")
                    linear_index = min(step_index, len(linear_states) - 1)
                    render_linear(items, linear_states, linear_index)
                    st.progress(min(step_index + 1, len(linear_states)) / len(linear_states))
                with right:
                    st.subheader("Binary search")
                    binary_index = min(step_index, len(binary_states) - 1)
                    render_binary(items, binary_states, binary_index)
                    st.progress(min(step_index + 1, len(binary_states)) / len(binary_states))
                time.sleep(delay)

            linear_final = linear_states[-1]
            binary_final = binary_states[-1]
            winner = "Binary" if binary_final["comparisons"] < linear_final["comparisons"] else "Linear"
            if winner == "Binary":
                saved = linear_final["comparisons"] - binary_final["comparisons"]
                st.balloons()
                st.markdown(
                    f"""
                    <div class="winner">
                        <h2>Binary search wins!</h2>
                        <p><span class="winner-card">{binary_final['comparisons']}</span>
                        comparisons vs <strong>{linear_final['comparisons']}</strong>.</p>
                        <p>Binary search saves <strong>{saved}</strong> comparisons by
                        halving the remaining search space after each step.</p>
                        <p><strong>Why it is faster:</strong> linear search follows
                        <em>O(n)</em> work, while binary search follows
                        <em>O(log n)</em> work. It is much more efficient because
                        every comparison removes about half of the remaining choices.</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                st.success(
                    f"{winner} search is the winner for this target "
                    f"({linear_final['comparisons']} vs "
                    f"{binary_final['comparisons']} comparisons)."
                )

            st.markdown("### Live CPU benchmark")
            st.caption(
                "Median of five repeated runs; comparisons are measured separately."
            )
            live = measure_live(items, target, repeats=5)
            linear_live = live["linear"]
            binary_live = live["binary"]
            linear_ms = linear_live["time_ms"]
            binary_ms = binary_live["time_ms"]

            stats_left, stats_middle, stats_right = st.columns(3)
            with stats_left:
                st.metric(
                    "Linear median",
                    f"{linear_ms:.5f} ms",
                    f"{linear_live['comparisons']} comparisons",
                )
            with stats_middle:
                st.metric(
                    "Binary median",
                    f"{binary_ms:.5f} ms",
                    f"{binary_live['comparisons']} comparisons",
                )
            with stats_right:
                speedup = linear_ms / binary_ms if binary_ms > 0 else float("inf")
                if speedup == float("inf"):
                    st.metric("Measured speedup", "too fast to divide")
                else:
                    st.metric("Measured speedup", f"{speedup:.1f}x")

            st.info(
                f"These results used {len(items):,} elements and "
                f"{linear_live['loops']:,} linear repetitions / "
                f"{binary_live['loops']:,} binary repetitions, "
                f"with the median of {live['linear']['repeats']} runs."
            )
        else:
            states = (
                linear_search_steps(items, target)
                if algorithm == "Linear"
                else binary_search_steps(items, target)
            )
            for step_index in range(len(states)):
                with placeholder.container():
                    if algorithm == "Linear":
                        render_linear(items, states, step_index)
                    else:
                        render_binary(items, states, step_index)
                time.sleep(delay)


def run_app():
    """Launch this module through the Streamlit server."""
    app_path = Path(__file__).resolve()
    subprocess.run(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(app_path),
            "--server.headless=true",
            "--browser.gatherUsageStats=false",
        ],
        check=True,
    )


if __name__ == "__main__":
    main()
