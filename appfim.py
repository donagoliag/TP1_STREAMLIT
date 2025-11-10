import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
from apriori import Apriori
from eclat import eclat
from utils import (
    load_transactions_from_url,
    load_transactions_from_csv,
    format_results_to_dataframe,
    run_performance_comparison
)

def main():
    st.title("📊 Pattern Mining: Apriori & ECLAT")
    st.markdown("### Analyse de Motifs Fréquents")
    
    # Sidebar pour la configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Section 1: Chargement des données
        st.subheader("1️⃣ Données")
        data_source = st.radio(
            "Source des données:",
            ["URL", "Fichier CSV"]
        )
        
        transactions = None
        
        if data_source == "URL":
            url = st.text_input(
                "URL du dataset:",
                value="http://fimi.uantwerpen.be/data/mushroom.dat"
            )
            if st.button("🔄 Charger depuis URL"):
                with st.spinner("Chargement en cours..."):
                    transactions, error = load_transactions_from_url(url)
                    if error:
                        st.error(f"Erreur: {error}")
                    else:
                        st.session_state['transactions'] = transactions
                        st.success(f"✅ {len(transactions)} transactions chargées")
        else:
            uploaded_file = st.file_uploader("📁 Charger un fichier CSV", type=['csv'])
            if uploaded_file:
                with st.spinner("Chargement en cours..."):
                    transactions, error = load_transactions_from_csv(uploaded_file)
                    if error:
                        st.error(f"Erreur: {error}")
                    else:
                        st.session_state['transactions'] = transactions
                        st.success(f"✅ {len(transactions)} transactions chargées")
        
        st.divider()
        
        # Section 2: Mode d'analyse
        st.subheader("2️⃣ Mode d'Analyse")
        analysis_mode = st.radio(
            "Type d'analyse:",
            ["Analyse Simple", "Comparaison Performances"]
        )
        
        if analysis_mode == "Analyse Simple":
            # Configuration du support pour l'analyse simple
            st.subheader("3️⃣ Support Minimal")
            support_type = st.radio(
                "Type de support:",
                ["Relatif (%)", "Absolu"]
            )
            
            if support_type == "Relatif (%)":
                min_support = st.slider(
                    "Support minimal (%):",
                    min_value=1,
                    max_value=100,
                    value=50,
                    step=1
                ) / 100
            else:
                if 'transactions' in st.session_state:
                    max_val = len(st.session_state['transactions'])
                    min_support = st.number_input(
                        "Support minimal absolu:",
                        min_value=1,
                        max_value=max_val,
                        value=min(100, max_val),
                        step=1
                    )
                else:
                    st.warning("⚠️ Chargez d'abord les données")
                    min_support = 100
            
            st.divider()
            
            # Choix de l'algorithme pour l'analyse simple
            st.subheader("4️⃣ Algorithme")
            algo_choice = st.selectbox(
                "Choisir l'algorithme:",
                ["Apriori", "ECLAT", "Comparer les deux"]
            )
            
            st.session_state['analysis_mode'] = 'simple'
            st.session_state['min_support'] = min_support
            st.session_state['support_type'] = support_type
            st.session_state['algo_choice'] = algo_choice
            
        else:  # Comparaison Performances
            st.subheader("3️⃣ Plage de Supports")
            st.info("Comparaison sur plage 40% à 60% avec pas de 5%")
            
            min_sup = st.number_input("Support minimal (%):", min_value=1, max_value=100, value=40)
            max_sup = st.number_input("Support maximal (%):", min_value=1, max_value=100, value=60)
            step = st.number_input("Pas (%):", min_value=1, max_value=20, value=5)
            
            if min_sup >= max_sup:
                st.error("Le support minimal doit être inférieur au support maximal")
            else:
                support_range = list(range(min_sup, max_sup + 1, step))
                st.write(f"Supports testés: {support_range}%")
            
            st.session_state['analysis_mode'] = 'comparison'
            st.session_state['support_range'] = support_range
    
    # Zone principale
    if 'transactions' not in st.session_state:
        st.info("👈 Veuillez charger vos données depuis le menu latéral")
        st.markdown("""
        ### Instructions:
        1. **Chargez vos données** via URL ou fichier CSV
        2. **Choisissez le mode d'analyse** (Simple ou Comparaison)
        3. **Configurez les paramètres** selon le mode choisi
        4. **Cliquez sur "Exécuter"** pour lancer l'analyse
        
        ### Datasets recommandés:
        - **Mushroom**: http://fimi.uantwerpen.be/data/mushroom.dat
        - **Retail**: http://fimi.uantwerpen.be/data/retail.dat
        """)
        return
    
    transactions = st.session_state['transactions']
    
    # Affichage des statistiques du dataset
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Nombre de transactions", len(transactions))
    with col2:
        all_items = set()
        for trans in transactions:
            all_items.update(trans)
        st.metric("Nombre d'items uniques", len(all_items))
    with col3:
        avg_size = sum(len(t) for t in transactions) / len(transactions)
        st.metric("Taille moyenne", f"{avg_size:.2f}")
    with col4:
        density = (sum(len(t) for t in transactions) / (len(transactions) * len(all_items))) * 100
        st.metric("Densité (%)", f"{density:.2f}%")
    
    st.divider()
    
    # Exécution selon le mode choisi
    if st.session_state['analysis_mode'] == 'simple':
        # ANALYSE SIMPLE
        if st.button("▶️ Exécuter l'analyse", type="primary", use_container_width=True):
            min_support = st.session_state['min_support']
            support_type = st.session_state['support_type']
            algo_choice = st.session_state['algo_choice']
            
            # Conversion du support si nécessaire
            if support_type == "Absolu":
                minsup_rel = min_support / len(transactions)
            else:
                minsup_rel = min_support
            
            if algo_choice == "Apriori":
                with st.spinner("🔄 Exécution d'Apriori..."):
                    apriori = Apriori(transactions)
                    freq_items, exec_time = apriori.apriori(Min_Freq=minsup_rel)
                    
                    st.success(f"✅ Exécution terminée en {exec_time:.2f}s")
                    
                    # Affichage des résultats
                    df_results = format_results_to_dataframe(freq_items, "Apriori")
                    
                    st.subheader("📊 Résultats Apriori")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Itemsets fréquents trouvés", len(df_results))
                    with col2:
                        st.metric("Temps d'exécution", f"{exec_time:.3f}s")
                    
                    st.dataframe(df_results, use_container_width=True)
                    
                    # Téléchargement CSV
                    csv = df_results.to_csv(index=False)
                    st.download_button(
                        label="📥 Télécharger les résultats (CSV)",
                        data=csv,
                        file_name=f"apriori_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
            
            elif algo_choice == "ECLAT":
                with st.spinner("🔄 Exécution d'ECLAT..."):
                    freq_items, exec_time = eclat(transactions, minsup_rel=minsup_rel)
                    
                    st.success(f"✅ Exécution terminée en {exec_time:.2f}s")
                    
                    # Affichage des résultats
                    df_results = format_results_to_dataframe(freq_items, "ECLAT")
                    
                    st.subheader("📊 Résultats ECLAT")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Itemsets fréquents trouvés", len(df_results))
                    with col2:
                        st.metric("Temps d'exécution", f"{exec_time:.3f}s")
                    
                    st.dataframe(df_results, use_container_width=True)
                    
                    # Téléchargement CSV
                    csv = df_results.to_csv(index=False)
                    st.download_button(
                        label="📥 Télécharger les résultats (CSV)",
                        data=csv,
                        file_name=f"eclat_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
            
            else:  # Comparer les deux
                with st.spinner("🔄 Comparaison en cours..."):
                    # Apriori
                    apriori = Apriori(transactions)
                    freq_items_apriori, time_apriori = apriori.apriori(Min_Freq=minsup_rel)
                    
                    # ECLAT
                    freq_items_eclat, time_eclat = eclat(transactions, minsup_rel=minsup_rel)
                    
                    st.success("✅ Comparaison terminée")
                    
                    # Résultats comparatifs
                    st.subheader("⚖️ Comparaison des Algorithmes")
                    
                    col1, col2, col3 = st.columns(3)
                    
                    df_apriori = format_results_to_dataframe(freq_items_apriori, "Apriori")
                    df_eclat = format_results_to_dataframe(freq_items_eclat, "ECLAT")
                    
                    with col1:
                        st.metric("Apriori - Itemsets", len(df_apriori))
                        st.metric("Apriori - Temps", f"{time_apriori:.3f}s")
                    
                    with col2:
                        st.metric("ECLAT - Itemsets", len(df_eclat))
                        st.metric("ECLAT - Temps", f"{time_eclat:.3f}s")
                    
                    with col3:
                        speedup = time_apriori / time_eclat if time_eclat > 0 else 0
                        st.metric("Speedup (Apriori/ECLAT)", f"{speedup:.2f}x")
                    
                    # Graphique comparatif
                    fig = go.Figure(data=[
                        go.Bar(name='Apriori', x=['Temps (s)', 'Itemsets'], y=[time_apriori, len(df_apriori)]),
                        go.Bar(name='ECLAT', x=['Temps (s)', 'Itemsets'], y=[time_eclat, len(df_eclat)])
                    ])
                    fig.update_layout(
                        title="Comparaison des performances",
                        barmode='group',
                        xaxis_title="Métriques",
                        yaxis_title="Valeurs"
                    )
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Affichage des résultats détaillés
                    tab1, tab2 = st.tabs(["Résultats Apriori", "Résultats ECLAT"])
                    
                    with tab1:
                        st.dataframe(df_apriori, use_container_width=True)
                        csv = df_apriori.to_csv(index=False)
                        st.download_button(
                            label="📥 Télécharger Apriori (CSV)",
                            data=csv,
                            file_name=f"apriori_comparison_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv"
                        )
                    
                    with tab2:
                        st.dataframe(df_eclat, use_container_width=True)
                        csv = df_eclat.to_csv(index=False)
                        st.download_button(
                            label="📥 Télécharger ECLAT (CSV)",
                            data=csv,
                            file_name=f"eclat_comparison_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv"
                        )
    
    else:
        # COMPARAISON PERFORMANCES
        st.subheader("📈 Comparaison des Performances (Supports Variables)")
        
        if st.button("🚀 Lancer la comparaison complète", type="primary", use_container_width=True):
            support_range = st.session_state.get('support_range', [40, 45, 50, 55, 60])
            
            with st.spinner("Comparaison en cours... Cette opération peut prendre plusieurs minutes"):
                df_comparison = run_performance_comparison(transactions, support_range)
            
            if not df_comparison.empty:
                st.success("✅ Comparaison terminée !")
                
                # Tableau des résultats
                st.subheader("📊 Tableau des Résultats")
                display_df = df_comparison[['Support (%)', 'Apriori_Time', 'ECLAT_Time', 
                                          'Apriori_Itemsets', 'ECLAT_Itemsets', 'Speedup']].copy()
                display_df.columns = ['Support (%)', 'Temps Apriori (s)', 'Temps ECLAT (s)', 
                                    'Itemsets Apriori', 'Itemsets ECLAT', 'Speedup (Apriori/ECLAT)']
                st.dataframe(display_df.style.format({
                    'Temps Apriori (s)': '{:.3f}',
                    'Temps ECLAT (s)': '{:.3f}',
                    'Speedup (Apriori/ECLAT)': '{:.2f}x'
                }))
                
                # Graphique des temps d'exécution
                st.subheader("⏱️ Comparaison des Temps d'Exécution")
                fig_time = go.Figure()
                fig_time.add_trace(go.Scatter(
                    x=df_comparison['Support (%)'], 
                    y=df_comparison['Apriori_Time'],
                    mode='lines+markers',
                    name='Apriori',
                    line=dict(color='red', width=3)
                ))
                fig_time.add_trace(go.Scatter(
                    x=df_comparison['Support (%)'], 
                    y=df_comparison['ECLAT_Time'],
                    mode='lines+markers',
                    name='ECLAT',
                    line=dict(color='blue', width=3)
                ))
                fig_time.update_layout(
                    title="Temps d'exécution vs Support minimal",
                    xaxis_title="Support Minimal (%)",
                    yaxis_title="Temps d'exécution (secondes)",
                    hovermode='x unified',
                    height=500
                )
                st.plotly_chart(fig_time, use_container_width=True)
                
                # Graphique du nombre d'itemsets
                st.subheader("🔢 Nombre d'Itemsets Fréquents")
                fig_itemsets = go.Figure()
                fig_itemsets.add_trace(go.Scatter(
                    x=df_comparison['Support (%)'], 
                    y=df_comparison['Apriori_Itemsets'],
                    mode='lines+markers',
                    name='Apriori',
                    line=dict(color='red', width=3)
                ))
                fig_itemsets.add_trace(go.Scatter(
                    x=df_comparison['Support (%)'], 
                    y=df_comparison['ECLAT_Itemsets'],
                    mode='lines+markers',
                    name='ECLAT',
                    line=dict(color='blue', width=3)
                ))
                fig_itemsets.update_layout(
                    title="Nombre d'itemsets fréquents vs Support minimal",
                    xaxis_title="Support Minimal (%)",
                    yaxis_title="Nombre d'itemsets fréquents",
                    hovermode='x unified',
                    height=500
                )
                st.plotly_chart(fig_itemsets, use_container_width=True)
                
                # Graphique du speedup
                st.subheader("⚡ Speedup (Apriori/ECLAT)")
                fig_speedup = go.Figure()
                fig_speedup.add_trace(go.Scatter(
                    x=df_comparison['Support (%)'], 
                    y=df_comparison['Speedup'],
                    mode='lines+markers',
                    name='Speedup',
                    line=dict(color='green', width=3, dash='dot')
                ))
                fig_speedup.add_hline(y=1, line_dash="dash", line_color="red", 
                                    annotation_text="Seuil de parité")
                fig_speedup.update_layout(
                    title="Speedup ECLAT vs Apriori",
                    xaxis_title="Support Minimal (%)",
                    yaxis_title="Speedup (Apriori/ECLAT)",
                    hovermode='x unified',
                    height=500
                )
                st.plotly_chart(fig_speedup, use_container_width=True)
                
                # Téléchargement des résultats
                csv = df_comparison.to_csv(index=False)
                st.download_button(
                    label="📥 Télécharger tous les résultats de comparaison",
                    data=csv,
                    file_name=f"performance_comparison_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                    use_container_width=True
                )


if __name__ == "__main__":
    main()