import unittest

from scripts.update_readme import END, START, render_certificate_section, render_section, replace_marked_section, validate


class LearningJourneyTests(unittest.TestCase):
    def setUp(self):
        self.courses = [{
            "id": "sample",
            "order": 1,
            "provider": "Example",
            "name": "Sample Course",
            "status": "not_started",
            "progress": 0,
            "estimated_minutes": 60,
            "start_date": None,
            "completion_date": None,
            "last_verified": "2026-12-22",
            "course_url": "https://example.org/course",
            "credential": {"earned": False, "evidence_url": None},
        }]

    def test_valid_initial_course(self):
        self.assertEqual(validate(self.courses, []), [])

    def test_completed_course_must_have_full_progress(self):
        course = {**self.courses[0], "status": "completed", "progress": 80}
        self.assertTrue(any("progresso 100" in error for error in validate([course], [])))

    def test_earned_credential_requires_evidence(self):
        course = {
            **self.courses[0],
            "credential": {"earned": True, "evidence_url": None},
        }
        self.assertTrue(any("evidence_url" in error for error in validate([course], [])))

    def test_study_hours_are_counted_only_from_sessions(self):
        section = render_section(self.courses, [{"course_id": "sample", "date": "2026-12-22", "minutes": 95}])
        self.assertIn("1 h 35 min", section)
        self.assertIn("Próximo curso", section)

    def test_blank_first_session_template_is_valid_and_adds_no_hours(self):
        template = [{"course_id": "sample", "date": None, "minutes": None, "notes": ""}]
        self.assertEqual(validate(self.courses, template), [])
        self.assertIn("0 h", render_section(self.courses, template))

    def test_marked_update_preserves_surrounding_readme(self):
        readme = f"before\n{START}\nold\n{END}\nafter\n"
        updated = replace_marked_section(readme, "new section")
        self.assertIn("before\n", updated)
        self.assertIn("\nafter\n", updated)
        self.assertIn("new section", updated)
        self.assertNotIn("old", updated)

    def test_empty_certificate_section_uses_first_person(self):
        section = render_certificate_section([])
        self.assertIn("não publiquei", section)


if __name__ == "__main__":
    unittest.main()
