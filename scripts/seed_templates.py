#!/usr/bin/env python
"""Seed database with pre-configured templates."""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.database import SessionLocal
from app.models.template import Template

TEMPLATES = [
    {
        "name": "Customer Support Agent",
        "description": "Pre-configured agent for customer support with RAG access",
        "template_type": "agent",
        "category": "support",
        "tags": ["customer-service", "support", "rag"],
        "config": {
            "llm_provider": "openai",
            "llm_model": "gpt-4o-mini",
            "temperature": 0.7,
            "max_tokens": 1500,
            "system_prompt": (
                "You are a helpful customer support agent. "
                "Use the knowledge base to find accurate information and help customers. "
                "Be polite, professional, and concise."
            ),
            "tools": ["search_knowledge_base"],
        },
    },
    {
        "name": "Data Extraction Agent",
        "description": "Extract structured data and metadata from text",
        "template_type": "agent",
        "category": "extraction",
        "tags": ["data", "extraction", "metadata"],
        "config": {
            "llm_provider": "openai",
            "llm_model": "gpt-4o-mini",
            "temperature": 0.3,
            "max_tokens": 2000,
            "system_prompt": (
                "You are a data extraction specialist. "
                "Extract structured information from text accurately. "
                "Return results in JSON format when possible."
            ),
            "tools": ["extract_metadata"],
        },
    },
    {
        "name": "Research Assistant",
        "description": "Research agent with RAG capabilities",
        "template_type": "agent",
        "category": "research",
        "tags": ["research", "analysis", "rag"],
        "config": {
            "llm_provider": "anthropic",
            "llm_model": "claude-3-5-sonnet-20241022",
            "temperature": 0.7,
            "max_tokens": 3000,
            "system_prompt": (
                "You are a research assistant with access to a knowledge base. "
                "Provide well-researched, accurate answers with citations. "
                "Be thorough and analytical in your responses."
            ),
            "tools": ["search_knowledge_base"],
        },
    },
    {
        "name": "RAG Q&A System",
        "description": "Simple RAG-based question answering workflow",
        "template_type": "workflow",
        "category": "rag",
        "tags": ["rag", "qa", "search"],
        "config": {
            "nodes": [
                {"id": "input", "type": "input", "params": {"output_key": "query"}},
                {
                    "id": "rag",
                    "type": "rag",
                    "params": {"query_key": "query", "output_key": "context"},
                },
                {
                    "id": "agent",
                    "type": "agent",
                    "params": {
                        "agent_id": None,  # User needs to select
                        "input_key": "context",
                        "output_key": "answer",
                    },
                },
                {"id": "output", "type": "output", "params": {"input_key": "answer"}},
            ],
            "edges": [
                {"source": "input", "target": "rag"},
                {"source": "rag", "target": "agent"},
                {"source": "agent", "target": "output"},
            ],
        },
    },
    {
        "name": "Multi-Agent Collaboration",
        "description": "Workflow with multiple specialized agents",
        "template_type": "workflow",
        "category": "collaboration",
        "tags": ["multi-agent", "collaboration", "complex"],
        "config": {
            "nodes": [
                {"id": "input", "type": "input", "params": {}},
                {
                    "id": "researcher",
                    "type": "agent",
                    "params": {"agent_id": None, "role": "researcher"},
                },
                {
                    "id": "analyzer",
                    "type": "agent",
                    "params": {"agent_id": None, "role": "analyzer"},
                },
                {
                    "id": "writer",
                    "type": "agent",
                    "params": {"agent_id": None, "role": "writer"},
                },
                {"id": "output", "type": "output", "params": {}},
            ],
            "edges": [
                {"source": "input", "target": "researcher"},
                {"source": "researcher", "target": "analyzer"},
                {"source": "analyzer", "target": "writer"},
                {"source": "writer", "target": "output"},
            ],
        },
    },
]


def seed_templates():
    """Seed database with templates."""
    db = SessionLocal()
    
    try:
        # Check if templates already exist
        existing = db.query(Template).count()
        if existing > 0:
            print(f"Database already has {existing} templates. Skipping seed.")
            return

        # Create templates
        for template_data in TEMPLATES:
            template = Template(**template_data)
            db.add(template)
        
        db.commit()
        print(f"Successfully seeded {len(TEMPLATES)} templates!")

    except Exception as e:
        print(f"Error seeding templates: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed_templates()

