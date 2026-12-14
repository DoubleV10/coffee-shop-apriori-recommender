import streamlit as st
import pandas as pd
import torch

st.set_page_config(
    page_title="Coffee Shop Menu Recommender",
    page_icon="☕",
    layout="wide"
)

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

if "pesanan_menu" not in st.session_state:
    st.session_state.pesanan_menu = (
        ["Barista Espresso", "Gourmet brewed coffee"]
        if "Barista Espresso" in available_products
        else [available_products[0]]
    )

st.title("☕ Sistem Rekomendasi Paket Menu Coffee Shop")
st.markdown(
    f"**Algoritma:** {artifact['algorithm']} | "
    f"**Total Aturan Model:** `{len(rules_data)}` aturan valid (`Lift > 1.0`)"
)
st.divider()

col1, col2 = st.columns([1.1, 1.4])

with col1:
    st.subheader("🛒 Input Pesanan Pelanggan")

    # 1. Dropdown pilih menu & tombol Reset
    menu_tersisa = [m for m in available_products if m not in st.session_state.pesanan_menu]
    c_add, c_clear = st.columns([3, 1])
    with c_add:
        pilihan_baru = st.selectbox(
            "Tambah menu pesanan:",
            options=["-- Pilih menu untuk ditambahkan --"] + menu_tersisa,
            label_visibility="collapsed"
        )
        if pilihan_baru != "-- Pilih menu untuk ditambahkan --":
            st.session_state.pesanan_menu.append(pilihan_baru)
            st.rerun()
    with c_clear:
        if st.button("🗑️ Reset", use_container_width=True):
            st.session_state.pesanan_menu = []
            st.rerun()

    # 2. Kotak khusus daftar menu terpilih dengan scrollbar bawaan Streamlit (tidak melebarkan halaman)
    st.caption(f"Menu terpilih ({len(st.session_state.pesanan_menu)}) — klik tanda ✕ untuk membatalkan:")
    if st.session_state.pesanan_menu:
        with st.container(height=115, border=False):
            # Susun rapi 3 tombol per baris di dalam area scroll lokal
            items = st.session_state.pesanan_menu
            for i in range(0, len(items), 2):
                row_cols = st.columns(2)
                for j in range(2):
                    if i + j < len(items):
                        item_name = items[i + j]
                        with row_cols[j]:
                            if st.button(f"{item_name} ✕", key=f"del_{item_name}_{i+j}", use_container_width=True):
                                st.session_state.pesanan_menu.remove(item_name)
                                st.rerun()
    else:
        st.info("Belum ada menu yang dipilih.")

    only_goodfit = st.checkbox("Hanya tampilkan aturan ketat Goodfit (Confidence >= 35%)", value=False)
    predict_btn = st.button("🔍 Tampilkan Rekomendasi Paket", type="primary", use_container_width=True)

with col2:
    st.subheader("💡 Rekomendasi Cross-Selling (Bundling)")
    selected_items = st.session_state.pesanan_menu

    if predict_btn or selected_items:
        if not selected_items:
            st.warning("Silakan pilih minimal 1 menu pesanan terlebih dahulu.")
        else:
            st.info(f"**Pesanan Saat Ini ({len(selected_items)} menu):** {', '.join(selected_items)}")
            selected_set = set(selected_items)
            matched_rules = []

            for r in rules_data:
                tier = r.get("tier", "Utama (Goodfit)")
                if only_goodfit and tier != "Utama (Goodfit)":
                    continue

                ant_set = set(r["antecedents_list"])
                if ant_set.issubset(selected_set):
                    rekomendasi = [item for item in r["consequents_list"] if item not in selected_set]
                    if rekomendasi:
                        matched_rules.append({
                            "Produk Dipilih (Trigger)": ", ".join(r["antecedents_list"]),
                            "Rekomendasi Menu Pendamping": ", ".join(rekomendasi),
                            "Confidence (%)": round(r["confidence"] * 100, 2),
                            "Lift Ratio": round(r["lift"], 2),
                            "Support (%)": round(r["support"] * 100, 2),
                            "Kategori Model": tier
                        })

            if matched_rules:
                df_res = pd.DataFrame(matched_rules).sort_values(
                    by=["Confidence (%)", "Lift Ratio"], ascending=False
                ).drop_duplicates(subset=["Produk Dipilih (Trigger)", "Rekomendasi Menu Pendamping"])

                top_rec = df_res.iloc[0]
                st.success(
                    f"**Saran Utama Kasir ({len(df_res)} rekomendasi ditemukan):** "
                    f"Untuk **{top_rec['Produk Dipilih (Trigger)']}**, tawarkan **{top_rec['Rekomendasi Menu Pendamping']}** "
                    f"(Confidence: **{top_rec['Confidence (%)']}%** | Lift Ratio: **{top_rec['Lift Ratio']}x**)"
                )
                st.dataframe(df_res, use_container_width=True, hide_index=True)
            else:
                st.warning(
                    "Tidak ada produk tersisa untuk direkomendasikan karena semua item terkait sudah dipilih ke dalam pesanan."
                )