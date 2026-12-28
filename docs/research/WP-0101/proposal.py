"""Causal lookup. Every symbol is one model ID. No prompt, file or model state."""
LIMIT = 1024


def lookup(history, followers):
    """Return key length, local follower offset and guess, or a recorded abstention."""
    if followers not in (1, 2) or len(history) > LIMIT:
        raise ValueError("lookup domain")
    # Unicode strings preserve one position per ID. Nothing is normalized or decoded.
    text = "".join(map(chr, history))
    end = len(text) - followers
    for size in range(min(end, 8), 1, -1):
        at = text.rfind(text[-size:], 0, end)
        if at >= 0:
            index = at+size
            return size, index, history[index]
    return 0, None, None


def propose(emitted, followers):
    past = tuple(emitted[-LIMIT:])
    size, offset, draft = lookup(past, followers)
    start = len(emitted) - len(past)
    return [len(emitted), size, start+offset if size else None, draft]
