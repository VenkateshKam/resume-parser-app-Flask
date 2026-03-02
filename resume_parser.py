import re
import spacy
from PyPDF2 import PdfReader
import docx

class ResumeParser:
    def __init__(self, file_path):
        self.file_path = file_path
        self.text = self.extract_text()
        self.nlp = spacy.load('en_core_web_sm')

    def extract_text(self):
        """Extract text based on file type (PDF or DOCX)."""
        if self.file_path.endswith('.pdf'):
            return self._extract_text_from_pdf()
        elif self.file_path.endswith('.docx'):
            return self._extract_text_from_docx()
        else:
            raise ValueError("Unsupported file format")

    def _extract_text_from_pdf(self):
        """Extract text from a PDF file."""
        reader = PdfReader(self.file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text()
        return text

    def _extract_text_from_docx(self):
        """Extract text from a DOCX file."""
        doc = docx.Document(self.file_path)
        return " ".join([p.text for p in doc.paragraphs])

    def extract_email(self):
        """Extract email from text."""
        match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', self.text)
        return match.group() if match else None

    def extract_phone(self):
        """Extract phone number from text."""
        match = re.search(r'\+?\d{10,15}', self.text)
        return match.group() if match else None

    def extract_name(self):
        """Extract name using NLP."""
        doc = self.nlp(self.text)
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                return ent.text
        return None

    def extract_skills(self):
        """Extract skills from predefined skills list."""
        skills = ["Python", "Java", "React", "SQL", "JavaScript", "HTML", "CSS", "Flask","OOPS","Manual Testing"]
        found_skills = [skill for skill in skills if skill.lower() in self.text.lower()]
        return found_skills

    # def extract_experience(self):
    #     """Extract experience duration."""
    #     experience = re.findall(r'\b\d{1,2}\+?\s?(years?|yrs?)\b', self.text, re.IGNORECASE)
    #     return ", ".join(experience)
    
    def extract_experience(self):
        """Extract all work experience durations with company names from resume text."""
        # Regex pattern to capture date ranges
        date_patterns = [
        r'(\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[ ]?\d{4}\s*[-–to]\s*(?:Present|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)?[ ]?\d{4})\b)',
        r'(\b\d{4}\s*[-–to]\s*(?:Present|\d{4})\b)'
        ]
    
        # Extract all date range matches
        experience_durations = []
        for pattern in date_patterns:
            experience_durations.extend(re.findall(pattern, self.text, re.IGNORECASE))

        # Use NLP to extract company names
        doc = self.nlp(self.text)
        company_names = [ent.text for ent in doc.ents if ent.label_ in ["ORG", "COMPANY"]]

        # Pair company names with experience durations (if available)
        experience_info = []
        for duration in experience_durations:
            company = next((name for name in company_names if name in self.text), "Unknown Company")
        experience_info.append(f"{company}: {duration}")

        return experience_info


    def parse(self):
        """Parse all information and return as a dictionary."""
        return {
            "Name": self.extract_name(),
            "Email": self.extract_email(),
            "Phone": self.extract_phone(),
            "Skills": self.extract_skills(),
            "Experience": self.extract_experience(),
        }
