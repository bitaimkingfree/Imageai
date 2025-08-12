from flask import Flask, request, jsonify, Response
from PIL import Image
import requests
import io
import os
from datetime import datetime

app = Flask(__name__)

# Add CORS headers
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
    return response

# Handle OPTIONS preflight
@app.route('/', methods=['OPTIONS'])
def handle_options():
    return Response(status=200)

# Main API route
@app.route('/', methods=['POST', 'GET'])
def main():
    if request.method == 'POST':
        try:
            prompt = request.form.get('prompt', '')
            model = request.form.get('model', 'turbo')
            size = request.form.get('size', '512x512')
            style = request.form.get('style', 'realistic')

            if not prompt:
                return jsonify(success=False, error="Prompt is required"), 400

            import time
            time.sleep(2)  # Simulate processing delay

            image_url = generate_placeholder_image(prompt, size)
            log_request(prompt, model, size, style)

            return jsonify({
                'success': True,
                'imageUrl': image_url,
                'prompt': prompt,
                'model': model,
                'size': size,
                'style': style,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
        except Exception as e:
            return jsonify(success=False, error=str(e)), 400

    elif request.method == 'GET':
        prompt = request.args.get('prompt', '')
        if not prompt:
            return jsonify(success=False, error="Prompt is required"), 400

        # Get image from Pollinations
        url = f"https://image.pollinations.ai/prompt/{requests.utils.quote(prompt)}"
        resp = requests.get(url)
        if resp.status_code != 200:
            return jsonify(success=False, error="Failed to fetch image"), 500

        original = Image.open(io.BytesIO(resp.content))
        width, height = original.size
        crop_height = height - 60
        cropped = original.crop((0, 0, width, crop_height))

        img_io = io.BytesIO()
        cropped.save(img_io, 'JPEG')
        img_io.seek(0)

        return Response(img_io, mimetype='image/jpeg')

    return jsonify(success=False, error="Method not allowed"), 405


def generate_placeholder_image(prompt, size):
    width, height = size.split('x')
    encoded_prompt = requests.utils.quote(prompt[:50])
    return f"https://via.placeholder.com/{width}x{height}/4f46e5/ffffff?text={encoded_prompt}"


def log_request(prompt, model, size, style):
    log_data = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'prompt': prompt,
        'model': model,
        'size': size,
        'style': style,
        'ip': request.remote_addr or 'unknown'
    }
    os.makedirs('logs', exist_ok=True)
    with open('logs/requests.log', 'a') as f:
        f.write(str(log_data) + "\n")


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)