import os
import csv
import io
from flask import Flask, render_template, jsonify, send_file, request
from utils.drive import list_drive_files, download_file
from utils.parser import extract_text
from utils.summarizer import summarize_text

app = Flask(__name__)

SUMMARIES_CACHE = []


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/summarize", methods=["POST"])
def summarize():
    global SUMMARIES_CACHE
    folder_id = request.json.get("folder_id", "")

    try:
        files = list_drive_files(folder_id)
    except Exception as e:
        return jsonify({"error": f"Google Drive error: {str(e)}"}), 500

    results = []
    for file in files:
        try:
            content, mime = download_file(file["id"])
            text = extract_text(content, mime, file["name"])
            summary = summarize_text(text, file["name"])
            results.append({
                "name": file["name"],
                "id": file["id"],
                "mime": mime,
                "summary": summary,
                "link": f"https://drive.google.com/file/d/{file['id']}/view"
            })
        except Exception as e:
            results.append({
                "name": file["name"],
                "id": file["id"],
                "mime": "",
                "summary": f"Error processing file: {str(e)}",
                "link": f"https://drive.google.com/file/d/{file['id']}/view"
            })

    SUMMARIES_CACHE = results
    return jsonify({"results": results})


@app.route("/api/download/csv")
def download_csv():
    if not SUMMARIES_CACHE:
        return jsonify({"error": "No summaries available. Run summarization first."}), 400

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=["name", "summary", "link"])
    writer.writeheader()
    for item in SUMMARIES_CACHE:
        writer.writerow({
            "name": item["name"],
            "summary": item["summary"],
            "link": item["link"]
        })

    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode()),
        mimetype="text/csv",
        as_attachment=True,
        download_name="summaries.csv"
    )


@app.route("/api/download/pdf")
def download_pdf():
    if not SUMMARIES_CACHE:
        return jsonify({"error": "No summaries available. Run summarization first."}), 400

    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.enums import TA_LEFT, TA_CENTER

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4,
                                rightMargin=2*cm, leftMargin=2*cm,
                                topMargin=2*cm, bottomMargin=2*cm)

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle('Title', parent=styles['Title'],
                                     fontSize=20, spaceAfter=20, textColor=colors.HexColor("#1a1a2e"))
        heading_style = ParagraphStyle('Heading', parent=styles['Heading2'],
                                       fontSize=13, textColor=colors.HexColor("#16213e"), spaceAfter=6)
        body_style = ParagraphStyle('Body', parent=styles['Normal'],
                                    fontSize=10, leading=14, textColor=colors.HexColor("#333333"))
        link_style = ParagraphStyle('Link', parent=styles['Normal'],
                                    fontSize=9, textColor=colors.HexColor("#0066cc"))

        story = [
            Paragraph("Document Summaries Report", title_style),
            Spacer(1, 0.3*cm),
        ]

        for i, item in enumerate(SUMMARIES_CACHE, 1):
            story.append(Paragraph(f"{i}. {item['name']}", heading_style))
            story.append(Paragraph(item['summary'], body_style))
            story.append(Paragraph(f"<a href='{item['link']}'>Open in Google Drive</a>", link_style))
            story.append(Spacer(1, 0.5*cm))

        doc.build(story)
        buffer.seek(0)
        return send_file(buffer, mimetype="application/pdf",
                         as_attachment=True, download_name="summaries.pdf")

    except ImportError:
        return jsonify({"error": "reportlab not installed. Run: pip install reportlab"}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
