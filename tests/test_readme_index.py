from pathlib import Path
import subprocess
import sys

import pytest

START = "# Available Galaxy - clusters"
END = "# Online documentation"


@pytest.mark.parametrize("markers", [(START,), (END,), (END, START), (START, START, END), (START, END, END)])
def test_bad_markers_leave_readme_untouched(tmp_path, markers):
    for directory in ["clusters", "galaxies", "tools"]:
        (tmp_path / directory).mkdir()
    path = tmp_path / "README.md"
    content = "\n".join(["Intro", *markers, "Keep this section."])
    path.write_text(content)
    script = Path(__file__).resolve().parents[1] / "tools/update_README_with_index.py"
    result = subprocess.run([sys.executable, script], cwd=tmp_path / "tools", capture_output=True)
    assert result.returncode != 0 and b"unchanged" in result.stderr
    assert path.read_text() == content
