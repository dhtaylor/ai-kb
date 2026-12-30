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


class ChainPairing(Findings):
    """#303: the last grep's fragment is paired with the URL of the fetch that feeds it, not the chain's first URL."""
    def weak(self):
        found = [{"file": f, "heading": sec.title, "line": st.line - 1, "cmd": st.recheck and st.recheck.cmd}
                 for f in sorted(self.root.rglob("*.md"))
                 for sec in factfiles.sections(f.read_text()) for st in sec.stamps]
        return lint.assess(self.root, [s for s in found if s["cmd"]]).weak

    def chain(self, first, last, frag=LONG):
        return f"curl -fsSL {first} | grep -qF 'Short one' && curl -fsSL {last} | grep -qF '{frag}'"

    def test_chains_ending_on_one_fragment_from_one_url_are_reused_and_name_it(self):
        self.write("widgets.md", section("One", self.chain("https://example.com/a1", "https://example.com/b")))
        self.write("gadgets.md", section("Two", self.chain("https://example.com/a2", "https://example.com/b")))
        self.assertEqual(self.findings(), {"One": ["reused-fragment"], "Two": ["reused-fragment"]})
        reused = [w for w in self.weak() if "one fragment backs" in w]
        self.assertEqual(len(reused), 1)
        self.assertIn("at https://example.com/b)", reused[0])

    def test_one_first_url_and_one_fragment_from_different_urls_is_not_reused(self):
        self.write("widgets.md", section("One", self.chain("https://example.com/a", "https://example.com/b")))
        self.write("gadgets.md", section("Two", self.chain("https://example.com/a", "https://example.com/c")))
        self.assertEqual(self.findings(), {"One": [], "Two": []})

    def test_a_single_fetch_command_is_paired_as_before(self):
        self.write("widgets.md", section("One", f"curl -fsSL https://example.com/b | grep -qF '{LONG}'"))
        self.write("gadgets.md", section("Two", f"curl -fsSL https://example.com/b | grep -qF '{LONG}'"))
        self.assertEqual(self.findings(), {"One": ["reused-fragment"], "Two": ["reused-fragment"]})
        self.assertIn("at https://example.com/b)", [w for w in self.weak() if "one fragment backs" in w][0])


