import random
import time
import numpy as np

# ------------------ 1. TimSort (Python usa TimSort en sorted()) ------------------
def timsort(arr):
    return sorted(arr)

# ------------------ 2. Comb Sort ------------------
def comb_sort(arr):
    n = len(arr)
    gap = n
    shrink = 1.3
    sorted_ = False
    while not sorted_:
        gap = int(gap / shrink)
        if gap <= 1:
            gap = 1
            sorted_ = True
        i = 0
        while i + gap < n:
            if arr[i] > arr[i + gap]:
                arr[i], arr[i + gap] = arr[i + gap], arr[i]
                sorted_ = False
            i += 1
    return arr

# ------------------ 3. Selection Sort ------------------
def selection_sort(arr):
    n = len(arr)
    for i in range(n):
        min_idx = i
        for j in range(i+1, n):
            if arr[j] < arr[min_idx]:
                min_idx = j
        arr[i], arr[min_idx] = arr[min_idx], arr[i]
    return arr

# ------------------ 4. Tree Sort ------------------
class Node:
    def __init__(self, key):
        self.left = None
        self.right = None
        self.val = key

def insert(root, key):
    if root is None:
        return Node(key)
    if key < root.val:
        root.left = insert(root.left, key)
    else:
        root.right = insert(root.right, key)
    return root

def inorder(root, res):
    if root:
        inorder(root.left, res)
        res.append(root.val)
        inorder(root.right, res)

def tree_sort(arr):
    if not arr:
        return []
    root = Node(arr[0])
    for i in range(1, len(arr)):
        insert(root, arr[i])
    res = []
    inorder(root, res)
    return res

# ------------------ 5. Pigeonhole Sort ------------------
def pigeonhole_sort(arr):
    min_val = min(arr)
    max_val = max(arr)
    size = max_val - min_val + 1
    holes = [0] * size
    for x in arr:
        holes[x - min_val] += 1
    i = 0
    for j in range(size):
        while holes[j] > 0:
            arr[i] = j + min_val
            i += 1
            holes[j] -= 1
    return arr

# ------------------ 6. Bucket Sort ------------------
def bucket_sort(arr):
    if len(arr) == 0:
        return arr

    # Normalizamos los datos para que estén en [0,1)
    max_val = max(arr)
    min_val = min(arr)
    norm = [(x - min_val) / (max_val - min_val + 1) for x in arr]

    # Crear buckets
    buckets = [[] for _ in range(len(arr))]

    for num in norm:
        index = min(len(arr) - 1, int(num * len(arr)))
        buckets[index].append(num)

    # Ordenar cada bucket
    for bucket in buckets:
        bucket.sort()

    # Reconstruir arreglo original desnormalizando
    sorted_arr = []
    for bucket in buckets:
        for num in bucket:
            original_val = int(num * (max_val - min_val + 1) + min_val)
            sorted_arr.append(original_val)

    return sorted_arr


# ------------------ 7. QuickSort ------------------
def quicksort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr)//2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quicksort(left) + middle + quicksort(right)

# ------------------ 8. HeapSort ------------------
def heapify(arr, n, i):
    largest = i
    l = 2*i + 1
    r = 2*i + 2
    if l < n and arr[l] > arr[largest]:
        largest = l
    if r < n and arr[r] > arr[largest]:
        largest = r
    if largest != i:
        arr[i], arr[largest] = arr[largest], arr[i]
        heapify(arr, n, largest)

def heapsort(arr):
    n = len(arr)
    for i in range(n//2 - 1, -1, -1):
        heapify(arr, n, i)
    for i in range(n-1, 0, -1):
        arr[i], arr[0] = arr[0], arr[i]
        heapify(arr, i, 0)
    return arr

# ------------------ 9. Bitonic Sort ------------------
def comp_and_swap(arr, i, j, dire):
    if (dire == 1 and arr[i] > arr[j]) or (dire == 0 and arr[i] < arr[j]):
        arr[i], arr[j] = arr[j], arr[i]

def bitonic_merge(arr, low, cnt, dire):
    if cnt > 1:
        k = cnt // 2
        for i in range(low, low+k):
            comp_and_swap(arr, i, i+k, dire)
        bitonic_merge(arr, low, k, dire)
        bitonic_merge(arr, low+k, k, dire)

def bitonic_sort_rec(arr, low, cnt, dire):
    if cnt > 1:
        k = cnt // 2
        bitonic_sort_rec(arr, low, k, 1)
        bitonic_sort_rec(arr, low+k, k, 0)
        bitonic_merge(arr, low, cnt, dire)

def bitonic_sort(arr):
    bitonic_sort_rec(arr, 0, len(arr), 1)
    return arr

# ------------------ 10. Gnome Sort ------------------
def gnome_sort(arr):
    i = 0
    while i < len(arr):
        if i == 0 or arr[i] >= arr[i - 1]:
            i += 1
        else:
            arr[i], arr[i-1] = arr[i-1], arr[i]
            i -= 1
    return arr

# ------------------ 11. Binary Insertion Sort ------------------
def binary_search(arr, val, start, end):
    if start == end:
        if arr[start] > val:
            return start
        else:
            return start + 1
    if start > end:
        return start
    mid = (start + end) // 2
    if arr[mid] < val:
        return binary_search(arr, val, mid + 1, end)
    elif arr[mid] > val:
        return binary_search(arr, val, start, mid - 1)
    else:
        return mid

def binary_insertion_sort(arr):
    for i in range(1, len(arr)):
        val = arr[i]
        j = binary_search(arr, val, 0, i-1)
        arr = arr[:j] + [val] + arr[j:i] + arr[i+1:]
    return arr

# ------------------ 12. Radix Sort ------------------
def counting_sort_exp(arr, exp):
    n = len(arr)
    output = [0] * n
    count = [0] * 10
    for i in range(n):
        index = arr[i] // exp
        count[index % 10] += 1
    for i in range(1, 10):
        count[i] += count[i - 1]
    i = n - 1
    while i >= 0:
        index = arr[i] // exp
        output[count[index % 10] - 1] = arr[i]
        count[index % 10] -= 1
        i -= 1
    for i in range(n):
        arr[i] = output[i]

def radix_sort(arr):
    max1 = max(arr)
    exp = 1
    while max1 // exp > 0:
        counting_sort_exp(arr, exp)
        exp *= 10
    return arr

# ------------------ MAIN ------------------
if __name__ == "__main__":
    n = 1000
    baseArr = [random.randint(0, 10000) for _ in range(n)]

    algoritmos = [
        ("TimSort", timsort),
        ("CombSort", comb_sort),
        ("SelectionSort", selection_sort),
        ("TreeSort", tree_sort),
        ("PigeonholeSort", pigeonhole_sort),
        ("BucketSort", bucket_sort),
        ("QuickSort", quicksort),
        ("HeapSort", heapsort),
        ("BitonicSort", bitonic_sort),
        ("GnomeSort", gnome_sort),
        ("BinaryInsertionSort", binary_insertion_sort),
        ("RadixSort", radix_sort)
    ]

    resultados = []

    for nombre, funcion in algoritmos:
        arr = baseArr.copy()
        start = time.time_ns()
        funcion(arr)
        end = time.time_ns()
        resultados.append((nombre, end - start))

    print(f"{'Algoritmo':<20} {'Tiempo (ns)':<15}")
    for nombre, tiempo in resultados:
        print(f"{nombre:<20} {tiempo:<15}")
