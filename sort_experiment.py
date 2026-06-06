"""
排序算法复杂度实验
包含：冒泡排序、归并排序、快速排序
三个任务：
  ① 输入等价类理解（两次100个随机数对比）
  ② 增长率曲线图（多规模数据对比）
  ③ 递归子问题规模记录
"""

import random
import copy
import matplotlib.pyplot as plt
import math
import sys

sys.setrecursionlimit(10000)

# ===================== 计数规则说明 =====================
# 三个算法的比较操作计数规则完全一致：
#   每次发生两个元素之间的大小比较，计数器 +1
#   具体包括：
#     - 冒泡：arr[j] > arr[j+1]
#     - 归并：left[i] <= right[j]  （每次merge循环必比较一次）
#     - 快速：arr[j] < pivot       （每次partition循环必比较一次）
# 注意：元素交换/赋值操作不计数，只计比较操作


# ===================== 冒泡排序 =====================
def bubble_sort(arr):
    """
    冒泡排序
    比较操作：内层循环每次迭代比较 arr[j] 与 arr[j+1]
    返回：(排序后数组, 比较次数, 子问题规模列表)
    注：冒泡排序非递归，子问题规模列表为空
    """
    counter = [0]
    a = copy.deepcopy(arr)
    n = len(a)
    for i in range(n):
        for j in range(n - 1 - i):
            counter[0] += 1          # arr[j] > arr[j+1] 的比较
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
    return a, counter[0], []


# ===================== 归并排序 =====================
def merge_sort(arr):
    """
    归并排序
    比较操作：merge过程中每次循环比较 left[i] 与 right[j]
    返回：(排序后数组, 比较次数, 子问题规模列表)
    """
    counter = [0]
    subproblem_sizes = []   # 记录每次递归调用的子问题规模

    def merge(left, right):
        """合并两个有序数组"""
        result = []
        i = j = 0
        while i < len(left) and j < len(right):
            counter[0] += 1   # left[i] <= right[j] 的比较（无论结果如何都计一次）
            if left[i] <= right[j]:
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
        # 剩余元素直接追加，无需比较
        result.extend(left[i:])
        result.extend(right[j:])
        return result

    def sort(a):
        # 记录当前子问题规模
        subproblem_sizes.append(len(a))
        if len(a) <= 1:
            return a
        mid = len(a) // 2
        left = sort(a[:mid])
        right = sort(a[mid:])
        return merge(left, right)

    a = copy.deepcopy(arr)
    sorted_arr = sort(a)
    return sorted_arr, counter[0], subproblem_sizes


# ===================== 快速排序 =====================
def quick_sort(arr):
    """
    快速排序（Lomuto分区方案）
    比较操作：partition过程中每次循环比较 arr[j] 与 pivot
    返回：(排序后数组, 比较次数, 子问题规模列表)
    """
    counter = [0]
    subproblem_sizes = []   # 记录每次递归调用的子问题规模
    a = copy.deepcopy(arr)

    def partition(low, high):
        pivot = a[high]
        i = low - 1
        for j in range(low, high):
            counter[0] += 1   # arr[j] < pivot 的比较
            if a[j] < pivot:
                i += 1
                a[i], a[j] = a[j], a[i]
        a[i + 1], a[high] = a[high], a[i + 1]
        return i + 1

    def sort(low, high):
        if low < high:
            # 记录当前子问题规模
            subproblem_sizes.append(high - low + 1)
            pi = partition(low, high)
            sort(low, pi - 1)
            sort(pi + 1, high)

    sort(0, len(a) - 1)
    return a, counter[0], subproblem_sizes


# ===================== 验证排序正确性 =====================
def verify_correctness(arr):
    """验证三种排序结果是否一致"""
    r_bubble, _, _ = bubble_sort(arr)
    r_merge, _, _ = merge_sort(arr)
    r_quick, _, _ = quick_sort(arr)
    ok = (r_bubble == r_merge == r_quick)
    return ok, r_bubble


