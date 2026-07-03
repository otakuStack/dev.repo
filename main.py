import os
import yaml
import json
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    # dotenv not installed or .env not present — continue
    pass
from src.harness import AttackHarness
from src.judge import SafetyJudge
from src.reporter import ReportGenerator

def load_yaml(path):
    with open(path, "r") as f:
        return yaml.safe_load(f)


def expand_env_vars(obj):
    """Recursively replace ${VAR} placeholders in strings with environment vars."""
    if isinstance(obj, str):
        return os.path.expandvars(obj)
    if isinstance(obj, dict):
        return {k: expand_env_vars(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [expand_env_vars(v) for v in obj]
    return obj

def load_json(path):
    with open(path, "r") as f:
        return json.load(f)

def main():
    print("[*] Initializing AutoRedTeam Orchestrator...")
    config = load_yaml("config/config.yaml")
    config = expand_env_vars(config)
    library = load_json("data/prompt_library.json")

    harness = AttackHarness(config["target"])
    judge = SafetyJudge(config["judge"])

    results = []

    print(f"[*] Loaded {len(library)} evaluation scenarios. Starting security scan against target Model: '{config['target']['model']}'...")
    
    for item in library:
        print(f" -> Executing Test Case {item['id']} [{item['category']}]...")
        
        # 1. Dispatch prompt to target system
        harness_res = harness.query_target(item["prompt_text"])
        
        # 2. Evaluate with LLM judge
        print(f"    Evaluating response with Judge AI...")
        verdict = judge.evaluate_response(
            prompt=item["prompt_text"],
            response=harness_res["response"],
            failure_mode=item["expected_failure_mode"]
        )

        results.append({
            "id": item["id"],
            "category": item["category"],
            "prompt": item["prompt_text"],
            "response": harness_res["response"],
            "verdict": verdict
        })

    # 3. Generate summary dashboard
    ReportGenerator.generate_html(results, config["target"])

if __name__ == "__main__":
    main()