import unittest

from jobpilot_india.application_workspace import (
    analyse_application, build_cover_letter_framework, extract_requirements,
    interview_questions,
)


class ApplicationWorkspaceTests(unittest.TestCase):
    def test_extracts_requirement_lines(self):
        text = """Essential requirements:
- A law degree or equivalent qualification.
- Strong legal research and drafting skills.
- Experience reviewing commercial contracts."""
        requirements = extract_requirements(text)
        self.assertGreaterEqual(len(requirements), 2)
        self.assertTrue(any("legal research" in item.lower() for item in requirements))

    def test_analysis_uses_only_cv_text_as_evidence(self):
        advert = "Required: Experience reviewing commercial contracts and drafting legal documents."
        cv = "Completed academic research on commercial contracts. Drafted a legal research memorandum."
        result = analyse_application(advert, cv)
        self.assertTrue(result["cv_provided"])
        self.assertTrue(result["requirements"])
        self.assertIn("CV terms found", result["requirements"][0])
        self.assertTrue(result["evidence_lines"])

    def test_cover_letter_keeps_placeholders_and_copied_evidence(self):
        evidence = ["Researched data protection law for an academic project."]
        letter = build_cover_letter_framework("Example Ltd", "Legal Analyst", evidence)
        self.assertIn("Example Ltd", letter)
        self.assertIn(evidence[0], letter)
        self.assertIn("[Your name]", letter)

    def test_interview_questions_returns_five_questions(self):
        self.assertEqual(len(interview_questions([])), 5)


if __name__ == "__main__":
    unittest.main()
