"""Shared constants for the canonical simple flow fixtures."""

from pathlib import Path

from rhizome.flows.simple_flow import canonical_projection_path
from rhizome.projection.identity import anchor_uuid

FLOW_SPEC_PATH = Path("tests/data/flows/simple_flow_spec.yaml")
FLOW_PROJECTION_PATH = canonical_projection_path(FLOW_SPEC_PATH)

FLOW_STORY_ID = anchor_uuid("flow", FLOW_PROJECTION_PATH, "flow-story-1")
FLOW_COMPUTE_ID = anchor_uuid("flow", FLOW_PROJECTION_PATH, "flow-compute-1")
FLOW_SEQ_ID = anchor_uuid("flow", FLOW_PROJECTION_PATH, "flow-seq-1")

FLOW_NODE_IDS = {
    "story": FLOW_STORY_ID,
    "compute": FLOW_COMPUTE_ID,
    "sequence": FLOW_SEQ_ID,
}

FLOW_EDGE_ANCHORS = {
    "first": "edge-first",
    "second": "edge-second",
}
