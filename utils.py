import pandas as pd
import requests
import streamlit as st
import time
from datetime import datetime
from apriori import Apriori
from eclat import eclat

# --- Chargement des données ---
def load_transactions_from_url(url):
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        transactions = []
        for line in response.text.strip().split("\n"):
            if line.strip():
                trans = frozenset(line.strip().split())
                transactions.append(trans)
        return transactions, None
    except Exception as e:
        return None, str(e)

def load_transactions_from_csv(uploaded_file):
    try:
        df = pd.read_csv(uploaded_file)
        transactions = []
        if 'items' in df.columns:
            for items in df['items']:
                trans = frozenset(str(items).split(','))
                transactions.append(trans)
        else:
            for _, row in df.iterrows():
                items = [str(val) for val in row.values if pd.notna(val)]
                if items:
                    transactions.append(frozenset(items))
        return transactions, None
    except Exception as e:
        return None, str(e)

# --- Format des résultats ---
def format_results_to_dataframe(freq_items, algo_name):
    all_itemsets = []
    if algo_name == "Apriori":
        for k, level in freq_items.items():
            for itemset, support in level.items():
                all_itemsets.append({
                    'Itemset': ', '.join(sorted(list(itemset))),
                    'Size': len(itemset),
                    'Support': support
                })
    else:
        for itemset, support in freq_items.items():
            all_itemsets.append({
                'Itemset': ', '.join(sorted(list(itemset))),
                'Size': len(itemset),
                'Support': support
            })
    return pd.DataFrame(all_itemsets)

# --- Comparaison des performances ---
def run_performance_comparison(transactions, support_range):
    results = []
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for i, sup_pct in enumerate(support_range):
        minsup_rel = sup_pct / 100
        status_text.text(f"Test en cours: support = {sup_pct}%")
        try:
            apriori = Apriori(transactions)
            freq_items_apriori, time_apriori = apriori.apriori(Min_Freq=minsup_rel)
            freq_items_eclat, time_eclat = eclat(transactions, minsup_rel=minsup_rel)
            count_apriori = sum(len(level) for level in freq_items_apriori.values())
            count_eclat = len(freq_items_eclat)
            results.append({
                'Support (%)': sup_pct,
                'Apriori_Time': time_apriori,
                'ECLAT_Time': time_eclat,
                'Apriori_Itemsets': count_apriori,
                'ECLAT_Itemsets': count_eclat,
                'Speedup': time_apriori / time_eclat if time_eclat > 0 else 0
            })
        except Exception as e:
            st.error(f"Erreur avec support {sup_pct}%: {str(e)}")
        progress_bar.progress((i + 1) / len(support_range))
    
    status_text.text("✅ Comparaison terminée !")
    time.sleep(1)
    progress_bar.empty()
    return pd.DataFrame(results)
