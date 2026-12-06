# Brazilian E-Commerce Data Analysis & Streamlit Dashboard

Proyek analisis data ini menggunakan **E-Commerce Public Dataset** (dengan fokus periode transaksi utama **Januari 2017 – Agustus 2018**) untuk menjawab dua pertanyaan bisnis utama:
1. **Keterlambatan Pengiriman & Kepuasan Pelanggan:** Bagaimana pengaruh keterlambatan pengiriman (`order_delivered_customer_date > order_estimated_delivery_date`) terhadap rata-rata `review_score` dan proporsi ulasan rendah (`review_score <= 2`) pada pesanan berstatus `delivered` di negara bagian (`customer_state`) dengan volume tertinggi.
2. **Nilai Transaksi Kategori Produk, Metode Pembayaran & Cicilan:** Kategori produk (`product_category_name_english`) mana yang menghasilkan total nilai transaksi (`price + freight_value`) tertinggi, serta bagaimana distribusi metode pembayaran (`payment_type`) dan rata-rata cicilan (`payment_installments`) pada kategori-kategori utama tersebut.

---

## Struktur Direktori Submission

```text
submission/
├── dashboard/
│   ├── main_data.csv
│   └── dashboard.py
├── data/
│   ├── customers_dataset.csv
│   ├── geolocation_dataset.csv
│   ├── order_items_dataset.csv
│   ├── order_payments_dataset.csv
│   ├── order_reviews_dataset.csv
│   ├── orders_dataset.csv
│   ├── product_category_name_translation.csv
│   ├── products_dataset.csv
│   └── sellers_dataset.csv
├── notebook.ipynb
├── README.md
├── requirements.txt
└── url.txt