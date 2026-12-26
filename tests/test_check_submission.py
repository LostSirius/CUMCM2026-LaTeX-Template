import contextlib
from io import StringIO
from pathlib import Path
import tempfile
import unittest

from tools.check_submission import check, main, without_comments


PAPER = r"""\documentclass[
    withoutpreface, bwprint
]{cumcmthesis}
\title{城市通勤时间预测}
\schoolname{}
\begin{document}
% \CumcmAIUsed{例}
\CumcmAINotUsed
\begin{thebibliography}{9}
\end{thebibliography}
\end{document}
"""


class PreflightTests(unittest.TestCase):
    def run_cli(self, *paths):
        out = StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = main([str(path) for path in paths])
        return code, out.getvalue()

    def test_clean_paper_and_comments(self):
        self.assertEqual(check(PAPER), ([], False))
        self.assertEqual(without_comments(r"10\% % test"), "10\\% ")
        self.assertEqual(without_comments(r"line\\% next"), "line\\\\")

    def test_template_examples_stay_visible(self):
        findings, used = check(PAPER.replace("城市通勤时间预测", "论文题目"))
        self.assertFalse(used)
        self.assertEqual([item.line for item in findings], [4])

    def test_literals_do_not_count_as_declarations(self):
        block = r"""
\begin{lstlisting}
\CumcmAIUsed{例}
\tableofcontents
\end{lstlisting}
\verb|\CumcmAINotUsed|
"""
        self.assertEqual(check(PAPER.replace(r"\end{document}", block + r"\end{document}")), ([], False))

    def test_conflicting_or_missing_declarations(self):
        self.assertTrue(check(PAPER.replace(r"\CumcmAINotUsed", ""))[0])
        findings, used = check(PAPER.replace(r"% \Cumcm", r"\Cumcm"))
        self.assertTrue(used)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].line, 8)

    def test_layout_and_declaration_order(self):
        paper = PAPER.replace("withoutpreface", "bwprint")
        paper = paper.replace(r"\CumcmAINotUsed", r"\tableofcontents")
        paper = paper.replace(r"\end{document}", r"\CumcmAINotUsed")
        self.assertEqual(len(check(paper)[0]), 3)

    def test_cli_redacts_identity_and_preserves_source(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "提交 样例.tex"
            path.write_text(PAPER.replace("schoolname{}", "schoolname{PRIVATE}"), encoding="utf-8-sig")
            original = path.read_bytes()
            code, output = self.run_cli(path)
            self.assertEqual(code, 1)
            self.assertIn(":5 ", output)
            self.assertNotIn("PRIVATE", output)
            self.assertEqual(path.read_bytes(), original)

    def test_tracks_ai_file_relative_to_paper_and_accepts_override(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "paper.tex"
            path.write_text(PAPER.replace("AINotUsed", "AIUsed{英语翻译}"), encoding="utf-8")
            self.assertEqual(self.run_cli(path)[0], 2)
            ai = path.parent / "templates" / "AI工具使用详情.tex"
            ai.parent.mkdir()
            ai.write_text("填写版本号", encoding="utf-8-sig")
            self.assertEqual(self.run_cli(path)[0], 1)
            custom = path.parent / "custom.tex"
            custom.write_text("对译文的逐句核对记录", encoding="utf-8")
            self.assertEqual(self.run_cli(path, "--ai-details", custom)[0], 0)

    def test_missing_and_bad_encoding(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "paper.tex"
            self.assertEqual(self.run_cli(path)[0], 2)
            path.write_bytes(b"\xff")
            self.assertEqual(self.run_cli(path)[0], 2)

    def test_chapters_preserve_tex_order_and_source_locations(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "chapters").mkdir()
            paper = root / "paper.tex"
            paper.write_text(PAPER.replace(r"\CumcmAINotUsed", r"\input{chapters/结论}"), encoding="utf8")
            chapter = root / "chapters" / "结论.tex"
            chapter.write_text("% comment\n\\include{chapters/声明.tex}\n", encoding="utf8")
            item = root / "chapters/声明.tex"
            item.write_text("\\CumcmAINotUsed\n\\schoolname{PRIVATE}\n", encoding="utf8")
            code, output = self.run_cli(paper)
            self.assertEqual(code, 1)
            self.assertIn("chapters/声明.tex:2", output)
            self.assertNotIn("PRIVATE", output)
            self.assertNotIn("只启用一个", output)
            item.write_text(r"\CumcmAINotUsed", encoding="utf8")
            self.assertEqual(self.run_cli(paper)[0], 0)

    def test_include_examples_and_comments_are_not_followed(self):
        with tempfile.TemporaryDirectory() as directory:
            paper = Path(directory) / "paper.tex"
            paper.write_text(PAPER + r"""
% \input{not-found}
\verb|\include{secret}|
\begin{lstlisting}
\input{missing}
\end{lstlisting}
""", encoding="utf8")
            self.assertEqual(self.run_cli(paper)[0], 0)

    def test_literal_percent_does_not_hide_later_input(self):
        with tempfile.TemporaryDirectory() as directory:
            paper = Path(directory) / "paper.tex"
            paper.write_text(PAPER + r"\verb|10%| \input{appendix}", encoding="utf8")
            self.assertEqual(self.run_cli(paper)[0], 2)
            (paper.parent / "appendix.tex").write_text(r"\schoolname{PRIVATE}", encoding="utf8")
            code, output = self.run_cli(paper)
            self.assertEqual(code, 1)
            self.assertIn("appendix.tex:1", output)
            self.assertNotIn("PRIVATE", output)

    def test_line_break_before_input_text_is_not_a_file_reference(self):
        with tempfile.TemporaryDirectory() as directory:
            paper = Path(directory) / "paper.tex"
            paper.write_text(PAPER + r"\\input data", encoding="utf8")
            self.assertEqual(self.run_cli(paper)[0], 0)

    def test_unresolvable_includes_are_not_clean(self):
        with tempfile.TemporaryDirectory() as directory:
            paper = Path(directory) / "paper.tex"
            for target in ("", "paper", "absent", "../outside", "/outside.tex",
                           r"C:\outside.tex", r"\folder/file", "readme.md"):
                with self.subTest(target=target):
                    paper.write_text(PAPER + "\n\\input{" + target + "}", encoding="utf8")
                    code, output = self.run_cli(paper)
                    self.assertEqual(code, 2)
                    self.assertIn("paper.tex:", output)

    def test_declaration_in_input_requests_the_details(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paper = root / "paper.tex"
            paper.write_text(PAPER.replace(r"\CumcmAINotUsed", r"\input claim"), encoding="utf8")
            (root / "claim.tex").write_text(r"\CumcmAIUsed{算法讨论}", encoding="utf8")
            self.assertEqual(self.run_cli(paper)[0], 2)
            (root / "details.tex").write_text(r"\input{usage}", encoding="utf8")
            (root / "usage.tex").write_text("请填写版本号", encoding="utf8")
            code, output = self.run_cli(paper, "--ai-details", root / "details.tex")
            self.assertEqual(code, 1)
            self.assertIn("usage.tex:1", output)


if __name__ == "__main__":
    unittest.main()
