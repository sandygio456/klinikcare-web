"""KlinikCare AI Assistant powered by Google Gemini."""
import os
from dotenv import load_dotenv
from flask import Blueprint, current_app, jsonify, render_template, request
from flask_login import login_required

ai_bp = Blueprint("ai", __name__)

SYSTEM_INSTRUCTION = """
Kamu adalah KlinikCare AI Assistant.
Gunakan bahasa Indonesia yang jelas, ramah, dan mudah dipahami.
Berikan edukasi kesehatan umum singkat dan terstruktur, bukan diagnosis atau resep.
Jangan mengarang data pasien, dokter, jadwal, stok obat, atau transaksi.
Jangan mengklaim telah membaca rekam medis atau database klinik.
Untuk gejala berat atau kondisi darurat, sarankan pengguna segera
menghubungi layanan gawat darurat atau fasilitas kesehatan.
Jangan meminta pengguna membagikan kata sandi, API key, atau data
identitas sensitif di percakapan.
"""

_cached_client = None
_cached_key = None


def get_gemini_client(api_key: str):
    """Gunakan ulang koneksi client agar permintaan berikutnya lebih cepat."""
    global _cached_client, _cached_key
    if _cached_client is None or _cached_key != api_key:
        from google import genai
        _cached_client = genai.Client(
            api_key=api_key,
            http_options={"timeout": 15000},  # Maksimal tunggu 15 detik per percobaan
        )
        _cached_key = api_key
    return _cached_client


def ask_gemini(message: str) -> str:
    """Kirim pertanyaan ke Gemini dengan fallback model cepat."""
    load_dotenv(override=True)
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Gemini belum dikonfigurasi. Isi GEMINI_API_KEY pada environment.")

    try:
        from google.genai import types
    except ImportError as exc:
        raise RuntimeError(
            "Library google-genai belum terpasang. Jalankan: pip install -r requirements.txt"
        ) from exc

    client = get_gemini_client(api_key)
    primary_model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
    candidate_models = list(dict.fromkeys([
        primary_model,
        "gemini-3.5-flash-lite",
        "gemini-2.5-flash-lite",
        "gemini-3.8-flash",
    ]))

    last_error = None
    for model_name in candidate_models:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=message,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    temperature=0.4,
                    max_output_tokens=600,
                ),
            )
            answer = getattr(response, "text", None)
            if answer:
                return answer.strip()
        except Exception as exc:
            last_error = exc
            current_app.logger.warning("Model %s dilewati: %s", model_name, exc)

    raise last_error or RuntimeError("Gemini tidak mengembalikan jawaban.")


@ai_bp.get("/")
@login_required
def page():
    return render_template("ai/chat.html")


@ai_bp.post("/chat")
@login_required
def chat():
    payload = request.get_json(silent=True) or {}
    message = str(payload.get("message", "")).strip()

    if not message:
        return jsonify({"error": "Pesan tidak boleh kosong."}), 400
    if len(message) > 4000:
        return jsonify({"error": "Pesan maksimal 4.000 karakter."}), 400

    try:
        return jsonify({"answer": ask_gemini(message)})
    except RuntimeError as exc:
        current_app.logger.warning("KlinikCare AI configuration/runtime issue: %s", exc)
        return jsonify({"error": str(exc)}), 503
    except Exception as exc:
        current_app.logger.exception("Gemini API request failed")
        return jsonify({
            "error": f"Layanan Gemini sedang sibuk, coba kirim ulang dalam beberapa detik. ({exc})"
        }), 502