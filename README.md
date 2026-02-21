# 📄 Document Summarizer via Google Drive Integration

A Flask web application that connects to a Google Drive folder, downloads documents (PDF, DOCX, TXT), extracts their text, and summarizes each using OpenAI GPT. Results are displayed in a styled web interface and can be exported as CSV or PDF.

---

## 🗂️ Project Structure

```
doc-summarizer/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── credentials.json        # (you provide) OAuth2 credentials from Google Cloud
├── token.json              # (auto-generated) Stored OAuth token
├── templates/
│   └── index.html          # Web UI
└── utils/
    ├── drive.py            # Google Drive OAuth2 + file listing/download
    ├── parser.py           # Text extraction (PDF, DOCX, TXT)
    └── summarizer.py       # OpenAI GPT summarization
```

---

## ⚙️ Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/Priyansh1401/doc-summarizer.git
cd doc-summarizer
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up Google Drive API

1. Go to [Google Cloud Console](https://console.cloud.google.com/).
2. Create a new project (or use an existing one).
3. Navigate to **APIs & Services → Library** and enable **Google Drive API**.
4. Go to **APIs & Services → Credentials** → **Create Credentials → OAuth 2.0 Client ID**.
5. Choose **Desktop app**, give it a name, and click **Create**.
6. Download the JSON file and save it as **`credentials.json`** in the project root.

### 5. Set your OpenAI API key

```bash
# Linux / macOS
export OPENAI_API_KEY="sk-..."

# Windows (Command Prompt)
set OPENAI_API_KEY=sk-...
```

> **Note:** If `OPENAI_API_KEY` is not set, the app falls back to a simple extractive summary (first few sentences). All features still work.

### 6. Run the application

```bash
python app.py
```

On first run, a browser window will open asking you to authorize Google Drive access. After approval, a `token.json` file is saved for future runs (no re-auth needed).

### 7. Use the app

1. Open [http://localhost:5000](http://localhost:5000) in your browser.
2. Paste a **Google Drive Folder ID** (from the folder's URL: `drive.google.com/drive/folders/<FOLDER_ID>`), or leave blank to use Drive root.
3. Click **▶ Summarize Documents**.
4. View results in the styled table, then download as **CSV** or **PDF**.

---

## 📦 Supported File Types

| Format | Library Used |
|--------|-------------|
| `.pdf` | PyMuPDF (`fitz`) with pdfplumber fallback |
| `.docx` | python-docx |
| `.txt` | Built-in decode |
| Google Docs | Exported as plain text via Drive API |

---

## 🧠 How It Works

```
Google Drive API
      ↓
List files in folder  →  Download each file
      ↓
Extract text (PyMuPDF / python-docx / plain text)
      ↓
Send to OpenAI GPT-4o-mini for summarization
      ↓
Display in HTML table + export as CSV / PDF
```

---

## 🔒 Security Notes

- `credentials.json` and `token.json` are **never committed** to the repo (add them to `.gitignore`).
- The app requests **read-only** Drive scope (`drive.readonly`).

---

## 📋 .gitignore (recommended)

```
venv/
__pycache__/
*.pyc
credentials.json
token.json
.env
```

---

## 🛠️ Dependencies

| Package | Purpose |
|---------|---------|
| Flask | Web framework |
| google-api-python-client | Google Drive API |
| google-auth-oauthlib | OAuth2 flow |
| openai | GPT summarization |
| pymupdf | PDF text extraction |
| python-docx | DOCX text extraction |
| reportlab | PDF report generation |
| pdfplumber | PDF fallback parser |
