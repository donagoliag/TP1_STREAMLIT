import time
from collections import defaultdict

class Apriori:
    def __init__(self, transactions):
        self.Transactions = transactions
        self.C_one = defaultdict(int)
        self.L_one = defaultdict(int)
        self.K = 1
        self.GlobalFreqItem = defaultdict(int)

    def Extract_Freq_Items(self, C_k, threshold):
        return {k: v for k, v in C_k.items() if v >= threshold}

    def Candidate_Generation(self, prev_freq_items, k):
        candidates = set()
        items_list = list(prev_freq_items.keys())
        
        for i in range(len(items_list)):
            for j in range(i + 1, len(items_list)):
                itemset1 = items_list[i]
                itemset2 = items_list[j]
                new_candidate = itemset1.union(itemset2)
                if len(new_candidate) == k:
                    candidates.add(new_candidate)
        return candidates

    def Count_Support(self, Candidates_Set, k):
        C_k = defaultdict(int)
        for transaction in self.Transactions:
            if len(transaction) >= k:
                for candidate in Candidates_Set:
                    if candidate.issubset(transaction):
                        C_k[candidate] += 1
        return C_k

    def apriori(self, Min_Freq=0.01):
        start_time = time.time()
        
        # Initialisation C1
        for transaction in self.Transactions:
            for item in transaction:
                self.C_one[frozenset([item])] += 1

        min_sup = Min_Freq * len(self.Transactions)
        
        # Items fréquents de taille 1
        self.L_one = self.Extract_Freq_Items(self.C_one, min_sup)
        prev_freq_items = self.L_one
        self.GlobalFreqItem[self.K] = prev_freq_items

        # Boucle pour les tailles >1
        self.K = 2
        while len(prev_freq_items) > 0:
            candidates = self.Candidate_Generation(prev_freq_items, self.K)
            if not candidates:
                break
                
            C_k = self.Count_Support(candidates, self.K)
            prev_freq_items = self.Extract_Freq_Items(C_k, min_sup)
            
            if prev_freq_items:
                self.GlobalFreqItem[self.K] = prev_freq_items
                self.K += 1
            else:
                break

        elapsed_time = time.time() - start_time
        return self.GlobalFreqItem, elapsed_time
