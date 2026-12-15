from dotenv import load_dotenv
from src.engine import SmartHelpdeskEngine
from src.scorer import GeminiScorerAdapter


def main():
    load_dotenv()

    engine = SmartHelpdeskEngine(scorer=GeminiScorerAdapter())

    print("=== 1. INPUT TIKET MASUK (MASKING PII + SCORING) ===")
    t1 = engine.buat_tiket(
        "TKT-001",
        "Andi",
        "Halo min, saya lupa password akun. Email saya andi.pratama@kampus.ac.id",
    )
    t2 = engine.buat_tiket(
        "TKT-002",
        "Budi",
        "URGENT! Server down dan database mati total sejak jam 8! Hubungi 081234567890",
    )
    t3 = engine.buat_tiket(
        "TKT-003",
        "Citra",
        "Transaksi gagal bayar padahal saldo terpotong. NIK saya 3507123456780001",
    )

    for t in (t1, t2, t3):
        print(t)

    print("\n=== 2. UJI HASHMAP O(1) LOOKUP ===")
    print("Cari TKT-003 ->", engine.cari_tiket_o1("TKT-003"))

    print("\n=== 3. ANTREAN PRIORITAS MAX-HEAP (URGENSI TERTINGGI DULUAN) ===")
    while True:
        prioritas = engine.ambil_tiket_terpenting()
        if not prioritas:
            break
        print("Diproses ->", prioritas)
        prioritas.selesaikan()


if __name__ == "__main__":
    main()
