from flask import Flask, request, render_template
import os
from werkzeug.utils import secure_filename
from resume_parser import ResumeParser

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        file = request.files['resume']
        if file:
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)

            # Parse the resume
            parser = ResumeParser(file_path)
            extracted_data = parser.parse()

            # Optional: Delete the uploaded file after parsing
            os.remove(file_path)

            return render_template('index.html', data=extracted_data)

    return render_template('index.html', data=None)

if __name__ == '__main__':
    if not os.path.exists('uploads'):
        os.makedirs('uploads')
    app.run(debug=True)
