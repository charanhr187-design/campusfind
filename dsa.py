"""Hand-written data structures and algorithms (no dict/sorted/deque)."""
class Node:
    def __init__(self, value):
        self.value, self.next = value, None

class LinkedList:                      # append O(1), find/remove O(n)
    def __init__(self):
        self.head = self.tail = None
        self.size = 0
    def append(self, value):
        n = Node(value)
        if self.tail: self.tail.next = n
        else: self.head = n
        self.tail = n
        self.size += 1
    def __iter__(self):
        n = self.head
        while n:
            yield n.value
            n = n.next
    def find(self, test):
        for v in self:
            if test(v): return v
        return None
    def remove(self, test):
        prev, n = None, self.head
        while n:
            if test(n.value):
                if prev: prev.next = n.next
                else: self.head = n.next
                if n is self.tail: self.tail = prev
                self.size -= 1
                return n.value
            prev, n = n, n.next
        return None

class HashTable:                       # separate chaining; average O(1)
    def __init__(self, capacity=16):
        self.buckets = [LinkedList() for _ in range(capacity)]
        self.size = 0
        self.comparisons = 0           # for the last get()
    def _chain(self, key):
        h = 0
        for ch in str(key):
            h = (h * 31 + ord(ch)) % 1000000007
        return self.buckets[h % len(self.buckets)]
    def get(self, key, default=None):
        self.comparisons = 0
        for pair in self._chain(key):
            self.comparisons += 1
            if pair[0] == key: return pair[1]
        return default
    def put(self, key, value):
        chain = self._chain(key)
        pair = chain.find(lambda p: p[0] == key)
        if pair:
            pair[1] = value
            return
        chain.append([key, value])
        self.size += 1
        if self.size > 0.75 * len(self.buckets): self._resize()
    def remove(self, key):
        if self._chain(key).remove(lambda p: p[0] == key): self.size -= 1
    def _resize(self):
        old = self.buckets
        self.buckets = [LinkedList() for _ in range(len(old) * 2)]
        for chain in old:
            for pair in chain:
                self._chain(pair[0]).append(pair)

class Stack:                           # LIFO, O(1)
    def __init__(self):
        self.top, self.size = None, 0
    def push(self, value):
        n = Node(value); n.next = self.top; self.top = n; self.size += 1
    def pop(self):
        if not self.top: return None
        n = self.top; self.top = n.next; self.size -= 1
        return n.value

class Queue:                           # FIFO, O(1)
    def __init__(self):
        self.items = LinkedList()
    def enqueue(self, value): self.items.append(value)
    def peek(self): return self.items.head.value if self.items.head else None
    def dequeue(self):
        return self.items.remove(lambda _: True)
    def __iter__(self): return iter(self.items)

def linear_search(records, text):
    """Substring match on name or category. Returns (matches, records checked)."""
    text, found, checked = text.strip().lower(), [], 0
    for r in records:
        checked += 1
        if text in r["name"].lower() or text in r["category"].lower():
            found.append(r)
    return found, checked

def bubble_sort(records, key):         # best O(n), worst O(n^2), stable
    a, comps = list(records), 0
    for end in range(len(a) - 1, 0, -1):
        swapped = False
        for i in range(end):
            comps += 1
            if a[i][key].lower() > a[i+1][key].lower():
                a[i], a[i+1] = a[i+1], a[i]; swapped = True
        if not swapped: break
    return a, comps

def insertion_sort(records, key):      # best O(n), worst O(n^2), stable
    a, comps = list(records), 0
    for i in range(1, len(a)):
        cur, j = a[i], i - 1
        while j >= 0:
            comps += 1
            if a[j][key].lower() <= cur[key].lower(): break
            a[j+1] = a[j]; j -= 1
        a[j+1] = cur
    return a, comps
