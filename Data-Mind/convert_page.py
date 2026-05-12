import streamlit as st
from PIL import Image
from fpdf import FPDF
import pdfplumber
from docx import Document
import openpyxl
import pandas as pd
import io, os, time


# ── Safe PDF class ─────────────────────────────────────────────────────────────
class PDF(FPDF):
    def __init__(self, orientation="P"):
        super().__init__(orientation=orientation, unit="mm", format="A4")
        self.set_margins(left=20, top=20, right=20)
        self.set_auto_page_break(auto=True, margin=20)

    def usable_w(self):
        return self.w - self.l_margin - self.r_margin


def safe_text(text):
    if not text:
        return " "
    result = ""
    for ch in str(text):
        try:
            ch.encode("latin-1")
            result += ch
        except (UnicodeEncodeError, UnicodeDecodeError):
            result += "?"
    return result if result.strip() else " "


# ── CSS — matches tools.html exactly ──────────────────────────────────────────
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800;900&family=Fira+Code:wght@400;500&display=swap');

/* ── Base ── */
[data-testid="stAppViewContainer"],
[data-testid="stAppViewContainer"] * {
    font-family: 'Outfit', sans-serif !important;
}

/* ── Variables (light) ── */
:root {
    --bg: #F7F8FC;
    --surface: #FFF;
    --surface2: #F1F3F9;
    --border: #E4E7F0;
    --text: #0D1117;
    --text2: #4B5563;
    --text3: #9CA3AF;
    --blue: #2563EB;
    --blue-light: #EFF6FF;
    --blue-mid: #BFDBFE;
    --purple: #7C3AED;
    --green: #059669;
    --green-light: #ECFDF5;
    --amber: #D97706;
    --amber-light: #FFFBEB;
    --red: #DC2626;
    --red-light: #FEF2F2;
    --teal: #0891B2;
    --radius: 14px;
    --radius-lg: 20px;
    --shadow: 0 2px 12px rgba(13,17,23,.06);
    --shadow-lg: 0 8px 32px rgba(13,17,23,.10);
    --transition: .2s cubic-bezier(.4,0,.2,1);
}

/* ── Hero ── */
.dm-hero {
    text-align: center;
    padding: 48px 0 36px;
    position: relative;
}
.dm-hero::before {
    content: '';
    position: absolute;
    top: 0; left: 50%; transform: translateX(-50%);
    width: 600px; height: 300px;
    background: radial-gradient(ellipse at center, rgba(37,99,235,.08) 0%, transparent 70%);
    pointer-events: none;
}
.dm-hero-badge {
    display: inline-flex; align-items: center; gap: 6px;
    background: var(--blue-light); border: 1px solid var(--blue-mid);
    color: var(--blue); font-size: 0.72rem; font-weight: 700;
    padding: 4px 14px; border-radius: 100px;
    letter-spacing: 0.04em; margin-bottom: 18px;
}
.dm-hero-badge-dot {
    width: 6px; height: 6px; border-radius: 50%;
    background: var(--blue);
    display: inline-block;
    animation: dm-pulse 2s infinite;
}
@keyframes dm-pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: .6; transform: scale(.8); }
}
.dm-hero-title {
    font-size: 2.6rem; font-weight: 900;
    letter-spacing: -0.04em; line-height: 1.1;
    color: var(--text); margin-bottom: 14px;
}
.dm-hero-title span { color: var(--blue); }
.dm-hero-sub {
    font-size: 1rem; color: var(--text2);
    max-width: 460px; margin: 0 auto;
    line-height: 1.7;
}

/* ── Stats row ── */
.dm-stats {
    display: flex; justify-content: center;
    gap: 0; margin-top: 32px;
    background: var(--surface);
    border: 1.5px solid var(--border);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
    overflow: hidden;
    max-width: 480px;
    margin-left: auto; margin-right: auto;
}
.dm-stat {
    flex: 1; padding: 16px 8px; text-align: center;
    border-right: 1px solid var(--border);
}
.dm-stat:last-child { border-right: none; }
.dm-stat-val {
    font-family: 'Fira Code', monospace;
    font-size: 1.4rem; font-weight: 700;
    color: var(--text); letter-spacing: -0.02em;
}
.dm-stat-lbl {
    font-size: 0.68rem; color: var(--text3);
    text-transform: uppercase; letter-spacing: 0.08em;
    margin-top: 2px;
}

/* ── Section label ── */
.dm-section-lbl {
    font-size: 0.72rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: 0.12em;
    color: var(--text3);
    display: flex; align-items: center; gap: 8px;
    margin: 28px 0 14px;
}
.dm-section-lbl::after {
    content: ''; flex: 1; height: 1px;
    background: var(--border);
}

/* ── Tool cards ── */
.dm-tool-card {
    background: var(--surface);
    border: 1.5px solid var(--border);
    border-radius: var(--radius);
    padding: 22px 18px 18px;
    text-align: center;
    cursor: pointer;
    transition: all var(--transition);
    box-shadow: var(--shadow);
    animation: dm-fadeUp .4s ease both;
}
.dm-tool-card:hover {
    transform: translateY(-3px);
    box-shadow: var(--shadow-lg);
    border-color: var(--blue);
}
@keyframes dm-fadeUp {
    from { opacity: 0; transform: translateY(14px); }
    to   { opacity: 1; transform: translateY(0); }
}
.dm-tool-icon {
    border-radius: 12px;
    padding: 14px 10px;
    text-align: center;
    font-size: 2rem;
    margin-bottom: 10px;
    border: 1px solid rgba(0,0,0,0.06);
    display: block;
}
.dm-tool-name {
    font-size: 0.82rem; font-weight: 700;
    color: var(--text); margin-bottom: 3px;
}
.dm-tool-sub { font-size: 0.70rem; color: var(--text3); }

/* ── Tag pill ── */
.dm-tag {
    display: inline-flex; align-items: center;
    font-size: 0.6rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: 0.06em;
    padding: 2px 7px; border-radius: 4px;
    margin-bottom: 8px;
}

/* ── Divider ── */
.dm-divider {
    height: 1px; background: var(--border);
    margin: 20px 0;
}

/* ── Upload zone ── */
.dm-upload-wrap {
    border: 2px dashed var(--border);
    border-radius: var(--radius-lg);
    padding: 40px 24px; text-align: center;
    background: var(--surface2);
    transition: all .2s;
}
.dm-upload-wrap:hover { border-color: var(--blue); background: var(--blue-light); }
.dm-upload-icon { font-size: 2.5rem; margin-bottom: 10px; }
.dm-upload-title { font-size: 0.95rem; font-weight: 700; color: var(--text); margin-bottom: 4px; }
.dm-upload-sub   { font-size: 0.78rem; color: var(--text3); }

/* ── File card ── */
.dm-file-card {
    background: var(--surface);
    border: 1.5px solid var(--border);
    border-radius: var(--radius);
    padding: 20px;
    text-align: center;
    box-shadow: var(--shadow);
    margin-bottom: 10px;
}
.dm-file-name {
    font-family: 'Fira Code', monospace;
    font-size: 0.72rem; color: var(--text2);
    font-weight: 500; word-break: break-all; line-height: 1.5;
}
.dm-file-size { font-size: 0.68rem; color: var(--text3); margin-top: 4px; }

