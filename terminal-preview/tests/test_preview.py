import os
from pathlib import Path
import pty
import subprocess
import tempfile
import unittest


PACKAGE = Path(__file__).resolve().parents[1]


class PreviewTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.trace = self.root / "trace"
        self.image = self.root / "sample image.png"
        self.image.touch()
        self.env = {
            "HOME": str(self.root),
            "PATH": f"{self.root}{os.pathsep}{os.environ['PATH']}",
            "TRACE": str(self.trace),
            "KONSOLE_VERSION": "260803",
        }
        self.command(
            "kitten",
            'if [ "$2" = --detect-support ]; then exit "${NO_KITTY:-0}"; fi\n'
            'printf "%s\\n" kitten "$@" > "$TRACE"\n',
        )
        self.command("xdg-open", 'printf "%s\\n" xdg-open "$@" > "$TRACE"\n')
        self.command("konsole", 'printf "%s\\n" konsole "$@" > "$TRACE"\n')
        self.command("codex", 'printf "%s\\n" "${TERM_PROGRAM:-unset}" "$@" > "$TRACE"\n')

    def command(self, name, script):
        path = self.root / name
        path.write_text("#!/bin/sh\n" + script)
        path.chmod(0o755)

    def launch(self, name, *args, tty=False, **extra):
        command = [str(PACKAGE / "bin" / name), *map(str, args)]
        env = self.env | extra
        if tty:
            master, slave = pty.openpty()
            try:
                subprocess.run(command, env=env, stdin=slave, stdout=slave, stderr=slave,
                               check=True, timeout=10)
            finally:
                os.close(slave)
                os.close(master)
        else:
            subprocess.run(command, env=env, stdin=subprocess.DEVNULL, capture_output=True,
                           check=True, timeout=10)
        return self.trace.read_text().splitlines()

    def test_terminal_drawing_uses_stream_when_supported(self):
        result = self.launch("img", self.image, tty=True)
        self.assertEqual(result, [
            "kitten", "icat", "--stdin=no", "--transfer-mode=stream", "--fit=both", "--",
            str(self.image),
        ])

    def test_unsupported_terminal_uses_default_viewer(self):
        self.assertEqual(
            self.launch("img", self.image, tty=True, NO_KITTY="1"),
            ["xdg-open", str(self.image)],
        )

    def test_background_preview_uses_its_own_installation_path(self):
        self.assertEqual(
            self.launch("img", self.image, DISPLAY=":1"),
            ["konsole", "--new-tab", "--hold", "-e", str(PACKAGE / "bin/img"), str(self.image)],
        )

    def test_codex_hint_requires_a_supported_interactive_konsole(self):
        args = ["resume", "session with spaces"]
        self.assertEqual(
            self.launch("codex-konsole", *args, tty=True),
            ["Konsole-kitty-graphics", *args],
        )
        self.assertEqual(
            self.launch("codex-konsole", *args, tty=True, TMUX_PANE="%1",
                        TERM_PROGRAM="original"),
            ["original", *args],
        )
        self.assertEqual(
            self.launch("codex-konsole", *args, TERM_PROGRAM="original"),
            ["original", *args],
        )

    def test_install_is_repeatable_and_requires_opt_in_to_overwrite(self):
        prefix = self.root / "custom prefix"
        env = self.env | {"PREFIX": str(prefix)}
        command = ["bash", str(PACKAGE / "install.sh")]
        for _ in range(2):
            subprocess.run(command, env=env, capture_output=True, check=True)
        img = prefix / "bin/img"
        self.assertTrue(os.access(img, os.X_OK))
        self.assertTrue((prefix / "share/lilyco-terminal-preview/codex-konsole.zsh").is_file())
        img.write_text("existing command")
        self.assertEqual(subprocess.run(command, env=env, capture_output=True).returncode, 1)
        self.assertEqual(img.read_text(), "existing command")
        subprocess.run([*command, "--force"], env=env, capture_output=True, check=True)
        self.assertEqual(img.read_bytes(), (PACKAGE / "bin/img").read_bytes())


if __name__ == "__main__":
    unittest.main()
