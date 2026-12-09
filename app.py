
from flask import Flask, request, jsonify
import yt_dlp

app = Flask(__name__)

@app.route("/")
def home():
    return "Instagram Downloader is running!"

@app.route("/download", methods=["POST"])
def download():
    data = request.get_json(silent=True) or {}
    url = data.get("url", "")

    if "instagram.com/" not in url:
        return jsonify({"error": "Instagram link noto'g'ri"}), 400

    try:
        options = {
            "quiet": True,
            "skip_download": True,
            "noplaylist": True,
        }

        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=False)

        return jsonify({
            "title": info.get("title"),
            "video_url": info.get("url"),
            "success": True
        })

    except Exception:
        return jsonify({
            "success": False,
            "error": "Videoni olishning imkoni bo'lmadi."
        }), 400

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
