from google.cloud import aiplatform
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class VertexAIDistributedTrainer:
    """
    A class to handle distributed training using Vertex AI's capabilities.
    """

    def __init__(self, project_id: str, location: str):
        """
        Initialize the Vertex AI distributed trainer.

        Args:
            project_id: GCP project ID
            location: GCP region/location
        """
        self.project_id = project_id
        self.location = location
        aiplatform.init(project=project_id, location=location)

    def create_distributed_training_job(
        self,
        display_name: str,
        container_uri: str,
        machine_type: str = "n1-standard-4",
        accelerator_type: Optional[str] = None,
        accelerator_count: Optional[int] = None,
        replica_count: int = 1,
        args: Optional[list] = None,
        environment_variables: Optional[Dict[str, str]] = None,
    ) -> aiplatform.CustomJob:
        """
        Create and run a distributed training job on Vertex AI.

        Args:
            display_name: Name for the job
            container_uri: URI of the container image
            machine_type: Machine type to use
            accelerator_type: Type of accelerator (e.g., 'NVIDIA_TESLA_T4')
            accelerator_count: Number of accelerators
            replica_count: Number of replicas
            args: Command line arguments to pass to the container
            environment_variables: Environment variables to set

        Returns:
            The created CustomJob object
        """
        worker_pool_specs = [
            {
                "machine_spec": {
                    "machine_type": machine_type,
                    "accelerator_type": accelerator_type,
                    "accelerator_count": accelerator_count,
                },
                "replica_count": replica_count,
                "container_spec": {
                    "image_uri": container_uri,
                    "args": args,
                    "env": environment_variables,
                },
            }
        ]

        job = aiplatform.CustomJob(
            display_name=display_name,
            worker_pool_specs=worker_pool_specs,
            project=self.project_id,
            location=self.location,
        )

        logger.info(f"Created distributed training job: {display_name}")
        return job

    def run_job(self, job: aiplatform.CustomJob) -> None:
        """
        Run a created distributed training job.

        Args:
            job: The CustomJob to run
        """
        job.run()
        logger.info(f"Started distributed training job: {job.display_name}")
