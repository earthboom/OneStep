"""Rank private lessons, canonical entries and explicitly bound project documents."""
import argparse
from collections import defaultdict
import json
import re
import sqlite3
import sys

from capture import Journal, ROOT, digest, document, ID
from consolidate import words
import search


def variants(query):
    terms = words(query)
    _, concepts = search.analyze_query(query)
    for rule in concepts:
        terms.update(words(" ".join(rule["expanded_terms"])))
    return terms


def snippets(project, names, terms, warnings):
    for name in names:
        try:
            path = document(project, name)
            if path.stat().st_size > 1_000_000:
                raise ValueError("Select a smaller document")
            body = path.read_text("utf-8-sig")
        except (OSError, ValueError) as e:
            warnings.append(f"{name}: {e}")
            continue
        best = None
        for number, line in enumerate(body.splitlines(), 1):
            common = words(line) & terms
            if not common:
                continue
            if best is None or len(common) > best[0]:
                best = (len(common), number, line.strip()[:240])
        if best:
            yield (best[0], dict(ref="native:"+digest(name)[:16], version=digest(body),
                                 path=name, line=best[1], preview=best[2]))


def shared_docs(item):
    pair, _, scope = item.partition(":")
    store, domain = pair.split("/")
    if store not in ("knowledge", "records") or not ID.fullmatch(domain):
        raise ValueError("Invalid shared source")
    folder = ROOT / store / domain
    search.safe_path(ROOT, folder.parent)
    search.safe_path(ROOT, folder)
    if not folder.is_dir():
        raise ValueError("Missing shared domain")
    checker = search.Catalogs(ROOT, "check")
    docs = []
    for path in folder.glob("*.md"):
        if path.name.lower().endswith(".kr.md") or path.name.lower() in ("index.md", "archive.md"):
            continue
        search.safe_path(ROOT, path)
        doc = search.canonical_document(checker, ROOT, path.relative_to(ROOT).as_posix(),
                                        (store, domain, None))
        if not scope or re.search(r"(?<![\w-])"+re.escape(scope)+r"(?![\w-])", doc["meta"]["scope"], re.I):
            docs.append(doc)
    if any(m["level"] == "error" for m in checker.messages):
        raise ValueError("Check shared catalog before use")
    return docs


def recall(project, queries, limit=3, context=None, local_only=False):
    if not 1 <= limit <= 5 or not 1 <= len(queries) <= 4:
        raise ValueError("Use 1–4 focused queries and 1–5 results")
    with Journal(project) as journal:
        project = journal.project
        profile = journal.profile()
        configured = journal.configured()
        notes, pending, past = journal.notes(), journal.pending(), journal.warnings()
    warnings, sources = [], {}
    pools = defaultdict(list)
    terms = set().union(*(variants(q) for q in queries))
    for note in notes:
        aliases = " ".join(note["aliases"])
        strong = words(" ".join([note["id"], note["trigger"], aliases]))
        common = strong & terms
        if not common:
            continue
        negative = words(note["except"]) - strong
        score = len(common) * 3 + len(words(note["scope"]) & terms)
        pools["private"].append((score, dict(ref="private:"+note["id"], version=digest(note),
                                               check_exception=bool(negative & terms),
                                               **{k: note[k] for k in ("scope", "trigger", "action", "except",
                                                                      "check", "evidence", "revision")})))
    pools["native"].extend(snippets(project, profile["sources"], terms, warnings))
    if not search.yaml:
        warnings.append("Install PyYAML for canonical retrieval")
    else:
        try:
            local, info = search.load_index(project, no_cache=True)
            sources["project"] = info["entries"]
            rank(local, queries, context, pools["project"], "project")
        except search.SEARCH_ERRORS as exc:
            warnings.append(f"Local catalog unavailable: {exc}")
        if not local_only and project != ROOT:
            for item in profile["shared"]:
                try:
                    docs = shared_docs(item)
                    sources[item] = len(docs)
                    rank(docs, queries, context, pools["shared"], "shared")
                except search.SEARCH_ERRORS as exc:
                    warnings.append(f"{item}: {exc}")
    # Combine ranks rather than comparing incompatible lexical scores.
    queue = []
    for priority, key in enumerate(("private", "project", "shared", "native")):
        seen = set()
        for score, hit in sorted(pools[key], key=lambda pair: -pair[0]):
            ref = hit["ref"]
            state = past.get((ref, hit["version"]))
            if ref in seen or state == "invalidated":
                continue
            if state:
                hit["review"] = "previous application failed; recheck"
            queue.append((len(seen) + (3 if state else 0), priority, hit))
            seen.add(ref)
    hits = [row[2] for row in sorted(queue, key=lambda row: row[:2])[:limit]]
    return dict(configured=configured, candidates=hits, pending=pending[:10], warnings=warnings, sources=sources,
                missing=[s for s in ("knowledge", "records") if not (project / s).is_dir()])


def rank(docs, queries, context, pool, prefix):
    for query in queries:
        for row in search.search(docs, query, context=context, limit=12)["results"]:
            hit = dict(ref=prefix+":"+row["id"], version=row["sha256"], path=row["path"],
                       scope=row["scope"], summary=row["summary"][:320], caveats=row["caveats"])
            if row.get("prevention_status") == "invalidated":
                hit["caveats"].append("Prevention invalidated")
            pool.append((row["score"], hit))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True)
    parser.add_argument("--query", action="append", required=True)
    parser.add_argument("--limit", type=int, default=3)
    parser.add_argument("--context", action="append", default=[])
    parser.add_argument("--local-only", action="store_true")
    args = parser.parse_args()
    try:
        result = recall(args.project, args.query, args.limit, search.context_filters(args.context),
                        args.local_only)
        print(json.dumps(result, ensure_ascii=False))
        if result["warnings"]:
            sys.exit(2)
    except (ValueError, OSError, sqlite3.Error) as error:
        sys.exit(str(error))
