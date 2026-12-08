"""Independent stdlib phase constructor and exact randomization inference for WP-0060."""

from .phase_constructor import (
    CANONICAL_PHASES,
    CRC_BLOCK_CALLS,
    CRC_BUFFER_BYTES,
    CRC_FILL_BYTE,
    CRC_FULL_CALLS,
    CRC_SEED,
    VALID_KINDS,
    compute_crc_reference,
    construct_phase_window,
    construct_row,
    evaluate_qualification,
)
from .randomization import (
    DEFAULT_ALPHA,
    DEFAULT_MIN_EFFECT_MS,
    DEFAULT_N_PAIRS,
    evaluate_multiple_endpoints,
    evaluate_single_endpoint,
    generate_balanced_schedules,
    parse_exact_rational,
)

__all__ = [
    "CANONICAL_PHASES",
    "CRC_BLOCK_CALLS",
    "CRC_BUFFER_BYTES",
    "CRC_FILL_BYTE",
    "CRC_FULL_CALLS",
    "CRC_SEED",
    "DEFAULT_ALPHA",
    "DEFAULT_MIN_EFFECT_MS",
    "DEFAULT_N_PAIRS",
    "VALID_KINDS",
    "compute_crc_reference",
    "construct_phase_window",
    "construct_row",
    "evaluate_multiple_endpoints",
    "evaluate_qualification",
    "evaluate_single_endpoint",
    "generate_balanced_schedules",
    "parse_exact_rational",
]
