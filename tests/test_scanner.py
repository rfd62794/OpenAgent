import pytest
from openagent.legacy.scanner import RepoScanner

def test_scanner_returns_file_tree(tmp_path):
    (tmp_path / "test.txt").write_text("hello")
    scanner = RepoScanner(str(tmp_path))
    result = scanner.scan()
    assert "file_tree" in result
    assert "test.txt" in result["file_tree"]

def test_scanner_ast_extracts_classes(tmp_path):
    py_file = tmp_path / "sample.py"
    py_file.write_text("class MyTestClass:\n    pass\n")
    scanner = RepoScanner(str(tmp_path))
    ast_result = scanner.extract_ast("sample.py")
    assert "MyTestClass" in ast_result["classes"]

def test_scanner_test_collection(tmp_path):
    test_file = tmp_path / "test_dummy.py"
    test_file.write_text("def test_example():\n    pass\n")
    scanner = RepoScanner(str(tmp_path))
    tests = scanner.collect_tests()
    assert any("test_example" in t for t in tests)

def test_scanner_truncation_preserves_test_files(tmp_path):
    (tmp_path / "tests").mkdir()
    for i in range(65):
        (tmp_path / f"file_{i}.py").write_text("a")
    (tmp_path / "tests" / "test_dummy.py").write_text("a")
    scanner = RepoScanner(str(tmp_path))
    res = scanner.scan()["file_tree"]
    assert "tests/test_dummy.py" in res
    assert len(res) == 61 # 60 + 1 for "... (truncated)"

def test_scanner_truncation_respects_priority_order(tmp_path):
    (tmp_path / "pyproject.toml").write_text("a")
    (tmp_path / "README.md").write_text("a")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_a.py").write_text("a")
    (tmp_path / "main.py").write_text("a")
    
    scanner = RepoScanner(str(tmp_path))
    res = scanner.scan()["file_tree"]
    # Order should be Python files, then tests, then configs, then docs
    idx_main = res.index("main.py")
    idx_test = res.index("tests/test_a.py")
    idx_toml = res.index("pyproject.toml")
    idx_doc = res.index("README.md")
    
    assert idx_main < idx_test < idx_toml < idx_doc
