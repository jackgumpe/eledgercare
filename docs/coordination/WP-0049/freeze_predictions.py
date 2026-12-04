"""Commit an opaque native prediction stream and quantitative receipts before scoring.

Inputs contain model outputs only. This command never takes a truth file. Row digests
include their stored delimiters. Token lists use compact UTF-8 JSON for comparison
between invocations. Literal output digests use the UTF-8 encoding of the string.
"""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def freeze(path):
    records = []
    stream_hash = hashlib.sha256()
    counts = Counter()
    with path.open("rb") as stream:
        for index, line in enumerate(stream, 1):
            stream_hash.update(line)
            row = {"line": index, "bytes": len(line), "stored_sha256": digest(line)}
            records.append(row)
            try:
                value = json.loads(line)
            except (ValueError, UnicodeDecodeError):
                row["observation"] = "unparseable JSON"
                continue
            if not isinstance(value, dict):
                row["observation"] = "unexpected JSON type"
                continue
            for key in ("schema", "phase", "label", "page_id", "image_sha256", "arm",
                        "checkpoint", "checkpoint_sha256", "selector", "call_index", "warm",
                        "status", "finish_reason", "n_tokens", "wall_s", "peak_allocated_bytes",
                        "peak_reserved_bytes", "expected_pages", "num_pages_out",
                        "model_forward_calls", "final_block_calls"):
                if key in value:
                    row[key] = value[key]
            token_ids = value.get("token_ids")
            if isinstance(token_ids, list) and all(type(x) is int for x in token_ids):
                row["tokens_sha256"] = digest(json.dumps(token_ids, separators=(",", ":")).encode())
            literal = value.get("raw_text")
            if isinstance(literal, str):
                row["text_sha256"] = digest(literal.encode("utf-8"))
            depth = value.get("depth")
            if isinstance(depth, dict):
                row["depth"] = {k: depth[k] for k in ("n_selected", "rollbacks", "calls_identity",
                                "one_entry_per_position", "alias_restored_all", "branch_equal_all")
                                if k in depth}
                if isinstance(depth.get("selected"), list):
                    trace = json.dumps(depth["selected"], sort_keys=True, separators=(",", ":"))
                    row["selected_trace_sha256"] = digest(trace.encode())
            counts[(row.get("label"), row.get("checkpoint"), row.get("arm"), row.get("status"))] += 1
    return {
        "stream_sha256": stream_hash.hexdigest(),
        "stream_bytes": sum(r["bytes"] for r in records),
        "lines": len(records),
        "observed_counts": [{"label": k[0], "checkpoint": k[1], "arm": k[2], "status": k[3],
                             "count": count} for k, count in counts.items()],
        "rows": records,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("new_receipt", type=Path)
    args = parser.parse_args()
    result = freeze(args.predictions)
    with args.new_receipt.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, ensure_ascii=True)
        stream.write("\n")
    print(result["lines"], result["stream_bytes"], result["stream_sha256"])