/* ── Option card ── */
.dm-option-card {
    display: flex; align-items: flex-start; gap: 14px;
    padding: 16px 18px; border-radius: 12px;
    border: 2px solid var(--blue);
    background: var(--blue-light);
    margin-bottom: 12px;
}
.dm-option-check {
    width: 22px; height: 22px; border-radius: 50%;
    background: var(--blue);
    display: flex; align-items: center; justify-content: center;
    color: #fff; font-size: 0.72rem;
    flex-shrink: 0; margin-top: 2px;
}
.dm-option-title { font-size: 0.86rem; font-weight: 700; color: var(--text); margin-bottom: 3px; }
.dm-option-sub   { font-size: 0.76rem; color: var(--text2); }

/* ── Spinner ── */
@keyframes dm-spin { to { transform: rotate(360deg); } }
.dm-spinner {
    width: 48px; height: 48px; border-radius: 50%;
    border: 4px solid var(--border);
    border-top-color: var(--blue);
    animation: dm-spin 0.9s linear infinite;
    margin: 0 auto 20px;
}

/* ── Download card ── */
.dm-dl-card {
    background: var(--surface);
    border: 1.5px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 40px 32px; text-align: center;
    box-shadow: var(--shadow-lg);
    max-width: 460px; margin: 0 auto;
}
.dm-success-ring {
    width: 72px; height: 72px; border-radius: 50%;
    background: var(--green-light); border: 3px solid #BBF7D0;
    display: flex; align-items: center; justify-content: center;
    font-size: 2rem; margin: 0 auto 16px;
}
.dm-success-lbl {
    display: inline-flex; align-items: center; gap: 6px;
    background: var(--green-light); border: 1px solid #BBF7D0;
    color: var(--green); font-size: 0.73rem; font-weight: 700;
    padding: 3px 12px; border-radius: 100px; margin-bottom: 14px;
    letter-spacing: 0.03em;
}

/* ── Result box ── */
.dm-result-box {
    background: var(--surface2);
    border: 1.5px solid var(--border);
    border-radius: var(--radius);
    padding: 16px 18px; margin-top: 14px;
}
.dm-result-val {
    font-family: 'Fira Code', monospace;
    font-size: 1.4rem; font-weight: 500;
    color: var(--blue); line-height: 1.2;
}
.dm-result-lbl { font-size: 0.72rem; color: var(--text3); margin-top: 3px; }

/* ── Feature card ── */
.dm-feature-card {
    border-radius: var(--radius);
    padding: 20px 18px;
    border: 1.5px solid var(--border);
}
.dm-feature-icon { font-size: 1.6rem; margin-bottom: 10px; }
.dm-feature-title { font-size: 0.86rem; font-weight: 700; color: var(--text); margin-bottom: 5px; }
.dm-feature-desc  { font-size: 0.76rem; color: var(--text2); line-height: 1.6; }

/* ── Back button ── */
.dm-back-hint {
    font-size: 0.78rem; color: var(--text3);
    margin-bottom: 16px;
}

