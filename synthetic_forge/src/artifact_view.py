"""Build a geometry-only view of trusted generator output and compare supplied orientations."""
from decimal import Decimal
from xml.etree import ElementTree as ET
import re

# Only reconstruct geometry. Text, styles, comments, IDs and embedded scripts are excluded.
FIELDS = {
    "rect": ("x","y","width","height","rx","ry"),
    "circle": ("cx","cy","r"),
    "line": ("x1","y1","x2","y2"),
    "polyline": ("points",),
    "polygon": ("points",),
    "path": ("d",),
}

def geometry_view(svg, cfg):
    # Some archived drawings have a bare ampersand in a discarded text label.
    svg = re.sub(r"&(?=\s)", "&amp;", svg)
    root = ET.fromstring(svg)
    view = ET.Element("svg", {"xmlns":"http://www.w3.org/2000/svg", "viewBox":root.attrib["viewBox"]})
    for elem in root:
        tag = elem.tag.split("}")[-1]
        if tag in ("text","title","desc","metadata","style","script"):
            continue
        if tag not in FIELDS:
            raise ValueError("Unsupported drawing element")
        attrs = {k:elem.attrib[k] for k in (*FIELDS[tag],"transform") if k in elem.attrib}
        attrs["stroke"] = cfg.runtime("geometry_ink")
        attrs["fill"] = "none"
        ET.SubElement(view,tag,attrs)
    if not len(view):
        raise ValueError("Empty geometry")
    return ET.tostring(view,encoding="unicode")

def compare_orientation(observed, specified, cfg):
    """Compare absolute angles recorded independently in the drawing and specification."""
    if observed is None or specified is None:
        return "unresolved"
    a,b=Decimal(str(observed)),Decimal(str(specified))
    if not a.is_finite() or not b.is_finite():
        raise ValueError("Invalid angle")
    return "match" if (a-b) % Decimal(cfg.runtime("angle_cycle")) == 0 else "mismatch"

def public_record(row):
    """Prevent labels, sequential IDs, stored facts and derived fault fields going to agents."""
    visible={"prompt_text":row["prompt_text"]}
    if "svg_content" in row:
        raise ValueError("Use drawing_record for rendered records")
    return visible

def drawing_record(row,cfg):
    return {"dxf_content":row["dxf_content"],"bom_csv":row["bom_csv"],
            "svg_content":geometry_view(row["svg_content"],cfg),
            "observed_angle":row.get("observed_angle"),"specified_angle":row.get("specified_angle")}
