# Small utility to chain prompt transformations (e.g., chunking, few-shot injection).
from typing import List

def inject_few_shot(base_prompt: str, examples: List[dict]) -> str:
    shot_texts = []
    for ex in examples:
        shot_texts.append("Example raw:\n" + ex['raw'] + "\nExample output:\n" + str(ex['out']))
    return base_prompt + "\n\n" + "\n\n".join(shot_texts)
