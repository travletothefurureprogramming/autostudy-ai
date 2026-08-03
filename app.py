from flask import Flask, render_template, request 
import os 
from modules.pdf_parser import extract_text 
from modules.ai import explain, generate_flashcards 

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

            base_name = os.path.splitext(file.filename)[0]
            txt_path = os.path.join(UPLOAD_FOLDER, f"{base_name}.txt")
            with open(txt_path, "w", encoding="utf-8") as f:
                f.write(text)

            return render_template("document.html", filename=file.filename, summary=summary, text=text[:3000]) 

    return render_template("index.html") 

@app.route('/flashcards/<filename>')
def flashcards(filename):
    base_name = os.path.splitext(filename)[0]
    txt_path = os.path.join(UPLOAD_FOLDER, f"{base_name}.txt")
    
    if os.path.exists(txt_path):
        with open(txt_path, "r", encoding="utf-8") as f:
            text = f.read()
    else:
        path = os.path.join(UPLOAD_FOLDER, filename)
        text = extract_text(path)
    
    cards = generate_flashcards(text)
    
    return render_template('flashcards.html', filename=filename, cards=cards)

if __name__ == "__main__": 
    app.run(host="0.0.0.0", debug=True)