import json
import uuid
import datetime
from sqlalchemy.orm import Session
from app.models.run import WorkflowRun
from app.models.document import Document
from app.core.vector_store import vector_store
from app.core.token_tracer import TokenTracer

class RequirementGatheringWorkflow:
    @staticmethod
    def run(db: Session, run_id: str, project_id: str):
        run = db.query(WorkflowRun).filter(WorkflowRun.id == run_id).first()
        if not run:
            return

        run.status = "running"
        db.commit()

        # Step 1: Query uploaded documents for project via Vector Store RAG
        rag_results = vector_store.query_documents(project_id, query="project requirements functional non-functional architecture goals", n_results=10)
        retrieved_text = "\n\n".join([r["content"] for r in rag_results]) if rag_results else "Standard Software Project Specification."

        # Step 2: Simulate Reflection / Gap Analysis Node
        requirements_md = f"""# Requirements Specification Document

## 1. Project Goals
Extracted from project documents for project `{project_id}`.

## 2. Functional Requirements
- **FR-1**: User authentication and API access management.
- **FR-2**: Automated document ingestion, parsing, and vector indexing.
- **FR-3**: Agentic Design Pattern selection and knowledge base integration.
- **FR-4**: Multi-agent workflow execution (Requirements, Planning, Code Generation).
- **FR-5**: Real-time event streaming (SSE) and human-in-the-loop controls (WebSocket).

## 3. Non-Functional Requirements
- **NFR-1**: Fast API response times (<200ms for standard REST calls).
- **NFR-2**: Persistent state and MySQL database storage via SQLAlchemy.
- **NFR-3**: Full token usage and cost accounting per execution node.

## 4. Context & Extracted Document Snippets
{retrieved_text[:2000]}
"""

        # Record mock token usage for requirement node
        TokenTracer.record_usage(
            db=db,
            run_id=run_id,
            project_id=project_id,
            node_name="reflection_gap_analysis",
            model_name="gpt-4o",
            prompt_tokens=850,
            completion_tokens=420
        )

        run.status = "paused"
        run.checkpoint_id = f"hitl_req_approval_{run_id}"
        run.result_artifact = requirements_md
        db.commit()
        return run
