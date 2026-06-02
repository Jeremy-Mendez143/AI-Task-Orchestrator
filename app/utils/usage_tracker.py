# Tack OpenAPI usage

class UsageTracker:
    def __init__(self):
        self.total_prompt_tokens = 0
        self.total_completion_tokens = 0
        self.total_requests = 0

    def add(self, usage):
        self.total_prompt_tokens += usage.prompt_tokens
        self.total_completion_tokens += usage.completion_tokens
        self.total_requests += 1

    def total_tokens(self):
        return self.total_prompt_tokens + self.total_completion_tokens

    def estimate_cost(self):
        # rough estimate for gpt-4o-mini pricing
        # adjust later if needed
        cost_per_1k_tokens = 0.0002
        return (self.total_tokens() / 1000) * cost_per_1k_tokens

    def report(self):
        return {
            "requests": self.total_requests,
            "prompt_tokens": self.total_prompt_tokens,
            "completion_tokens": self.total_completion_tokens,
            "total_tokens": self.total_tokens(),
            "estimated_cost_usd": round(self.estimate_cost(), 6)
        }