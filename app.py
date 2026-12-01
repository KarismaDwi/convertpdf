
from flask import Flask, render_template, request, send_file
from pdf2docx import Converter
from werkzeug.utils import secure_filename
import tempfile
import os
import shutil

app = Flask(__name__)

app.config['MAX_CONTENT_LENGTH'] = 25 * 1024 * 1024


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/convert', methods=['POST'])
def convert():

    file = request.files.get('file')

    if not file or file.filename == '':
        return 'Silakan pilih file PDF terlebih dahulu!', 400

    filename = secure_filename(file.filename)

    if not filename.lower().endswith('.pdf'):
        return 'Format file harus PDF!', 400

    temp_dir = tempfile.mkdtemp()

    try:

        input_path = os.path.join(temp_dir, filename)
        output_path = os.path.join(temp_dir, 'hasil-konversi.docx')

        file.save(input_path)

        cv = Converter(input_path)
        cv.convert(output_path)
        cv.close()

        if not os.path.exists(output_path):
            raise Exception('File gagal dikonversi!')

        response = send_file(
            output_path,
            as_attachment=True,
            download_name='hasil-konversi.docx'
        )

        response.call_on_close(
            lambda: shutil.rmtree(temp_dir, ignore_errors=True)
        )

        return response

    except Exception as e:

        shutil.rmtree(temp_dir, ignore_errors=True)

        return f'Gagal mengonversi PDF: {str(e)}', 400


@app.errorhandler(413)
def file_too_large(e):
    return 'Ukuran file maksimal 25 MB!', 413


if __name__ == '__main__':
    app.run(debug=True)
