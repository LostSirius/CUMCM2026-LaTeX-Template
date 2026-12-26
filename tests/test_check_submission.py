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


if __name__ == "__main__":
    unittest.main()
