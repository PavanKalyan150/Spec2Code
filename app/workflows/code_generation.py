import json
import uuid
from sqlalchemy.orm import Session
from app.models.run import WorkflowRun
from app.models.task import ProjectTask
from app.core.filestore import file_store
from app.core.token_tracer import TokenTracer

class CodeGenerationWorkflow:
    @staticmethod
    def run(db: Session, run_id: str, project_id: str):
        run = db.query(WorkflowRun).filter(WorkflowRun.id == run_id).first()
        if not run:
            return

        run.status = "running"
        db.commit()

        # Step 1: Query tasks associated with planning run for this project
        tasks = db.query(ProjectTask).filter(ProjectTask.project_id == project_id).order_by(ProjectTask.order_index).all()

        generated_summary = []

        for task in tasks:
            task.status = "in_progress"
            db.commit()

            # Execute task code generation & write via FileStore
            target_files = json.loads(task.target_files) if task.target_files else ["app/generated.py"]
            for rel_file in target_files:
                sample_code = f"# Generated code for task: {task.title}\n# Description: {task.description}\n# Pattern: {task.pattern_refs}\n\ndef execute():\n    print('Executing task logic for {task.title}')\n"
                saved_path = file_store.write_generated_file(
                    project_id=project_id,
                    run_id=run_id,
                    relative_path=rel_file,
                    content=sample_code
                )
                generated_summary.append(f"- Generated `{rel_file}` at `{saved_path}`")

            # Record token usage per task execution
            TokenTracer.record_usage(
                db=db,
                run_id=run_id,
                project_id=project_id,
                node_name=f"developer_agent_task_{task.order_index}",
                model_name="gpt-4o",
                prompt_tokens=900,
                completion_tokens=450
            )

            task.status = "completed"
            db.commit()

        run.status = "completed"
        run.result_artifact = "\n".join(generated_summary)
        db.commit()
        return run
