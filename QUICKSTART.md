#  Quick Start Guide

Get up and running with the PDF to Excel Extractor in 5 minutes!

## 5-Minute Setup

### Step 1: Get Your API Key (2 minutes)

1. Visit [Google AI Studio](https://aistudio.google.com/)
2. Sign in with your Google account
3. Click "Get API Key" → "Create API Key"
4. Copy your API key

### Step 2: Install (1 minute)

```bash
# Clone the repository
git clone <your-repo-url>
cd pdf-to-excel-extractor

# Run setup script
chmod +x setup.sh
./setup.sh
```

Or manually:

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Set API Key (30 seconds)

```bash
export GEMINI_API_KEY="your-api-key-here"
```

**Windows users:**
```cmd
set GEMINI_API_KEY=your-api-key-here
```

### Step 4: Run (1 minute)

```bash
python pdf_extractor.py "Data Input.pdf" output.xlsx
```

Done! Check `output.xlsx` for results.

---

## 📝 Common Usage Patterns

### Extract Single PDF

```bash
python pdf_extractor.py input.pdf output.xlsx
```

### Use Default Output Name

```bash
python pdf_extractor.py input.pdf
# Creates output.xlsx automatically
```

### Pass API Key Directly

```bash
python pdf_extractor.py input.pdf --api-key "YOUR_KEY"
```

### Test Your Installation

```bash
# Run all demos
python demo.py

# Validate output
python test_extractor.py output.xlsx
```

---

## 🎯 Real-World Examples

### Example 1: Resume/CV Extraction

```bash
python pdf_extractor.py "John_Doe_Resume.pdf" john_resume.xlsx
```

**Output:**
- Structured personal info (name, contact, DOB)
- Education history with grades
- Work experience with dates
- Skills with proficiency levels
- Certifications with scores

### Example 2: Invoice Processing

```bash
python pdf_extractor.py "Invoice_2024.pdf" invoice_data.xlsx
```

**Output:**
- Invoice numbers and dates
- Vendor information
- Line items with prices
- Tax calculations
- Payment terms

### Example 3: Research Paper Data

```bash
python pdf_extractor.py "Research_Paper.pdf" paper_data.xlsx
```

**Output:**
- Title and authors
- Abstract key points
- Methodology details
- Results and findings
- References

---

## 🔧 Troubleshooting

### "API key not found"

```bash
# Make sure it's exported
export GEMINI_API_KEY="your-key"

# Verify it's set
echo $GEMINI_API_KEY
```

### "No text extracted"

Your PDF might be image-based. Try:

```bash
# Install OCR tools
pip install pytesseract

# Preprocess with OCR first
# (Coming in next version)
```

### "JSON parsing error"

The AI returned invalid JSON. Solution:

1. Retry (code auto-retries 3 times)
2. Check PDF complexity
3. Try smaller PDFs first

### Need More Help?

```bash
# Get command help
python pdf_extractor.py --help

# Run diagnostics
python demo.py

# Validate output
python test_extractor.py output.xlsx
```

---

## 📊 Understanding the Output

### Output Structure

```
┌──────────────┬──────────────────┬──────────────────────────────┐
│ Key          │ Value            │ Comments                     │
├──────────────┼──────────────────┼──────────────────────────────┤
│ Name         │ John Doe         │                              │
│ Birth Date   │ Jan 15, 1990     │                              │
│ Birth Date   │ 1990-01-15       │ for easy parsing             │
│ Education    │ B.Tech           │                              │
│ University   │ MIT              │ prestigious institution      │
│ GPA          │ 9.2/10           │ exceptional academic record  │
└──────────────┴──────────────────┴──────────────────────────────┘
```

### Key Features

- **Multiple entries**: Same key can appear multiple times (e.g., Birth Date in different formats)
- **Truncated keys**: Keys limited to ~10-12 chars to match your format
- **Concise values**: Values kept short (~15-20 chars)
- **Context comments**: Explanatory notes added automatically

---

## 🎨 Customization Tips

### Adjust Truncation

Edit `pdf_extractor.py`:

```python
# Line ~250 in create_extraction_prompt()
Keys: max 10-12 characters  # Change to your preference
Values: max 15-20 characters # Change to your preference
```

### Change Retry Behavior

```python
# Line ~30 in __init__()
self.max_retries = 3     # Increase for flaky connections
self.retry_delay = 2     # Seconds between retries
```

### Modify AI Temperature

```python
# Line ~130 in call_gemini_api()
"temperature": 0.05,  # Lower = more consistent, Higher = more creative
```

---

## 📱 Integration Examples

### Use in Python Script

```python
from pdf_extractor import PDFToExcelExtractor

# Initialize
extractor = PDFToExcelExtractor()

# Process file
success = extractor.process("input.pdf", "output.xlsx")

if success:
    print("Extraction completed!")
```

### Batch Processing

```python
import os
from pdf_extractor import PDFToExcelExtractor

extractor = PDFToExcelExtractor()

# Process all PDFs in folder
for filename in os.listdir("pdfs/"):
    if filename.endswith(".pdf"):
        input_path = f"pdfs/{filename}"
        output_path = f"outputs/{filename.replace('.pdf', '.xlsx')}"
        extractor.process(input_path, output_path)
```

### Flask Web API

```python
from flask import Flask, request, send_file
from pdf_extractor import PDFToExcelExtractor

app = Flask(__name__)

@app.route('/extract', methods=['POST'])
def extract():
    pdf_file = request.files['pdf']
    pdf_file.save("temp.pdf")
    
    extractor = PDFToExcelExtractor()
    extractor.process("temp.pdf", "temp.xlsx")
    
    return send_file("temp.xlsx")
```

---

## 🎓 Best Practices

### 1. Start Small

Test with 1-2 page PDFs first before processing large documents.

### 2. Check Output Quality

Always validate the first few extractions:

```bash
python test_extractor.py output.xlsx
```

### 3. Preserve API Key Security

Never commit API keys to Git:

```bash
# Add to .gitignore
echo "*.key" >> .gitignore
echo ".env" >> .gitignore
```

### 4. Handle Errors Gracefully

```python
try:
    success = extractor.process(pdf_path, excel_path)
except FileNotFoundError:
    print("PDF not found")
except ValueError:
    print("Invalid PDF or no text")
```

### 5. Monitor API Usage

- Free tier: 60 requests/minute
- Track your usage at [AI Studio](https://aistudio.google.com/)

---



1. ✅ **Test with your own PDFs**
   ```bash
   python pdf_extractor.py your_file.pdf
   ```

2. ✅ **Run the demo suite**
   ```bash
   python demo.py
   ```

3. ✅ **Integrate into your workflow**
   - Add to CI/CD pipeline
   - Create batch processing scripts
   - Build web interface

4. ✅ **Contribute improvements**
   - Add OCR support
   - Improve prompts
   - Add new features

---

## 📞 Getting Help

- **Documentation**: See [README.md](README.md) for full details
- **Issues**: Create a GitHub issue
- **Demo**: Schedule a screenshare session

---


```bash
python pdf_extractor.py "Data Input.pdf" output.xlsx
```