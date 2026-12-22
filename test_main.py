from integrity import compare, snapshot


def test_detects_changes(tmp_path):
    (tmp_path / "a").write_text("1")
    (tmp_path / "b").write_text("2")
    old = snapshot(tmp_path, None)
    (tmp_path / "a").write_text("changed")
    (tmp_path / "b").unlink()
    (tmp_path / "c").write_text("3")
    assert compare(old, snapshot(tmp_path, None)) == {"added": ["c"], "removed": ["b"], "changed": ["a"]}
