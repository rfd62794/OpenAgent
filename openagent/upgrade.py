"""
Upgrade capability for OpenAgent.
Handles version checking and package updates via PyPI.
"""

import json
import logging
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests
from pydantic import BaseModel, Field


class VersionInfo(BaseModel):
    """
    Data model to represent version information.
    """
    current_version: str
    latest_version: str
    is_compatible: bool = True
    upgrade_available: bool = False
    checked_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> Dict[str, Any]:
        return self.model_dump()


class UpgradeManager:
    """
    A class to manage the self-upgrade capability of the application.
    Handles version checking and package updates.
    """

    def __init__(self, current_version: str, package_name: str = "openagent"):
        """
        Initialize the UpgradeManager with the current version and package name.
        """
        self.current_version = current_version
        self.package_name = package_name
        self.logger = logging.getLogger("openagent.upgrade")

    def check_for_updates(self) -> Optional[str]:
        """
        Check PyPI for the latest version of the package.

        Returns:
            Optional[str]: The latest version if available and newer, None otherwise.
        """
        try:
            response = requests.get(f"https://pypi.org/pypi/{self.package_name}/json", timeout=10)
            response.raise_for_status()
            data = response.json()
            latest_version = data["info"]["version"]
            
            if latest_version != self.current_version:
                return latest_version
            return None
        except Exception as e:
            self.logger.error(f"Failed to check for updates: {e}")
            return None

    def upgrade_package(self) -> bool:
        """
        Upgrade the package to the latest version via pip.

        Returns:
            bool: True if the upgrade was successful, False otherwise.
        """
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", self.package_name])
            return True
        except subprocess.CalledProcessError as e:
            self.logger.error(f"Failed to upgrade package: {e}")
            return False

    def run_upgrade(self) -> Dict[str, Any]:
        """
        Check for updates and upgrade if available.

        Returns:
            Dict[str, Any]: A dictionary containing the upgrade status and details.
        """
        latest_version = self.check_for_updates()
        if latest_version:
            success = self.upgrade_package()
            return {
                "upgrade_available": True,
                "current_version": self.current_version,
                "latest_version": latest_version,
                "upgrade_successful": success
            }
        return {
            "upgrade_available": False,
            "current_version": self.current_version,
            "latest_version": self.current_version,
            "upgrade_successful": None
        }
