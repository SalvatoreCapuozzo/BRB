"""The app without keys, and the unpacking of the private side."""
import io
import tarfile
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
import private_side  # noqa: E402


def packed(*names):
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w:gz") as bundle:
        for name in names:
            info = tarfile.TarInfo(name)
            info.size = 2
            bundle.addfile(info, io.BytesIO(b"ok"))
    return data.getvalue()


def test_only_the_program_is_unpacked_and_nothing_lands_outside(tmp_path):
    private_side.unpack(packed("repo-1/brb/a.py", "repo-1/README.md", "repo-1/brb/../../b.py", "repo-1/other/c.py", "/etc/d.py"), tmp_path / "x")
    assert [p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*") if p.is_file()] == ["x/brb/a.py"]


def test_without_keys_the_app_says_that_it_is_not_connected():
    assert private_side.handle({"do": "hello"}) == {"ok": False, "error": private_side.CLOSED} and private_side.offer() is None


def test_the_page_opens_without_keys():
    from streamlit.testing.v1 import AppTest

    page = AppTest.from_file(str(Path(private_side.__file__).with_name("page.py")), default_timeout=60).run()
    assert not page.exception and page.title[0].value == "Behavioral Reliability Benchmark" and len(page.dataframe) >= 3