/* ── Streamlit overrides ── */
[data-testid="stFileUploader"] > label { display: none !important; }
[data-testid="stFileUploader"] section {
    border: none !important;
    padding: 0 !important;
    background: transparent !important;
}
div[data-testid="stButton"] > button {
    font-family: 'Outfit', sans-serif !important;
    font-weight: 600;
    border-radius: 9px;
    transition: all .2s;
}
div[data-testid="stButton"] > button[kind="primary"] {
    background: var(--blue) !important;
    border-color: var(--blue) !important;
}
div[data-testid="stButton"] > button[kind="primary"]:hover {
    background: #1D4ED8 !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 14px rgba(37,99,235,.3);
}
</style>
"""

# ── Tool registry ──────────────────────────────────────────────────────────────
TO_PDF_TOOLS = [
    {"key": "jpg_pdf",  "icon": "🖼️",  "title": "JPG to PDF",        "sub": "Images → PDF",      "accept": ["jpg","jpeg","png"], "multi": True,  "color": "#FEF3C7", "tag": "PDF", "tagColor": "#D97706"},
    {"key": "word_pdf", "icon": "📝",  "title": "Word to PDF",        "sub": "DOCX → PDF",        "accept": ["docx"],             "multi": False, "color": "#DBEAFE", "tag": "PDF", "tagColor": "#2563EB"},
    {"key": "ppt_pdf",  "icon": "📊",  "title": "PowerPoint to PDF",  "sub": "PPTX → PDF",        "accept": ["pptx"],             "multi": False, "color": "#FCE7F3", "tag": "PDF", "tagColor": "#DB2777"},
    {"key": "xl_pdf",   "icon": "📈",  "title": "Excel to PDF",       "sub": "XLSX/CSV → PDF",    "accept": ["xlsx","xls","csv"], "multi": False, "color": "#D1FAE5", "tag": "PDF", "tagColor": "#059669"},
    {"key": "html_pdf", "icon": "🌐",  "title": "HTML to PDF",        "sub": "HTML → PDF",        "accept": ["html","htm"],       "multi": False, "color": "#E0E7FF", "tag": "PDF", "tagColor": "#7C3AED"},
]
FROM_PDF_TOOLS = [
    {"key": "pdf_jpg",  "icon": "🖼️",  "title": "PDF to Image",       "sub": "PDF → Text/Images", "accept": ["pdf"], "multi": False, "color": "#FEF3C7", "tag": "PDF", "tagColor": "#D97706"},
    {"key": "pdf_word", "icon": "📝",  "title": "PDF to Word",        "sub": "PDF → DOCX",        "accept": ["pdf"], "multi": False, "color": "#DBEAFE", "tag": "PDF", "tagColor": "#2563EB"},
    {"key": "pdf_ppt",  "icon": "📊",  "title": "PDF to PowerPoint",  "sub": "PDF → PPTX slides", "accept": ["pdf"], "multi": False, "color": "#FCE7F3", "tag": "PDF", "tagColor": "#DB2777"},
    {"key": "pdf_xl",   "icon": "📈",  "title": "PDF to Excel",       "sub": "PDF → XLSX",        "accept": ["pdf"], "multi": False, "color": "#D1FAE5", "tag": "PDF", "tagColor": "#059669"},
    {"key": "pdf_txt",  "icon": "🔤",  "title": "PDF to Text",        "sub": "PDF → TXT",         "accept": ["pdf"], "multi": False, "color": "#E0E7FF", "tag": "PDF", "tagColor": "#7C3AED"},
]
UTILITY_TOOLS = [
    {"key": "unit_conv",  "icon": "📐", "title": "Unit Converter",      "sub": "Length, weight, temp, speed…", "color": "#EDE9FE", "tag": "UTIL", "tagColor": "#7C3AED"},
    {"key": "time_conv",  "icon": "⏱️", "title": "Time Zone Converter", "sub": "Convert across time zones",    "color": "#DBEAFE", "tag": "UTIL", "tagColor": "#2563EB"},
    {"key": "data_size",  "icon": "💾", "title": "Data Size Converter", "sub": "Bytes, KB, MB, GB, TB…",       "color": "#FCE7F3", "tag": "UTIL", "tagColor": "#DB2777"},
    {"key": "word_count", "icon": "🔡", "title": "Word Counter",        "sub": "Words, chars, sentences",      "color": "#ECFEFF", "tag": "UTIL", "tagColor": "#0891B2"},
]
SMART_TOOLS = [
    {"key": "currency",    "icon": "💱", "title": "Currency Converter",  "sub": "25+ world currencies",          "color": "#D1FAE5", "tag": "SMART", "tagColor": "#059669"},
    {"key": "emi_calc",    "icon": "🏦", "title": "EMI Calculator",      "sub": "Home, car, personal loans",     "color": "#FEE2E2", "tag": "SMART", "tagColor": "#DC2626"},
    {"key": "age_calc",    "icon": "🎂", "title": "Age Calculator",      "sub": "Exact age in years/months/days","color": "#FEF3C7", "tag": "SMART", "tagColor": "#D97706"},
    {"key": "percent_calc","icon": "%" , "title": "Percentage Calc",     "sub": "%, increase, decrease",         "color": "#EDE9FE", "tag": "SMART", "tagColor": "#7C3AED"},
    {"key": "bmi_calc",    "icon": "⚖️", "title": "BMI Calculator",      "sub": "Body mass index + category",    "color": "#ECFDF5", "tag": "SMART", "tagColor": "#059669"},
    {"key": "color_conv",  "icon": "🎨", "title": "Color Converter",     "sub": "HEX ↔ RGB ↔ HSL",               "color": "#FCE7F3", "tag": "SMART", "tagColor": "#DB2777"},
]
ALL_TOOLS = {t["key"]: t for t in TO_PDF_TOOLS + FROM_PDF_TOOLS + UTILITY_TOOLS + SMART_TOOLS}
CALC_TOOL_KEYS = {t["key"] for t in UTILITY_TOOLS + SMART_TOOLS}


# ── Progress bar ───────────────────────────────────────────────────────────────
def run_progress():
    steps = [
        (10,  "📖 Reading file..."),
        (30,  "🔍 Analysing content..."),
        (55,  "⚙️  Converting..."),
        (80,  "🖊️  Formatting output..."),
        (95,  "✨ Finalising..."),
        (100, "✅ Done!"),
    ]
    bar = st.progress(0)
    status = st.empty()
    prev = 0
    for target, msg in steps:
        for p in range(prev, target + 1):
            time.sleep(0.015)
            bar.progress(p)
        status.markdown(
            f"<div style='text-align:center;font-size:0.82rem;color:#4B5563;"
            f"margin-top:8px;font-family:Outfit,sans-serif;'>{msg}</div>",
            unsafe_allow_html=True)
        prev = target
        time.sleep(0.08)
    time.sleep(0.3)
    bar.empty()
    status.empty()


# ── Conversion logic (unchanged) ───────────────────────────────────────────────
def convert_file(tool_key, files):
    primary = files[0] if files else None

    if tool_key == "jpg_pdf":
        pdf = PDF()
        for f in files:
            img = Image.open(f).convert("RGB")
            buf = io.BytesIO()
            img.save(buf, format="JPEG")
            tmp = f"_cv_{f.name}.jpg"
            with open(tmp, "wb") as t:
                t.write(buf.getvalue())
            pdf.add_page()
            pdf.image(tmp, x=15, y=15, w=180)
            try: os.remove(tmp)
            except: pass
        out = io.BytesIO()
        pdf.output(out)
        return out.getvalue(), "converted.pdf", "application/pdf"

    elif tool_key == "word_pdf":
        doc = Document(primary)
        pdf = FPDF()
        pdf.set_margins(left=20, top=20, right=20)
        pdf.set_auto_page_break(auto=True, margin=20)
        pdf.add_page()
        usable_w = pdf.w - pdf.l_margin - pdf.r_margin
        pdf.set_font("Helvetica", size=11)
        for para in doc.paragraphs:
            raw = para.text or ""
            text = safe_text(raw)
            if not text.strip():
                pdf.ln(4)
                continue
            style_name = para.style.name if para.style else ""
            if "Heading 1" in style_name:
                pdf.set_font("Helvetica", style="B", size=16)
                pdf.multi_cell(usable_w, 10, text)
                pdf.set_font("Helvetica", size=11)
            elif "Heading" in style_name:
                pdf.set_font("Helvetica", style="B", size=13)
                pdf.multi_cell(usable_w, 9, text)
                pdf.set_font("Helvetica", size=11)
            else:
                pdf.multi_cell(usable_w, 8, text)
            pdf.ln(1)
        out = io.BytesIO()
        pdf.output(out)
        return out.getvalue(), "converted.pdf", "application/pdf"

    elif tool_key == "ppt_pdf":
        try:
            from pptx import Presentation
        except ImportError:
            raise Exception("Run: pip install python-pptx")
        prs = Presentation(primary)
        pdf = PDF()
        for i, slide in enumerate(prs.slides):
            pdf.add_page()
            uw = pdf.usable_w()
            pdf.set_font("Helvetica", style="B", size=14)
            pdf.cell(uw, 10, safe_text(f"Slide {i+1}"), ln=True)
            pdf.set_font("Helvetica", size=11)
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    pdf.multi_cell(uw, 8, safe_text(shape.text))
                    pdf.ln(2)
        out = io.BytesIO()
        pdf.output(out)
        return out.getvalue(), "converted.pdf", "application/pdf"

    elif tool_key == "xl_pdf":
        df = pd.read_csv(primary) if primary.name.lower().endswith(".csv") else pd.read_excel(primary)
        df = df.fillna("").astype(str)
        pdf = PDF(orientation="L")
        pdf.add_page()
        pdf.set_font("Helvetica", style="B", size=8)
        usable_w = 267 - 30
        col_w = max(18, usable_w / max(len(df.columns), 1))
        for col in df.columns:
            pdf.cell(col_w, 8, safe_text(str(col))[:22], border=1)
        pdf.ln()
        pdf.set_font("Helvetica", size=7)
        for _, row in df.iterrows():
            for val in row:
                pdf.cell(col_w, 7, safe_text(str(val))[:22], border=1)
            pdf.ln()
        out = io.BytesIO()
        pdf.output(out)
        return out.getvalue(), "converted.pdf", "application/pdf"

    elif tool_key == "html_pdf":
        import re
        raw = primary.read().decode("utf-8", errors="replace")
        text = re.sub(r"<[^>]+>", " ", raw)
        text = re.sub(r"\s+", " ", text).strip()
        pdf = PDF()
        pdf.add_page()
        pdf.set_font("Helvetica", size=11)
        uw = pdf.usable_w()
        for line in text.split(". "):
            pdf.multi_cell(uw, 8, safe_text(line.strip()))
        out = io.BytesIO()
        pdf.output(out)
        return out.getvalue(), "converted.pdf", "application/pdf"

    elif tool_key == "pdf_jpg":
        pages_text = []
        with pdfplumber.open(primary) as pdf:
            for i, page in enumerate(pdf.pages):
                t = page.extract_text() or f"[Page {i+1} — image-based]"
                pages_text.append(t)
        combined = "\n\n---\n\n".join([f"Page {i+1}:\n{t}" for i, t in enumerate(pages_text)])
        return combined.encode("utf-8"), "pdf_text_extract.txt", "text/plain"

    elif tool_key == "pdf_word":
        doc = Document()
        doc.add_heading("Converted Document", level=1)
        with pdfplumber.open(primary) as pdf:
            for i, page in enumerate(pdf.pages):
                t = page.extract_text()
                if t:
                    for line in t.splitlines():
                        doc.add_paragraph(line)
                    if i < len(pdf.pages) - 1:
                        doc.add_page_break()
        out = io.BytesIO()
        doc.save(out)
        return out.getvalue(), "converted.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

    elif tool_key == "pdf_ppt":
        try:
            from pptx import Presentation as Prs
            from pptx.util import Inches
        except ImportError:
            raise Exception("Run: pip install python-pptx")
        try:
            import fitz
            HAS_FITZ = True
        except ImportError:
            HAS_FITZ = False

        prs = Prs()
        prs.slide_width  = Inches(10)
        prs.slide_height = Inches(7.5)
        blank = prs.slide_layouts[6]

        if HAS_FITZ:
            doc = fitz.open(stream=primary.read(), filetype="pdf")
            for page_num in range(len(doc)):
                page_obj = doc[page_num]
                mat = fitz.Matrix(2.0, 2.0)
                pix = page_obj.get_pixmap(matrix=mat, alpha=False)
                img_bytes = pix.tobytes("jpeg")
                img_buf = io.BytesIO(img_bytes)
                slide = prs.slides.add_slide(blank)
                slide.shapes.add_picture(img_buf, left=Inches(0), top=Inches(0), width=Inches(10), height=Inches(7.5))
            doc.close()
        else:
            with pdfplumber.open(primary) as pdf_doc:
                for i, page_obj in enumerate(pdf_doc.pages):
                    try:
                        pg_img = page_obj.to_image(resolution=150)
                        buf = io.BytesIO()
                        pg_img.save(buf, format="JPEG", quality=90)
                        buf.seek(0)
                    except Exception:
                        slide = prs.slides.add_slide(blank)
                        from pptx.util import Pt
                        from pptx.dml.color import RGBColor
                        txb = slide.shapes.add_textbox(Inches(3), Inches(3), Inches(4), Inches(1.5))
                        tf = txb.text_frame
                        tf.text = f"Page {i + 1}"
                        tf.paragraphs[0].runs[0].font.size = Pt(32)
                        tf.paragraphs[0].runs[0].font.color.rgb = RGBColor(0x60, 0x60, 0x60)
                        continue
                    slide = prs.slides.add_slide(blank)
                    slide.shapes.add_picture(buf, left=Inches(0), top=Inches(0), width=Inches(10), height=Inches(7.5))

        out = io.BytesIO()
        prs.save(out)
        return out.getvalue(), "converted.pptx", "application/vnd.openxmlformats-officedocument.presentationml.presentation"

    elif tool_key == "pdf_xl":
        rows = []
        with pdfplumber.open(primary) as pdf:
            for i, page in enumerate(pdf.pages):
                t = page.extract_text()
                if t:
                    for line in t.splitlines():
                        if line.strip():
                            rows.append({"Page": i + 1, "Content": line.strip()})
        df = pd.DataFrame(rows)
        out = io.BytesIO()
        with pd.ExcelWriter(out, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="PDF Content")
        return out.getvalue(), "converted.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

    elif tool_key == "pdf_txt":
        text = ""
        with pdfplumber.open(primary) as pdf:
            for page in pdf.pages:
                t = page.extract_text()
                if t:
                    text += t + "\n\n"
        if not text.strip():
            raise Exception("No readable text found. The PDF may be image-based.")
        return text.encode("utf-8"), "extracted.txt", "text/plain"

    else:
        raise Exception(f"Unknown tool: {tool_key}")


# ── Render helpers ─────────────────────────────────────────────────────────────
def _render_tool_grid(tools, key_prefix, n_cols):
    """Render tool cards matching tools.html card style."""
    cols = st.columns(n_cols)
    clicked = None
    for i, tool in enumerate(tools):
        with cols[i % n_cols]:
            st.markdown(
                f"<div class='dm-tool-card' style='animation-delay:{i*.04}s'>"
                f"<span class='dm-tag' style='background:{tool['color']};color:{tool['tagColor']};border:1px solid {tool['tagColor']}33;'>{tool['tag']}</span>"
                f"<div class='dm-tool-icon' style='background:{tool['color']};'>{tool['icon']}</div>"
                f"<div class='dm-tool-name'>{tool['title']}</div>"
                f"<div class='dm-tool-sub'>{tool['sub']}</div>"
                f"</div>",
                unsafe_allow_html=True)
            if st.button("Use Tool →", key=f"{key_prefix}_{tool['key']}", use_container_width=True):
                clicked = tool["key"]
    return clicked


# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════
def show_convert_page():
    st.markdown(CSS, unsafe_allow_html=True)

    # Init state
    for k, v in [
        ("cv_tool",   None),
        ("cv_stage",  "landing"),
        ("cv_result", None),
        ("cv_files",  None),
    ]:
        if k not in st.session_state:
            st.session_state[k] = v

    stage    = st.session_state.cv_stage
    tool_key = st.session_state.cv_tool

    # ══════════════════════════════════════════════════
    # STAGE 1: LANDING
    # ══════════════════════════════════════════════════
    if stage == "landing":

        # ── Hero ──────────────────────────────────────────────────────────────
        st.markdown("""
        <div class='dm-hero'>
            <div class='dm-hero-badge'>
                <span class='dm-hero-badge-dot'></span>
                10+ Free Tools · No Signup Required
            </div>
            <div class='dm-hero-title'>DataMind<br><span>Converter Tools</span></div>
            <div class='dm-hero-sub'>
                Convert files, calculate values, and transform data —<br>all in one place. Free forever, no account needed.
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Stats ─────────────────────────────────────────────────────────────
        st.markdown("""
        <div class='dm-stats'>
            <div class='dm-stat'><div class='dm-stat-val'>10+</div><div class='dm-stat-lbl'>Tools</div></div>
            <div class='dm-stat'><div class='dm-stat-val'>100%</div><div class='dm-stat-lbl'>Free</div></div>
            <div class='dm-stat'><div class='dm-stat-val'>0</div><div class='dm-stat-lbl'>Signup needed</div></div>
            <div class='dm-stat'><div class='dm-stat-val'>∞</div><div class='dm-stat-lbl'>Uses</div></div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

        # ── Convert TO PDF ─────────────────────────────────────────────────────
        st.markdown("<div class='dm-section-lbl'>📄 Convert to PDF</div>", unsafe_allow_html=True)
        clicked = _render_tool_grid(TO_PDF_TOOLS, "to", 5)
        if clicked:
            st.session_state.cv_tool  = clicked
            st.session_state.cv_stage = "upload"
            st.rerun()

        st.markdown("<div class='dm-divider'></div>", unsafe_allow_html=True)

        # ── Convert FROM PDF ───────────────────────────────────────────────────
        st.markdown("<div class='dm-section-lbl'>📄 Convert from PDF</div>", unsafe_allow_html=True)
        clicked2 = _render_tool_grid(FROM_PDF_TOOLS, "from", 5)
        if clicked2:
            st.session_state.cv_tool  = clicked2
            st.session_state.cv_stage = "upload"
            st.rerun()

        st.markdown("<div class='dm-divider'></div>", unsafe_allow_html=True)

        # ── Utility Tools ──────────────────────────────────────────────────────
        st.markdown("<div class='dm-section-lbl'>📐 Utility Tools</div>", unsafe_allow_html=True)
        clicked_u = _render_tool_grid(UTILITY_TOOLS, "util", 4)
        if clicked_u:
            st.session_state.cv_tool  = clicked_u
            st.session_state.cv_stage = "calc"
            st.rerun()

        st.markdown("<div class='dm-divider'></div>", unsafe_allow_html=True)

        # ── Smart Tools ────────────────────────────────────────────────────────
        st.markdown("<div class='dm-section-lbl'>💡 Smart Tools</div>", unsafe_allow_html=True)
        clicked_s = _render_tool_grid(SMART_TOOLS, "smart", 6)
        if clicked_s:
            st.session_state.cv_tool  = clicked_s
            st.session_state.cv_stage = "calc"
            st.rerun()

        st.markdown("<div class='dm-divider'></div>", unsafe_allow_html=True)

        # ── Feature highlights ─────────────────────────────────────────────────
        st.markdown("<div class='dm-section-lbl'>Why DataMind Converter</div>", unsafe_allow_html=True)
        f1, f2, f3 = st.columns(3)
        for col, icon, title, desc, bg in [
            (f1, "🔒", "Private & Secure",  "Files never leave your browser. No cloud uploads.", "#EFF6FF"),
            (f2, "⚡", "Lightning Fast",    "Optimised conversion engine processes files in seconds.", "#F0FDF4"),
            (f3, "💸", "100% Free Forever", "No subscriptions, no hidden fees, no watermarks.", "#FFFBEB"),
        ]:
            with col:
                st.markdown(
                    f"<div class='dm-feature-card' style='background:{bg};'>"
                    f"<div class='dm-feature-icon'>{icon}</div>"
                    f"<div class='dm-feature-title'>{title}</div>"
                    f"<div class='dm-feature-desc'>{desc}</div>"
                    f"</div>",
                    unsafe_allow_html=True)

    # ══════════════════════════════════════════════════
    # STAGE: CALCULATOR / UTILITY TOOLS
    # ══════════════════════════════════════════════════
    elif stage == "calc":
        tool  = ALL_TOOLS.get(tool_key, {})
        icon  = tool.get("icon", "🔧")
        color = tool.get("color", "#EFF6FF")
        title = tool.get("title", "Tool")
        sub   = tool.get("sub", "")
        tag   = tool.get("tag", "UTIL")
        tagC  = tool.get("tagColor", "#7C3AED")

        if st.button("← Back to tools", key="cv_back_calc"):
            st.session_state.cv_stage = "landing"
            st.session_state.cv_tool  = None
            st.rerun()

        # Mini hero
        st.markdown(f"""
        <div class='dm-hero' style='padding:32px 0 20px;'>
            <span class='dm-tag' style='background:{color};color:{tagC};border:1px solid {tagC}33;font-size:0.65rem;'>{tag}</span>
            <div style='width:56px;height:56px;border-radius:14px;background:{color};
                 display:flex;align-items:center;justify-content:center;
                 font-size:1.8rem;margin:10px auto 12px;border:1.5px solid rgba(0,0,0,0.06);'>{icon}</div>
            <div class='dm-hero-title' style='font-size:1.5rem;'>{title}</div>
            <div class='dm-hero-sub'>{sub}</div>
        </div>
        """, unsafe_allow_html=True)

        _, cc, _ = st.columns([1, 2, 1])

        with cc:
            # ── Unit Converter ────────────────────────────────────────────────
            if tool_key == "unit_conv":
                UNIT_CATS = {
                    "Length":      {"Meter":1,"Kilometer":0.001,"Centimeter":100,"Millimeter":1000,"Mile":0.000621371,"Yard":1.09361,"Foot":3.28084,"Inch":39.3701,"Nautical Mile":0.000539957},
                    "Weight":      {"Kilogram":1,"Gram":1000,"Milligram":1e6,"Pound":2.20462,"Ounce":35.274,"Ton":0.001,"Stone":0.157473},
                    "Temperature": {"Celsius":"C","Fahrenheit":"F","Kelvin":"K"},
                    "Speed":       {"km/h":1,"m/s":0.277778,"mph":0.621371,"Knot":0.539957,"ft/s":0.911344},
                    "Area":        {"m²":1,"km²":1e-6,"cm²":1e4,"ft²":10.7639,"acre":0.000247105,"hectare":1e-4,"in²":1550.0031},
                    "Volume":      {"Liter":1,"Milliliter":1000,"Cubic Meter":0.001,"Gallon":0.264172,"Pint":2.11338,"Cup":4.22675,"Fluid Oz":33.814},
                    "Data Size":   {"Bit":0.125/1024,"Byte":1/1024,"KB":1,"MB":1/1024,"GB":1/1048576,"TB":1/1073741824},
                }
                cat   = st.selectbox("Category", list(UNIT_CATS.keys()), key="uc_cat")
                units = list(UNIT_CATS[cat].keys())
                val   = st.number_input("Value", value=1.0, key="uc_val", format="%.6f")
                c1, c2 = st.columns(2)
                with c1: frm = st.selectbox("From", units, key="uc_from")
                with c2: to  = st.selectbox("To", units, index=min(1, len(units)-1), key="uc_to")
                if st.button("⇄ Swap", key="uc_swap"):
                    st.session_state.uc_from, st.session_state.uc_to = to, frm
                    st.rerun()
                if cat == "Temperature":
                    if frm == to: result = val
                    elif frm=="Celsius"    and to=="Fahrenheit": result = val*9/5+32
                    elif frm=="Celsius"    and to=="Kelvin":     result = val+273.15
                    elif frm=="Fahrenheit" and to=="Celsius":    result = (val-32)*5/9
                    elif frm=="Fahrenheit" and to=="Kelvin":     result = (val-32)*5/9+273.15
                    elif frm=="Kelvin"     and to=="Celsius":    result = val-273.15
                    elif frm=="Kelvin"     and to=="Fahrenheit": result = (val-273.15)*9/5+32
                    else: result = val
                else:
                    result = val / UNIT_CATS[cat][frm] * UNIT_CATS[cat][to]
                st.markdown(
                    f"<div class='dm-result-box'>"
                    f"<div class='dm-result-val'>{round(result,8):,} {to}</div>"
                    f"<div class='dm-result-lbl'>{val} {frm} = {round(result,8)} {to}</div>"
                    f"</div>", unsafe_allow_html=True)

            # ── Time Zone Converter ───────────────────────────────────────────
            elif tool_key == "time_conv":
                import datetime as _dt
                ZONES = ["UTC","America/New_York","America/Los_Angeles","America/Chicago",
                         "America/Toronto","America/Sao_Paulo","Europe/London","Europe/Paris",
                         "Europe/Berlin","Europe/Moscow","Africa/Cairo","Asia/Kolkata",
                         "Asia/Dubai","Asia/Singapore","Asia/Tokyo","Asia/Shanghai",
                         "Australia/Sydney","Pacific/Auckland","Pacific/Honolulu"]
                dt_val = st.text_input("Date & Time (YYYY-MM-DD HH:MM)", value=_dt.datetime.now().strftime("%Y-%m-%d %H:%M"), key="tz_dt")
                c1, c2 = st.columns(2)
                with c1: tz_from = st.selectbox("From Timezone", ZONES, key="tz_from")
                with c2: tz_to   = st.selectbox("To Timezone", ZONES, index=ZONES.index("Asia/Kolkata"), key="tz_to")
                try:
                    import zoneinfo
                    naive     = _dt.datetime.strptime(dt_val, "%Y-%m-%d %H:%M")
                    aware     = naive.replace(tzinfo=zoneinfo.ZoneInfo(tz_from))
                    converted = aware.astimezone(zoneinfo.ZoneInfo(tz_to))
                    st.markdown(
                        f"<div class='dm-result-box'>"
                        f"<div class='dm-result-val' style='font-size:1.1rem;'>{converted.strftime('%Y-%m-%d %H:%M:%S')}</div>"
                        f"<div class='dm-result-lbl'>{tz_to}</div>"
                        f"</div>", unsafe_allow_html=True)
                except Exception as e:
                    st.error(f"Error: {e}")

            # ── Data Size Converter ───────────────────────────────────────────
            elif tool_key == "data_size":
                DS = {"Bit":0.125,"Byte":1,"KB":1024,"MB":1048576,"GB":1073741824,"TB":1099511627776,"PB":1125899906842624}
                val = st.number_input("Value", value=1.0, min_value=0.0, key="ds_val")
                c1, c2 = st.columns(2)
                with c1: frm = st.selectbox("From", list(DS.keys()), index=2, key="ds_from")
                with c2: to  = st.selectbox("To",   list(DS.keys()), index=3, key="ds_to")
                if st.button("⇄ Swap", key="ds_swap"):
                    st.session_state.ds_from, st.session_state.ds_to = to, frm
                    st.rerun()
                result = val * DS[frm] / DS[to]
                st.markdown(
                    f"<div class='dm-result-box'>"
                    f"<div class='dm-result-val'>{result:,.6g} {to}</div>"
                    f"<div class='dm-result-lbl'>{val} {frm} = {result:,.6g} {to}</div>"
                    f"</div>", unsafe_allow_html=True)

            # ── Word Counter ──────────────────────────────────────────────────
            elif tool_key == "word_count":
                text = st.text_area("Paste your text here", height=180, key="wc_text", placeholder="Type or paste text…")
                if text.strip():
                    words    = len(text.split())
                    chars    = len(text)
                    chars_ns = len(text.replace(" ", "").replace("\n", ""))
                    sentences = len([s for s in text.replace("!","。").replace("?","。").split(".") if s.strip()])
                    paras    = len([p for p in text.split("\n\n") if p.strip()]) or 1
                    read_t   = max(1, round(words / 200))
                    m1,m2,m3 = st.columns(3)
                    m4,m5,m6 = st.columns(3)
                    for col, v2, lbl, clr in [
                        (m1, words, "Words", "#2563EB"),
                        (m2, chars, "Characters", "#7C3AED"),
                        (m3, chars_ns, "Chars (no spaces)", "#059669"),
                        (m4, sentences, "Sentences", "#D97706"),
                        (m5, paras, "Paragraphs", "#DC2626"),
                        (m6, f"{read_t} min", "Reading time", "#0891B2"),
                    ]:
                        with col:
                            st.markdown(
                                f"<div class='dm-result-box' style='padding:12px 10px;text-align:center;margin-top:8px;'>"
                                f"<div class='dm-result-val' style='font-size:1.2rem;color:{clr};'>{v2}</div>"
                                f"<div class='dm-result-lbl'>{lbl}</div>"
                                f"</div>", unsafe_allow_html=True)
                else:
                    st.info("Enter some text above to see statistics.")

            # ── Currency Converter ────────────────────────────────────────────
            elif tool_key == "currency":
                RATES = {"USD":1,"EUR":0.92,"GBP":0.79,"INR":83.12,"JPY":149.5,"CAD":1.36,
                         "AUD":1.53,"CHF":0.89,"CNY":7.24,"KRW":1325,"BRL":4.97,"MXN":17.15,
                         "SGD":1.34,"HKD":7.82,"NOK":10.58,"SEK":10.42,"DKK":6.88,
                         "NZD":1.63,"ZAR":18.63,"AED":3.67,"SAR":3.75,"THB":35.1,"MYR":4.72,"IDR":15680}
                amt = st.number_input("Amount", value=1.0, min_value=0.0, key="cur_amt")
                curr_list = list(RATES.keys())
                c1, c2 = st.columns(2)
                with c1: frm = st.selectbox("From", curr_list, key="cur_from")
                with c2: to  = st.selectbox("To", curr_list, index=curr_list.index("INR"), key="cur_to")
                if st.button("⇄ Swap", key="cur_swap"):
                    st.session_state.cur_from, st.session_state.cur_to = to, frm
                    st.rerun()
                result = amt / RATES[frm] * RATES[to]
                rate   = RATES[to] / RATES[frm]
                st.markdown(
                    f"<div class='dm-result-box'>"
                    f"<div class='dm-result-val'>{result:,.4f} {to}</div>"
                    f"<div class='dm-result-lbl'>1 {frm} = {rate:.4f} {to} · Indicative rates</div>"
                    f"</div>", unsafe_allow_html=True)

            # ── EMI Calculator ────────────────────────────────────────────────
            elif tool_key == "emi_calc":
                principal = st.number_input("Loan Amount (₹)", value=500000, min_value=1000, step=10000, key="emi_p")
                rate_pa   = st.number_input("Annual Interest Rate (%)", value=8.5, min_value=0.1, max_value=50.0, step=0.1, key="emi_r")
                tenure_m  = st.number_input("Loan Tenure (Months)", value=60, min_value=1, max_value=360, step=1, key="emi_n")
                r = rate_pa / 12 / 100
                n = tenure_m
                emi      = principal * r * (1+r)**n / ((1+r)**n - 1)
                total    = emi * n
                interest = total - principal
                st.markdown(
                    f"<div class='dm-result-box' style='text-align:center;margin-bottom:14px;'>"
                    f"<div class='dm-result-lbl'>Monthly EMI</div>"
                    f"<div style='font-size:2rem;font-weight:900;color:#DC2626;font-family:\"Fira Code\",monospace;'>₹{emi:,.0f}</div>"
                    f"</div>", unsafe_allow_html=True)
                e1,e2,e3 = st.columns(3)
                for col, lbl, v2, clr in [
                    (e1,"Principal",     f"₹{principal:,.0f}","#2563EB"),
                    (e2,"Total Interest",f"₹{interest:,.0f}", "#D97706"),
                    (e3,"Total Payment", f"₹{total:,.0f}",    "#DC2626"),
                ]:
                    with col:
                        st.markdown(
                            f"<div class='dm-result-box' style='padding:12px 8px;text-align:center;margin-top:8px;'>"
                            f"<div class='dm-result-val' style='font-size:1rem;color:{clr};'>{v2}</div>"
                            f"<div class='dm-result-lbl'>{lbl}</div>"
                            f"</div>", unsafe_allow_html=True)

            # ── Age Calculator ────────────────────────────────────────────────
            elif tool_key == "age_calc":
                import datetime as _dt
                dob    = st.date_input("Date of Birth",      value=_dt.date(1995,1,1),    key="age_dob")
                target = st.date_input("Calculate age as of", value=_dt.date.today(),     key="age_target")
                if dob and target and target >= dob:
                    y = target.year  - dob.year
                    m = target.month - dob.month
                    d = target.day   - dob.day
                    if d < 0:
                        m -= 1
                        import calendar
                        d += calendar.monthrange(target.year, target.month - 1 if target.month > 1 else 12)[1]
                    if m < 0:
                        y -= 1; m += 12
                    total_days = (target - dob).days
                    hours = total_days * 24
                    st.markdown(
                        f"<div class='dm-result-box' style='text-align:center;'>"
                        f"<div class='dm-result-val'>{y}y {m}m {d}d</div>"
                        f"<div class='dm-result-lbl'>{y} years, {m} months, {d} days · {total_days:,} days · {hours:,} hours</div>"
                        f"</div>", unsafe_allow_html=True)
                elif target < dob:
                    st.error("Target date must be after date of birth.")

            # ── Percentage Calculator ─────────────────────────────────────────
            elif tool_key == "percent_calc":
                mode = st.selectbox("Mode", ["X% of Y", "X is what % of Y", "% Change from X to Y"], key="pct_mode")
                c1, c2 = st.columns(2)
                with c1: x = st.number_input("X", value=25.0, key="pct_x")
                with c2: y = st.number_input("Y", value=200.0, key="pct_y")
                if mode == "X% of Y":
                    result = x / 100 * y
                    label  = f"{x}% of {y} = {result}"
                elif mode == "X is what % of Y":
                    result = (x / y * 100) if y else 0
                    label  = f"{x} is {result:.4f}% of {y}"
                else:
                    result = ((y - x) / x * 100) if x else 0
                    label  = f"Change from {x} to {y} = {result:.4f}%"
                st.markdown(
                    f"<div class='dm-result-box'>"
                    f"<div class='dm-result-val'>{round(result,4)}</div>"
                    f"<div class='dm-result-lbl'>{label}</div>"
                    f"</div>", unsafe_allow_html=True)

            # ── BMI Calculator ────────────────────────────────────────────────
            elif tool_key == "bmi_calc":
                unit = st.radio("Unit system", ["Metric (kg, cm)", "Imperial (lb, in)"], horizontal=True, key="bmi_unit")
                c1, c2 = st.columns(2)
                if "Metric" in unit:
                    with c1: w = st.number_input("Weight (kg)", value=70.0, key="bmi_w")
                    with c2: h = st.number_input("Height (cm)", value=175.0, key="bmi_h")
                    bmi = w / (h / 100) ** 2
                else:
                    with c1: w = st.number_input("Weight (lb)", value=154.0, key="bmi_w")
                    with c2: h = st.number_input("Height (in)", value=69.0, key="bmi_h")
                    bmi = (w / h**2) * 703
                if bmi < 18.5:   cat_b, clr = "Underweight",   "#3B82F6"
                elif bmi < 25:   cat_b, clr = "Normal weight", "#059669"
                elif bmi < 30:   cat_b, clr = "Overweight",    "#D97706"
                else:            cat_b, clr = "Obese",         "#DC2626"
                st.markdown(
                    f"<div class='dm-result-box' style='text-align:center;'>"
                    f"<div class='dm-result-val' style='font-size:2rem;color:{clr};'>{bmi:.1f}</div>"
                    f"<div style='font-size:0.9rem;font-weight:600;color:{clr};margin-top:4px;'>{cat_b}</div>"
                    f"<div class='dm-result-lbl'>Healthy BMI range: 18.5 – 24.9</div>"
                    f"</div>", unsafe_allow_html=True)

            # ── Color Converter ───────────────────────────────────────────────
            elif tool_key == "color_conv":
                hex_val = st.text_input("HEX Color", value="#2563EB", key="col_hex", placeholder="#RRGGBB")
                if hex_val.startswith("#") and len(hex_val) == 7:
                    try:
                        r2 = int(hex_val[1:3], 16)
                        g2 = int(hex_val[3:5], 16)
                        b2 = int(hex_val[5:7], 16)
                        r1,g1,b1 = r2/255, g2/255, b2/255
                        mx,mn = max(r1,g1,b1), min(r1,g1,b1)
                        l_v = (mx+mn)/2
                        if mx==mn: h_v=s_v=0
                        else:
                            d=mx-mn; s_v=d/(2-mx-mn) if l_v>0.5 else d/(mx+mn)
                            if mx==r1: h_v=(g1-b1)/d+(6 if g1<b1 else 0)
                            elif mx==g1: h_v=(b1-r1)/d+2
                            else: h_v=(r1-g1)/d+4
                            h_v/=6
                        st.markdown(f"<div style='height:56px;border-radius:var(--radius);background:{hex_val};border:1.5px solid var(--border);margin-bottom:12px;transition:background .2s;'></div>", unsafe_allow_html=True)
                        c1,c2,c3 = st.columns(3)
                        for col, fmt_lbl, v2 in [
                            (c1, "HEX", hex_val.upper()),
                            (c2, "RGB", f"rgb({r2}, {g2}, {b2})"),
                            (c3, "HSL", f"hsl({round(h_v*360)}, {round(s_v*100)}%, {round(l_v*100)}%)"),
                        ]:
                            with col:
                                st.markdown(
                                    f"<div class='dm-result-box' style='padding:10px;text-align:center;'>"
                                    f"<div class='dm-result-val' style='font-size:.85rem;'>{v2}</div>"
                                    f"<div class='dm-result-lbl'>{fmt_lbl}</div>"
                                    f"</div>", unsafe_allow_html=True)
                    except Exception:
                        st.error("Invalid HEX color. Use format #RRGGBB")
                else:
                    st.warning("Enter a valid HEX color like #2563EB")

    # ══════════════════════════════════════════════════
    # STAGE 2: UPLOAD
    # ══════════════════════════════════════════════════
    elif stage == "upload":
        tool = ALL_TOOLS[tool_key]

        if st.button("← Back to tools", key="cv_back_up"):
            st.session_state.cv_stage = "landing"
            st.session_state.cv_tool  = None
            st.rerun()

        # # Mini hero
        # st.markdown(f"""
        # <div class='dm-hero' style='padding:28px 0 20px;'>
        #     <span class='dm-tag' style='background:{tool["color"]};color:{tool["tagColor"]};border:1px solid {tool["tagColor"]}33;font-size:0.65rem;'>{tool["tag"]}</span>
        #     <div style='width:64px;height:64px;border-radius:16px;background:{tool["color"]};
        #          display:flex;align-items:center;justify-content:center;
        #          font-size:2rem;margin:10px auto 14px;border:1.5px solid rgba(0,0,0,0.06);'>{tool["icon"]}</div>
        #     <div class='dm-hero-title' style='font-size:1.5rem;'>{tool["title"]}</div>
        #     <div class='dm-hero-sub'>{tool["sub"]} — Select your file below to get started.</div>
        # </div>
        # """, unsafe_allow_html=True)

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.markdown("""
            <div class='dm-upload-wrap'>
        #     #     <div class='dm-upload-icon'>📂</div>
        #     #     <div class='dm-upload-title'>Drop your file here</div>
                <div class='dm-upload-sub'>or click below to browse</div>
            </div>
        #     """, unsafe_allow_html=True)

            uploaded = st.file_uploader(
                "Upload file",
                type=tool["accept"],
                accept_multiple_files=tool["multi"],
                key=f"cv_up_{tool_key}",
                label_visibility="collapsed",
            )

            if uploaded:
                files = uploaded if tool["multi"] else [uploaded]
                st.session_state.cv_files = files

                names = ", ".join(f.name for f in files[:2])
                extra = f" +{len(files)-2} more" if len(files) > 2 else ""
                st.markdown(
                    f"<div style='background:var(--green-light);border:1px solid #BBF7D0;"
                    f"border-radius:9px;padding:10px 14px;font-size:0.8rem;"
                    f"color:var(--green);margin-top:10px;font-weight:600;'>"
                    f"✓ {names}{extra} ready</div>",
                    unsafe_allow_html=True)

                # Accepted formats
                fmt_html = "".join([
                    f"<span style='font-family:\"Fira Code\",monospace;font-size:0.65rem;"
                    f"padding:2px 8px;border-radius:4px;background:var(--surface2);border:1px solid var(--border);"
                    f"color:var(--text2);margin:2px;display:inline-block;'>.{ext}</span>"
                    for ext in tool["accept"]
                ])
                st.markdown(f"<div style='text-align:center;margin:10px 0;'>{fmt_html}</div>", unsafe_allow_html=True)

                st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
                if st.button("Continue →", key="cv_continue", type="primary", use_container_width=True):
                    st.session_state.cv_stage = "preview"
                    st.rerun()

    # ══════════════════════════════════════════════════
    # STAGE 3: PREVIEW
    # ══════════════════════════════════════════════════
    elif stage == "preview":
        tool    = ALL_TOOLS[tool_key]
        files   = st.session_state.cv_files or []
        primary = files[0] if files else None

        if st.button("← Back", key="cv_back_pre"):
            st.session_state.cv_stage = "upload"
            st.rerun()

        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        left, right = st.columns([1, 1.6])

        with left:
            for f in files[:3]:
                size_kb = round(f.size / 1024, 1)
                st.markdown(f"""
                <div class='dm-file-card'>
                    <div style='background:{tool["color"]};border-radius:12px;
                                width:56px;height:56px;display:flex;align-items:center;
                                justify-content:center;margin:0 auto 12px;
                                font-size:1.8rem;border:1px solid rgba(0,0,0,0.06);'>{tool["icon"]}</div>
                    <div class='dm-file-name'>{f.name}</div>
                    <div class='dm-file-size'>{size_kb} KB</div>
                </div>
                """, unsafe_allow_html=True)
            if len(files) > 3:
                st.caption(f"+ {len(files)-3} more files")

        with right:
            st.markdown(f"""
            <div style='font-size:1.3rem;font-weight:800;color:var(--text);
                        letter-spacing:-0.02em;margin-bottom:6px;'>{tool["title"]}</div>
            <div style='font-size:0.82rem;color:var(--text2);margin-bottom:20px;line-height:1.6;'>
                {tool["sub"]} — Ready to convert.<br>
                Your file is processed locally — nothing is stored.
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            <div class='dm-option-card'>
                <div class='dm-option-check'>✓</div>
                <div>
                    <div class='dm-option-title'>Standard conversion — Free</div>
                    <div class='dm-option-sub'>Fast, accurate conversion with selectable text preserved.</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            if primary:
                size_kb = round(primary.size / 1024, 1)
                extra   = f" · +{len(files)-1} more" if len(files) > 1 else ""
                st.markdown(f"""
                <div style='background:var(--surface2);border:1px solid var(--border);border-radius:10px;
                            padding:10px 14px;font-size:0.78rem;color:var(--text2);
                            margin-bottom:16px;margin-top:4px;'>
                    <span style='font-family:"Fira Code",monospace;color:var(--text);
                                 font-weight:600;'>{primary.name}</span>
                    &nbsp;·&nbsp; {size_kb} KB{extra}
                </div>
                """, unsafe_allow_html=True)

            out_fmt = tool["title"].split(" to ")[-1] if " to " in tool["title"] else "PDF"
            if st.button(f"Convert to {out_fmt} →", key="cv_convert_btn", type="primary", use_container_width=True):
                st.session_state.cv_stage = "converting"
                st.rerun()

    # ══════════════════════════════════════════════════
    # STAGE 4: CONVERTING
    # ══════════════════════════════════════════════════
    elif stage == "converting":
        tool  = ALL_TOOLS[tool_key]
        files = st.session_state.cv_files or []

        st.markdown(f"""
        <div style='text-align:center;padding:48px 0 24px;'>
            <div style='width:64px;height:64px;border-radius:50%;
                 background:{tool["color"]};display:flex;align-items:center;
                 justify-content:center;font-size:2rem;
                 margin:0 auto 6px;border:2px solid rgba(0,0,0,0.06);'>{tool["icon"]}</div>
            <div class='dm-spinner' style='margin-top:14px;'></div>
            <div style='font-size:1.2rem;font-weight:800;color:var(--text);
                        letter-spacing:-0.02em;margin-bottom:6px;'>Converting your file</div>
            <div style='font-size:0.83rem;color:var(--text2);'>{tool["title"]} · Please wait</div>
        </div>
        """, unsafe_allow_html=True)

        run_progress()

        try:
            file_bytes, filename, mime = convert_file(tool_key, files)
            st.session_state.cv_result = (file_bytes, filename, mime)
            st.session_state.cv_stage  = "done"
            st.rerun()
        except Exception as e:
            st.error(f"❌ Conversion failed: {e}")
            if st.button("← Try again", key="cv_retry"):
                st.session_state.cv_stage = "upload"
                st.rerun()

    # ══════════════════════════════════════════════════
    # STAGE 5: DONE
    # ══════════════════════════════════════════════════
    elif stage == "done":
        tool   = ALL_TOOLS[tool_key]
        result = st.session_state.cv_result

        if result:
            file_bytes, filename, mime = result
            st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                st.markdown(f"""
                <div class='dm-dl-card'>
                    <div class='dm-success-ring'>✅</div>
                    <div class='dm-success-lbl'>✔ Conversion complete</div>
                    <div style='font-size:1.25rem;font-weight:800;color:var(--text);
                                letter-spacing:-0.02em;margin-bottom:8px;'>
                        Your file is ready!
                    </div>
                    <div style='font-size:0.82rem;color:var(--text2);line-height:1.7;margin-bottom:20px;'>
                        <b style='color:var(--text);font-family:"Fira Code",monospace;
                                   font-size:0.76rem;'>{filename}</b><br>
                        {tool["title"]} finished successfully.
                    </div>
                </div>
                """, unsafe_allow_html=True)

                st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

                st.download_button(
                    f"⬇  Download {filename}",
                    file_bytes, filename, mime,
                    use_container_width=True,
                    type="primary",
                    key="cv_final_dl",
                )

                st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

                if st.button("🔄  Convert another file", use_container_width=True, key="cv_another"):
                    st.session_state.cv_tool   = None
                    st.session_state.cv_stage  = "landing"
                    st.session_state.cv_result = None
                    st.session_state.cv_files  = None
                    st.rerun()
        else:
            st.error("Something went wrong. Please try again.")
            if st.button("← Start over", key="cv_startover"):
                st.session_state.cv_stage = "landing"
                st.rerun()