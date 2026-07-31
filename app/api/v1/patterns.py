import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.pattern import Pattern
from app.schemas.pattern import PatternCreate, PatternResponse
from app.core.dependencies import get_current_user
from app.core.vector_store import vector_store

router = APIRouter(prefix="/patterns", tags=["Pattern Knowledge Base"])

CANONICAL_PATTERNS = [
    {
        "name": "ReAct",
        "category": "Reasoning & Action",
        "intent": "Interleave reasoning steps with tool execution actions to solve tasks iteratively.",
        "structure": "Thought -> Action -> Observation loop.",
        "when_to_use": "When tasks require external data retrieval or multi-step tool invocation.",
        "tags": "react,reasoning,tool-use"
    },
    {
        "name": "Reflection",
        "category": "Self-Critique",
        "intent": "Evaluate past agent outputs and generate explicit critiques to refine work quality.",
        "structure": "Generator -> Evaluator -> Refiner cycle.",
        "when_to_use": "Complex content generation, code review, or requirements validation.",
        "tags": "reflection,critique,refine"
    },
    {
        "name": "Planner-Executor",
        "category": "Decomposition",
        "intent": "Decompose complex multi-step problems into an explicit plan before execution.",
        "structure": "Planner agent creates task list -> Executor processes tasks step-by-step.",
        "when_to_use": "Large software engineering tasks, multi-file code generation.",
        "tags": "planner,executor,plan-and-execute"
    },
    {
        "name": "Multi-Agent Debate",
        "category": "Consensus",
        "intent": "Multiple agent personas discuss and debate solutions to reach consensus.",
        "structure": "Debater A vs Debater B -> Moderator synthesizes final decision.",
        "when_to_use": "High-stakes decision making, architecture design reviews.",
        "tags": "debate,multi-agent,consensus"
    },
    {
        "name": "Router",
        "category": "Classification & Dispatch",
        "intent": "Classify user intent or input complexity and route to specialized sub-workflows.",
        "structure": "Classifier -> Conditional edge -> Specialist agent.",
        "when_to_use": "Handling diverse query types or lightweight vs heavyweight planning paths.",
        "tags": "router,routing,classification"
    },
    {
        "name": "RAG",
        "category": "Retrieval Augmented Generation",
        "intent": "Retrieve contextually relevant document chunks from a vector store to ground LLM responses.",
        "structure": "Query -> Vector search -> Context injection -> Generation.",
        "when_to_use": "Grounding agent responses on domain-specific BRD/PRD documents.",
        "tags": "rag,retrieval,chromadb"
    },
    {
        "name": "Tool-Use",
        "category": "Tool Integration",
        "intent": "Provide agents with dynamic function calling capabilities.",
        "structure": "Tool registry -> Agent selection -> Execution -> Response formatting.",
        "when_to_use": "Interacting with APIs, databases, file system, or web search.",
        "tags": "tool,function-calling,api"
    },
    {
        "name": "Hierarchical",
        "category": "Multi-Tier Supervision",
        "intent": "Supervisor agents manage subordinate worker agents for specialized domain tasks.",
        "structure": "Supervisor -> Sub-agents -> Result aggregation.",
        "when_to_use": "Large engineering pipelines with multiple domains (Frontend, Backend, DB).",
        "tags": "hierarchical,supervisor,orchestrator"
    },
    {
        "name": "Critic-Refine",
        "category": "Optimization",
        "intent": "Strict evaluator loops to continuously score and improve artifacts until target threshold.",
        "structure": "Generator -> Critic score check -> Loop if score < threshold.",
        "when_to_use": "Code validation, test compliance, prompt optimization.",
        "tags": "critic,evaluator,optimizer"
    },
    {
        "name": "Map-Reduce",
        "category": "Parallel Processing",
        "intent": "Process chunks of work in parallel across multiple worker nodes and reduce results.",
        "structure": "Map tasks -> Parallel execution -> Aggregator node.",
        "when_to_use": "Parallel doc research, security auditing across code files.",
        "tags": "map-reduce,parallel,aggregation"
    }
]

@router.post("/seed", response_model=List[PatternResponse])
def seed_patterns(db: Session = Depends(get_db)):
    created = []
    for item in CANONICAL_PATTERNS:
        existing = db.query(Pattern).filter(Pattern.name == item["name"]).first()
        if not existing:
            pattern_id = str(uuid.uuid4())
            p = Pattern(
                id=pattern_id,
                name=item["name"],
                category=item["category"],
                intent=item["intent"],
                structure=item["structure"],
                when_to_use=item["when_to_use"],
                tags=item["tags"],
                is_canonical=True
            )
            db.add(p)
            db.commit()
            db.refresh(p)
            vector_store.add_pattern(
                pattern_id=pattern_id,
                text_content=f"{item['name']} - {item['intent']} {item['when_to_use']}",
                metadata={"name": item["name"], "category": item["category"]}
            )
            created.append(p)
    return created or db.query(Pattern).all()

@router.get("", response_model=List[PatternResponse])
def list_patterns(
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Pattern)
    if search:
        query = query.filter(Pattern.name.ilike(f"%{search}%") | Pattern.tags.ilike(f"%{search}%"))
    return query.all()

@router.post("", response_model=PatternResponse, status_code=status.HTTP_201_CREATED)
def create_pattern(
    pattern_in: PatternCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    existing = db.query(Pattern).filter(Pattern.name == pattern_in.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Pattern with this name already exists.")

    pattern_id = str(uuid.uuid4())
    p = Pattern(
        id=pattern_id,
        name=pattern_in.name,
        category=pattern_in.category,
        intent=pattern_in.intent,
        structure=pattern_in.structure,
        when_to_use=pattern_in.when_to_use,
        anti_patterns=pattern_in.anti_patterns,
        tags=pattern_in.tags,
        is_canonical=pattern_in.is_canonical
    )
    db.add(p)
    db.commit()
    db.refresh(p)

    vector_store.add_pattern(
        pattern_id=pattern_id,
        text_content=f"{p.name} - {p.intent} {p.when_to_use}",
        metadata={"name": p.name, "category": p.category}
    )
    return p
