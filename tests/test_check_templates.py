"""Each rule of the issue-form and link checks, shown to fire on a bad fixture and to stay quiet on a good set.

Run from the repository root: python3 -m unittest tests/test_check_templates.py
"""

import contextlib
import io
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "tests" / "fixtures"
sys.path.insert(0, str(ROOT / "scripts"))

import check_links  # noqa: E402
import check_templates  # noqa: E402


def errors_in(name):
    return check_templates.check_folder(FIXTURES / name)[1]


class FormRules(unittest.TestCase):
    def assertOnlyError(self, fixture, fragment):
        errors = errors_in(fixture)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn(fragment, errors[0])

    def test_good_set_has_no_problems(self):
        files, errors = check_templates.check_folder(FIXTURES / "good")
        self.assertEqual(len(files), 3)
        self.assertEqual(errors, [])

    def test_unknown_key(self):
        self.assertOnlyError("unknown-key", "unknown key 'colour'")

    def test_duplicate_key(self):
        self.assertOnlyError("duplicate-key", "key 'name' is written twice")

    def test_duplicate_id(self):
        self.assertOnlyError("duplicate-id", "id 'summary' is used twice")

    def test_id_with_a_space(self):
        self.assertOnlyError("bad-id", "id 'has space' may hold only letters, digits, - and _")

    def test_duplicate_label(self):
        self.assertOnlyError("duplicate-label", "label 'Summary' is used twice")

    def test_empty_options(self):
        self.assertOnlyError("empty-options", "'options' must be a list with at least one option")

    def test_unquoted_yes_and_no(self):
        self.assertOnlyError("unquoted-yes", "every option needs text (quote yes, no, true and numbers)")

    def test_missing_front_matter(self):
        self.assertOnlyError("missing-front-matter", "no front matter between two --- lines at the top")

    def test_markdown_only_body(self):
        self.assertOnlyError("markdown-only", "'body' needs at least one element that is not markdown")

    def test_invalid_yaml(self):
        self.assertOnlyError("invalid-yaml", "not valid YAML")

    def test_dropdown_default_past_its_options(self):
        self.assertOnlyError("dropdown-default", "'default' must be a whole number from 0 to 1")

    def test_issue_type_the_org_does_not_have(self):
        self.assertOnlyError("unknown-type", "type 'Feture' is not an issue type of contact-os")

    def test_config_unknown_key(self):
        self.assertOnlyError("config-unknown-key", "unknown key 'contact_link'")

    def test_no_templates(self):
        self.assertOnlyError("empty", "no templates found")


class ExitCode(unittest.TestCase):
    """The check must fail the job when it finds a problem, and pass it when it finds none."""

    def run_main(self, fixture):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = check_templates.main([str(FIXTURES / fixture)])
        return code, out.getvalue()

    def test_exits_1_on_a_problem(self):
        code, out = self.run_main("duplicate-id")
        self.assertEqual(code, 1)
        self.assertIn("::error::", out)
        self.assertIn("1 templates checked, 1 problems", out)

    def test_exits_0_on_the_good_set(self):
        code, out = self.run_main("good")
        self.assertEqual(code, 0)
        self.assertIn("3 templates checked, 0 problems", out)


class LinkRules(unittest.TestCase):
    def test_broken_relative_link(self):
        web, broken = check_links.scan("broken-link/README.md", FIXTURES)
        self.assertEqual(web, [])
        self.assertEqual(broken, [("no-such-file.md", 1)])

    def test_good_relative_link_and_web_link(self):
        web, broken = check_links.scan("good/template.md", FIXTURES)
        self.assertEqual(broken, [])
        web, _ = check_links.scan("good/config.yml", FIXTURES)
        self.assertEqual(web, [("https://example.com", 4)])


    def test_section_link_to_a_missing_heading(self):
        _, broken = check_links.scan("broken-anchor/README.md", FIXTURES)
        self.assertEqual(broken, [("README.md#no-such-heading", 3), ("#nowhere", 3)])


class RepositoryTemplates(unittest.TestCase):
    def test_this_repositorys_templates_pass(self):
        files, errors = check_templates.check_folder(ROOT / ".github" / "ISSUE_TEMPLATE")
        self.assertTrue(files)
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
