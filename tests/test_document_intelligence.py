import os
import io
import shutil
import tempfile
import unittest
import pymupdf
import docx
from app import create_app
from config import Config
from utils.text_cleaner import clean_resume_text
from services.resume_structure import (
    extract_sections,
    identify_heading,
    normalize_heading_candidate,
    CANONICAL_SECTIONS
)
from services.document_processor import (
    process_document,
    extract_text_from_pdf,
    extract_text_from_docx,
    detect_file_type
)
from services.resume_parser import parse_resume_text, parse_resume_file


class Phase2DocumentIntelligenceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir = tempfile.mkdtemp()
        
        # Create test configuration
        class TestConfig(Config):
            TESTING = True
            DATABASE_PATH = os.path.join(cls.temp_dir, 'phase2_test.db')
            UPLOAD_FOLDER = os.path.join(cls.temp_dir, 'phase2_uploads')

        cls.app = create_app(TestConfig)
        cls.client = cls.app.test_client()
        os.makedirs(TestConfig.UPLOAD_FOLDER, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.temp_dir, ignore_errors=True)

    # -------------------------------------------------------------------------
    # 1. Text Cleaner Tests
    # -------------------------------------------------------------------------

    def test_text_cleaner_line_endings_and_whitespace(self):
        raw = "Line 1\r\nLine 2\rLine 3\n\n\n\nLine 4   with   extra   spaces\t\thère"
        cleaned = clean_resume_text(raw)
        self.assertNotIn("\r", cleaned)
        self.assertNotIn("\n\n\n", cleaned)
        self.assertIn("Line 4 with extra spaces hère", cleaned)

    def test_text_cleaner_preserves_dates_and_bullets(self):
        raw = (
            "WORK EXPERIENCE\n"
            "• Software Engineer | Jan 2021 – Present\n"
            "* Developed microservices (05/2019 - 08/2020)\n"
            "- Managed 10+ cloud deployments at $1.5M scale."
        )
        cleaned = clean_resume_text(raw)
        self.assertIn("Jan 2021 – Present", cleaned)
        self.assertIn("05/2019 - 08/2020", cleaned)
        self.assertIn("$1.5M scale", cleaned)
        # Bullet markers should be normalized to standard bullets
        self.assertIn("• Software Engineer", cleaned)

    def test_text_cleaner_artifacts_removal(self):
        raw = "Page 1 Content\x0cPage 2 Content\x00\u200b\xa0Test"
        cleaned = clean_resume_text(raw)
        self.assertNotIn("\x0c", cleaned)
        self.assertNotIn("\x00", cleaned)
        self.assertNotIn("\u200b", cleaned)
        self.assertIn("Page 1 Content", cleaned)
        self.assertIn("Page 2 Content Test", cleaned)

    def test_text_cleaner_empty_input(self):
        self.assertEqual(clean_resume_text(""), "")
        self.assertEqual(clean_resume_text(None), "")
        self.assertEqual(clean_resume_text("   \n\t   "), "")

    # -------------------------------------------------------------------------
    # 2. Section Detection Tests
    # -------------------------------------------------------------------------

    def test_section_heading_identification(self):
        # Case insensitive
        self.assertEqual(identify_heading("EXPERIENCE"), "experience")
        self.assertEqual(identify_heading("Work Experience"), "experience")
        self.assertEqual(identify_heading("professional experience"), "experience")
        self.assertEqual(identify_heading("EDUCATION"), "education")
        self.assertEqual(identify_heading("Academic History"), "education")
        self.assertEqual(identify_heading("TECHNICAL SKILLS"), "skills")
        self.assertEqual(identify_heading("Core Competencies"), "skills")
        self.assertEqual(identify_heading("PROJECTS"), "projects")
        self.assertEqual(identify_heading("Certifications"), "certifications")
        self.assertEqual(identify_heading("Awards & Achievements"), "achievements")
        self.assertEqual(identify_heading("Languages"), "languages")
        self.assertEqual(identify_heading("Interests"), "interests")
        self.assertEqual(identify_heading("References"), "references")

    def test_section_heading_mixed_case_and_punctuation(self):
        self.assertEqual(identify_heading("## Experience:"), "experience")
        self.assertEqual(identify_heading("**Technical Skills**"), "skills")
        self.assertEqual(identify_heading("[Education]"), "education")
        self.assertEqual(identify_heading("Projects -"), "projects")
        self.assertEqual(identify_heading("W O R K  E X P E R I E N C E"), "experience")
        self.assertEqual(identify_heading("S K I L L S"), "skills")

    def test_section_detection_missing_sections(self):
        sample_text = (
            "John Doe\njohn@example.com\n"
            "EDUCATION\n"
            "B.S. in Computer Science, 2022\n"
            "SKILLS\n"
            "Python, Flask, PyMuPDF, Docker\n"
        )
        sections = extract_sections(sample_text)
        # All 11 canonical sections must exist
        for sec in CANONICAL_SECTIONS:
            self.assertIn(sec, sections)

        self.assertIn("B.S. in Computer Science", sections["education"])
        self.assertIn("Python, Flask", sections["skills"])
        # Missing sections must be empty strings, not fabricated
        self.assertEqual(sections["experience"], "")
        self.assertEqual(sections["projects"], "")
        self.assertEqual(sections["certifications"], "")
        self.assertEqual(sections["languages"], "")

    def test_section_detection_preamble_as_contact(self):
        sample_text = (
            "Jane Smith | jane@smith.dev | (555) 019-2834\n"
            "Austin, TX | linkedin.com/in/janesmith\n\n"
            "SUMMARY\n"
            "Senior Backend Engineer with 7+ years of distributed systems experience.\n"
        )
        sections = extract_sections(sample_text)
        self.assertIn("Jane Smith", sections["contact"])
        self.assertIn("jane@smith.dev", sections["contact"])
        self.assertIn("Senior Backend Engineer", sections["summary"])

    # -------------------------------------------------------------------------
    # 3. Document Processor Tests (PDF & DOCX)
    # -------------------------------------------------------------------------

    def test_pdf_extraction_single_and_multi_page(self):
        # Create a real multi-page PDF using PyMuPDF
        pdf_path = os.path.join(self.temp_dir, "multipage_sample.pdf")
        doc = pymupdf.open()
        
        # Page 1
        page1 = doc.new_page()
        page1.insert_text((50, 72), "ALEX MERCER\nEmail: alex@example.com\nSUMMARY\nExperienced Cloud Architect\n")
        
        # Page 2
        page2 = doc.new_page()
        page2.insert_text((50, 72), "EXPERIENCE\nSenior Cloud Engineer at Tech Corp (2020-Present)\nSKILLS\nAWS, Python, Kubernetes\n")
        
        doc.save(pdf_path)
        doc.close()

        result = process_document(pdf_path)
        self.assertTrue(result["success"])
        self.assertEqual(result["file_type"], "pdf")
        self.assertEqual(result["page_count"], 2)
        self.assertIn("ALEX MERCER", result["raw_text"])
        self.assertIn("Experienced Cloud Architect", result["raw_text"])
        self.assertIn("Senior Cloud Engineer at Tech Corp", result["raw_text"])
        self.assertIn("AWS, Python, Kubernetes", result["raw_text"])

    def test_pdf_extraction_empty_or_zero_bytes(self):
        empty_pdf = os.path.join(self.temp_dir, "empty_zero_byte.pdf")
        with open(empty_pdf, "wb") as f:
            pass  # 0 bytes

        result = process_document(empty_pdf)
        self.assertFalse(result["success"])
        self.assertIn("0 bytes", result["error"])

    def test_pdf_blank_pages(self):
        blank_pdf = os.path.join(self.temp_dir, "blank_pages.pdf")
        doc = pymupdf.open()
        doc.new_page()  # blank page without text
        doc.save(blank_pdf)
        doc.close()

        result = process_document(blank_pdf)
        self.assertTrue(result["success"])
        self.assertTrue(result["is_scanned_or_empty"])
        self.assertEqual(result["raw_text"], "")

    def test_docx_extraction_valid(self):
        docx_path = os.path.join(self.temp_dir, "sample_resume.docx")
        doc = docx.Document()
        doc.add_heading("SARAH CONNER", level=0)
        doc.add_paragraph("sarah@resistance.org | Los Angeles, CA")
        doc.add_heading("PROFESSIONAL SUMMARY", level=1)
        doc.add_paragraph("Defensive systems strategist and cybersecurity specialist.")
        doc.add_heading("SKILLS", level=1)
        doc.add_paragraph("Tactical Operations, Network Security, Python")
        
        # Add table
        table = doc.add_table(rows=2, cols=2)
        table.rows[0].cells[0].text = "Employer"
        table.rows[0].cells[1].text = "Role"
        table.rows[1].cells[0].text = "Cyberdyne Systems"
        table.rows[1].cells[1].text = "Security Lead"
        
        doc.save(docx_path)

        result = process_document(docx_path)
        self.assertTrue(result["success"])
        self.assertEqual(result["file_type"], "docx")
        self.assertIn("SARAH CONNER", result["raw_text"])
        self.assertIn("Defensive systems strategist", result["raw_text"])
        self.assertIn("Tactical Operations", result["raw_text"])
        self.assertIn("Cyberdyne Systems", result["raw_text"])

    def test_docx_empty_file(self):
        empty_docx = os.path.join(self.temp_dir, "empty_zero.docx")
        with open(empty_docx, "wb") as f:
            pass
        result = process_document(empty_docx)
        self.assertFalse(result["success"])
        self.assertIn("0 bytes", result["error"])

    def test_malformed_document_handling(self):
        corrupt_pdf = os.path.join(self.temp_dir, "corrupt.pdf")
        with open(corrupt_pdf, "wb") as f:
            f.write(b"NOT A REAL PDF FILE HEADER 1234567890")

        result = process_document(corrupt_pdf)
        self.assertFalse(result["success"])
        self.assertIn("Failed to parse", result["error"])

    def test_unsupported_file_extension(self):
        txt_path = os.path.join(self.temp_dir, "unsupported.txt")
        with open(txt_path, "w") as f:
            f.write("Some text")

        result = process_document(txt_path)
        self.assertFalse(result["success"])
        self.assertIn("Unsupported file type", result["error"])

    # -------------------------------------------------------------------------
    # 4. Resume Parser Pipeline
    # -------------------------------------------------------------------------

    def test_complete_resume_parser_pipeline(self):
        full_resume_text = (
            "Michael Scott\nmichael@dundermifflin.com | 555-123-4567\n"
            "Scranton, PA\n\n"
            "PROFILE\n"
            "Regional Manager with exceptional client relationship building skills.\n\n"
            "EXPERIENCE\n"
            "Regional Manager | Dunder Mifflin Paper Company | 2005 – 2013\n"
            "• Managed Scranton branch leading to highest quarterly sales\n"
            "• Increased client retention by 18%\n\n"
            "EDUCATION\n"
            "Scranton High School | 1983\n\n"
            "SKILLS\n"
            "Sales Management, Negotiation, Public Speaking, Paper Products\n\n"
            "AWARDS\n"
            "• Dundie Award: Best Boss in the World (Consecutive)\n"
        )
        parsed = parse_resume_text(full_resume_text, file_type="text")
        self.assertTrue(parsed["success"])
        self.assertEqual(parsed["file_type"], "text")
        
        # Check sections
        self.assertIn("Michael Scott", parsed["sections"]["contact"])
        self.assertIn("Regional Manager with exceptional", parsed["sections"]["summary"])
        self.assertIn("Dunder Mifflin", parsed["sections"]["experience"])
        self.assertIn("Scranton High School", parsed["sections"]["education"])
        self.assertIn("Sales Management", parsed["sections"]["skills"])
        self.assertIn("Dundie Award", parsed["sections"]["achievements"])
        
        # Empty sections must be clean empty strings
        self.assertEqual(parsed["sections"]["projects"], "")
        self.assertEqual(parsed["sections"]["certifications"], "")
        self.assertEqual(parsed["sections"]["languages"], "")

        # Metadata
        meta = parsed["metadata"]
        self.assertGreater(meta["word_count"], 40)
        self.assertIn("summary", meta["sections_detected"])
        self.assertIn("experience", meta["sections_detected"])
        self.assertIn("skills", meta["sections_detected"])
        self.assertIn("education", meta["sections_detected"])
        self.assertIn("achievements", meta["sections_detected"])

    # -------------------------------------------------------------------------
    # 5. Flask End-to-End Upload & Processing Integration
    # -------------------------------------------------------------------------

    def test_flask_pdf_upload_and_section_persistence(self):
        # Create a real in-memory PDF with PyMuPDF
        doc = pymupdf.open()
        p = doc.new_page()
        p.insert_text((50, 72), (
            "David Wallace\nCFO | david@wallace.com\n\n"
            "SUMMARY\nExecutive finance leader with private equity experience.\n\n"
            "EXPERIENCE\nChief Financial Officer at Dunder Mifflin\n\n"
            "SKILLS\nFinancial Modeling, M&A, Corporate Strategy\n"
        ))
        pdf_bytes = doc.write()
        doc.close()

        pdf_stream = (io.BytesIO(pdf_bytes), "david_wallace_cv.pdf")
        
        # POST to /analyze
        resp = self.client.post('/analyze', data={
            'resume_file': pdf_stream,
            'target_role': 'Chief Financial Officer',
            'job_description': 'Senior executive finance role.'
        }, headers={'X-Requested-With': 'XMLHttpRequest'})

        self.assertEqual(resp.status_code, 200)
        json_data = resp.get_json()
        self.assertTrue(json_data["success"])
        self.assertIn("parsed", json_data)
        self.assertTrue(json_data["parsed"]["success"])
        
        sub_id = json_data["submission_id"]

        # View report page for this submission
        report_resp = self.client.get(f'/analyze?id={sub_id}')
        self.assertEqual(report_resp.status_code, 200)
        report_html = report_resp.data.decode('utf-8')

        # Verify Document Processing status and extracted sections in HTML
        self.assertIn("DOCUMENT PROCESSING COMPLETE", report_html)
        self.assertIn("Analysis Engine Standby", report_html)
        self.assertIn("David Wallace", report_html)
        self.assertIn("Financial Modeling", report_html)
        self.assertIn("Executive finance leader", report_html)
        self.assertIn("1. Resume Overview", report_html)
        self.assertIn("4. Skills Analysis", report_html)

    def test_flask_docx_upload_and_processing_integration(self):
        # Create a real in-memory DOCX
        doc = docx.Document()
        doc.add_heading("Pam Beesly", level=0)
        doc.add_paragraph("pam@dundermifflin.com | Scranton, PA")
        doc.add_heading("OBJECTIVE", level=1)
        doc.add_paragraph("Transitioning from Office Administrator to Graphic Designer.")
        doc.add_heading("SKILLS", level=1)
        doc.add_paragraph("Adobe Photoshop, Illustrator, Office Administration")
        
        docx_io = io.BytesIO()
        doc.save(docx_io)
        docx_io.seek(0)

        docx_stream = (docx_io, "pam_beesly_resume.docx")
        
        resp = self.client.post('/analyze', data={
            'resume_file': docx_stream,
            'target_role': 'Graphic Designer'
        }, headers={'X-Requested-With': 'XMLHttpRequest'})

        self.assertEqual(resp.status_code, 200)
        json_data = resp.get_json()
        self.assertTrue(json_data["success"])
        self.assertEqual(json_data["parsed"]["file_type"], "docx")
        self.assertIn("Adobe Photoshop", json_data["parsed"]["sections"]["skills"])
        self.assertIn("Transitioning from Office Administrator", json_data["parsed"]["sections"]["summary"])


if __name__ == '__main__':
    unittest.main()
