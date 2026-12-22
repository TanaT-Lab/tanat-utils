#!/usr/bin/env python3
"""
Check for the latest version of a package on PyPI and warn if an update is available.

The check is skipped when the environment variable ``TANAT_NO_VERSION_CHECK``
is set to ``"1"``, or when the ``CI`` variable is defined (whatever its value).
Network and HTTP errors are never raised: the check is silently abandoned.
"""

import http.client
import json
import os
import urllib.request
import warnings
from importlib.metadata import PackageNotFoundError, version


def _parse_version(v: str) -> tuple:
    return tuple(int(x) for x in v.split(".")[:3])


def check_latest_version(package_name: str):
    """
    Check for the latest version of a package on PyPI and warn if an update is available.

    Skipped when ``TANAT_NO_VERSION_CHECK=1`` or when ``CI`` is defined.
    Network, HTTP and parsing errors are silently ignored.
    """
    if os.environ.get("TANAT_NO_VERSION_CHECK") == "1" or "CI" in os.environ:
        return
    try:
        current = version(package_name)
        with urllib.request.urlopen(
            f"https://pypi.org/pypi/{package_name}/json", timeout=0.5
        ) as r:
            latest = json.loads(r.read())["info"]["version"]
        if _parse_version(current) < _parse_version(latest):
            warnings.warn(
                f"A new release of {package_name} is available: {current} -> {latest}.\n"
                f"To silence this warning, run: pip install --upgrade {package_name}",
                UserWarning,
                stacklevel=2,
            )
    except (
        PackageNotFoundError,
        OSError,
        http.client.HTTPException,
        json.JSONDecodeError,
        KeyError,
        ValueError,
    ):
        pass
