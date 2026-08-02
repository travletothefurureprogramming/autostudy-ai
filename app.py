from flask import Flask, render_template, request 
import os 
os.environ["PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK"] = "True"
from modules.pdf_parser import extract_text
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/", methods=["GET", "POST"]) 
def index():
    if request.method == "POST":
        file = request.files["pdf"]

        if file:

            path = os.path.join(UPLOAD_FOLDER, file.filename) 
            file.save(path)

            text = extract_text(path)

            return render_template(
                "document.html",
                filename=file.filename, 
                text=text[:5000]
            )

    return render_template("index.html")

if __name__ == "__main__": 
    app.run(host="0.0.0.0",debug=True)