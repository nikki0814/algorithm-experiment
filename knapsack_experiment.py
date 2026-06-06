"""
0-1 Knapsack Problem - Algorithm Comparison Experiment
Four algorithms: Brute Force, Dynamic Programming, Greedy, Backtracking

Test sizes: [10..24] for BF/BT, [100,200,500,1000..10000+] for DP/Greedy
Capacities: [10000, 100000, 1000000]
"""

import random
import time
import matplotlib.pyplot as plt

# ==================== Configuration ====================
ENABLE_BRUTE_FORCE = True    # O(2^n), only n<=20
ENABLE_BACKTRACKING = True   # O(2^n) with pruning, only n<=24
ENABLE_DP = True             # O(n*C)
ENABLE_GREEDY = True         # O(n log n)

MAX_TIME_MS = 120000         # 120s timeout per algorithm run
DP_MAX_NC = 100_000_000     # DP max n*C iterations


# ==================== Algorithm 1: Brute Force ====================
def brute_force(n, weights, values, capacity):
    """Enumerate all 2^n subsets, find max value within capacity."""
    best_value = 0.0
    best_mask = 0
    for mask in range(1 << n):
        w_sum = 0
        v_sum = 0.0
        valid = True
        for i in range(n):
            if mask & (1 << i):
                w_sum += weights[i]
                if w_sum > capacity:
                    valid = False
                    break
                v_sum += values[i]
        if valid and v_sum > best_value:
            best_value = v_sum
            best_mask = mask
    items = [i for i in range(n) if best_mask & (1 << i)]
    return best_value, items


# ==================== Algorithm 2: Dynamic Programming ====================
def dynamic_programming(n, weights, values, capacity):
    """0-1 Knapsack DP: O(n*C) time, O(C) space."""
    dp = [0.0] * (capacity + 1)
    for i in range(n):
        wi = weights[i]
        vi = values[i]
        for w in range(capacity, wi - 1, -1):
            new_val = dp[w - wi] + vi
            if new_val > dp[w]:
                dp[w] = new_val
    # Find best value and its weight
    best_value = 0.0
    best_w = 0
    for w in range(capacity + 1):
        if dp[w] > best_value:
            best_value = dp[w]
            best_w = w
    # Backtrack to find selected items (reverse order)
    items = []
    w = best_w
    for i in range(n - 1, -1, -1):
        if w >= weights[i] and abs(dp[w] - dp[w - weights[i]] - values[i]) < 1e-6:
            items.append(i)
            w -= weights[i]
    return best_value, sorted(items)


# ==================== Algorithm 3: Greedy ====================
def greedy(n, weights, values, capacity):
    """Greedy by value/weight ratio. Not always optimal."""
    order = sorted(range(n), key=lambda i: values[i] / weights[i], reverse=True)
    total_w = 0
    total_v = 0.0
    items = []
    for i in order:
        if total_w + weights[i] <= capacity:
            total_w += weights[i]
            total_v += values[i]
            items.append(i)
    return total_v, sorted(items)


# ==================== Algorithm 4: Backtracking ====================
def backtracking(n, weights, values, capacity):
    """Backtracking with greedy upper bound pruning."""
    best = [0.0]
    best_set = [[]]
    # Sort by value/weight ratio for better pruning
    order = sorted(range(n), key=lambda i: values[i] / weights[i], reverse=True)
    sw = [weights[i] for i in order]
    sv = [values[i] for i in order]

    def bound(k, rem_w, cur_v):
        """Greedy relaxation upper bound."""
        ub = cur_v
        cap = rem_w
        i = k
        while i < n and cap > 0:
            if sw[i] <= cap:
                ub += sv[i]
                cap -= sw[i]
            else:
                ub += sv[i] * cap / sw[i]
                break
            i += 1
        return ub

    def dfs(k, rem_w, cur_v, cur_set):
        if k == n or rem_w <= 0:
            if cur_v > best[0]:
                best[0] = cur_v
                best_set[0] = cur_set[:]
            return
        if bound(k, rem_w, cur_v) <= best[0] + 1e-9:
            return
        # Include item k
        if sw[k] <= rem_w:
            cur_set.append(order[k])
            dfs(k + 1, rem_w - sw[k], cur_v + sv[k], cur_set)
            cur_set.pop()
        # Exclude item k
        dfs(k + 1, rem_w, cur_v, cur_set)

    dfs(0, capacity, 0.0, [])
    return best[0], sorted(best_set[0])


