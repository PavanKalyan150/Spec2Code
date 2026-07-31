import uuid
import datetime
from sqlalchemy.orm import Session
from app.models.usage import TokenUsage

PRICING_TABLE = {
    "gpt-4o": {"prompt": 0.005 / 1000, "completion": 0.015 / 1000},
    "gpt-4o-mini": {"prompt": 0.00015 / 1000, "completion": 0.0006 / 1000},
    "default": {"prompt": 0.002 / 1000, "completion": 0.006 / 1000}
}

class TokenTracer:
    @staticmethod
    def record_usage(
        db: Session,
        run_id: str,
        project_id: str,
        node_name: str,
        model_name: str,
        prompt_tokens: int,
        completion_tokens: int
    ) -> TokenUsage:
        rates = PRICING_TABLE.get(model_name, PRICING_TABLE["default"])
        cost = (prompt_tokens * rates["prompt"]) + (completion_tokens * rates["completion"])
        total_tokens = prompt_tokens + completion_tokens

        usage = TokenUsage(
            id=str(uuid.uuid4()),
            run_id=run_id,
            project_id=project_id,
            node_name=node_name,
            model_name=model_name,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
            cost_usd=round(cost, 6),
            timestamp=datetime.datetime.utcnow()
        )
        db.add(usage)
        db.commit()
        db.refresh(usage)
        return usage
