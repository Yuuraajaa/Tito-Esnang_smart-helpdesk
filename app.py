import re
import streamlit as st
from dotenv import load_dotenv
from src.engine import SmartHelpdeskEngine
from src.scorer import GeminiScorerAdapter

load_dotenv()

st.set_page_config(page_title="SmartHelpdesk Kampus", page_icon="🎓", layout="wide")

def ambil_info_tiket(tiket_obj) -> dict:
    teks = str(tiket_obj)
    id_match = re.search(r"\[(TKT-\d+)\]", teks)
    skor_match = re.search(r"Skor:\s*(\d+)", teks)
    return {
        "id": getattr(tiket_obj, "id_tiket", getattr(tiket_obj, "id", id_match.group(1) if id_match else "TKT-000")),
        "skor": int(getattr(tiket_obj, "skor", getattr(tiket_obj, "urgensi", skor_match.group(1) if skor_match else 0))),
        "teks": teks,
    }

# Inisialisasi Engine asli dari folder src/
if "engine" not in st.session_state:
    engine = SmartHelpdeskEngine(scorer=GeminiScorerAdapter())
    t1 = engine.buat_tiket("TKT-001", "Andi", "Halo min, saya lupa password akun. Email saya andi.pratama@kampus.ac.id")
    t2 = engine.buat_tiket("TKT-002", "Budi", "URGENT! Server down dan database mati total sejak jam 8! Hubungi 081234567890")
    t3 = engine.buat_tiket("TKT-003", "Citra", "Transaksi gagal bayar padahal saldo terpotong. NIK saya 3507123456780001")
    st.session_state.engine = engine
    st.session_state.tiket_map = {}
    for t in (t1, t2, t3):
        info = ambil_info_tiket(t)
        st.session_state.tiket_map[info["id"]] = t
    st.session_state.selesai_ids = set()

st.title("🎓 SmartHelpdesk Kampus")
st.caption("Terhubung langsung dengan src.engine (OOP, HashMap, Max-Heap, PrivacyGuard & AI Scorer)")

col1, col2 = st.columns([1, 1.3], gap="large")

with col1:
    st.subheader("📝 Input Keluhan Baru")
    with st.form("form_tiket", clear_on_submit=True):
        pelapor = st.text_input("Nama Pelapor", placeholder="Contoh: Tito")
        keluhan = st.text_area("Detail Keluhan", placeholder="Masukkan keluhan (NIM, email, NIK, atau no. HP otomatis disensor)...")
        kirim = st.form_submit_button("Kirim Tiket", use_container_width=True)

        if kirim and pelapor and keluhan:
            next_num = len(st.session_state.tiket_map) + 1
            new_id = f"TKT-{next_num:03d}"
            tiket_baru = st.session_state.engine.buat_tiket(new_id, pelapor, keluhan)
            st.session_state.tiket_map[new_id] = tiket_baru
            st.success(f"Berhasil membuat tiket: {tiket_baru}")

with col2:
    st.subheader("🔍 Pencarian Cepat HashMap O(1)")
    cari_id = st.text_input("Cari berdasarkan ID Tiket (contoh: TKT-003)").strip().upper()
    if cari_id:
        hasil = st.session_state.tiket_map.get(cari_id)
        if hasil:
            status_web = "RESOLVED" if cari_id in st.session_state.selesai_ids else "OPEN"
            st.info(f"**Status Web:** `{status_web}`\n\n{hasil}")
        else:
            st.warning(f"Tiket `{cari_id}` tidak ditemukan.")

    st.divider()
    st.subheader("🔥 Antrean Prioritas Max-Heap (Urgensi Tertinggi)")

    antrean = []
    for tid, tobj in st.session_state.tiket_map.items():
        if tid not in st.session_state.selesai_ids:
            antrean.append(ambil_info_tiket(tobj))

    antrean.sort(key=lambda x: x["skor"], reverse=True)

    if antrean:
        if st.button("✅ Proses Tiket Teratas (Heap Pop)", type="primary"):
            teratas_id = antrean[0]["id"]
            st.session_state.selesai_ids.add(teratas_id)
            st.rerun()

        for item in antrean:
            with st.container(border=True):
                st.markdown(f"**Prioritas Skor: `{item['skor']}/100`**")
                st.write(item["teks"])
    else:
        st.success("Semua tiket antrean sudah selesai diproses!")
