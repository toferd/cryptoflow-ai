from .base import BaseAgent, record_task


TASK_TEMPLATES = {
    "market": {
        "agents": ["Market Agent"],
        "description": "Fetch real-time market data for crypto tokens",
    },
    "whale": {
        "agents": ["Whale Agent"],
        "description": "Monitor whale wallet activity and token flows",
    },
    "sentiment": {
        "agents": ["Sentiment Agent"],
        "description": "Analyze market sentiment from Fear & Greed Index and trending data",
    },
    "signals": {
        "agents": ["Market Agent", "Sentiment Agent", "Whale Agent", "Signal Agent"],
        "description": "Generate comprehensive trading signals using all data sources",
    },
    "portfolio": {
        "agents": ["Portfolio Agent"],
        "description": "Analyze wallet holdings and token balances",
    },
    "report": {
        "agents": ["Market Agent", "Sentiment Agent", "Whale Agent", "Signal Agent", "Alert Agent"],
        "description": "Generate and send a full market report via Telegram",
    },
    "full_analysis": {
        "agents": ["Market Agent", "Sentiment Agent", "Whale Agent", "Signal Agent", "Portfolio Agent"],
        "description": "Complete market analysis with all agents",
    },
}


class PlannerAgent(BaseAgent):
    name = "Planner Agent"

    async def run(self, task: str = "", query: str = "", **kwargs):
        self.log(f"Planning task: {task or query}")

        task_lower = (task or query).lower()

        if any(w in task_lower for w in ["signal", "trade", "buy", "sell"]):
            plan_key = "signals"
        elif any(w in task_lower for w in ["whale", "track", "monitor"]):
            plan_key = "whale"
        elif any(w in task_lower for w in ["sentiment", "fear", "greed", "mood"]):
            plan_key = "sentiment"
        elif any(w in task_lower for w in ["portfolio", "holdings", "balance", "wallet"]):
            plan_key = "portfolio"
        elif any(w in task_lower for w in ["report", "summary", "daily"]):
            plan_key = "report"
        elif any(w in task_lower for w in ["price", "market", "cap", "volume"]):
            plan_key = "market"
        else:
            plan_key = "full_analysis"

        template = TASK_TEMPLATES[plan_key]

        plan = {
            "task_type": plan_key,
            "description": template["description"],
            "agents": template["agents"],
            "steps": [
                {"step": i + 1, "agent": agent, "status": "pending"}
                for i, agent in enumerate(template["agents"])
            ],
        }

        self.log(f"Plan: {plan_key} — {len(template['agents'])} agents: {', '.join(template['agents'])}")
        record_task(True, self.name, api_calls=0)
        return plan
