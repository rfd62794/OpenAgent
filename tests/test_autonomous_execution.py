import pytest
import os
from pathlib import Path
from dotenv import load_dotenv
from openagent.src.agents.executor_agent import ExecutorAgent
from openagent.src.models.code_analysis import ElaboratedTask, Step
from openagent.src.models.execution import ExecutionReport

# Load environment variables for OpenRouter API Key
load_dotenv()


def test_executor_agent_initialization():
    """Test executor initializes correctly"""
    executor = ExecutorAgent()
    assert executor.name == "executor"


def test_executor_execute_create_file(tmp_path):
    """Test creating a file via ExecutorAgent"""
    executor = ExecutorAgent()
    
    test_file = "test_created_file.txt"
    task = ElaboratedTask(
        task_id="test_create",
        title="Test Create",
        original_task={},
        refined_effort_minutes=5,
        refined_risk_level="low",
        steps=[
            Step(
                step_id="step_1",
                sequence=1,
                title="Create Test File",
                description="Creates a test file.",
                action_type="create_file",
                file_path=test_file,
                code_to_insert="Hello World",
                estimated_minutes=1,
                validation_method="ast_check"
            )
        ]
    )
    
    # Run in dry run first
    report = executor.execute_elaborated_task(task, str(tmp_path), dry_run=True)
    assert report.overall_status == "success"
    assert not (tmp_path / test_file).exists()
    
    # Run for real (note: _backup_repository might fail if not a git repo, 
    # but our mock check in _backup_repository handles non-git gracefully with exception)
    # Since tmp_path is not a git repo, we expect backup to fail unless we mock git.
    
    # For unit testing individual methods:
    result = executor._do_create_file(task.steps[0], tmp_path)
    assert (tmp_path / test_file).exists()
    assert (tmp_path / test_file).read_text() == "Hello World"


def test_executor_execute_add_code(tmp_path):
    """Test adding code to a file"""
    executor = ExecutorAgent()
    
    test_file = tmp_path / "test_add.py"
    test_file.write_text("def hello():\n    pass\n", encoding="utf-8")
    
    step = Step(
        step_id="step_2",
        sequence=2,
        title="Add Print",
        description="Adds a print statement.",
        action_type="add_code",
        file_path="test_add.py",
        line_number=2,
        code_to_insert="    print('hi')",
        estimated_minutes=1,
        validation_method="ast_check"
    )
    
    executor._do_add_code(step, tmp_path)
    
    content = test_file.read_text()
    lines = content.splitlines()
    assert "    print('hi')" in lines[1]


def test_executor_execute_modify_code(tmp_path):
    """Test modifying code"""
    executor = ExecutorAgent()
    
    test_file = tmp_path / "test_modify.py"
    test_file.write_text("x = 10\n", encoding="utf-8")
    
    step = Step(
        step_id="step_3",
        sequence=3,
        title="Modify X",
        description="Modifies variable X.",
        action_type="modify_code",
        file_path="test_modify.py",
        before_code="x = 10",
        code_to_insert="x = 20",
        estimated_minutes=1,
        validation_method="ast_check"
    )
    
    executor._do_modify_code(step, tmp_path)
    
    assert test_file.read_text() == "x = 20\n"


def test_executor_verify_execution(tmp_path):
    """Test syntax verification"""
    executor = ExecutorAgent()
    
    # Valid syntax
    (tmp_path / "valid.py").write_text("def f(): pass", encoding="utf-8")
    task_valid = ElaboratedTask(
        task_id="v1", 
        title="Valid", 
        original_task={},
        refined_effort_minutes=1,
        refined_risk_level="low",
        steps=[Step(
            step_id="s1", 
            sequence=1, 
            title="T", 
            description="T",
            action_type="create_file", 
            file_path="valid.py",
            estimated_minutes=1,
            validation_method="ast_check"
        )]
    )
    is_ok, errors = executor._verify_execution(task_valid, str(tmp_path))
    assert is_ok
    assert not errors
    
    # Invalid syntax
    (tmp_path / "invalid.py").write_text("def f(:", encoding="utf-8")
    task_invalid = ElaboratedTask(
        task_id="v2", 
        title="Invalid", 
        original_task={},
        refined_effort_minutes=1,
        refined_risk_level="low",
        steps=[Step(
            step_id="s2", 
            sequence=1, 
            title="T", 
            description="T",
            action_type="create_file", 
            file_path="invalid.py",
            estimated_minutes=1,
            validation_method="ast_check"
        )]
    )
    is_ok, errors = executor._verify_execution(task_invalid, str(tmp_path))
    assert not is_ok
    assert any("Syntax error" in e for e in errors)