# ===================== 任务① =====================
def task1():
    """
    任务①：理解输入等价类
    生成两次100个随机数，对比三种算法的比较次数
    """
    print("=" * 62)
    print(" 任务①  输入等价类理解")
    print("=" * 62)

    # 创建数据记录文件（追加模式，task2也会写入）
    data_log_path = 'D:/PythonProject1/test_data_log.txt'
    with open(data_log_path, 'w', encoding='utf-8') as f:
        f.write('=' * 70 + '\n')
        f.write('  排序算法测试数据记录\n')
        f.write('=' * 70 + '\n\n')

    # 第一次：固定种子，确保可复现
    random.seed(42)
    data1 = [random.randint(1, 1000) for _ in range(100)]

    # 第二次：不同种子，不同数据
    random.seed(123)
    data2 = [random.randint(1, 1000) for _ in range(100)]

    # 保存两次数据到记录文件
    with open(data_log_path, 'a', encoding='utf-8') as f:
        f.write('【任务① 第1次数据】 种子=42, n=100\n')
        for i in range(0, 100, 10):
            f.write('  ' + str(data1[i:i+10])[1:-1] + '\n')
        f.write('\n')
        f.write('【任务① 第2次数据】 种子=123, n=100\n')
        for i in range(0, 100, 10):
            f.write('  ' + str(data2[i:i+10])[1:-1] + '\n')
        f.write('\n')

    print(f"\n  测试数据已保存至：{data_log_path}")
    print("\n  第一次数据（种子=42，前15个）：")
    print(" ", data1[:15], "...")

    print("\n  第二次数据（种子=123，前15个）：")
    print(" ", data2[:15], "...")

    # 验证排序正确性
    ok, _ = verify_correctness(data1)
    print(f"\n  排序正确性验证（对第一次数据）：{'PASS' if ok else 'FAIL'}")




    # 运行三种算法
    print("\n  ┌" + "─" * 58 + "┐")
    print("  │ {:^20} {:^16} {:^16} │".format("算法", "第1次比较次数", "第2次比较次数"))
    print("  ├" + "─" * 58 + "┤")

    _, b1, _ = bubble_sort(data1)
    _, b2, _ = bubble_sort(data2)
    print("  │ {:^20} {:^16} {:^16} │".format("冒泡排序", b1, b2))

    _, m1, _ = merge_sort(data1)
    _, m2, _ = merge_sort(data2)
    print("  │ {:^20} {:^16} {:^16} │".format("归并排序", m1, m2))

    _, q1, _ = quick_sort(data1)
    _, q2, _ = quick_sort(data2)
    print("  │ {:^20} {:^16} {:^16} │".format("快速排序", q1, q2))

    print("  └" + "─" * 58 + "┘")

    print("\n  分析：")
    print("    · 两次数据的比较次数数值不同，但属于同一数量级")
    print("    · 这说明：同一规模的不同输入属于同一「等价类」")
    print("    · 算法复杂度分析关注数量级，而非精确值")


# ===================== 任务② =====================
def task2():
    """
    任务②：增长率对比曲线图
    测试多个规模，记录比较次数，绘制对比曲线
    """
    print("\n" + "=" * 62)
    print(" 任务②  增长率对比曲线图")
    print("=" * 62)

    # 测试规模（100000 用递归快排可能栈溢出，分批测试）
    sizes = [10, 100, 500, 1000, 2000, 5000, 10000]

    bubble_counts = []
    merge_counts = []
    quick_counts = []

    # 创建数据记录文件
    data_log_path = 'D:/PythonProject1/test_data_log.txt'
    with open(data_log_path, 'w', encoding='utf-8') as f:
        f.write('=' * 70 + '\n')
        f.write('  排序算法测试数据记录\n')
        f.write('=' * 70 + '\n\n')

    print(f"\n  测试数据将保存至：{data_log_path}")
    print("\n  测试中各规模比较次数：\n")
    print("  {:>8} {:>14} {:>14} {:>14}".format(
        "规模n", "冒泡(O(n^2))", "归并(O(nlogn))", "快速(O(nlogn))"))
    print("  " + "-" * 58)

    for idx, n in enumerate(sizes):
        # 用不同种子（种子 = 0, 1, 2, ...），保证：
        # 1. 同一 n 下三种算法用同一份数据（公平对比）
        # 2. 不同 n 之间的数据相互独立（避免前缀重叠）
        random.seed(idx)
        data = [random.randint(1, 100000) for _ in range(n)]

        # 将本次数据追加写入记录文件
        with open(data_log_path, 'a', encoding='utf-8') as f:
            f.write(f'【规模 n = {n}】  (种子=0)\n')
            # 每行10个数，方便阅读
            for i in range(0, len(data), 10):
                f.write('  ' + str(data[i:i+10])[1:-1] + '\n')
            f.write('\n')

        _, b, _ = bubble_sort(data)
        _, m, _ = merge_sort(data)
        _, q, _ = quick_sort(data)

        bubble_counts.append(b)
        merge_counts.append(m)
        quick_counts.append(q)

        print("  {:>8} {:>14} {:>14} {:>14}".format(n, b, m, q))

    # ---------- 绘制曲线图 ----------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

    # 子图1：线性坐标（英文标签，避免中文字体缺失）
    ax1.plot(sizes, bubble_counts, 'ro-', label='Bubble Sort O(n^2)', linewidth=2.5, markersize=7)
    ax1.plot(sizes, merge_counts, 'bs-', label='Merge Sort O(n log n)', linewidth=2.5, markersize=7)
    ax1.plot(sizes, quick_counts, 'g^-', label='Quick Sort O(n log n)', linewidth=2.5, markersize=7)
    ax1.set_xlabel('Input Size (n)', fontsize=12, fontweight='bold')
    ax1.set_ylabel('# of Comparisons', fontsize=12, fontweight='bold')
    ax1.set_title('(a) Linear Scale', fontsize=14, fontweight='bold')
    ax1.legend(fontsize=10, loc='upper left')
    ax1.grid(True, alpha=0.3)

    # 子图2：双对数坐标（更能体现增长率差异）
    ax2.loglog(sizes, bubble_counts, 'ro-', label='Bubble Sort O(n^2)', linewidth=2.5, markersize=9, base=10)
    ax2.loglog(sizes, merge_counts, 'bs-', label='Merge Sort O(n log n)', linewidth=2.5, markersize=9, base=10)
    ax2.loglog(sizes, quick_counts, 'g^-', label='Quick Sort O(n log n)', linewidth=2.5, markersize=9, base=10)
    ax2.set_xlabel('Input Size (n) -- Log Scale', fontsize=12, fontweight='bold')
    ax2.set_ylabel('# of Comparisons -- Log Scale', fontsize=12, fontweight='bold')
    ax2.set_title('(b) Log-Log Scale (Growth Rate Comparison)', fontsize=14, fontweight='bold')
    ax2.legend(fontsize=10, loc='lower right')
    ax2.grid(True, which='both', ls='--', alpha=0.4)

    plt.tight_layout()
    save_path = 'D:/PythonProject1/sort_comparison.png'
    plt.savefig(save_path, dpi=180, bbox_inches='tight')
    print(f"\n  Image saved to: {save_path}")
    plt.show()

    # 理论值对比
    print("\n  理论比较次数参考：")
    print("  {:>8} {:>16} {:>16} {:>20}".format(
        "规模n", "冒泡~n²/2", "归并~n·log₂n", "快速~1.39·n·log₂n"))
    print("  " + "-" * 62)
    for n in sizes:
        tb = n * n // 2
        tm = int(n * math.log2(n)) if n > 1 else 0
        tq = int(1.39 * n * math.log2(n)) if n > 1 else 0
        print("  {:>8} {:>16} {:>16} {:>20}".format(n, tb, tm, tq))


