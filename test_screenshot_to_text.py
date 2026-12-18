"""CLI regressions. Use fake compositor and clipboard commands, not a live desktop."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name("noctalia-screenshot-to-text")
PNG = b"\x89PNG\r\n\x1a\n"


class CliTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.dataset = self.root / "OCR data"
        self.dataset.mkdir()
        self.script = self.root / "script's directory with spaces" / SCRIPT.name
        self.script.parent.mkdir()
        self.script.write_bytes(SCRIPT.read_bytes())
        self.env = os.environ.copy()
        for name in ("SCREEN_OCR_LANG", "SCREEN_OCR_TESSDATA"):
            self.env.pop(name, None)
        self.env.update({"PATH": f"{self.bin}:{self.env['PATH']}", "HOME": str(self.root),
                         "TEST_ROOT": str(self.root)})
        self.helper("tesseract", """
import os, sys
from pathlib import Path
Path(os.environ['TEST_ROOT'], 'ocr-args.txt').write_text(repr(sys.argv[1:]))
if '--tessdata-dir' in sys.argv and not Path(sys.argv[sys.argv.index('--tessdata-dir')+1]).is_dir():
    sys.exit(1)
assert sys.stdin.buffer.read().startswith(b'\\x89PNG\\r\\n\\x1a\\n')
if os.environ.get('TEST_PARTIAL_LANGUAGE_LOAD'):
    print("Failed loading language 'missing'", file=sys.stderr)
print(os.environ.get('TEST_OCR_RESULT', 'Olá'))
""")
        self.helper("wl-copy", """
import os, sys
from pathlib import Path
assert sys.argv[1:] == ['--type', 'text/plain;charset=utf-8']
Path(os.environ['TEST_ROOT'], 'clipboard').write_bytes(sys.stdin.buffer.read())
""")
        self.helper("notify-send", """
import os, sys
from pathlib import Path
Path(os.environ['TEST_ROOT'], 'notification').write_text(sys.argv[-1])
""")
        self.helper("noctalia", """
import os, subprocess, sys
from pathlib import Path
args = sys.argv[1:]
assert args[:2] == ['msg', 'screenshot-region']
assert {'--pipe-to-command', '--no-save-to-file', '--no-copy-to-clipboard',
        '--no-annotate', '--no-show-cursor', '--no-remember-last-region'} <= set(args)
if os.environ.get('TEST_CAPTURE_FAILURE'):
    print('Noctalia is unavailable', file=sys.stderr)
    sys.exit(17)
# Noctalia waits for another action when region confirmation is enabled.
if os.environ.get('TEST_CONFIRM_REGION') and '--no-confirm-region' not in args:
    Path(os.environ['TEST_ROOT'], 'region-confirmation').touch()
    sys.exit(0)
if not os.environ.get('TEST_CANCEL'):
    sys.exit(subprocess.run(['/bin/sh', '-c', args[args.index('--pipe-command')+1]],
                           input=b'\\x89PNG\\r\\n\\x1a\\n').returncode)
""")

    def helper(self, name, body):
        p = self.bin / name
        p.write_text(f"#!{sys.executable}\n" + body)
        p.chmod(0o700)

    def cli(self, *args, data=b''):
        return subprocess.run([sys.executable, str(self.script), *args], input=data,
                              capture_output=True, env=self.env, cwd=self.root, timeout=10)

    def test_explicit_and_environment_language_paths_in_print_only(self):
        result = self.cli('--print-only', '--language', 'por', '--tessdata-dir', '~/OCR data', data=PNG)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.decode(), 'Olá\n')
        self.assertIn(repr(str(self.dataset)), (self.root / 'ocr-args.txt').read_text())
        self.env.update(SCREEN_OCR_LANG="por", SCREEN_OCR_TESSDATA="~/OCR data")
        result = self.cli('--print-only', data=PNG)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("'por'", (self.root / 'ocr-args.txt').read_text())
        self.assertFalse((self.root / 'clipboard').exists())

    def test_capture_callback_copies_only_text_and_quotes_paths(self):
        result = self.cli('--language', 'por', '--tessdata-dir', 'OCR data')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.root / 'clipboard').read_text(), 'Olá')
        self.assertIn(repr(str(self.dataset)), (self.root / 'ocr-args.txt').read_text())

    def test_ocr_selection_bypasses_global_confirmation(self):
        self.env['TEST_CONFIRM_REGION'] = '1'
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / 'region-confirmation').exists())
        self.assertEqual((self.root / 'clipboard').read_text(), 'Olá')

    def test_partial_language_load_does_not_replace_clipboard(self):
        self.env['TEST_PARTIAL_LANGUAGE_LOAD'] = '1'
        previous = self.root / 'clipboard'
        previous.write_text('existing')
        result = self.cli('--from-stdin', '--language', 'por+missing', data=PNG)
        self.assertEqual(result.returncode, 1)
        self.assertIn(b'requested language model', result.stderr)
        self.assertEqual(previous.read_text(), 'existing')

    def test_capture_failure_reports_to_shortcut_user(self):
        self.env['TEST_CAPTURE_FAILURE'] = '1'
        result = self.cli()
        self.assertEqual(result.returncode, 17)
        self.assertIn(b'Noctalia is unavailable', result.stderr)
        self.assertIn(b'Noctalia capture request failed', result.stderr)
        self.assertIn("Couldn't start a screenshot", (self.root / 'notification').read_text())
        self.assertFalse((self.root / 'clipboard').exists())

    def test_cancel_blank_and_invalid_image_never_replace_clipboard(self):
        previous = self.root / 'clipboard'
        previous.write_text('existing')
        self.env['TEST_CANCEL'] = '1'
        result = self.cli()
        self.assertEqual(result.returncode, 0)
        self.assertFalse((self.root / 'notification').exists())
        self.assertEqual(self.cli('--from-stdin').returncode, 0)
        self.env['TEST_OCR_RESULT'] = ''
        self.assertEqual(self.cli('--from-stdin', data=PNG).returncode, 0)
        result = self.cli('--print-only', data=b'not a png')
        self.assertEqual(result.returncode, 1)
        self.assertIn(b'Expected a PNG', result.stderr)
        self.assertEqual(previous.read_text(), 'existing')


if __name__ == '__main__':
    unittest.main()
