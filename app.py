from flask import Flask, render_template, request, jsonify, send_file
import yt_dlp
import os
import uuid
from datetime import datetime

app = Flask(__name__)

# Folder to save downloads
DOWNLOAD_FOLDER = "downloads"
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/download', methods=['POST'])
def download_video():
    data = request.json
    url = data.get('url')
    quality = data.get('quality', 'best')
    download_type = data.get('type', 'video')  # video, thumbnail, segment
    
    if not url:
        return jsonify({"error": "الرجاء إدخال رابط صحيح"}), 400

    try:
        # Unique filename
        unique_id = str(uuid.uuid4())[:8]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if download_type == 'thumbnail':
            # Download only thumbnail
            ydl_opts = {
                'skip_download': True,
                'writethumbnail': True,
                'outtmpl': f'{DOWNLOAD_FOLDER}/thumb_{timestamp}_{unique_id}.%(ext)s',
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                thumbnail_path = ydl.prepare_filename(info).replace('.webm', '.jpg').replace('.mp4', '.jpg')
                
                if os.path.exists(thumbnail_path):
                    return send_file(thumbnail_path, as_attachment=True)
                else:
                    return jsonify({"error": "لم يتم العثور على الصورة المصغرة"}), 404

        elif download_type == 'segment':
            start = data.get('start', '00:00:00')
            end = data.get('end', '00:01:00')
            
            ydl_opts = {
                'format': quality,
                'outtmpl': f'{DOWNLOAD_FOLDER}/segment_{timestamp}_{unique_id}.%(ext)s',
                'download_sections': [{
                    'start_time': start,
                    'end_time': end
                }]
            }
        else:
            # Full video
            if quality == 'audio':
                ydl_opts = {
                    'format': 'bestaudio/best',
                    'outtmpl': f'{DOWNLOAD_FOLDER}/audio_{timestamp}_{unique_id}.%(ext)s',
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                    }]
                }
            else:
                ydl_opts = {
                    'format': quality,
                    'outtmpl': f'{DOWNLOAD_FOLDER}/video_{timestamp}_{unique_id}.%(ext)s',
                }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            
            if os.path.exists(filename):
                return send_file(filename, as_attachment=True)
            else:
                return jsonify({"error": "فشل التحميل"}), 500

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("🚀 الموقع يعمل على: http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)