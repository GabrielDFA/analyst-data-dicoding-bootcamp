from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st

st.set_page_config(
    page_title="Brazilian E-Commerce Dashboard",
    page_icon="📦",
    layout="wide",
)

sns.set_theme(style="whitegrid", context="notebook")


@st.cache_data
def load_data() -> pd.DataFrame:
  data_path = Path(__file__).parent / "main_data.csv"
  df = pd.read_csv(data_path)
  df["order_purchase_timestamp"] = pd.to_datetime(
      df["order_purchase_timestamp"], errors="coerce"
  )
  return df


df = load_data()

# --- Sidebar Filters ---
st.sidebar.header("Filter Analisis")

months = sorted(df["order_year_month_str"].dropna().unique().tolist())
selected_months = st.sidebar.select_slider(
    "Rentang Periode (Bulan)",
    options=months,
    value=(months[0], months[-1]),
)

states = sorted(df["customer_state"].dropna().unique().tolist())
default_states = [s for s in ["SP", "RJ", "MG", "RS", "PR"] if s in states]
selected_states = st.sidebar.multiselect(
    "Negara Bagian (customer_state)",
    options=states,
    default=default_states if default_states else states,
)

filtered_df = df[
    (df["order_year_month_str"] >= selected_months[0])
    & (df["order_year_month_str"] <= selected_months[1])
].copy()

if selected_states:
  filtered_df = filtered_df[
      filtered_df["customer_state"].isin(selected_states)
  ]

# --- Title & KPI Metrics ---
st.title("📦 Brazilian E-Commerce Analytics Dashboard")
st.caption(
    f"Periode: **{selected_months[0]}** s.d. **{selected_months[1]}** | State:"
    f" **{', '.join(selected_states) if selected_states else 'Semua'}**"
)

total_orders = filtered_df["order_id"].nunique()
total_value = filtered_df["total_item_value"].sum()

deliv_orders = filtered_df[
    (filtered_df["order_status"] == "delivered")
    & (filtered_df["is_late"].notna())
    & (filtered_df["review_score"].notna())
].drop_duplicates(subset=["order_id"])

late_rate = (
    (deliv_orders["is_late"].astype(bool).mean() * 100)
    if len(deliv_orders) > 0
    else 0.0
)
avg_review = (
    deliv_orders["review_score"].mean() if len(deliv_orders) > 0 else 0.0
)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Pesanan Unik", f"{total_orders:,}")
k2.metric("Total Nilai Transaksi (BRL)", f"{total_value:,.2f}")
k3.metric("Tingkat Keterlambatan", f"{late_rate:.2f}%")
k4.metric("Rata-Rata Review Score", f"{avg_review:.2f} / 5.00")

st.divider()

# --- Pertanyaan Bisnis 1 ---
st.subheader(
    "1. Pengaruh Keterlambatan Pengiriman terhadap Kepuasan Pelanggan"
)

if len(deliv_orders) > 0:
  deliv_plot = deliv_orders.copy()
  deliv_plot["status_kirim"] = np.where(
      deliv_plot["is_late"].astype(bool), "Terlambat", "Tepat Waktu"
  )
  deliv_plot["is_low_review"] = deliv_plot["review_score"] <= 2

  state_order = (
      deliv_plot["customer_state"].value_counts().head(6).index.tolist()
  )
  state_agg = deliv_plot[deliv_plot["customer_state"].isin(state_order)].groupby(
      ["customer_state", "status_kirim"], as_index=False
  ).agg(
      avg_review=("review_score", "mean"),
      low_review_pct=("is_low_review", lambda s: s.mean() * 100),
  )

  c1, c2 = st.columns(2)
  palette = {"Tepat Waktu": "#2b8cbe", "Terlambat": "#d95f02"}

  with c1:
    fig, ax = plt.subplots(figsize=(7, 4.2))
    sns.barplot(
        data=state_agg,
        x="customer_state",
        y="avg_review",
        hue="status_kirim",
        order=state_order,
        hue_order=["Tepat Waktu", "Terlambat"],
        palette=palette,
        ax=ax,
    )
    ax.set_title("Rata-Rata Review Score per Negara Bagian")
    ax.set_xlabel("customer_state")
    ax.set_ylabel("Rata-Rata review_score (1-5)")
    ax.set_ylim(0, 5.2)
    for container in ax.containers:
      ax.bar_label(container, fmt="%.2f", padding=2, fontsize=8)
    ax.legend(title="Status", loc="upper right")
    plt.tight_layout()
    st.pyplot(fig)

  with c2:
    fig, ax = plt.subplots(figsize=(7, 4.2))
    sns.barplot(
        data=state_agg,
        x="customer_state",
        y="low_review_pct",
        hue="status_kirim",
        order=state_order,
        hue_order=["Tepat Waktu", "Terlambat"],
        palette=palette,
        ax=ax,
    )
    ax.set_title("Proporsi Ulasan Rendah Skor <= 2 (%)")
    ax.set_xlabel("customer_state")
    ax.set_ylabel("Persentase Ulasan Rendah (%)")
    ax.set_ylim(0, 80)
    for container in ax.containers:
      ax.bar_label(container, fmt="%.1f%%", padding=2, fontsize=8)
    ax.legend(title="Status", loc="upper right")
    plt.tight_layout()
    st.pyplot(fig)
