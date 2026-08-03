from flask import Flask, render_template, request 
import os 
from modules.pdf_parser import extract_text 
from modules.ai import explain 

app = Flask(__name__) 

UPLOAD_FOLDER = "uploads" 
os.makedirs(UPLOAD_FOLDER, exist_ok=True) 

@app.route("/", methods=["GET", "POST"]) 
def index(): 
    if request.method == "POST": 
        file = request.files.get("pdf") 
        if file and file.filename.endswith(".pdf"): 
            path = os.path.join(UPLOAD_FOLDER, file.filename) 
            file.save(path) 

            text = extract_text(path) 
            summary = explain(text[:1500]) 

            return render_template("document.html", filename=file.filename, summary=summary, text=text[:3000]) 

    return render_template("index.html") 

if __name__ == "__main__": 
    app.run(host="0.0.0.0", debug=True)