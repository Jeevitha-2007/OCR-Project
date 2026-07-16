from flask import Flask, request, render_template_string, redirect, url_for
from PIL import Image
import pytesseract
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['SECRET_KEY'] = 'ocr-project-secret'

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

HTML_TEMPLATE = '''
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Smart OCR Studio</title>
  <style>
    :root { --bg:#07111f; --panel:#111b2d; --accent:#5ee7df; --accent2:#ff7a59; --text:#f4f7fb; --muted:#9fb0c9; }
    * { box-sizing: border-box; }
    body { margin:0; font-family: 'Segoe UI', Tahoma, sans-serif; background:linear-gradient(135deg, var(--bg), #182742 55%, #0e1728); color:var(--text); min-height:100vh; }
    .wrap { max-width:1100px; margin:0 auto; padding:24px; }
    .hero { background:linear-gradient(120deg, rgba(94,231,223,0.15), rgba(255,122,89,0.2)); border:1px solid rgba(255,255,255,0.13); border-radius:24px; padding:28px; box-shadow:0 20px 45px rgba(0,0,0,0.25); }
    .hero h1 { margin:0 0 8px; font-size:2rem; }
    .hero p { color:var(--muted); margin:0 0 18px; }
    .grid { display:grid; grid-template-columns: 1.1fr 0.9fr; gap:20px; margin-top:20px; }
    .panel { background:rgba(17,27,45,0.95); border:1px solid rgba(255,255,255,0.1); border-radius:20px; padding:20px; }
    .dropzone { border:2px dashed rgba(94,231,223,0.5); padding:24px; border-radius:16px; text-align:center; background:rgba(94,231,223,0.06); }
    .btn { background:linear-gradient(90deg, var(--accent), var(--accent2)); color:white; padding:12px 16px; border:none; border-radius:999px; cursor:pointer; font-weight:700; }
    input[type="file"] { margin-top:10px; }
    .result { white-space:pre-wrap; background:#06111f; color:#e8f7ff; padding:16px; border-radius:14px; min-height:220px; border:1px solid rgba(255,255,255,0.08); }
    .pill { display:inline-block; background:rgba(255,255,255,0.1); padding:6px 10px; border-radius:999px; font-size:0.9rem; color:#bfe8f7; margin-bottom:8px; }
    .msg { padding:12px 14px; border-radius:12px; margin-bottom:12px; }
    .msg.success { background:rgba(94,231,223,0.14); color:#bff7ef; }
    .msg.error { background:rgba(255,122,89,0.16); color:#ffc1af; }
    @media (max-width: 860px) { .grid { grid-template-columns:1fr; } }
  </style>
</head>
<body>
  <div class="wrap">
    <section class="hero">
      <span class="pill">Python + Flask + OCR</span>
      <h1>Smart OCR Reader</h1>
      <p>Upload an image or scanned document and extract the text instantly with a colorful, interactive experience.</p>
    </section>

    <div class="grid">
      <div class="panel">
        <form method="post" enctype="multipart/form-data" action="{{ url_for('upload') }}">
          <div class="dropzone">
            <h3>Choose an image or document</h3>
            <p>PNG, JPG, JPEG, and PDF files are supported.</p>
            <input type="file" name="file" accept="image/*,.pdf" required>
            <br><br>
            <button class="btn" type="submit">Extract Text</button>
          </div>
        </form>
      </div>
      <div class="panel">
        {% if message %}
          <div class="msg {{ message_type }}">{{ message }}</div>
        {% endif %}
        <h3>Extracted text</h3>
        <div class="result">{{ extracted_text if extracted_text else 'Your extracted text will appear here.' }}</div>
      </div>
    </div>
  </div>
</body>
</html>
'''

@app.route('/', methods=['GET'])
def index():
    return render_template_string(HTML_TEMPLATE, message=None, message_type='success', extracted_text='')

@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return render_template_string(HTML_TEMPLATE, message='No file selected.', message_type='error', extracted_text='')

    uploaded_file = request.files['file']
    if uploaded_file.filename == '':
        return render_template_string(HTML_TEMPLATE, message='Please choose a valid file.', message_type='error', extracted_text='')

    filename = secure_filename(uploaded_file.filename)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    uploaded_file.save(file_path)

    try:
        if filename.lower().endswith('.pdf'):
            text = 'PDF OCR is available with a PDF-capable backend. For now, upload a PNG/JPG image for full extraction.'
        else:
            img = Image.open(file_path)
            text = pytesseract.image_to_string(img)

        return render_template_string(HTML_TEMPLATE, message='Text extracted successfully!', message_type='success', extracted_text=text)
    except Exception as exc:
        return render_template_string(HTML_TEMPLATE, message=f'OCR failed: {exc}', message_type='error', extracted_text='')

if __name__ == '__main__':
    app.run(debug=True)
