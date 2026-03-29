from flask import Flask, render_template, request, jsonify, Response, send_file
import requests
import io
from gtts import gTTS

app = Flask(__name__, template_folder='../templates', static_folder='../static')


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/speak')
def speak():
    """Text-to-Speech using gTTS — supports Urdu, Hindi, Arabic & 50+ languages."""
    text = request.args.get('text', '')
    lang = request.args.get('lang', 'en')

    if not text.strip():
        return Response(status=400)

    try:
        tts = gTTS(text=text, lang=lang, slow=False)
        audio_buffer = io.BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)

        return send_file(
            audio_buffer,
            mimetype='audio/mpeg',
            as_attachment=False,
            download_name='speech.mp3'
        )
    except Exception as e:
        print(f"TTS Error: {e}")
        return Response(status=500)


@app.route('/translate', methods=['POST'])
def translate():
    data = request.get_json()
    text = data.get('text', '')
    source = data.get('source', 'en')
    target = data.get('target', 'ur')

    if not text.strip():
        return jsonify({'translated': '', 'error': 'No text provided'})

    try:
        # Using MyMemory Translation API (free, no API key required)
        url = "https://api.mymemory.translated.net/get"
        params = {
            'q': text,
            'langpair': f'{source}|{target}'
        }
        response = requests.get(url, params=params, timeout=10)
        result = response.json()

        translated_text = result.get('responseData', {}).get('translatedText', '')

        if not translated_text:
            return jsonify({'translated': '', 'error': 'Translation failed'})

        return jsonify({'translated': translated_text})

    except requests.exceptions.Timeout:
        return jsonify({'translated': '', 'error': 'Request timed out. Please try again.'})
    except requests.exceptions.ConnectionError:
        return jsonify({'translated': '', 'error': 'Could not connect to translation service.'})
    except Exception as e:
        return jsonify({'translated': '', 'error': str(e)})


if __name__ == '__main__':
    app.run(debug=True)
