"""Render a strip of Morse groups as ideal dot-time units."""


def signal(groups, gaps=None):
    """Use one- or three-unit marks and a three-unit group gap unless specified."""
    parts = []
    for group in groups:
        if not group or set(group) - {".", "-"}:
            raise ValueError(f"Invalid Morse group: {group!r}")
        parts.append("_".join("." if mark == "." else "---" for mark in group))
    if gaps is None:
        return "___".join(parts)
    if len(gaps) != len(parts) - 1 or any(gap not in (3, 7) for gap in gaps):
        raise ValueError("Choose a letter or word gap between each pair of groups")
    return parts[0] + "".join("_" * gap + part for gap, part in zip(gaps, parts[1:]))


def seam_rows(fragments):
    """Optional joins of photographed portions of the same row on adjacent plates."""
    groups = {fragment["id"]: fragment["groups"] for fragment in fragments}
    return [
        {"id": "virtually-seam", "groups": groups["virtua"] + groups["lly"]},
        {"id": "invisible-seam", "groups": groups["invi"] + ["..."] + groups["ible"]},
    ]
