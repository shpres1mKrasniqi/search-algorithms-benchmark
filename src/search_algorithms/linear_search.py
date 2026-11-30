def linear_search(items, target, verbose=False):
    """Search items from left to right and return (index, comparisons).

    The input may be unsorted. The index is -1 when target is not found.
    """
    comparisons = 0

    for index, value in enumerate(items):
        comparisons += 1

        if value == target:
            if verbose:
                print(f"Step {comparisons}: items[{index}]={value!r} "
                      f"== target {target!r} -> found")
            return index, comparisons

        if verbose:
            print(f"Step {comparisons}: items[{index}]={value!r} "
                  f"!= target {target!r} -> next")

    if verbose:
        print(f"Not found after {comparisons} comparisons")
    return -1, comparisons
