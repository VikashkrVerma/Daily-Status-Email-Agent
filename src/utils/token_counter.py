# Simple token count approximation - replace with tiktoken or provider-specific tokenizer for accuracy.
def count_tokens(text: str) -> int:
    return len(text.split())
