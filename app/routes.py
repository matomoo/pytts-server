from flask import Blueprint, render_template, request, send_file, jsonify
from gtts import gTTS
import os
import io
import base64
from datetime import datetime
import logging

main = Blueprint('main', __name__)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@main.route('/')
def index():
    return render_template('index.html')

@main.route('/tts', methods=['POST'])
def text_to_speech():
    try:
        text = request.form.get('text', '')
        lang = request.form.get('lang', 'id')  # Default to Indonesian
        
        if not text:
            return jsonify({'error': 'Teks tidak boleh kosong'}), 400
        
        if len(text) > 2000:
            return jsonify({'error': 'Teks terlalu panjang (maksimal 2000 karakter)'}), 400
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"tts_{timestamp}.mp3"
        filepath = os.path.join(main.root_path, 'static', 'audio', filename)
        
        # Create TTS object and save to file
        tts = gTTS(text=text, lang=lang, slow=False)
        tts.save(filepath)
        
        audio_url = f"/static/audio/{filename}"
        return jsonify({'success': True, 'audio_url': audio_url})
        
    except Exception as e:
        logger.error(f"Error in TTS: {str(e)}")
        return jsonify({'error': f'Terjadi kesalahan: {str(e)}'}), 500

@main.route('/api/tts', methods=['GET'])
def api_tts():
    """API endpoint for direct usage"""
    text = request.args.get('text', '')
    lang = request.args.get('lang', 'id')
    download = request.args.get('download', 'false').lower() == 'true'
    
    if not text:
        return jsonify({'error': 'Parameter text diperlukan'}), 400
    
    try:
        tts = gTTS(text=text, lang=lang, slow=False)
        audio_buffer = io.BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)
        
        if download:
            return send_file(
                audio_buffer,
                as_attachment=True,
                download_name='tts_output.mp3',
                mimetype='audio/mpeg'
            )
        
        audio_base64 = base64.b64encode(audio_buffer.read()).decode('utf-8')
        return jsonify({
            'success': True,
            'audio_data': f"data:audio/mpeg;base64,{audio_base64}",
            'text': text,
            'language': lang
        })
        
    except Exception as e:
        logger.error(f"API Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@main.route('/languages')
def get_languages():
    languages = {
        'id': 'Bahasa Indonesia',
    }
    return jsonify(languages)