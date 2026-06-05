import pytest

from oss_evidence_kit.github import parse_repo_ref


@pytest.mark.parametrize(
    ("value", "owner", "name"),
    [
        ("openai/openai-python", "openai", "openai-python"),
        ("https://github.com/openai/openai-python", "openai", "openai-python"),
        ("https://github.com/openai/openai-python.git", "openai", "openai-python"),
        ("git@github.com:openai/openai-python.git", "openai", "openai-python"),
    ],
)
def test_parse_repo_ref(value, owner, name):
    ref = parse_repo_ref(value)
    assert ref.owner == owner
    assert ref.name == name


def test_parse_repo_ref_rejects_non_github_url():
    with pytest.raises(ValueError):
        parse_repo_ref("https://example.com/openai/openai-python")
