"""VisionPulse People Detection."""
from frontend.features.vision import render_vision


def render() -> None:
    render_vision("People Detection", "Visible people, occupancy over time and movement paths.", "people")
