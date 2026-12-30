from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from terraform import cloud


@pytest.fixture
def backend():
    return {
        "hostname": "example.com",
        "token": "test-token",
        "organization": "example",
        "workspaces": {"prefix": "test-"},
    }


def test_new_workspace_reports_creation(monkeypatch, backend):
    api = Mock()
    api.post.return_value.json.return_value = {"data": {"id": "ws-123"}}
    monkeypatch.setattr(cloud, "TerraformCloudApi", Mock(return_value=api))

    assert cloud.new_workspace(backend, "demo") is True
    assert api.post.call_args.args[1]["data"]["attributes"]["name"] == "test-demo"


def test_new_workspace_reports_existing(monkeypatch, backend):
    response = SimpleNamespace(json=lambda: {"errors": [{"detail": "Name has already been taken"}]})
    api = Mock()
    api.post.side_effect = cloud.CloudException("conflict", response)
    monkeypatch.setattr(cloud, "TerraformCloudApi", Mock(return_value=api))

    assert cloud.new_workspace(backend, "demo") is False
