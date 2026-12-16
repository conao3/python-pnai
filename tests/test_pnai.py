import os
import shlex
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from unittest.mock import patch

from pnai import rep
from pnai.__main__ import main
from pnai.types import Result


def python_command(code: str) -> str:
    args = [sys.executable, "-c", code]
    return subprocess.list2cmdline(args) if os.name == "nt" else shlex.join(args)


def run_module(*args: str, commands: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "pnai", *args],
        input=commands,
        text=True,
        capture_output=True,
        timeout=10,
    )


class ExecutionTests(unittest.TestCase):
    def test_read_preserves_shell_input(self):
        command = "  echo fixture  "
        self.assertEqual(rep.read_(command), command)

    def test_default_result_keeps_streams_unset_and_nonzero_status(self):
        command = "exit 7"
        result = rep.eval_(command)

        self.assertIsInstance(result, Result)
        self.assertEqual(result.proc.args, command)
        self.assertEqual(result.proc.returncode, 7)
        self.assertIsNone(result.proc.stdout)
        self.assertIsNone(result.proc.stderr)

    def test_capture_separates_streams_without_decoding_or_checking_status(self):
        command = python_command(
            "import sys; sys.stdout.buffer.write(bytes([255])); "
            "sys.stderr.buffer.write(b'fixture error'); sys.exit(8)"
        )

        proc = rep.eval_(command, capture_output=True).proc

        self.assertEqual(proc.stdout, b"\xff")
        self.assertEqual(proc.stderr, b"fixture error")
        self.assertEqual(proc.returncode, 8)

    def test_capture_distinguishes_empty_streams_from_uncaptured_streams(self):
        proc = rep.eval_("exit 0", capture_output=True).proc

        self.assertEqual(proc.stdout, b"")
        self.assertEqual(proc.stderr, b"")

    def test_rep_keeps_string_return_and_supports_capture(self):
        self.assertEqual(rep.rep("exit 0"), rep.print_(rep.eval_("exit 0")))
        command = python_command("print('captured fixture')")
        formatted = rep.rep(command, capture_output=True)
        self.assertIn("stdout=b'captured fixture", formatted)


class PromptTests(unittest.TestCase):
    def test_blank_lines_do_not_launch_a_shell_and_commands_keep_their_spaces(self):
        command = "  echo fixture  "
        result = Result(proc=subprocess.CompletedProcess(command, 0))
        with (
            patch("builtins.input", side_effect=["", " \t", command, EOFError]) as read,
            patch("pnai.__main__.rep.eval_", return_value=result) as run,
            redirect_stdout(StringIO()) as output,
        ):
            main([])

        run.assert_called_once_with(command)
        self.assertEqual(read.call_count, 4)
        self.assertEqual(read.call_args.args, ("pnai> ",))
        self.assertEqual(output.getvalue(), "\n")

    def test_ctrl_c_exits_both_at_the_prompt_and_during_execution(self):
        for at_prompt in (True, False):
            with (
                self.subTest(at_prompt=at_prompt),
                patch(
                    "builtins.input",
                    side_effect=[KeyboardInterrupt] if at_prompt else ["echo fixture"],
                ) as read,
                patch("pnai.__main__.rep.eval_", side_effect=KeyboardInterrupt) as run,
                redirect_stdout(StringIO()) as output,
            ):
                main([])
                read.assert_called_once_with("pnai> ")
                self.assertEqual(run.call_count, 0 if at_prompt else 1)
                self.assertEqual(output.getvalue(), "\n")

    def test_expected_execution_errors_reach_stderr_and_prompt_recovers(self):
        good = "echo fixture"
        result = Result(proc=subprocess.CompletedProcess(good, 0))
        with (
            patch(
                "builtins.input", side_effect=["echo one", "echo two", good, EOFError]
            ),
            patch(
                "pnai.__main__.rep.eval_",
                side_effect=[
                    OSError("fixture unavailable"),
                    ValueError("fixture invalid"),
                    result,
                ],
            ) as run,
            redirect_stdout(StringIO()) as output,
            redirect_stderr(StringIO()) as errors,
        ):
            main(["--status"])

        self.assertEqual(run.call_count, 3)
        self.assertEqual(output.getvalue(), "\n")
        self.assertEqual(
            errors.getvalue().splitlines(),
            ["pnai: fixture unavailable", "pnai: fixture invalid", "[exit 0]"],
        )

    def test_unreadable_input_exits_instead_of_retrying_the_prompt(self):
        with (
            patch(
                "builtins.input", side_effect=OSError("fixture input unavailable")
            ) as read,
            redirect_stderr(StringIO()) as errors,
            self.assertRaises(SystemExit) as exit_status,
        ):
            main([])

        read.assert_called_once_with("pnai> ")
        self.assertEqual(exit_status.exception.code, 1)
        self.assertEqual(
            errors.getvalue().splitlines(), ["pnai: fixture input unavailable"]
        )

    def test_module_entry_point_streams_commands_and_keeps_running_after_failure(self):
        process = run_module(commands="echo first-fixture\nexit 7\necho last-fixture\n")

        self.assertEqual(process.returncode, 0)
        self.assertIn("\n", process.stdout)
        self.assertIn("first-fixture", process.stdout)
        self.assertIn("last-fixture", process.stdout)
        self.assertEqual(process.stdout.count("pnai> "), 4)
        self.assertNotIn("CompletedProcess", process.stdout)
        self.assertEqual(process.stderr, "")

    def test_module_status_is_written_to_stderr_without_changing_session_exit(self):
        process = run_module("--status", commands="exit 7\n  \necho still-running\n")

        self.assertEqual(process.returncode, 0)
        self.assertIn("still-running", process.stdout)
        self.assertNotIn("[exit", process.stdout)
        self.assertEqual(process.stderr.splitlines(), ["[exit 7]", "[exit 0]"])

    def test_help_exits_without_entering_prompt(self):
        process = run_module("--help", commands="echo do-not-run\n")

        self.assertEqual(process.returncode, 0)
        self.assertIn("--status", process.stdout)
        self.assertNotIn("pnai> ", process.stdout)
        self.assertNotIn("do-not-run", process.stdout)
        self.assertEqual(process.stderr, "")


if __name__ == "__main__":
    unittest.main()
