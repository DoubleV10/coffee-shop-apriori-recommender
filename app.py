import streamlit as st
import pandas as pd
import torch

# Konfigurasi halaman
st.set_page_config(
    page_title="Coffee Shop Menu Recommender",
    page_icon="☕",
    layout="wide"
)

# Load model
@st.cache_resource
def load_model(path="model_apriori_coffee.pth"):
    return torch.load(path, map_location="cpu", weights_only=False)

try:
    artifact = load_model()
    rules_data = artifact["rules"]
    available_products = artifact["products"]
    params = artifact["parameters"]
except Exception as e:
    st.error(f"Gagal memuat file model .pth: {e}")
    st.stop()

# Header UI
st.title("☕ Sistem Rekomendasi Paket Menu Coffee Shop")
st.markdown(
    f"**Algoritma:** {artifact['algorithm']} | "
    f"**Min. Support:** `{params['min_support']}` | "
    f"**Min. Confidence:** `{params['min_confidence']}`"
)
st.divider()

# Layout 2 Kolom: Kiri (Input Kasir), Kanan (Hasil Rekomendasi)
col1, col2 = st.columns([1, 1.5])

with col1:
    st.subheader("🛒 Input Pesanan Pelanggan")
    selected_items = st.multiselect(
        "Pilih menu yang sedang dipesan pelanggan:",
        options=available_products,
        default=[available_products[0]] if available_products else []
    )
    predict_btn = st.button("🔍 Tampilkan Rekomendasi Paket", type="primary", use_container_width=True)

with col2:
    st.subheader("💡 Rekomendasi Cross-Selling (Bundling)")
    if predict_btn or selected_items:
        if not selected_items:
            st.warning("Silakan pilih minimal 1 menu pesanan terlebih dahulu.")
        else:
            selected_set = set(selected_items)
            matched_rules = []

            for r in rules_data:
                ant_set = set(r["antecedents_list"])
                # Cocokkan jika item prasyarat ada dalam keranjang pesanan
                if ant_set.issubset(selected_set):
                    rekomendasi = [item for item in r["consequents_list"] if item not in selected_set]
                    if rekomendasi:
                        matched_rules.append({
                            "Jika Membeli": ", ".join(r["antecedents_list"]),
                            "Rekomendasi Menu Pendamping": ", ".join(rekomendasi),
                            "Confidence (%)": round(r["confidence"] * 100, 2),
                            "Lift Ratio": round(r["lift"], 2),
                            "Support (%)": round(r["support"] * 100, 2)
                        })

            if matched_rules:
                df_res = pd.DataFrame(matched_rules).sort_values(
                    by=["Lift Ratio", "Confidence (%)"], ascending=False
                ).drop_duplicates(subset=["Rekomendasi Menu Pendamping"])

                top_rec = df_res.iloc[0]
                st.success(
                    f"**Saran Utama Kasir:** Tawarkan **{top_rec['Rekomendasi Menu Pendamping']}** "
                    f"(Tingkat kepastian: **{top_rec['Confidence (%)']}%**, Lift Ratio: **{top_rec['Lift Ratio']}x**)"
                )
                st.dataframe(df_res, use_container_width=True, hide_index=True)
            else:
                st.info("Belum ada aturan asosiasi spesifik untuk kombinasi menu ini. Coba pilih menu utama lain (misalnya Barista Espresso atau Brewed Green tea).")