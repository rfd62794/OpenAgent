"""
Agent Factory: Initialize all agents with tools.

This module creates the three core agents and registers their tools.
Uses relative imports to maintain package integrity.
"""

from typing import Dict, Any, List

from ..agents.auditor_agent import AuditorAgent
from ..agents.coder_agent import CoderAgent
from ..agents.self_auditor_agent import SelfAuditorAgent
from ..agents.designer_agent import DesignerAgent
from ..agents.elaborator_agent import TaskElaboratorAgent
from ..agents.verification_agent import VerificationAgent
from ..agents.directive_generator_agent import DirectiveGeneratorAgent

# Import tool functions (standard Python functions, not decorated)
from ..tools.repo_scanner_tool import (
    scan_repository,
    scan_specific_directory,
)
from ..tools.doc_reader_tool import (
    read_document,
    read_multiple_documents,
    parse_spec_md,
)
from ..tools.state_writer_tool import (
    update_current_state,
    write_assessment_result,
    write_directive_result,
)


class AgentFactory:
    """Factory for creating and configuring all agents."""
    
    @staticmethod
    def create_auditor_agent() -> AuditorAgent:
        """
        Create AuditorAgent with all necessary tools.
        
        Returns:
            Configured AuditorAgent
        """
        auditor = AuditorAgent()
        
        # Register tools (ADK v1.27.0 auto-wraps them)
        auditor.register_tools([
            scan_repository,
            scan_specific_directory,
            read_document,
            read_multiple_documents,
            parse_spec_md,
        ])
        
        return auditor
    
    @staticmethod
    def create_coder_agent() -> CoderAgent:
        """
        Create CoderAgent with all necessary tools.
        
        Returns:
            Configured CoderAgent
        """
        coder = CoderAgent()
        
        # Register tools
        coder.register_tools([
            scan_repository,
            read_document,
            parse_spec_md,
        ])
        
        return coder
    
    @staticmethod
    def create_self_auditor_agent() -> SelfAuditorAgent:
        """
        Create SelfAuditorAgent with all necessary tools.
        
        Returns:
            Configured SelfAuditorAgent
        """
        self_auditor = SelfAuditorAgent()
        
        # Register tools
        self_auditor.register_tools([
            scan_repository,
            scan_specific_directory,
            read_document,
            read_multiple_documents,
            parse_spec_md,
        ])
        
        return self_auditor
    
    @staticmethod
    def create_designer_agent() -> DesignerAgent:
        """
        Create DesignerAgent with all necessary tools.
        
        Returns:
            Configured DesignerAgent
        """
        designer = DesignerAgent()
        
        # Register tools
        designer.register_tools([
            scan_repository,
            read_document,
            parse_spec_md,
        ])
        
        return designer

    @staticmethod
    def create_elaborator_agent() -> TaskElaboratorAgent:
        """
        Create TaskElaboratorAgent with all necessary tools.
        
        Returns:
            Configured TaskElaboratorAgent
        """
        elaborator = TaskElaboratorAgent()
        
        # Register tools
        elaborator.register_tools([
            scan_repository,
            read_document,
            parse_spec_md,
        ])
        
        return elaborator

    @staticmethod
    def create_verification_agent() -> VerificationAgent:
        """
        Create VerificationAgent with all necessary tools.
        
        Returns:
            Configured VerificationAgent
        """
        verifier = VerificationAgent()
        
        # Register tools
        verifier.register_tools([
            scan_repository,
            read_document,
            parse_spec_md,
        ])
        
        return verifier

    @staticmethod
    def create_directive_generator_agent() -> DirectiveGeneratorAgent:
        """
        Create DirectiveGeneratorAgent with all necessary tools.
        
        Returns:
            Configured DirectiveGeneratorAgent
        """
        generator = DirectiveGeneratorAgent()
        
        # Register tools
        generator.register_tools([
            scan_repository,
            read_document,
        ])
        
        return generator

    @staticmethod
    def create_all_agents() -> Dict[str, Any]:
        """
        Create and return all agents.
        
        Returns:
            Dictionary with all agent instances
        """
        return {
            "auditor": AgentFactory.create_auditor_agent(),
            "coder": AgentFactory.create_coder_agent(),
            "self_auditor": AgentFactory.create_self_auditor_agent(),
            "designer": AgentFactory.create_designer_agent(),
            "elaborator": AgentFactory.create_elaborator_agent(),
            "verifier": AgentFactory.create_verification_agent(),
            "directive_generator": AgentFactory.create_directive_generator_agent(),
        }


# Global agent instances (lazy-loaded)
_agents = None


def get_agents() -> Dict[str, Any]:
    """Get or create the global agent instances."""
    global _agents
    if _agents is None:
        _agents = AgentFactory.create_all_agents()
    return _agents
