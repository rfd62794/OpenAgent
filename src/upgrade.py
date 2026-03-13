import requests
import subprocess
import sys
from typing import Optional, Dict, Any
class VersionInfo:
    """
    Data model to represent version information.

    Attributes:
        current_version (str): The currently installed version.
        latest_version (str): The latest available version.
        is_compatible (bool): Whether the latest version is compatible with the current version.
    """

    def __init__(self, current_version: str, latest_version: str, is_compatible: bool):
        self.current_version = current_version
        self.latest_version = latest_version
        self.is_compatible = is_compatible

import requests
import os
import shutil
import tempfile
import subprocess
from typing import Optional

class UpgradeManager:
    def __init__(self, current_version: str, repo_url: str):
        self.current_version = current_version
        self.repo_url = repo_url

    def check_for_updates(self) -> Optional[str]:
        """Check if a newer version is available.
        
        Returns:
            Optional[str]: The latest version if available, None otherwise.
        """
        try:
            response = requests.get(f"{self.repo_url}/latest_version")
            response.raise_for_status()
            latest_version = response.text.strip()
            if latest_version > self.current_version:
                return latest_version
            return None
        except requests.RequestException:
            return None

    def download_update(self, version: str) -> Optional[str]:
        """Download the update package for the specified version.
        
        Args:
            version (str): The version to download.
            
        Returns:
            Optional[str]: Path to the downloaded package if successful, None otherwise.
        """
        try:
            temp_dir = tempfile.mkdtemp()
            package_url = f"{self.repo_url}/download/{version}"
            response = requests.get(package_url, stream=True)
            response.raise_for_status()
            
            package_path = os.path.join(temp_dir, f"update_{version}.zip")
            with open(package_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            return package_path
        except (requests.RequestException, IOError):
            return None

    def apply_update(self, package_path: str) -> bool:
        """Apply the update from the downloaded package.
        
        Args:
            package_path (str): Path to the update package.
            
        Returns:
            bool: True if the update was applied successfully, False otherwise.
        """
        try:
            # Extract the package to a temporary directory
            temp_dir = tempfile.mkdtemp()
            shutil.unpack_archive(package_path, temp_dir)
            
            # Run the update script if it exists
            update_script = os.path.join(temp_dir, "update.sh")
            if os.path.exists(update_script):
                subprocess.run([update_script], check=True)
            
            # Clean up
            shutil.rmtree(temp_dir)
            return True
        except (shutil.Error, subprocess.CalledProcessError, IOError):
            return False

    def perform_upgrade(self) -> bool:
        """Perform the entire upgrade process.
        
        Returns:
            bool: True if the upgrade was successful, False otherwise.
        """
        latest_version = self.check_for_updates()
        if not latest_version:
            return False
        
        package_path = self.download_update(latest_version)
        if not package_path:
            return False
        
        return self.apply_update(package_path)
    def __repr__(self):
        return f"VersionInfo(current_version={self.current_version}, latest_version={self.latest_version}, is_compatible={self.is_compatible})"

    def to_dict(self):
        """
        Convert the VersionInfo object to a dictionary.

        Returns:
            dict: A dictionary representation of the VersionInfo object.
        """
        return {
            "current_version": self.current_version,
            "latest_version": self.latest_version,
            "is_compatible": self.is_compatible
        }

    @classmethod
    def from_dict(cls, data: dict):
        """
        Create a VersionInfo object from a dictionary.

        Args:
            data (dict): A dictionary containing version information.

        Returns:
            VersionInfo: A VersionInfo object.
        """
        return cls(
            current_version=data["current_version"],
            latest_version=data["latest_version"],
            is_compatible=data["is_compatible"]
        )

class UpgradeManager:
    """
    A class to manage the self-upgrade capability of the application.
    Handles version checking and package updates.
    """

    def __init__(self, current_version: str, package_name: str):
        """
        Initialize the UpgradeManager with the current version and package name.

        Args:
            current_version (str): The current version of the package.
            package_name (str): The name of the package to upgrade.
        """
        self.current_version = current_version
        self.package_name = package_name

    def check_for_updates(self) -> Optional[str]:
        """
        Check PyPI for the latest version of the package.

        Returns:
            Optional[str]: The latest version if available, None otherwise.
        """
        try:
            response = requests.get(f"https://pypi.org/pypi/{self.package_name}/json")
            response.raise_for_status()
            data = response.json()
            latest_version = data["info"]["version"]
            return latest_version if latest_version != self.current_version else None
        except requests.RequestException:
            return None

    def upgrade_package(self) -> bool:
        """
        Upgrade the package to the latest version.

        Returns:
            bool: True if the upgrade was successful, False otherwise.
        """
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", self.package_name])
            return True
        except subprocess.CalledProcessError:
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
                "latest_version": latest_version,
                "upgrade_successful": success
            }
        return {
            "upgrade_available": False,
            "latest_version": None,
            "upgrade_successful": None
        }