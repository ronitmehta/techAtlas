#!/usr/bin/env python3
"""
Merges content.js from all four learning websites into a single consolidated content.js.
Each site's sections are prefixed with a domain tag to avoid ID collisions.
Chapters sharing the same parent are merged into a single chapter.
"""

import json
import os
import re
from collections import OrderedDict

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(SCRIPT_DIR)

SOURCES = [
    {
        "dir": "SdWeb",
        "prefix": "sd",
        "domain": "System Design",
        "domain_icon": "🏛️",
    },
    {
        "dir": "MsWeb",
        "prefix": "ms",
        "domain": "Microservices",
        "domain_icon": "🔗",
    },
    {
        "dir": "MqWeb",
        "prefix": "mq",
        "domain": "Message Queues",
        "domain_icon": "📬",
    },
    {
        "dir": "SpringWeb",
        "prefix": "spring",
        "domain": "Spring Framework",
        "domain_icon": "🌱",
    },
]

KEEP_SEPARATE = {
    "Pattern Catalogue",
    "Component Deep Dives",
}


def extract_content_array(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()
    match = re.search(r"const\s+CONTENT\s*=\s*(\[[\s\S]*\])\s*;?\s*$", text)
    if not match:
        print(f"  WARNING: Could not parse CONTENT from {filepath}")
        return []
    try:
        return json.loads(match.group(1))
    except json.JSONDecodeError as e:
        print(f"  WARNING: JSON parse error in {filepath}: {e}")
        return []


def slugify(text):
    s = text.lower().strip()
    s = re.sub(r"[^a-z0-9\s-]", "", s)
    s = re.sub(r"[\s-]+", "-", s).strip("-")
    return s[:80]


def merge_chapters(chapters):
    """Merge all chapters sharing the same parent into single chapters.
    Maintains order of first occurrence. Parents in KEEP_SEPARATE stay individual."""
    if not chapters:
        return chapters

    parent_groups = OrderedDict()
    standalone = []

    for i, ch in enumerate(chapters):
        parent = ch.get("parent", "")
        if not parent:
            standalone.append((i, ch))
        elif parent in KEEP_SEPARATE:
            standalone.append((i, ch))
        else:
            if parent not in parent_groups:
                parent_groups[parent] = {"first_idx": i, "chapters": []}
            parent_groups[parent]["chapters"].append(ch)

    result_with_idx = []

    for idx, ch in standalone:
        result_with_idx.append((idx, ch))

    for parent, info in parent_groups.items():
        group = info["chapters"]
        if len(group) == 1:
            result_with_idx.append((info["first_idx"], group[0]))
            continue

        combined_content = "\n\n---\n\n".join(ch["content"] for ch in group)
        merged_ch = {
            "id": slugify(parent),
            "title": parent,
            "content": combined_content,
        }
        result_with_idx.append((info["first_idx"], merged_ch))

    result_with_idx.sort(key=lambda x: x[0])
    return [ch for _, ch in result_with_idx]


def split_and_rename_sections(sections, source_dir):
    """Split, rename, and reorder sections per source site."""
    if source_dir == "MsWeb":
        return _process_ms(sections)
    if source_dir == "SdWeb":
        return _process_sd(sections)
    if source_dir == "MqWeb":
        return _process_mq(sections)
    if source_dir == "SpringWeb":
        return _process_spring(sections)
    return sections


def _find(sections, sid):
    for s in sections:
        if s.get("id") == sid:
            return s
    return None


def _process_sd(sections):
    renames = {
        "foundations":     ("🏗️", "Foundations",      "Networking, APIs, data formats, and core system design concepts."),
        "building-blocks": ("🧱", "Building Blocks",  "Databases, caching, load balancing, and CDNs."),
        "scalability":    ("📈", "Scalability",       "Scaling strategies, sharding, message queues, and microservices."),
        "reliability":    ("🛡️", "Reliability",       "CAP theorem, rate limiting, fault tolerance, and observability."),
        "case-studies":   ("🎯", "Case Studies",      "10 end-to-end system design walkthroughs."),
    }
    for s in sections:
        r = renames.get(s["id"])
        if r:
            s["icon"], s["title"], s["description"] = r
    order = ["foundations", "building-blocks", "scalability", "reliability", "case-studies"]
    return _reorder(sections, order)


def _process_ms(sections):
    result = []
    for section in sections:
        if section.get("id") != "patterns":
            result.append(section)
            continue

        catalogue = []
        deep_dives = []
        for ch in section.get("chapters", []):
            if ch.get("parent") == "Pattern Catalogue":
                ch_copy = dict(ch)
                ch_copy.pop("parent", None)
                catalogue.append(ch_copy)
            else:
                deep_dives.append(ch)

        if catalogue:
            result.append({
                "id": "pattern-catalogue",
                "title": "Design Patterns",
                "icon": "🧩",
                "description": "The 9 essential microservices patterns: API Gateway, Circuit Breaker, Saga, CQRS, and more.",
                "chapters": catalogue,
            })
        if deep_dives:
            result.append({
                "id": "pattern-deep-dives",
                "title": "Advanced Pattern Analysis",
                "icon": "🔬",
                "description": "In-depth exploration of Choreography vs Orchestration and CQRS.",
                "chapters": deep_dives,
            })

    renames = {
        "learning":           ("📋", "Learning Roadmap",           "Complete 7-phase learning plan, practice projects, and key principles."),
        "pattern-catalogue":  ("🧩", "Core Design Patterns",      "The 9 essential microservices patterns: API Gateway, Circuit Breaker, Saga, CQRS, and more."),
        "pattern-deep-dives": ("🔬", "Pattern Deep Dives",        "In-depth analysis of Choreography vs Orchestration and CQRS."),
        "architecture":       ("🏛️", "Architecture Guide",         "6 architecture styles, 9 component deep dives, and migration strategies."),
    }
    for s in result:
        r = renames.get(s["id"])
        if r:
            s["icon"], s["title"], s["description"] = r

    order = ["learning", "pattern-catalogue", "pattern-deep-dives", "architecture"]
    return _reorder(result, order)


def _process_mq(sections):
    renames = {
        "foundations":   ("📦", "Foundations",            "Message queue fundamentals, core vocabulary, and async communication."),
        "patterns":      ("🔀", "Messaging Patterns",     "Point-to-point, publish/subscribe, request/reply, DLQ, and routing."),
        "reliability":   ("🛡️", "Reliability & Delivery",  "Delivery semantics, acknowledgments, idempotency, and backpressure."),
        "deepdives":     ("🔍", "Technology Deep Dives",   "RabbitMQ, Kafka, AWS SQS/SNS, Redis Streams compared."),
        "architecture":  ("🏗️", "Architecture Patterns",   "EDA, CQRS + Event Sourcing, Saga, Transactional Outbox."),
        "exercises":     ("🛠️", "Hands-On Exercises",      "5 practical exercises from beginner to advanced."),
        "appendix":      ("📚", "Appendix",                "Glossary, recommended reading, and official documentation."),
    }
    for s in sections:
        r = renames.get(s["id"])
        if r:
            s["icon"], s["title"], s["description"] = r

    order = ["foundations", "patterns", "reliability", "deepdives", "architecture", "exercises", "appendix"]
    return _reorder(sections, order)


def _process_spring(sections):
    renames = {
        "spring":      ("🌱", "Core Framework",    "IoC, Dependency Injection, Bean lifecycle, annotations, and configuration."),
        "springboot":  ("🚀", "Spring Boot",        "Auto-configuration, starters, REST APIs, database integration."),
        "advanced":    ("⚡", "Advanced Topics",     "AOP, Spring JDBC, Hibernate integration, and Spring MVC."),
    }
    for s in sections:
        r = renames.get(s["id"])
        if r:
            s["icon"], s["title"], s["description"] = r
    order = ["spring", "springboot", "advanced"]
    return _reorder(sections, order)


def _reorder(sections, id_order):
    by_id = {s["id"]: s for s in sections}
    ordered = [by_id[sid] for sid in id_order if sid in by_id]
    remaining = [s for s in sections if s["id"] not in {sid for sid in id_order}]
    return ordered + remaining


def prefix_ids(sections, prefix):
    all_ch_ids = {}
    for section in sections:
        for ch in section.get("chapters", []):
            key = f"{prefix}-{ch['id']}"
            all_ch_ids.setdefault(key, []).append(section["id"])

    duplicates = {k for k, v in all_ch_ids.items() if len(v) > 1}

    for section in sections:
        raw_section_id = section["id"]
        section["id"] = f"{prefix}-{raw_section_id}"
        for ch in section.get("chapters", []):
            base = f"{prefix}-{ch['id']}"
            if base in duplicates:
                ch["id"] = f"{base}-{raw_section_id}"
            else:
                ch["id"] = base
    return sections


def main():
    all_sections = []

    for src in SOURCES:
        content_path = os.path.join(PARENT_DIR, src["dir"], "content.js")
        if not os.path.exists(content_path):
            print(f"  SKIP: {content_path} not found")
            continue

        print(f"  Reading {src['dir']}/content.js ...")
        sections = extract_content_array(content_path)

        before_total = sum(len(s.get("chapters", [])) for s in sections)

        for section in sections:
            section["chapters"] = merge_chapters(section.get("chapters", []))

        sections = split_and_rename_sections(sections, src["dir"])
        after_total = sum(len(s.get("chapters", [])) for s in sections)
        sections = prefix_ids(sections, src["prefix"])

        print(f"    → {len(sections)} sections, {before_total} → {after_total} chapters (merged {before_total - after_total})")

        all_sections.extend(sections)

    total_chapters = sum(len(s.get("chapters", [])) for s in all_sections)
    print(f"\n  TOTAL: {len(all_sections)} sections, {total_chapters} chapters")

    out_path = os.path.join(SCRIPT_DIR, "content.js")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("const CONTENT = ")
        json.dump(all_sections, f, ensure_ascii=False, indent=2)
        f.write(";\n")

    size_kb = os.path.getsize(out_path) / 1024
    print(f"  Written to {out_path} ({size_kb:.0f} KB)")


if __name__ == "__main__":
    main()
