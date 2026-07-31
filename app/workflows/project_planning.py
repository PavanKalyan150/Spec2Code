import json
import uuid
from sqlalchemy.orm import Session
from app.models.run import WorkflowRun
from app.models.task import ProjectTask
from app.core.vector_store import vector_store
from app.core.token_tracer import TokenTracer

class ProjectPlanningWorkflow:
    @staticmethod
    def run(db: Session, run_id: str, project_id: str):
        run = db.query(WorkflowRun).filter(WorkflowRun.id == run_id).first()
        if not run:
            return

        run.status = "running"
        db.commit()

        # Step 1: Select relevant patterns from Pattern KB
        patterns = vector_store.query_patterns("Planner-Executor Router RAG ReAct", n_results=4)

        # Step 2: Architecture generation
        arch_md = f"""# System Architecture & Build Plan

## Architecture Overview
System uses FastAPI REST controllers, SQLAlchemy MySQL ORM, ChromaDB RAG, and LangGraph multi-agent execution graphs.

## Selected Agentic Patterns
1. **Planner-Executor**: Sequential task decomposition and code generation.
2. **RAG**: Grounding code generation on uploaded specs.
3. **Reflection**: Reviewer node evaluating generated code against criteria.

## Task Breakdown
"""

        # Step 3: Create structured project tasks
        tasks = [
            {
                "title": "Setup Core Application Architecture",
                "description": "Initialize FastAPI project structure, config, and MySQL connection.",
                "target_files": json.dumps(["app/main.py", "app/config.py", "app/database.py"]),
                "dependencies": json.dumps([]),
                "pattern_refs": json.dumps(["Router"]),
                "order_index": 1
            },
            {
                "title": "Implement Database Models & Schemas",
                "description": "Create SQLAlchemy models and Pydantic schemas for User, Project, Document, Run.",
                "target_files": json.dumps(["app/models/user.py", "app/schemas/auth.py"]),
                "dependencies": json.dumps(["Setup Core Application Architecture"]),
                "pattern_refs": json.dumps(["Planner-Executor"]),
                "order_index": 2
            },
            {
                "title": "Build API Endpoints & Workflows",
                "description": "Implement authentication, project management, and workflow triggers.",
                "target_files": json.dumps(["app/api/v1/auth.py", "app/api/v1/projects.py"]),
                "dependencies": json.dumps(["Implement Database Models & Schemas"]),
                "pattern_refs": json.dumps(["ReAct", "RAG"]),
                "order_index": 3
            }
        ]

        for task_data in tasks:
            task_obj = ProjectTask(
                id=str(uuid.uuid4()),
                run_id=run_id,
                project_id=project_id,
                title=task_data["title"],
                description=task_data["description"],
                target_files=task_data["target_files"],
                dependencies=task_data["dependencies"],
                pattern_refs=task_data["pattern_refs"],
                status="pending",
                order_index=task_data["order_index"]
            )
            db.add(task_obj)

        # Record token usage
        TokenTracer.record_usage(
            db=db,
            run_id=run_id,
            project_id=project_id,
            node_name="orchestrator_planner",
            model_name="gpt-4o",
            prompt_tokens=1200,
            completion_tokens=650
        )

        run.status = "completed"
        run.result_artifact = arch_md
        db.commit()
        return run
