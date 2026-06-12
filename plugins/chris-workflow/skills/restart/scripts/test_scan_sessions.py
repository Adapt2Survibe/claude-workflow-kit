#!/usr/bin/env python3
"""Smoke tests for scan_sessions.py -- locks the load-bearing contract guarantees.

Run: python3 scripts/test_scan_sessions.py   (stdlib only, no pytest needed)

These exist because the tool's contract is non-trivial exactly where it matters most for
crash recovery: tail-from-end math, tolerating a corrupt trailing line, and keeping
system-injected noise out of the recognition anchor. A regression in any of those silently
degrades the one scenario the tool is for. The noise-filter case below is the one that would
have caught the P1 found in review.
"""

import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scan_sessions as sc


def write_jsonl(path, objs):
    with open(path, "w", encoding="utf-8") as f:
        for o in objs:
            f.write(json.dumps(o) + "\n")


def user(text, cwd=None):
    o = {"type": "user", "message": {"content": text}}
    if cwd:
        o["cwd"] = cwd
    return o


def assistant(text, cwd=None):
    o = {"type": "assistant", "message": {"content": text}}
    if cwd:
        o["cwd"] = cwd
    return o


class TailLines(unittest.TestCase):
    def test_block_boundary_exact_last_n(self):
        # The seek-backwards math must return exactly the last n lines regardless of block size.
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
            for i in range(20):
                f.write(f"line{i}\n")
            path = f.name
        try:
            for block in (3, 7, 64, 8192):
                got = sc.tail_lines(path, 5, block=block)
                self.assertEqual(got, [f"line{i}" for i in range(15, 20)],
                                 f"wrong tail at block={block}")
        finally:
            os.unlink(path)

    def test_n_larger_than_file(self):
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
            f.write("only\n")
            path = f.name
        try:
            self.assertEqual(sc.tail_lines(path, 10), ["only"])
        finally:
            os.unlink(path)

    def test_no_trailing_newline_and_empty(self):
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
            f.write("a\nb")  # no trailing newline on last line
            path = f.name
        try:
            self.assertEqual(sc.tail_lines(path, 5), ["a", "b"])
        finally:
            os.unlink(path)
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
            path = f.name  # empty file
        try:
            self.assertEqual(sc.tail_lines(path, 5), [])
        finally:
            os.unlink(path)


class ParseLine(unittest.TestCase):
    def test_corrupt_trailing_line_returns_none(self):
        self.assertIsNone(sc.parse_line('{"type": "user", "message"'))  # truncated
        self.assertIsNone(sc.parse_line(""))
        self.assertIsNone(sc.parse_line("   "))
        self.assertEqual(sc.parse_line('{"a": 1}'), {"a": 1})


class MessageText(unittest.TestCase):
    def test_system_blobs_filtered(self):
        # The P1: these injected blobs must NOT reach last_messages -- they poison the anchor.
        for noise in ("<task-notification> 12 done",
                      "<bash-input>ls -la",
                      "<bash-stdout>total 0",
                      "<command-name>foo",
                      "<system-reminder>be good"):
            self.assertIsNone(sc.message_text({"type": "user", "message": {"content": noise}}),
                              f"should have filtered: {noise!r}")

    def test_real_text_kept_even_if_it_mentions_a_tag(self):
        # A message that MENTIONS a tag mid-text is real content and must survive.
        got = sc.message_text({"type": "assistant",
                               "message": {"content": "I extended the filter to drop <task-notification> blobs"}})
        self.assertIsNotNone(got)
        self.assertEqual(got[0], "assistant")

    def test_string_and_list_content(self):
        self.assertEqual(sc.message_text(user("hello"))[1], "hello")
        listed = {"type": "user", "message": {"content": [
            {"type": "text", "text": "part one"},
            {"type": "tool_use", "name": "Bash"},
            {"type": "text", "text": "part two"},
        ]}}
        self.assertEqual(sc.message_text(listed), ("user", "part one part two"))

    def test_tool_result_and_null_text_no_crash(self):
        # tool-result lines carry no text blocks -> None; an explicit null text must not raise.
        self.assertIsNone(sc.message_text({"type": "user", "message": {"content": [
            {"type": "tool_result", "content": "x"}]}}))
        self.assertIsNone(sc.message_text({"type": "assistant", "message": {"content": [
            {"type": "text", "text": None}]}}))


class BuildRecord(unittest.TestCase):
    def test_corrupt_trailing_line_does_not_sink_record(self):
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
            f.write(json.dumps(user("first thing", cwd="/Users/c/Dev/proj")) + "\n")
            f.write(json.dumps(assistant("a reply")) + "\n")
            f.write('{"type": "user", "message":')  # corrupt, no newline
            path = f.name
        try:
            rec = sc.build_record(path, preview_chars=240, n_messages=4)
            self.assertEqual(rec["project"], "proj")
            texts = [m["text"] for m in rec["last_messages"]]
            self.assertIn("first thing", texts)
            self.assertIn("a reply", texts)
            self.assertTrue(rec["resume"].startswith("claude --resume "))
        finally:
            os.unlink(path)

    def test_cwd_last_in_tail_wins(self):
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
            write_jsonl(f.name, [
                user("a", cwd="/Users/c/Dev/old"),
                assistant("b", cwd="/Users/c/Dev/new"),
            ])
            path = f.name
        try:
            rec = sc.build_record(path, preview_chars=240, n_messages=4)
            self.assertEqual(rec["cwd"], "/Users/c/Dev/new")
            self.assertEqual(rec["project"], "new")
        finally:
            os.unlink(path)


class MainEndToEnd(unittest.TestCase):
    def test_missing_projects_dir_emits_empty_array(self):
        old_dir, old_argv = sc.PROJECTS_DIR, sys.argv
        sc.PROJECTS_DIR = "/nonexistent/path/does/not/exist"
        sys.argv = ["scan_sessions.py", "--limit", "5"]
        try:
            buf = io.StringIO()
            with redirect_stdout(buf):
                sc.main()
            self.assertEqual(json.loads(buf.getvalue()), [])
        finally:
            sc.PROJECTS_DIR, sys.argv = old_dir, old_argv


if __name__ == "__main__":
    unittest.main(verbosity=2)
