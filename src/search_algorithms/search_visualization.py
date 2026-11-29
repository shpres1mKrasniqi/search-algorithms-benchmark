"""Step-by-step search state for interactive visualizations."""


def linear_search_steps(items, target):
    """Return one state per comparison for linear search."""
    states = []
    comparisons = 0

    for index, value in enumerate(items):
        comparisons += 1
        found = value == target
        states.append({
            "step": comparisons,
            "index": index,
            "value": value,
            "target": target,
            "found": found,
            "comparisons": comparisons,
            "result_index": index if found else -1,
            "done": found or index == len(items) - 1,
        })
        if found:
            break

    if not states or states[-1]["found"]:
        return states

    states[-1]["result_index"] = -1
    return states


def binary_search_steps(items, target):
    """Return one state per comparison for binary search."""
    states = []
    low = 0
    high = len(items) - 1
    comparisons = 0

    while low <= high:
        mid = (low + high) // 2
        comparisons += 1
        value = items[mid]

        if value == target:
            states.append({
                "step": comparisons,
                "low": low,
                "high": high,
                "mid": mid,
                "value": value,
                "target": target,
                "found": True,
                "comparisons": comparisons,
                "result_index": mid,
                "direction": "found",
                "done": True,
            })
            break

        direction = "right" if value < target else "left"
        states.append({
            "step": comparisons,
            "low": low,
            "high": high,
            "mid": mid,
            "value": value,
            "target": target,
            "found": False,
            "comparisons": comparisons,
            "result_index": -1,
            "direction": direction,
            "done": low == high,
        })

        if direction == "right":
            low = mid + 1
        else:
            high = mid - 1

    if not states or not states[-1]["found"]:
        states.append({
            "step": comparisons,
            "low": low,
            "high": high,
            "mid": None,
            "value": None,
            "target": target,
            "found": False,
            "comparisons": comparisons,
            "result_index": -1,
            "direction": "not_found",
            "done": True,
        })
    return states
