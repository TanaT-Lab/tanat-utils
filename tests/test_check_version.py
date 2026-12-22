#!/usr/bin/env python3
"""
Tests for the version checking functionality.
"""

import http.client
import json
import urllib.error
from unittest.mock import MagicMock, patch

import pytest

from tanat_utils.check_version import check_latest_version


@pytest.fixture(autouse=True)
def _enable_version_check(monkeypatch):
    """
    Clears the skip variables so the check runs (and never reaches the network
    unless a test patches urlopen).
    """
    monkeypatch.delenv("TANAT_NO_VERSION_CHECK", raising=False)
    monkeypatch.delenv("CI", raising=False)


class SlowResponse:
    """
    Response whose read() times out, as in issue tanat-utils#1.
    """

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        raise TimeoutError("The read operation timed out")


def _mock_response(latest: str):
    """
    Creates a mock response object for urllib.request.urlopen that simulates a JSON response from PyPI.
    """
    mock = MagicMock()
    mock.__enter__ = lambda s: s
    mock.__exit__ = MagicMock(return_value=False)
    mock.read.return_value = json.dumps({"info": {"version": latest}}).encode()
    return mock


def test_warns_when_outdated():
    """
    Tests that a warning is issued when the installed version is outdated.
    """
    with patch("tanat_utils.check_version.version", return_value="0.1.0"):
        with patch("urllib.request.urlopen", return_value=_mock_response("0.2.0")):
            with pytest.warns(UserWarning, match="0.2.0"):
                check_latest_version("tanat-utils")


def test_no_warning_when_up_to_date(recwarn):
    """
    Tests that no warning is issued when the installed version is up to date.
    """
    with patch("tanat_utils.check_version.version", return_value="0.1.0"):
        with patch("urllib.request.urlopen", return_value=_mock_response("0.1.0")):
            check_latest_version("tanat-utils")
    assert len(recwarn) == 0


def test_silent_on_network_error(recwarn):
    """
    Tests that no warning is issued when there is a network error while checking for the latest version.
    """
    with patch("tanat_utils.check_version.version", return_value="0.1.0"):
        with patch(
            "urllib.request.urlopen", side_effect=urllib.error.URLError("timeout")
        ):
            check_latest_version("tanat-utils")
    assert len(recwarn) == 0


def test_silent_on_slow_read(recwarn):
    """
    Tests that a read timeout (issue tanat-utils#1) is swallowed: no exception, no warning.
    """
    with patch("tanat_utils.check_version.version", return_value="0.1.0"):
        with patch("urllib.request.urlopen", return_value=SlowResponse()):
            assert check_latest_version("tanat-utils") is None
    assert len(recwarn) == 0


@pytest.mark.parametrize(
    "exc",
    [
        urllib.error.URLError("boom"),
        TimeoutError("timed out"),
        ConnectionError("reset"),
        ConnectionResetError("reset"),
        OSError("generic"),
        http.client.RemoteDisconnected("closed"),
        http.client.IncompleteRead(b"partial"),
        http.client.HTTPException("bad"),
    ],
    ids=lambda e: type(e).__name__,
)
def test_silent_on_os_and_http_errors(exc, recwarn):
    """
    Tests that any OSError or http.client.HTTPException raised by urlopen is swallowed.
    """
    with patch("tanat_utils.check_version.version", return_value="0.1.0"):
        with patch("urllib.request.urlopen", side_effect=exc):
            assert check_latest_version("tanat-utils") is None
    assert len(recwarn) == 0


def test_env_no_version_check_skips(monkeypatch, recwarn):
    """
    Tests that TANAT_NO_VERSION_CHECK=1 skips the check: urlopen is not called, no warning.
    """
    monkeypatch.setenv("TANAT_NO_VERSION_CHECK", "1")
    with patch("tanat_utils.check_version.version", return_value="0.1.0"):
        with patch("urllib.request.urlopen") as urlopen:
            check_latest_version("tanat-utils")
    urlopen.assert_not_called()
    assert len(recwarn) == 0


@pytest.mark.parametrize("value", ["", "true", "0"])
def test_env_no_version_check_other_values_do_not_skip(value, monkeypatch):
    """
    Tests that TANAT_NO_VERSION_CHECK values other than "1" do not skip the check.
    """
    monkeypatch.setenv("TANAT_NO_VERSION_CHECK", value)
    with patch("tanat_utils.check_version.version", return_value="0.1.0"):
        with patch(
            "urllib.request.urlopen", return_value=_mock_response("0.1.0")
        ) as urlopen:
            check_latest_version("tanat-utils")
    urlopen.assert_called_once()


@pytest.mark.parametrize("value", ["", "1", "true"])
def test_ci_defined_skips(value, monkeypatch, recwarn):
    """
    Tests that CI being defined (whatever its value) skips the check: urlopen is not called.
    """
    monkeypatch.setenv("CI", value)
    with patch("tanat_utils.check_version.version", return_value="0.1.0"):
        with patch("urllib.request.urlopen") as urlopen:
            check_latest_version("tanat-utils")
    urlopen.assert_not_called()
    assert len(recwarn) == 0
