# How to Submit - UIDAI Data Hackathon 2026

## Step-by-Step Submission Guide

### Prerequisites

1. **Run the complete pipeline** to generate all outputs:
   ```bash
   python src/run_pipeline.py
   ```
   This will generate all visualizations, tables, and analysis results.

2. **Install PDF generation dependency**:
   ```bash
   pip install reportlab
   ```

### Step 1: Generate PDF Report

```bash
python src/generate_pdf_report.py
```

This will create `UIDAI_Hackathon_2026_Report.pdf` in the repository root.

**Check file size:**
- The script will warn you if the PDF exceeds 25 MB
- If it does, you may need to:
  - Reduce image DPI in visualization modules
  - Remove some less critical visualizations
  - Compress images

### Step 2: Prepare Submission Text

Open `SUBMISSION_TEXT.md` and copy:

1. **Idea/Concept** (max 1000 characters)
   - Copy the text from section 1
   - Verify character count (should be ≤ 1000)

2. **Project Description** (max 2000 characters)
   - Copy the text from section 2
   - Verify character count (should be ≤ 2000)

### Step 3: Prepare Student ID

1. Scan or take a photo of your student ID card
2. Convert to PDF (use online tools or print to PDF)
3. Ensure file size is ≤ 8 MB
4. If too large, compress the PDF or reduce image quality

### Step 4: Upload to Hackathon Portal

Go to the hackathon submission portal and fill in:

1. **Idea/Concept** (text field, max 1000 characters)
   - Paste from `SUBMISSION_TEXT.md` section 1

2. **Project Description** (text field, max 2000 characters)
   - Paste from `SUBMISSION_TEXT.md` section 2

3. **Project Report** (file upload, up to 25 MB)
   - Upload: `UIDAI_Hackathon_2026_Report.pdf`

4. **Student ID** (file upload, up to 8 MB)
   - Upload your student ID PDF

### Step 5: Verify Submission

Before final submission, verify:

- [ ] PDF report is generated and under 25 MB
- [ ] PDF contains all visualizations
- [ ] PDF is readable and professional
- [ ] Idea/Concept text is ≤ 1000 characters
- [ ] Project Description is ≤ 2000 characters
- [ ] Student ID PDF is under 8 MB
- [ ] All required fields are filled

### Troubleshooting

**PDF too large (>25 MB):**
- Reduce DPI in visualization modules (change 300 to 150)
- Remove some visualizations from PDF generator
- Compress the PDF using online tools

**Missing visualizations:**
- Ensure you've run the complete pipeline: `python src/run_pipeline.py`
- Check that `outputs/figures/` contains all PNG files
- Re-run PDF generation: `python src/generate_pdf_report.py`

**Character count issues:**
- Use a character counter tool
- Trim text if needed while preserving key information
- Ensure no extra spaces or line breaks

### Quick Checklist

- [ ] Pipeline run complete (`python src/run_pipeline.py`)
- [ ] PDF generated (`python src/generate_pdf_report.py`)
- [ ] PDF size checked (< 25 MB)
- [ ] Submission text prepared (from `SUBMISSION_TEXT.md`)
- [ ] Student ID PDF ready (< 8 MB)
- [ ] All fields ready for portal upload

---

## Submission Portal Fields Summary

| Field | Type | Limit | Content |
|-------|------|-------|---------|
| Idea/Concept | Text | 1000 chars | From `SUBMISSION_TEXT.md` section 1 |
| Project Description | Text | 2000 chars | From `SUBMISSION_TEXT.md` section 2 |
| Project Report | PDF | 25 MB | `UIDAI_Hackathon_2026_Report.pdf` |
| Student ID | PDF | 8 MB | Your student ID card PDF |

---

**Good luck with your submission!**





