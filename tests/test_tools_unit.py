import pytest
from pydantic import ValidationError
# Importing schemas from the project's schema file
from schemas import IssueKeySchema, CreateIssueSchema, SearchIssuesSchema

# --- IssueKeySchema Tests ---
def test_valid_key():
    """Verify that a standard valid issue key is accepted"""
    schema = IssueKeySchema(issue_key="DEV-1")
    assert schema.issue_key == "DEV-1"

def test_lowercase_converted():
    """Verify automatic conversion from lowercase to uppercase (dev-1 -> DEV-1)"""
    schema = IssueKeySchema(issue_key="dev-1")
    assert schema.issue_key == "DEV-1"

def test_empty_key_raises():
    """Verify that an empty key raises a ValidationError"""
    with pytest.raises(ValidationError):
        IssueKeySchema(issue_key="")

def test_invalid_format_raises():
    """Verify that a malformed key (no dash) raises a ValidationError"""
    with pytest.raises(ValidationError):
        IssueKeySchema(issue_key="INVALID")

# --- CreateIssueSchema Tests ---
def test_empty_summary_raises():
    """Verify that an empty summary is not allowed"""
    with pytest.raises(ValidationError):
        CreateIssueSchema(summary="", issue_type="Bug")

def test_whitespace_summary_raises():
    """Verify that a whitespace-only summary is not allowed"""
    with pytest.raises(ValidationError):
        CreateIssueSchema(summary="   ", issue_type="Bug")

def test_summary_too_long_raises():
    """Verify that a summary exceeding 255 characters raises a ValidationError"""
    with pytest.raises(ValidationError):
        CreateIssueSchema(summary="A" * 256, issue_type="Bug")

def test_invalid_issue_type_raises():
    """Verify that an invalid issue type (not Bug/Task/Epic) raises a ValidationError"""
    with pytest.raises(ValidationError):
        CreateIssueSchema(summary="Test", issue_type="InvalidType")

# --- SearchIssuesSchema Tests ---
def test_max_results_out_of_range_raises():
    """Verify max_results boundary validation (must be between 1 and 50)"""
    with pytest.raises(ValidationError):
        SearchIssuesSchema(jql="project=DEV", max_results=0)
    with pytest.raises(ValidationError):
        SearchIssuesSchema(jql="project=DEV", max_results=51)