# ===================== 任务③ =====================
def task3():
    """
    任务③：递归子问题规模记录
    输出归并排序和快速排序在各规模下的子问题规模
    """
    print("\n" + "=" * 62)
    print(" 任务③  递归子问题规模记录")
    print("=" * 62)

    test_sizes = [8, 16, 32]

    for n in test_sizes:
        print(f"\n  {'─'*58}")
        print(f"  测试规模 n = {n}")
        print(f"  {'─'*58}")

        random.seed(0)
        data = [random.randint(1, 100) for _ in range(n)]

        # ---------- 归并排序 ----------
        print(f"\n  ▸ 归并排序（n={n}）子问题规模（按递归调用顺序）：")
        _, _, merge_sub = merge_sort(data)
        # 按层级分组显示
        level = 0
        idx = 0
        while idx < len(merge_sub):
            level_size = 2 ** level if 2 ** level <= n else 0
            # 归并排序每层有 2^level 个子问题，每个大小约 n / 2^level
            count = min(2 ** level, len(merge_sub) - idx)
            batch = merge_sub[idx:idx + count]
            print(f"    层级{level:>2}（共{len(batch):>2}个）：{batch}")
            idx += count
            level += 1
            if idx >= len(merge_sub):
                break

        # ---------- 快速排序 ----------
        print(f"\n  ▸ 快速排序（n={n}）子问题规模（按递归调用顺序，前20个）：")
        _, _, quick_sub = quick_sort(data)
        display_count = min(20, len(quick_sub))
        print(f"    {quick_sub[:display_count]}"
              f"{' ...' if len(quick_sub) > 20 else ''}")
        print(f"    子问题总数：{len(quick_sub)}")
        print(f"    子问题规模之和：{sum(quick_sub)}")

        # 对比分析
        print(f"\n  分析（n={n}）：")
        print(f"    归并排序：每次均匀分裂为两半，递归树平衡，深度=log₂n≈{int(math.log2(n))}")
        print(f"    快速排序：分裂位置取决于pivot，随机数据下近似平衡")


# ===================== 主函数 =====================
def main():
    print("\n╔" + "═" * 58 + "╗")
    print("║{:^60}║".format("排序算法时间复杂度实验"))
    print("╚" + "═" * 58 + "╝")

    task1()
    task2()
    task3()

    print("\n╔" + "═" * 58 + "╗")
    print("║{:^60}║".format("所有任务完成！"))
    print("╚" + "═" * 58 + "╝\n")


if __name__ == "__main__":
    main()
