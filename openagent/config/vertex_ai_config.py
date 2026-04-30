from dataclasses import dataclass

@dataclass
class VertexAIConfig:
    """
    Configuration class for Vertex AI distributed execution.

    Attributes:
        project_id (str): Google Cloud project ID.
        location (str): Region where Vertex AI resources will be created.
        staging_bucket (str): GCS bucket for staging files.
        service_account (str): Service account email for Vertex AI operations.
        machine_type (str): Machine type for training jobs.
        accelerator_type (str): Type of accelerator (GPU/TPU) for training.
        accelerator_count (int): Number of accelerators.
    """
    project_id: str
    location: str = "us-central1"
    staging_bucket: str = ""
    service_account: str = ""
    machine_type: str = "n1-standard-4"
    accelerator_type: str = ""
    accelerator_count: int = 0

    def validate(self):
        """Validates the configuration."""
        if not self.project_id:
            raise ValueError("project_id must be specified")
        if not self.staging_bucket:
            raise ValueError("staging_bucket must be specified")