else:
  st.info(
      "Tidak ada pesanan berstatus delivered dengan review pada filter yang"
      " dipilih."
  )

st.divider()

# --- Pertanyaan Bisnis 2 ---
st.subheader(
    "2. Nilai Transaksi Kategori Produk, Metode Pembayaran & Cicilan"
)

if len(filtered_df) > 0:
  cat_agg = (
      filtered_df.groupby("product_category_name_english", as_index=False)
      .agg(
          total_value=("total_item_value", "sum"),
          avg_installments=("avg_installments", "mean"),
          items=("order_item_id", "count"),
      )
      .sort_values("total_value", ascending=False)
  )

  top_n = st.slider(
      "Jumlah Kategori Teratas", min_value=3, max_value=10, value=5
  )
  top_cats = cat_agg.head(top_n)["product_category_name_english"].tolist()

  pay_agg = (
      filtered_df[filtered_df["product_category_name_english"].isin(top_cats)]
      .groupby(
          ["product_category_name_english", "primary_payment_type"],
          as_index=False,
      )
      .agg(total_value=("total_item_value", "sum"))
  )
  pay_agg["share_pct"] = pay_agg.groupby("product_category_name_english")[
      "total_value"
  ].transform(lambda s: s / s.sum() * 100)

  c3, c4 = st.columns(2)

  with c3:
    fig, ax = plt.subplots(figsize=(7, 4.2))
    top_plot = cat_agg.head(top_n).sort_values("total_value", ascending=True)
    bars = ax.barh(
        top_plot["product_category_name_english"],
        top_plot["total_value"] / 1e3,
        color="#2b8cbe",
    )
    ax.set_title(f"Top {top_n} Kategori Berdasarkan Nilai Transaksi")
    ax.set_xlabel("Total Nilai Transaksi (Ribu BRL)")
    ax.set_ylabel("Kategori Produk")
    for bar in bars:
      w = bar.get_width()
      ax.text(
          w + (top_plot["total_value"].max() / 1e3) * 0.02,
          bar.get_y() + bar.get_height() / 2,
          f"{w:,.1f}k",
          va="center",
          fontsize=8,
      )
    plt.tight_layout()
    st.pyplot(fig)

  with c4:
    fig, ax = plt.subplots(figsize=(7, 4.2))
    pivot_pay = (
        pay_agg.pivot(
            index="product_category_name_english",
            columns="primary_payment_type",
            values="share_pct",
        )
        .fillna(0)
        .reindex(top_cats)
    )
    pay_cols = [
        c
        for c in ["credit_card", "boleto", "voucher", "debit_card", "unknown"]
        if c in pivot_pay.columns
    ]
    pivot_pay[pay_cols].plot(kind="bar", stacked=True, ax=ax, colormap="Set2")
    ax.set_title(f"Komposisi Metode Pembayaran Top {top_n} Kategori (%)")
    ax.set_xlabel("Kategori Produk")
    ax.set_ylabel("Persentase Nilai Transaksi (%)")
    ax.tick_params(axis="x", rotation=25)
    ax.legend(title="Metode", bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.tight_layout()
    st.pyplot(fig)

  st.dataframe(
      cat_agg.head(top_n)
      .rename(
          columns={
              "product_category_name_english": "Kategori",
              "total_value": "Total Nilai Transaksi (BRL)",
              "avg_installments": "Rata-Rata Cicilan",
              "items": "Jumlah Item",
          }
      )
      .round({"Total Nilai Transaksi (BRL)": 2, "Rata-Rata Cicilan": 2}),
      use_container_width=True,
      hide_index=True,
  )
else:
  st.info("Tidak ada data sesuai filter yang dipilih.")