# ==================== Utility ====================
def run_algo(algo_func, n, weights, values, capacity):
    """Run algorithm with timing. Returns (value, items, time_ms) or None."""
    start = time.perf_counter()
    try:
        value, items = algo_func(n, weights, values, capacity)
    except (RecursionError, MemoryError):
        return None
    elapsed_ms = (time.perf_counter() - start) * 1000
    if elapsed_ms > MAX_TIME_MS:
        return None
    return value, items, elapsed_ms


def verify_solution(n, weights, values, capacity, items, algo_value):
    """Verify solution correctness."""
    tw = sum(weights[i] for i in items)
    tv = sum(values[i] for i in items)
    ok_w = tw <= capacity + 1e-9
    ok_v = abs(tv - algo_value) < 0.01
    return ok_w and ok_v, tw, tv


# ==================== Main Experiment ====================
def main():
    # Test sizes
    main_sizes = [1000, 2000, 3000, 4000, 5000, 6000, 7000, 8000, 9000, 10000,
                  20000, 40000, 80000, 160000, 320000]
    dp_extra = [100, 200, 500]  # Extra sizes for DP at large C
    small_sizes = [10, 12, 14, 16, 18, 20, 22, 24]
    capacities = [10000, 100000, 1000000]

    log_path = 'D:/PythonProject1/knapsack_results.txt'
    data_log_path = 'D:/PythonProject1/knapsack_test_data.txt'
    RECORD_SIZES = [1000]  # 记录这些规模的完整测试数据

    all_results = {}  # {C: {algo_name: [(n, value, n_items, time_ms)]}}

    # Clear data log file at start
    with open(data_log_path, 'w', encoding='utf-8') as df:
        df.write('=' * 80 + '\n')
        df.write('  0-1 Knapsack Problem - Test Data Record\n')
        df.write('=' * 80 + '\n\n')

    with open(log_path, 'w', encoding='utf-8') as log:
        log.write('=' * 80 + '\n')
        log.write('  0-1 Knapsack Problem - Algorithm Comparison Results\n')
        log.write('=' * 80 + '\n\n')

        for C in capacities:
            print(f"\n{'=' * 70}")
            print(f"  Capacity C = {C}")
            print(f"{'=' * 70}")
            log.write(f'\n{"=" * 70}\n')
            log.write(f'  Capacity C = {C}\n')
            log.write(f'{"=" * 70}\n\n')

            all_results[C] = {
                'Brute Force': [],
                'Backtracking': [],
                'Dynamic Programming': [],
                'Greedy': [],
            }

            # ---- Determine test sizes per algorithm ----
            bf_sizes = [s for s in small_sizes if s <= 20]
            bt_sizes = [s for s in small_sizes if s <= 24]
            dp_sizes = sorted(set(
                small_sizes + dp_extra +
                [s for s in main_sizes if s * C <= DP_MAX_NC]
            ))
            greedy_sizes = sorted(set(small_sizes + main_sizes))

            algo_tests = []
            if ENABLE_BRUTE_FORCE:
                algo_tests.append(('Brute Force', brute_force, bf_sizes))
            if ENABLE_BACKTRACKING:
                algo_tests.append(('Backtracking', backtracking, bt_sizes))
            if ENABLE_DP:
                algo_tests.append(('Dynamic Programming', dynamic_programming, dp_sizes))
            if ENABLE_GREEDY:
                algo_tests.append(('Greedy', greedy, greedy_sizes))

            for algo_name, algo_func, test_sizes in algo_tests:
                print(f"\n  [{algo_name}]")
                print(f"  {'n':>8} {'Value':>14} {'Items':>6} {'Weight':>10} {'Time(ms)':>14}")
                print(f"  {'-' * 60}")
                log.write(f'  [{algo_name}]\n')
                log.write(f'  {"n":>8} {"Value":>14} {"Items":>6} {"Weight":>10} {"Time(ms)":>14}\n')
                log.write(f'  {"-" * 60}\n')

                for n in test_sizes:
                    # Generate data (same seed for same n and C)
                    seed = n * 137 + C % 997
                    random.seed(seed)
                    weights = [random.randint(1, 100) for _ in range(n)]
                    values = [round(random.uniform(100, 1000), 2) for _ in range(n)]

                    # Record test data for specific sizes
                    if n in RECORD_SIZES:
                        with open(data_log_path, 'a', encoding='utf-8') as df:
                            df.write(f'\n{"=" * 70}\n')
                            df.write(f'  Test Data: n = {n}, C = {C}, seed = {seed}\n')
                            df.write(f'{"=" * 70}\n')
                            df.write(f'  {"ItemID":>8}  {"Weight":>8}  {"Value":>10}\n')
                            df.write(f'  {"-" * 30}\n')
                            for i in range(n):
                                df.write(f'  {i:>8}  {weights[i]:>8}  {values[i]:>10.2f}\n')
                            df.write(f'  (Total {n} items recorded)\n')

                    result = run_algo(algo_func, n, weights, values, C)
                    if result:
                        value, items, time_ms = result
                        ok, tw, tv = verify_solution(n, weights, values, C, items, value)
                        all_results[C][algo_name].append((n, value, len(items), time_ms))

                        line = f"  {n:>8} {value:>14.2f} {len(items):>6} {tw:>10} {time_ms:>14.2f}"
                        print(line)
                        log.write(line + '\n')
                    else:
                        line = f"  {n:>8} {'SKIPPED':>14}"
                        print(line)
                        log.write(line + '\n')

                log.write('\n')

    # ==================== Generate Charts ====================
    print(f"\n\n{'=' * 70}")
    print("  Generating comparison charts...")
    print(f"{'=' * 70}")

    colors = {
        'Brute Force': 'red',
        'Backtracking': 'purple',
        'Dynamic Programming': 'blue',
        'Greedy': 'green',
    }
    markers = {
        'Brute Force': 'o',
        'Backtracking': 's',
        'Dynamic Programming': '^',
        'Greedy': 'D',
    }

    figs = []  # collect all figure objects
    for C in capacities:
        fig, ax = plt.subplots(figsize=(12, 7))
        figs.append(fig)
        for algo_name in ['Brute Force', 'Backtracking', 'Dynamic Programming', 'Greedy']:
            results = all_results[C][algo_name]
            if len(results) > 0:
                ns = [r[0] for r in results]
                times = [max(r[3], 0.01) for r in results]  # floor at 0.01ms
                ax.loglog(ns, times,
                         color=colors[algo_name],
                         marker=markers[algo_name],
                         linestyle='-', linewidth=2, markersize=7,
                         label=f'{algo_name}')

        ax.set_xlabel('Number of Items (n)', fontsize=13, fontweight='bold')
        ax.set_ylabel('Execution Time (ms)', fontsize=13, fontweight='bold')
        ax.set_title(f'0-1 Knapsack Algorithm Comparison (C = {C})', fontsize=15, fontweight='bold')
        ax.legend(fontsize=11, loc='upper left')
        ax.grid(True, which='both', ls='--', alpha=0.4)
        plt.tight_layout()
        chart_path = f'D:/PythonProject1/knapsack_C{C}.png'
        plt.savefig(chart_path, dpi=180, bbox_inches='tight')
        print(f"  Chart saved: {chart_path}")
        fig.show()  # display this figure immediately (non-blocking)

    print(f"\n  All 3 charts are now open. Close all figure windows to exit.")
    plt.show()  # keep all figure windows open until user closes them
    print(f"\n  All results saved to: {log_path}")
    print("  Done!")


if __name__ == "__main__":
    main()
