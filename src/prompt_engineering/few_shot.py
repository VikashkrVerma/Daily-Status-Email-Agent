# Few-shot helper: supplies examples to the prompt template.
def few_shot_examples():
    # A small list of example mappings to insert into prompts for improved consistency.
    return [
        {
            "raw": "[alice] Fixed login issue. [bob] Started integration tests. [charlie] Waiting on DB creds.",
            "out": {
                "date": "01-Jan-2025",
                "project": "Example",
                "completed": [{"text": "Fixed login issue", "owner": "alice"}],
                "in_progress": [{"text": "Started integration tests", "owner": "bob"}],
                "blockers": [{"text": "Waiting on DB creds", "owner": "charlie"}],
                "next_steps": []
            }
        }
    ]
