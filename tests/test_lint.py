"""In-process tests of the assertion lint (kbengine.lint) as structured findings (#235): which
sections the weak-assertion and outside-the-library checks flag, and why, so the lease (ADR-0022) and
assertion coverage can use them. The printed warnings are covered by tests/run-checks.

Run by tests/run-checks with scripts/ on PYTHONPATH:
    PYTHONPATH=scripts python3 -m unittest discover -s tests -p 'test_*.py'
"""
import pathlib, tempfile, unittest

from kbengine import factfiles, lint

FM = ("---\nname: {n}\ndescription: x.\nmemory_type: reference\ndomain: fx\nscope: general\n"
      "metadata:\n  type: topic\n  node_type: memory\n  created: 2026-09-22\ntags: [fx]\nkeywords: [fx]\n---\n")
LONG = "Widgets ship with exactly four sprockets each"


def section(title, recheck):
    return (f"\n## {title}\n\nA claim about {title}.\n\nSource: manual\n"
            f"Verified: 2026-11-01 · by: agent · method: doc-review\nRecheck: {recheck}\n")


class Findings(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name) / "fx"
        (self.root / "sub").mkdir(parents=True)

    def write(self, name, *sections):
        (self.root / name).write_text(FM.format(n=pathlib.Path(name).stem) + "# T\n" + "".join(sections))

    def findings(self):
        found = [{"file": f, "heading": sec.title, "line": st.line - 1, "cmd": st.recheck and st.recheck.cmd}
                 for f in sorted(self.root.rglob("*.md"))
                 for sec in factfiles.sections(f.read_text()) for st in sec.stamps]
        got = lint.assess(self.root, [s for s in found if s["cmd"]]).findings
        return {s["heading"]: sorted(got.get((s["file"], s["line"]), [])) for s in found}

    def test_names_each_flagged_section_and_why(self):
        self.write("widgets.md",
                   section("Title grep", "curl -fsSL https://example.com/a | grep -qF 'Widgets'"),
                   section("Shared one", f"curl -fsSL https://example.com/b | grep -qF '{LONG}'"),
                   section("Sound", "curl -fsSL https://example.com/c | grep -qF 'Each gadget weighs two hundred grams'"))
        self.write("gadgets.md",
                   section("Shared two", f"curl -fsSL https://example.com/b | grep -qF '{LONG}'"))
        self.write("sub/deep.md",
                   section("Climbs out", "../../../scripts/check-kb ."))
        self.assertEqual(self.findings(), {
            "Title grep": ["short-fragment"],
            "Shared one": ["reused-fragment"],
            "Shared two": ["reused-fragment"],
            "Sound": [],
            "Climbs out": ["outside"],
        })


class Unjudged(Findings):
    """#275: a Recheck that fetches a URL but has no grep fragment the lint can read is reported, not
    passed silently. It is a warning distinct from WEAK and demotes nothing: no finding kind."""
    PY = "curl -fsSL https://example.com/a | python3 -c 'import sys; sys.exit(0 if \"Title\" in sys.stdin.read() else 1)'"

    def assess(self, *rechecks):
        self.write("widgets.md", *(section(f"S{i}", r) for i, r in enumerate(rechecks)))
        found = [{"file": f, "heading": sec.title, "line": st.line - 1, "cmd": st.recheck and st.recheck.cmd}
                 for f in sorted(self.root.rglob("*.md"))
                 for sec in factfiles.sections(f.read_text()) for st in sec.stamps]
        return lint.assess(self.root, [s for s in found if s["cmd"]])

    def test_a_fetch_asserted_by_python_is_unjudged_and_is_no_finding(self):
        got = self.assess(self.PY)
        self.assertEqual(got.findings, {})
        self.assertEqual(got.weak, ())
        self.assertEqual(len(got.unjudged), 1)
        self.assertTrue(got.unjudged[0].startswith("UNJUDGED widgets.md § S0: fetches https://example.com/a"))
        self.assertIn("no grep fragment", got.unjudged[0])

    def test_awk_and_jq_are_unjudged_too(self):
        got = self.assess("curl -fsSL https://example.com/a | awk '/Title/ {f=1} END {exit !f}'",
                          "curl -fsSL https://example.com/b.json | jq -e '.title == \"Widgets\"'",
                          "wget -qO- https://example.com/c | python3 check.py")
        self.assertEqual([m.split(":")[0] for m in got.unjudged],
                         ["UNJUDGED widgets.md § S0", "UNJUDGED widgets.md § S1", "UNJUDGED widgets.md § S2"])

    def test_a_judged_fetch_is_not_unjudged(self):
        got = self.assess("curl -fsSL https://example.com/a | grep -qF 'Widgets'",
                          "curl -fsSL https://example.com/b | grep -qF 'Each gadget weighs two hundred grams'")
        self.assertEqual(got.unjudged, ())
        self.assertEqual(len(got.weak), 1)

    def test_a_command_that_fetches_nothing_is_not_unjudged(self):
        got = self.assess("[ -f widgets.md ]", "echo https://example.com/a | python3 -c 'import sys'",
                          "grep -q Widgets widgets.md")
        self.assertEqual(got.unjudged, ())

    def test_a_grep_it_cannot_read_leaves_the_fetch_unjudged(self):
        got = self.assess("curl -fsSL https://example.com/a | grep | python3 -c 'import sys'")
        self.assertEqual(len(got.unjudged), 1)

    def test_findings_stay_the_lints_kinds_so_nothing_is_demoted(self):
        self.write("widgets.md", section("Py", self.PY), section("Weak", "curl -fsSL https://example.com/a | grep -qF 'Widgets'"))
        self.assertEqual(self.findings(), {"Py": [], "Weak": ["short-fragment"]})


if __name__ == "__main__":
    unittest.main()
