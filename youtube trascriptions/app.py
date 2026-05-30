import os
import re
from flask import Flask, request, jsonify, send_from_directory
from youtube_transcript_api import YouTubeTranscriptApi

app = Flask(__name__)

# YOUR WORKING ID EXTRACTOR
def extract_video_id(url):
    match = re.search(
        r"(?:youtube\.com/watch\?v=|youtu\.be/)([A-Za-z0-9_-]{11})",
        url
    )
    return match.group(1) if match else None

@app.route('/')
def serve_frontend():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    return send_from_directory(current_dir, 'index.html')

@app.after_request
def add_cors_headers(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
    return response

@app.route('/api/transcript', methods=['GET'])
def get_transcript():
    url = request.args.get('url')
    if not url:
        return jsonify({"success": False, "error": "URL is required"}), 400
    
    video_id = extract_video_id(url)
    if not video_id:
        return jsonify({"success": False, "error": "Invalid YouTube URL"}), 400

    try:
        # YOUR WORKING INSTANCE LOGIC
        api = YouTubeTranscriptApi()
        transcript = api.fetch(video_id)

        # Build the texts exactly as your Design System expects
        plain_text = " ".join([item.text for item in transcript])
        
        formatted_list = []
        for item in transcript:
            # Safely handle the 'start' attribute for timestamps
            start = getattr(item, 'start', 0)
            mins, secs = divmod(int(start), 60)
            formatted_list.append(f"[{mins:02d}:{secs:02d}] {item.text}")
            
        formatted_text = "\n".join(formatted_list)
        
        return jsonify({
            "success": True,
            "plain_text": plain_text,
            "formatted_text": formatted_text,
            "video_id": video_id
        })
        
    except Exception as e:
        return jsonify({
            "success": False, 
            "error": f"YouTube Error: {str(e)}"
        }), 400

if __name__ == '__main__':
    # Use the port assigned by the cloud provider, or 5500 as a fallback
    port = int(os.environ.get("PORT", 5500))
    # '0.0.0.0' is required for deployment to receive external traffic
    app.run(host='0.0.0.0', port=port)