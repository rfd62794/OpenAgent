import pytest
from openagent.scanner import RepoScanner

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
