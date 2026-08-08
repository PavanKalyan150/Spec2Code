import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db, SessionLocal
from app.models.user import User
from app.models.project import Project
from app.models.run import WorkflowRun
from app.models.usage import TokenUsage
from app.schemas.run import WorkflowRunCreate, WorkflowRunResponse, HITLResumeRequest
from app.core.dependencies import get_current_user
from app.workflows.requirement_gathering import RequirementGatheringWorkflow
from app.workflows.project_planning import ProjectPlanningWorkflow
from app.workflows.code_generation import CodeGenerationWorkflow

router = APIRouter(prefix="/projects/{project_id}/workflows", tags=["Workflows"])

def run_requirements_in_background(run_id: str, project_id: str):
    db_session = SessionLocal()
    try:
        RequirementGatheringWorkflow.run(db_session, run_id, project_id)
    finally:
        db_session.close()

def run_planning_in_background(run_id: str, project_id: str):
    db_session = SessionLocal()
    try:
        ProjectPlanningWorkflow.run(db_session, run_id, project_id)
    finally:
        db_session.close()

def run_codegen_in_background(run_id: str, project_id: str):
    db_session = SessionLocal()
    try:
        CodeGenerationWorkflow.run(db_session, run_id, project_id)
    finally:
        db_session.close()

@router.post("/requirements", response_model=WorkflowRunResponse, status_code=status.HTTP_202_ACCEPTED)
def trigger_requirements_workflow(
    project_id: str,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    run_id = str(uuid.uuid4())
    run = WorkflowRun(
        id=run_id,
        project_id=project_id,
        workflow_type="requirements",
        status="queued"
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    # Run in background with dedicated DB session
    background_tasks.add_task(run_requirements_in_background, run_id, project_id)
    return run

@router.post("/planning", response_model=WorkflowRunResponse, status_code=status.HTTP_202_ACCEPTED)
def trigger_planning_workflow(
    project_id: str,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    req_run = db.query(WorkflowRun).filter(
        WorkflowRun.project_id == project_id,
        WorkflowRun.workflow_type == "requirements",
        WorkflowRun.status == "completed"
    ).first()
    if not req_run:
        raise HTTPException(
            status_code=400,
            detail="Requirement Gathering workflow must be completed and approved before starting Planning."
        )

    run_id = str(uuid.uuid4())
    run = WorkflowRun(
        id=run_id,
        project_id=project_id,
        workflow_type="planning",
        status="queued"
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    background_tasks.add_task(run_planning_in_background, run_id, project_id)
    return run

@router.post("/codegen", response_model=WorkflowRunResponse, status_code=status.HTTP_202_ACCEPTED)
def trigger_codegen_workflow(
    project_id: str,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == current_user.id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    run_id = str(uuid.uuid4())
    run = WorkflowRun(
        id=run_id,
        project_id=project_id,
        workflow_type="codegen",
        status="queued"
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    background_tasks.add_task(run_codegen_in_background, run_id, project_id)
    return run

@router.get("/runs/{run_id}", response_model=WorkflowRunResponse)
def get_run_status(
    project_id: str,
    run_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    run = db.query(WorkflowRun).filter(WorkflowRun.id == run_id, WorkflowRun.project_id == project_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Workflow run not found")
    return run

@router.post("/runs/{run_id}/resume", response_model=WorkflowRunResponse)
def resume_hitl_run(
    project_id: str,
    run_id: str,
    req: HITLResumeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    run = db.query(WorkflowRun).filter(WorkflowRun.id == run_id, WorkflowRun.project_id == project_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Workflow run not found")

    if req.action == "approve":
        run.status = "completed"
        run.error_message = None
    elif req.action == "reject":
        run.status = "failed"
        run.error_message = f"Rejected with feedback: {req.feedback or 'No feedback provided'}"
    
    db.commit()
    db.refresh(run)
    return run

@router.get("/runs/{run_id}/usage")
def get_run_usage(
    project_id: str,
    run_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    usages = db.query(TokenUsage).filter(TokenUsage.run_id == run_id).all()
    total_tokens = sum([u.total_tokens for u in usages])
    total_cost = sum([u.cost_usd for u in usages])
    return {
        "run_id": run_id,
        "total_tokens": total_tokens,
        "total_cost_usd": round(total_cost, 6),
        "breakdown": [
            {
                "node_name": u.node_name,
                "model_name": u.model_name,
                "prompt_tokens": u.prompt_tokens,
                "completion_tokens": u.completion_tokens,
                "total_tokens": u.total_tokens,
                "cost_usd": u.cost_usd
            } for u in usages
        ]
    }