class Unjudged(Findings):
    """#275: a Recheck that fetches a URL but has no grep fragment the lint can read is reported, not
    passed silently. It is a warning distinct from WEAK and demotes nothing: no finding kind."""
    PY = ("curl -fsSL https://example.com/a | python3 -c 'import sys; "
          "sys.exit(0 if \"Each gadget weighs two hundred grams\" in sys.stdin.read() else 1)'")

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
        got = self.assess("curl -fsSL https://example.com/a | awk '/Each gadget weighs two hundred grams/ {f=1} END {exit !f}'",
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


class Inline(Findings):
    """#289: a fetch with no grep fragment, asserted by an inline `python3 -c` or `awk` body, is judged by the
    string literals in that body. Asymmetric on purpose: a body with EXACTLY ONE literal, and that short, is
    WEAK short-fragment (and demotes); anything else (two or more literals, none readable, one long one) stays
    UNJUDGED. Several literals usually mean a structured or multi-part assertion. The lint here can only
    demote, never approve."""
    assess = Unjudged.assess
    FETCH = "curl -fsSL https://example.com/a | "
    ISSUE = FETCH + "python3 -c 'import sys; sys.exit(0 if \"Title\" in sys.stdin.read() else 1)'"
    SENTENCE = FETCH + "python3 -c 'import sys; sys.exit(0 if \"Each gadget weighs two hundred grams\" in sys.stdin.read() else 1)'"

    def weak(self, cmd):
        got = self.assess(cmd)
        self.assertEqual((len(got.weak), got.unjudged), (1, ()), cmd)
        self.assertEqual(list(got.findings.values()), [["short-fragment"]])
        return got.weak[0]

    def unjudged(self, cmd):
        got = self.assess(cmd)
        self.assertEqual((got.weak, got.findings, len(got.unjudged)), ((), {}, 1), cmd)

    def test_the_issue_example_is_weak_short_fragment(self):
        self.assertIn("WEAK widgets.md § S0:", self.weak(self.ISSUE))
        self.assertIn("'Title'", self.weak(self.ISSUE))

    def test_it_is_demoted_like_a_grep(self):
        self.write("widgets.md", section("Py", self.ISSUE), section("Grep", self.FETCH + "grep -qF 'Title'"))
        self.assertEqual(self.findings(), {"Py": ["short-fragment"], "Grep": ["short-fragment"]})

    def test_flags_before_dash_c_and_python_without_the_3(self):
        for py in ("python3 -I -c", "python -c", "python3 -I -B -c", "python3 -Ic", "/usr/bin/python3 -c"):
            self.weak(self.FETCH + py + " 'import sys; sys.exit(0 if \"Title\" in sys.stdin.read() else 1)'")

    def test_a_full_sentence_literal_stays_unjudged(self):
        self.unjudged(self.SENTENCE)

    def test_a_message_beside_a_short_tested_literal_stays_unjudged(self):
        # THE ACCEPTED LIMIT: a weak check padded with another string (a print message, a mode) has two
        # literals and stays UNJUDGED rather than WEAK, whether the message is long or short. Demote-only.
        self.unjudged(self.FETCH + "python3 -c 'import sys; ok = \"Title\" in sys.stdin.read(); "
                      "print(\"no title\"); sys.exit(0 if ok else 1)'")
        self.unjudged(self.FETCH + "python3 -c 'import sys; ok = \"Title\" in sys.stdin.read(); "
                      "print(\"the page no longer carries the title we asserted\"); sys.exit(0 if ok else 1)'")

    def test_several_short_literals_together_are_not_a_title_check(self):
        self.unjudged(self.FETCH + "python3 -c 'import sys; t = sys.stdin.read(); "
                      "sys.exit(0 if all(s in t for s in [\"required field\", \"Title\", \"work item type\"]) else 1)'")

    def test_an_exact_structured_check_is_not_weak(self):
        self.unjudged("curl -fsSL https://example.com/a.json | python3 -c 'import json, sys; d = json.load(sys.stdin); "
                      "sys.exit(d[\"version\"] != \"2.8\")'")

    def test_awk_regex_plus_a_string_literal_stays_unjudged(self):
        self.unjudged(self.FETCH + "awk '/Title/ {f=1} END {print \"x\"; exit !f}'")

    def test_a_demoted_single_literal_and_an_asserted_multi_literal_in_one_library(self):
        self.write("widgets.md", section("One", self.ISSUE),
                   section("Two", self.FETCH + "python3 -c 'import sys; t = sys.stdin.read(); "
                           "sys.exit(0 if \"A\" in t and \"B\" in t else 1)'"))
        self.assertEqual(self.findings(), {"One": ["short-fragment"], "Two": []})

    def test_awk_with_a_short_regex_literal_is_weak(self):
        self.weak(self.FETCH + "awk '/Title/ {f=1} END {exit !f}'")
        self.weak(self.FETCH + "awk -F: -v x=1 '$0 ~ \"Title\" {f=1} END {exit !f}'")

    def test_awk_with_a_long_literal_stays_unjudged(self):
        self.unjudged(self.FETCH + "awk '/Each gadget weighs two hundred grams/ {f=1} END {exit !f}'")

    def test_the_shell_quote_idiom_inside_a_single_quoted_body(self):
        weak = self.FETCH + "python3 -c 'import sys; sys.exit(0 if \"Title\" in sys.stdin.read() else 1)  # it'\"'\"'s'"
        self.weak(weak)
        # a single-quoted Python literal built with the idiom: 'Title' is read through it
        self.weak(self.FETCH + "python3 -c 'import sys; sys.exit(0 if '\"'\"'Title'\"'\"' in sys.stdin.read() else 1)'")
        self.unjudged(self.FETCH + "python3 -c 'import sys; sys.exit(0 if '\"'\"'Each gadget weighs two hundred grams'\"'\"' in sys.stdin.read() else 1)'")

    def test_a_body_with_no_literal_stays_unjudged(self):
        self.unjudged(self.FETCH + "python3 -c 'import sys; sys.exit(0)'")
        self.unjudged(self.FETCH + "awk '{f=1} END {exit !f}'")

    def test_what_cannot_be_read_stays_unjudged(self):
        self.unjudged(self.FETCH + "python3 check.py")                    # a script, not an inline body
        self.unjudged(self.FETCH + "awk -f check.awk")                    # a program file
        self.unjudged(self.FETCH + "python3 -c 'import sys; \"Title\" in")  # unbalanced shell quote
        self.unjudged(self.FETCH + "jq -e '.title == \"Widgets\"'")      # jq is out of scope

    def test_a_url_literal_is_not_page_text(self):
        self.unjudged("python3 -c 'import urllib.request as R, sys; sys.exit(0 if R.urlopen(\"https://example.com/a\") else 1)'")

    def test_a_grep_fragment_still_decides_and_is_unchanged(self):
        got = self.assess(self.FETCH + "python3 -c 'import sys' | grep -qF 'Each gadget weighs two hundred grams'",
                          self.FETCH + "grep -qF 'Widgets' | python3 -c 'print(\"x\")'")
        self.assertEqual((got.unjudged, len(got.weak)), ((), 1))
        self.assertIn("greps 1 word", got.weak[0])

    def test_a_reserved_host_stub_is_still_skipped_entirely(self):
        got = self.assess("python3 -I -c 'import urllib.request as R; R.urlopen = lambda r, timeout=None: 1; "
                          "m.fetch(\"http://example.invalid/\"); import sys; sys.exit(0 if \"x\" else 1)'",
                          "curl -fsSL https://a.example.test/a | python3 -c 'import sys; sys.exit(0 if \"Title\" in sys.stdin.read() else 1)'")
        self.assertEqual((got.findings, got.weak, got.unjudged), ({}, (), ()))


class Reserved(Findings):
    """#288: a Recheck whose URLs are all under reserved, non-resolvable names (RFC 2606 / 6761) contacts
    nothing, so it is not a fetching assertion: no WEAK, no reused-fragment, no UNJUDGED. One real URL
    among them and it is judged as before."""
    # modelled on knowledge-architecture, agent-lifecycle-roles.md § The request timeout
    STUB = ("python3 -I -B -c 'import urllib.request as R, sys; seen = []; "
            "R.urlopen = lambda req, timeout=None: seen.append(timeout); "
            "m.fetch(\"http://example.invalid/\"); sys.exit(0 if seen else 1)' \"$KB_ENGINE_ROOT/scripts/kb-sources\"")
    REAL = "https://docs.widgets.dev/a"
    assess = Unjudged.assess

    def quiet(self, *rechecks):
        got = self.assess(*rechecks)
        self.assertEqual((got.findings, got.weak, got.unjudged), ({}, (), ()), rechecks)

    def test_a_stubbed_network_call_is_not_reported(self):
        self.quiet(self.STUB)

    def test_a_grep_of_a_reserved_url_is_not_weak(self):
        self.quiet("curl -fsSL https://example.invalid/ | grep -q x",
                   "curl -fsSL https://example.invalid/ | grep -qF 'Title'")

    def test_reserved_urls_are_not_a_reused_fragment(self):
        self.write("widgets.md", *(section(f"S{i}", "curl -fsSL https://example.test/p | grep -qF 'Widgets'") for i in range(4)))
        self.write("gadgets.md", section("G", "curl -fsSL https://example.test/p | grep -qF 'Widgets'"))
        self.assertEqual(set(map(tuple, self.findings().values())), {()})

    def test_a_real_host_is_judged_as_before(self):
        got = self.assess(f"curl -fsSL {self.REAL} | grep -qF 'Title'", f"curl -fsSL {self.REAL} | python3 -c 'import sys'")
        self.assertEqual(len(got.weak), 1)
        self.assertIn("WEAK widgets.md § S0: greps 1 word", got.weak[0])
        self.assertEqual(len(got.unjudged), 1)
        self.assertIn("S1", got.unjudged[0])

    def test_names_that_resolve_are_judged(self):
        got = self.assess("curl -fsSL https://example.com | grep -q Example", "curl -fsSL http://localhost:8080 | grep -q Title",
                          "curl -fsSL https://sub.example.com/a | grep -q Title")
        self.assertEqual(len(got.weak), 3)

    def test_one_real_url_among_reserved_ones_is_judged_as_today(self):
        got = self.assess(f"curl -fsSL https://example.invalid/ {self.REAL} | grep -qF 'Title'",
                          f"curl -fsSL {self.REAL} https://example.invalid/ | grep -qF 'Title'",
                          f"curl -fsSL https://example.invalid/ {self.REAL} | python3 -c 'import sys'")
        self.assertEqual(len(got.weak), 2)
        self.assertEqual(len(got.unjudged), 1)

    def test_host_matching(self):
        reserved = ["http://example.invalid/", "https://a.b.test/x", "https://x.example/", "https://EXAMPLE.INVALID/a",
                    "https://x.example:8443/a", "https://Sub.Example.Test:8080/a", "http://thing.invalid:80",
                    "https://x.test:443/a", "http://thing.invalid./a",
                    "https://me@x.test:443/a"]   # lint-allow: userinfo is stripped before the host is read
        real = ["https://notexample.com/a", "https://example.com.evil.net/a", "https://docs.widgets.dev/a",
                "https://example.com:80@evil.net/a",   # lint-allow: example host in userinfo
                "https://evil.net\\@example.com/", "https://example.com/", "https://sub.example.com/a",
                "https://example.net/", "https://example.org:8443/a", "http://localhost/", "http://localhost:8080/p",
                "http://foo.localhost/", "https://invalid.com/", "https://test.org/", "https://localhost.evil.net/",
                "https://example.co/", "https://invalid.evil.net/"]
        for u in reserved:
            self.quiet(f"curl -fsSL {u} | python3 -c 'import sys'")
        for u in real:
            self.assertEqual(len(self.assess(f"curl -fsSL {u} | python3 -c 'import sys'").unjudged), 1, u)


if __name__ == "__main__":
    unittest.main()
