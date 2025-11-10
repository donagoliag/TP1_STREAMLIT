import time
from collections import defaultdict

def eclat(transactions, minsup_rel=0.2):
    start_time = time.time()
    n_trans = len(transactions)
    minsup = int(minsup_rel * n_trans)

    item_tid = defaultdict(set)
    for tid, trans in enumerate(transactions):
        for item in trans:
            item_tid[item].add(tid)

    FreqItems = dict()

    def recursive_eclat(prefix, items):
        while items:
            i, tids = items.pop()
            if len(tids) >= minsup:
                itemset = frozenset(prefix + [i])
                FreqItems[itemset] = len(tids)
                suffix = []
                for j, jtids in items:
                    inter = tids & jtids
                    if len(inter) >= minsup:
                        suffix.append((j, inter))
                recursive_eclat(prefix + [i], sorted(suffix, key=lambda x: len(x[1]), reverse=True))

    sorted_items = sorted(item_tid.items(), key=lambda x: len(x[1]), reverse=True)
    recursive_eclat([], sorted_items)

    elapsed_time = time.time() - start_time
    return FreqItems, elapsed_time
