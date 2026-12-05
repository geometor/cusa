"""Deterministic source-first Book Codex assembler for Nicholas of Cusa's *De Docta Ignorantia* (1440).

Compiles 100% of ``docsrc/de_docta_ignorantia/`` strictly from
``resources/de_docta_ignorantia/`` on every ``publish assemble`` invocation:

- Book Root and ``liber_i`` / ``liber_ii`` declarative ``.. collection::`` container pages
  from ``structure_map.json["collections"]`` via ``photon_platform.publish.folio_assemble``
- Native Latin title page (``title-la.rst``) from ``resources/de_docta_ignorantia/apparatus/``
- Book Root and ``liber_i`` / ``liber_ii`` container summaries from ``summaries/``
- All 21 treatise leaf units across 4 synchronized tracks:

  - ``index.rst``: Original GEOMETOR English translation wrapped from ``en/<liber>/<unit>.rst``
    with footer-only 4-digit ``:folios:`` metadata and inverted archival diagram figures in
    *Liber I, Caps. XIII–XV*
  - ``la.rst``: Verbatim Paolo Rotta 1913 Latin witness compiled directly from visually vetted
    ``folios/<NNNN>.rst`` scans (55 distinct folios across ``0049``–``0214``), with exact
    mid-page chapter slicing, cross-folio de-pagination, multi-page footnote merging
    (``#f0153_1`` across folios ``0153``–``0154``), balanced unit footnotes, and Cusa's 5
    original 1913 geometric diagrams
  - ``summary.rst``: Analytical synopsis wrapped from ``summaries/<liber>/<unit>.rst``
  - ``notes.rst``: Editorial commentary from ``notes/<liber>/<unit>.rst`` plus deterministic
    **Archival Folio Provenance** table linking every folio to Internet Archive (McGill
    University Library Klibansky copy) and GitHub repository source assets

- Cusa's 5 cropped 1913 geometric diagrams (``0076.g1.png``, ``0077.g1.png``, ``0077.g2.png``,
  ``0079.g1.png``, ``0079.g2.png``) deterministically inverted into dark-mode white-on-black
  ``archival-plate`` PNGs inside ``docsrc/de_docta_ignorantia/liber_i/cap_{13,14,15}/`` while
  preserving raw un-inverted crops untouched under ``resources/de_docta_ignorantia/folios/``
- Live verified edition statistics refreshed in ``docsrc/sources/_stats.rst.inc`` and
  ``docsrc/sources/de_docta_ignorantia/_stats.rst.inc``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

try:
    from photon_platform.publish.folio_assemble import (
        NON_CONTENT_FOLIO_KINDS,
        emit_repo_stats_rst,
        invert_archival_plate,
        is_blockquote,
        is_heading_block,
        is_structural_block,
        join_across_folio_boundary,
        parse_rst_frontmatter_and_blocks,
        should_merge_folio_boundary,
        sync_collection_containers,
    )
except ModuleNotFoundError:  # Fallback to sibling photon-platform/publish checkout in monorepo
    _publish_src = Path(__file__).resolve().parents[5] / "photon-platform" / "publish" / "src"
    if _publish_src.is_dir() and str(_publish_src) not in sys.path:
        sys.path.insert(0, str(_publish_src))
    from photon_platform.publish.folio_assemble import (
        NON_CONTENT_FOLIO_KINDS,
        emit_repo_stats_rst,
        invert_archival_plate,
        is_blockquote,
        is_heading_block,
        is_structural_block,
        join_across_folio_boundary,
        parse_rst_frontmatter_and_blocks,
        should_merge_folio_boundary,
        sync_collection_containers,
    )

EDITION_SLUG = "de_docta_ignorantia"
BOOK_DOCSRC = "de_docta_ignorantia"
GH_ORG = "geometor"
GH_REPO = "cusa"
GH_BRANCH = "main"
GITHUB_BLOB_BASE = (
    f"https://github.com/{GH_ORG}/{GH_REPO}/blob/{GH_BRANCH}/resources/{EDITION_SLUG}/folios"
)
IA_ITEM_ID = "McGillLibrary-rbsc_klibansky_nicolai-cusani-de-docta_B765N53D61913-20860"
IA_BASE_URL = f"https://archive.org/details/{IA_ITEM_ID}"

UNIT_TRACKS = "English: index | Latin: la | Summary: summary | Notes: notes"
ROOT_TRACKS = "English: index | Latin: title-la | Summary: summary"
PART_TRACKS = "English: index | Summary: summary"
PROVENANCE_HEADING = "Archival Folio Provenance"

_SOURCE_META_LINE_RE = re.compile(r"^:([a-zA-Z0-9_-]+):(?!`)\s*(.*)$")
_ANCHOR_LINE_RE = re.compile(r"^\.\.\s+_([^:]+):\s*$")
_INLINE_FOLIO_RE = re.compile(r"^\.\.\s+folio::\b")
_GRAPHIC_DIRECTIVE_RE = re.compile(r"^\.\.\s+(?:figure|picture)::\s*(\d{4}\.g\d+\.png)\s*$")
_PROVENANCE_SPLIT_RE = re.compile(
    r"\n+(?:Archival Folio Provenance|Folio Audit Trail & Scholarly Provenance)\n-+"
)
_FN_CONT_HEADER_RE = re.compile(r"^\.\.\s+container::\s+footnote-continuation\s*$")
_FN_CONT_PREFIX_RE = re.compile(r"^\*\(Continuation of Rotta footnote \([^)]+\) from p\.\s*\d+\):\*\s*")
_FN_CONT_SUFFIX_RE = re.compile(r"\s*\*\(continued on p\.\s*\d+\)\*\s*$")
_FN_REF_RE = re.compile(r"\[#([A-Za-z0-9_]+)\]_")
_FN_DEF_RE = re.compile(r"^\.\.\s+\[#([A-Za-z0-9_]+)\]\s+")

__all__ = [
    "BOOK_DOCSRC",
    "EDITION_SLUG",
    "GITHUB_BLOB_BASE",
    "IA_BASE_URL",
    "IA_ITEM_ID",
    "PROVENANCE_HEADING",
    "UNIT_TRACKS",
    "assemble_all",
    "assemble_edition",
    "audit_de_docta_ignorantia_structure",
    "compile_unit_la_rst",
    "default_repo_root",
    "main",
]


def default_repo_root() -> Path:
    """Return the root directory of the ``geometor/cusa`` repository."""
    return Path(__file__).resolve().parents[3]


def _sha256_bytes(data: bytes) -> str:
    """Return lowercase hexadecimal SHA-256 digest of ``data``."""
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    """Return lowercase hexadecimal SHA-256 digest of ``path``."""
    return _sha256_bytes(path.read_bytes())


def _write_if_changed(path: Path, content: str, *, write: bool) -> bool:
    """Write ``content`` to ``path`` when changed and ``write`` is True; return whether it differed."""
    existing = path.read_text(encoding="utf-8") if path.is_file() else None
    changed = existing != content
    if write and changed:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return changed


def _copy_if_changed(src: Path, dst: Path, *, write: bool) -> bool:
    """Copy ``src`` to ``dst`` when bytes differ and ``write`` is True; return whether it differed."""
    if not src.is_file():
        raise FileNotFoundError(f"Missing source asset: {src}")
    same = dst.is_file() and _sha256_file(src) == _sha256_file(dst)
    if not same and write:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    return not same


def _rst_overlined_h1(title: str) -> str:
    """Render an overlined and underlined RST H1 heading."""
    clean = " ".join(title.splitlines()).strip()
    bar = "=" * max(3, len(clean))
    return f"{bar}\n{clean}\n{bar}"


def _rst_heading(title: str, char: str) -> str:
    """Render an underlined RST heading with ``char``."""
    clean = " ".join(title.splitlines()).strip()
    return f"{clean}\n{char * max(3, len(clean))}"


def _format_frontmatter(fields: list[tuple[str, str]]) -> str:
    """Render non-empty ``(key, value)`` pairs as RST field-list frontmatter."""
    return "\n".join(f":{k}: {v}" for k, v in fields if v)


def _split_source_meta_and_body(text: str) -> tuple[dict[str, str], str]:
    """Split optional leading RST ``:key: value`` frontmatter lines from body text."""
    lines = text.splitlines()
    meta: dict[str, str] = {}
    idx = 0
    while idx < len(lines):
        stripped = lines[idx].strip()
        if not stripped:
            idx += 1
            if meta:
                break
            continue
        m = _SOURCE_META_LINE_RE.match(stripped)
        if m:
            meta[m.group(1).strip()] = m.group(2).strip()
            idx += 1
            continue
        break
    while idx < len(lines) and not lines[idx].strip():
        idx += 1
    return meta, "\n".join(lines[idx:]).strip()


def _dedupe_anchors(anchors: list[str]) -> list[str]:
    """Deduplicate Sphinx anchor names case-insensitively while preserving order."""
    out: list[str] = []
    seen: set[str] = set()
    for anc in anchors:
        clean = anc.strip().lstrip("_").rstrip(":")
        key = clean.lower()
        if clean and key not in seen:
            seen.add(key)
            out.append(clean)
    return out


def _strip_inline_folio_directives(body: str) -> str:
    """Remove any stray inline ``.. folio::`` directive blocks from ``body``."""
    lines = body.splitlines()
    out: list[str] = []
    idx = 0
    n = len(lines)
    while idx < n:
        if _INLINE_FOLIO_RE.match(lines[idx].strip()):
            idx += 1
            while idx < n:
                nxt = lines[idx]
                if not nxt.strip():
                    idx += 1
                    break
                if nxt.startswith((" ", "\t")):
                    idx += 1
                    continue
                break
            continue
        out.append(lines[idx])
        idx += 1
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()


def _clean_prose_block(block: str) -> str:
    """Join soft-wrapped lines inside plain prose blocks cleanly without altering directives."""
    if is_structural_block(block) or is_blockquote(block):
        return block
    lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
    if len(lines) <= 1:
        return block.strip()
    joined = lines[0]
    for nxt in lines[1:]:
        if joined.endswith("-") and not joined.endswith("--"):
            joined = joined[:-1] + nxt
        else:
            joined = f"{joined} {nxt}"
    return joined


def _wrap_long_prose_line(line: str, *, max_len: int = 2000) -> str:
    """Split over-long prose lines at safe whitespace so docutils's 10,000-char limit is never hit."""
    if len(line) <= max_len:
        return line
    chunks: list[str] = []
    remaining = line
    while len(remaining) > max_len:
        split_at = -1
        pos = max_len
        while pos > 200:
            cand = remaining.rfind(" ", 0, pos)
            if cand <= 0:
                break
            nxt = remaining[cand + 1 :].lstrip()
            if (
                nxt
                and not nxt.startswith(("-", "*", "+", ":", "..", "|", "."))
                and not re.match(r"^(?:\d+|[a-zA-Z])[.)]\s", nxt)
            ):
                split_at = cand
                break
            pos = cand
        if split_at <= 0:
            split_at = remaining.rfind(" ", 0, max_len)
        if split_at <= 0:
            break
        chunks.append(remaining[:split_at].rstrip())
        remaining = remaining[split_at + 1 :].lstrip()
    if remaining:
        chunks.append(remaining)
    return "\n".join(chunks)


def _wrap_long_prose_block(block: str, *, max_len: int = 2000) -> str:
    """Wrap any single prose line exceeding ``max_len`` in non-structural blocks."""
    if is_structural_block(block) or is_blockquote(block):
        return block
    if all(len(ln) <= max_len for ln in block.splitlines()):
        return block
    return "\n".join(_wrap_long_prose_line(ln, max_len=max_len) for ln in block.splitlines())


def _extract_footnote_continuation_text(block: str) -> str | None:
    """If ``block`` is a ``.. container:: footnote-continuation``, return its cleaned prose body."""
    lines = block.splitlines()
    if not lines or not _FN_CONT_HEADER_RE.match(lines[0].strip()):
        return None
    inner_lines = [ln[3:] if ln.startswith("   ") else ln.lstrip() for ln in lines[1:]]
    body = " ".join(ln.strip() for ln in inner_lines if ln.strip()).strip()
    body = _FN_CONT_PREFIX_RE.sub("", body).strip()
    return body


def _slice_folio_blocks_for_chapter(
    blocks: list[str],
    *,
    start_marker: str | None,
    stop_marker: str | None,
    is_first_folio: bool,
    is_last_folio: bool,
) -> list[str]:
    """Slice a folio's body blocks to the chapter delimited by ``start_marker`` and ``stop_marker``."""
    start_idx = 0
    end_idx = len(blocks)

    if is_first_folio and start_marker:
        pat_start = re.compile(start_marker)
        for i, blk in enumerate(blocks):
            first_line = blk.strip().splitlines()[0].strip() if blk.strip() else ""
            if is_heading_block(blk) and pat_start.search(first_line):
                start_idx = i
                break

    if is_last_folio and stop_marker:
        pat_stop = re.compile(stop_marker)
        for i in range(start_idx, len(blocks)):
            first_line = blocks[i].strip().splitlines()[0].strip() if blocks[i].strip() else ""
            if is_heading_block(blocks[i]) and pat_stop.search(first_line):
                end_idx = i
                break

    return blocks[start_idx:end_idx]


def _picture_block(svg_name: str, alt: str, caption: str) -> str:
    """Render an interactive ``.. picture:: /_static/figures/<svg_name>`` RST directive block."""
    return (
        f".. picture:: /_static/figures/{svg_name}\n"
        f"   :alt: {alt}\n"
        f"   :caption: {caption}"
    )


def compile_unit_la_rst(
    unit: dict[str, Any],
    folios_dir: Path,
) -> tuple[str, list[str]]:
    """Deterministically compile ``la.rst`` for one unit directly from ``folios/<NNNN>.rst``.

    Args:
        unit: Unit metadata dictionary from ``structure_map.json["units"]``.
        folios_dir: Path to ``resources/de_docta_ignorantia/folios/``.

    Returns:
        Tuple of ``(rendered_rst, referenced_plate_filenames)`` in canonical folio order.
    """
    order = int(unit["order"])
    canonical_id = str(unit["canonical_id"])
    title = str(unit["title"])
    locus_summary = str(unit.get("locus_summary") or canonical_id)
    excerpt = str(unit.get("excerpt") or "")
    folios: list[str] = [str(f) for f in unit["folios"]]
    folios_csv = ", ".join(folios)
    folio_first = folios[0]
    start_marker = unit.get("start_marker")
    stop_marker = unit.get("stop_marker")
    anchors_la = _dedupe_anchors(list(unit.get("anchors_la") or []))
    section_anchor_la = str(unit.get("section_anchor_la") or "")
    figure_svg = str(unit.get("figure_svg") or "")
    figure_caption = str(unit.get("figure_caption") or "")

    assembled_blocks: list[str] = []
    fn_defs: dict[str, str] = {}
    last_fn_id: str | None = None
    referenced_plates: list[str] = []
    seen_plates: set[str] = set()

    for f_idx, fid in enumerate(folios):
        rst_path = folios_dir / f"{fid}.rst"
        if not rst_path.is_file():
            raise FileNotFoundError(f"Missing folio transcription for unit {unit['path']}: {rst_path}")
        _, raw_body_blocks, raw_fn_blocks = parse_rst_frontmatter_and_blocks(
            rst_path.read_text(encoding="utf-8")
        )

        # Register footnote definitions from this folio (folding any [fNNNN_k_cont] continuations)
        for fblk in raw_fn_blocks:
            sub_blks = re.split(r"\n\n(?=\.\.\s+\[f\d+_[^\]]+_cont\])", fblk.strip())
            for sblk in sub_blks:
                sblk_s = sblk.strip()
                m_cont = re.match(
                    r"^\.\.\s+\[(f\d+_[^\]]+)_cont\]\s*(?:\*\([^)]*\)\*\s*)?(.*)$",
                    sblk_s,
                    re.DOTALL,
                )
                if m_cont:
                    parent_id = f"#{m_cont.group(1)}"
                    cont_body = m_cont.group(2).strip()
                    if cont_body and parent_id in fn_defs:
                        prev_def = _FN_CONT_SUFFIX_RE.sub("", fn_defs[parent_id]).rstrip()
                        fn_defs[parent_id] = f"{prev_def} {cont_body}"
                    continue
                m_fn = _FN_DEF_RE.match(sblk_s)
                if m_fn:
                    fn_id = m_fn.group(1)
                    fn_defs[fn_id] = sblk_s
                    last_fn_id = fn_id

        # Extract any footnote-continuation containers before chapter slicing / prose merging
        clean_raw_blocks: list[str] = []
        raw_idx = 0
        while raw_idx < len(raw_body_blocks):
            blk = raw_body_blocks[raw_idx]
            if _FN_CONT_HEADER_RE.match(blk.strip().splitlines()[0].strip()):
                cont_parts: list[str] = []
                inline_body = _extract_footnote_continuation_text(blk)
                if inline_body:
                    cont_parts.append(inline_body)
                raw_idx += 1
                while raw_idx < len(raw_body_blocks) and is_blockquote(raw_body_blocks[raw_idx]):
                    bq = " ".join(
                        ln.strip() for ln in raw_body_blocks[raw_idx].splitlines() if ln.strip()
                    )
                    bq = _FN_CONT_PREFIX_RE.sub("", bq).strip()
                    if bq:
                        cont_parts.append(bq)
                    raw_idx += 1
                cont_text = " ".join(cont_parts).strip()
                if cont_text and last_fn_id and last_fn_id in fn_defs:
                    prev_def = _FN_CONT_SUFFIX_RE.sub("", fn_defs[last_fn_id]).rstrip()
                    fn_defs[last_fn_id] = f"{prev_def} {cont_text}"
                continue
            clean_raw_blocks.append(blk)
            raw_idx += 1

        sliced = _slice_folio_blocks_for_chapter(
            clean_raw_blocks,
            start_marker=str(start_marker) if start_marker else None,
            stop_marker=str(stop_marker) if stop_marker else None,
            is_first_folio=(f_idx == 0),
            is_last_folio=(f_idx == len(folios) - 1),
        )

        processed: list[str] = []
        for blk in sliced:
            s = blk.strip()
            if not s or _INLINE_FOLIO_RE.match(s):
                continue
            first_ln = s.splitlines()[0].strip()
            m_fig = _GRAPHIC_DIRECTIVE_RE.match(first_ln)
            if m_fig:
                gfile = m_fig.group(1)
                if gfile not in seen_plates:
                    seen_plates.add(gfile)
                    referenced_plates.append(gfile)
                processed.append(s)
                continue
            if is_heading_block(s):
                # Normalize folio chapter heading to clean H2 (`-`) so H1 remains the unit title
                h_lines = [ln.strip() for ln in s.splitlines() if ln.strip()]
                h_text = h_lines[1] if len(h_lines) == 3 else h_lines[0]
                if section_anchor_la and f_idx == 0 and not processed:
                    processed.append(f".. _{section_anchor_la}:")
                processed.append(_rst_heading(h_text, "-"))
                if f_idx == 0:
                    pages_str = str(unit.get("pages") or "")
                    page_lbl = f"pp. {pages_str}" if "–" in pages_str else f"p. {pages_str}"
                    folio_span = f"{folios[0]}–{folios[-1]}" if len(folios) > 1 else folios[0]
                    processed.append(
                        f"*Paolo Rotta (Bari: Laterza, 1913), {page_lbl} · folios {folio_span}*"
                    )
                continue
            processed.append(_clean_prose_block(blk))

        if not processed:
            continue

        if assembled_blocks and should_merge_folio_boundary(assembled_blocks[-1], processed[0]):
            assembled_blocks[-1] = join_across_folio_boundary(assembled_blocks[-1], processed[0])
            processed = processed[1:]

        assembled_blocks.extend(processed)

    assembled_blocks = [_wrap_long_prose_block(blk) for blk in assembled_blocks]

    body_joined = "\n\n".join(assembled_blocks).strip()

    # Balance footnotes: include only footnote definitions actually referenced in this chapter slice
    ref_order: list[str] = []
    for fn_id in _FN_REF_RE.findall(body_joined):
        if fn_id not in ref_order:
            ref_order.append(fn_id)

    fn_out_blocks: list[str] = []
    for fn_id in ref_order:
        if fn_id in fn_defs:
            fn_out_blocks.append(fn_defs[fn_id])

    heading_main = f"{title} — Latin (1440 / 1514–1913)"
    fm_str = _format_frontmatter(
        [
            ("order", str(order)),
            ("layout", "book"),
            ("type", "la"),
            ("title", heading_main),
            ("canonical_id", canonical_id),
            ("original_id", canonical_id),
            ("excerpt", excerpt),
            ("folio", folio_first),
            ("folios", folios_csv),
            ("page", str(unit.get("page_first") or "")),
            ("tracks", UNIT_TRACKS),
        ]
    )

    parts: list[str] = [fm_str]
    if anchors_la:
        parts.append("\n".join(f".. _{a}:" for a in anchors_la))
    parts.append(_rst_overlined_h1(heading_main))
    parts.append(
        ".. rubric:: Textus Latinus ex Editione Pauli Rottae (Barii: Laterza, 1913; "
        f"pp. {unit['pages']}) · {locus_summary}"
    )
    if figure_svg and figure_caption:
        parts.append(_picture_block(figure_svg, title, figure_caption))
    if body_joined:
        parts.append(body_joined)
    if fn_out_blocks:
        parts.append("----")
        parts.extend(fn_out_blocks)

    return "\n\n".join(p for p in parts if p).rstrip() + "\n", referenced_plates


def _render_provenance_table(
    folios: list[str],
    folios_dir: Path,
    folio_map_entries: dict[str, Any],
) -> str:
    """Render deterministic Archival Folio Provenance table for ``notes.rst``."""
    lines = [
        PROVENANCE_HEADING,
        "-" * len(PROVENANCE_HEADING),
        "",
        (
            "Primary archival witness: Nicolaus Cusanus, *De docta ignorantia libri tres*, "
            "ed. Paolo Rotta (Bari: Gius. Laterza & Figli, 1913; Internet Archive "
            f"`{IA_ITEM_ID} <{IA_BASE_URL}>`__, Raymond Klibansky's annotated copy, "
            "McGill University Library, 244 archival scans)."
        ),
        "",
        ".. list-table::",
        "   :header-rows: 1",
        "   :widths: 10 10 18 22 40",
        "",
        "   * - Folio",
        "     - 1913 p.",
        "     - Internet Archive",
        "     - Diagrams",
        "     - GitHub Witness Assets",
    ]
    for fid in folios:
        entry = folio_map_entries.get(fid) or {}
        page = str(entry.get("page") or "—")
        leaf = entry.get("leaf")
        ia_url = str(entry.get("url") or f"{IA_BASE_URL}/page/n{int(fid) - 1}/mode/1up")
        leaf_label = f"leaf n{leaf}" if leaf is not None else f"scan {fid}"

        jpath = folios_dir / f"{fid}.json"
        gfx_items: list[str] = []
        if jpath.is_file():
            jdata = json.loads(jpath.read_text(encoding="utf-8"))
            for g in jdata.get("graphics") or []:
                gfile = str(g.get("file") or "").strip()
                if gfile:
                    gfx_items.append(f"``{gfile}``")
        gfx_cell = ", ".join(gfx_items) if gfx_items else "—"

        png_url = f"{GITHUB_BLOB_BASE}/{fid}.png"
        rst_url = f"{GITHUB_BLOB_BASE}/{fid}.rst"
        notes_url = f"{GITHUB_BLOB_BASE}/{fid}.notes.rst"
        json_url = f"{GITHUB_BLOB_BASE}/{fid}.json"
        lines.extend(
            [
                f"   * - ``{fid}``",
                f"     - {page}",
                f"     - `{leaf_label} <{ia_url}>`__",
                f"     - {gfx_cell}",
                (
                    f"     - `Scan (.png) <{png_url}>`__ · "
                    f"`Transcription (.rst) <{rst_url}>`__ · "
                    f"`Notes (.notes.rst) <{notes_url}>`__ · "
                    f"`Manifest (.json) <{json_url}>`__"
                ),
            ]
        )
    lines.append("")
    return "\n".join(lines)


def audit_de_docta_ignorantia_structure(
    ed_dir: Path,
    smap: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Audit 244-scan coverage, folio witnesses, blocked-folio honesty, and diagram crops.

    Transparently reports the 4 non-codex blocked folios (``0011``, ``0032``, ``0139``, ``0140``)
    while verifying 100% completeness across all 240 non-blocked folios, all 55 folios compiled
    into the 21 bilingual codex units, all 244 ``.notes.rst`` and ``.json`` manifests, and all
    6 cropped graphics.

    Args:
        ed_dir: Path to ``resources/de_docta_ignorantia/``.
        smap: Optional pre-loaded ``structure_map.json`` dictionary.

    Returns:
        Structured audit summary dictionary.
    """
    ed_dir = ed_dir.resolve()
    smap_path = ed_dir / "structure_map.json"
    if smap is None:
        smap = json.loads(smap_path.read_text(encoding="utf-8")) if smap_path.is_file() else {}
    folios_dir = ed_dir / "folios"

    disk_scans = sorted(
        p.stem
        for p in folios_dir.glob("[0-9][0-9][0-9][0-9].png")
        if re.fullmatch(r"\d{4}", p.stem)
    )
    disk_scan_set = set(disk_scans)
    mapped_folios: dict[str, Any] = smap.get("folios") if isinstance(smap.get("folios"), dict) else {}
    mapped_set = set(mapped_folios.keys())

    unmapped_scans = sorted(disk_scan_set - mapped_set)
    missing_scans = sorted(mapped_set - disk_scan_set)

    unit_folio_set: set[str] = {
        str(fid)
        for u in (smap.get("units") or [])
        for fid in (u.get("folios") or [])
    }

    content_folios = 0
    non_content_folios = 0
    blocked_folios: list[str] = []
    missing_rst: list[str] = []
    unit_missing_rst: list[str] = []
    blocked_in_units: list[str] = []
    missing_notes: list[str] = []
    missing_json: list[str] = []
    missing_crops: list[str] = []
    total_graphics = 0

    for fid in disk_scans:
        entry = mapped_folios.get(fid, {})
        kind = str(entry.get("kind") or "body")
        is_non_content = kind in NON_CONTENT_FOLIO_KINDS
        if is_non_content:
            non_content_folios += 1
        else:
            content_folios += 1

        rst_p = folios_dir / f"{fid}.rst"
        notes_p = folios_dir / f"{fid}.notes.rst"
        json_p = folios_dir / f"{fid}.json"

        if not notes_p.is_file():
            missing_notes.append(fid)
        if not json_p.is_file():
            missing_json.append(fid)
            jdata: dict[str, Any] = {}
        else:
            jdata = json.loads(json_p.read_text(encoding="utf-8"))

        is_blocked = bool(entry.get("transcription_blocked") or jdata.get("transcription_blocked"))
        if is_blocked:
            blocked_folios.append(fid)
            if fid in unit_folio_set:
                blocked_in_units.append(fid)
        elif not is_non_content and not rst_p.is_file():
            missing_rst.append(fid)

        if fid in unit_folio_set and not rst_p.is_file():
            unit_missing_rst.append(fid)

        for g in jdata.get("graphics") or []:
            total_graphics += 1
            gfile = str(g.get("file") or "").strip()
            if not gfile or not (folios_dir / gfile).is_file():
                missing_crops.append(f"{fid}:{gfile}")

    expected_scans = int(smap.get("total_scans") or len(disk_scans))
    scan_count_ok = len(disk_scans) == expected_scans
    audit_ok = (
        smap_path.is_file()
        and scan_count_ok
        and not unmapped_scans
        and not missing_scans
        and not missing_rst
        and not unit_missing_rst
        and not blocked_in_units
        and not missing_notes
        and not missing_json
        and not missing_crops
    )

    return {
        "edition": EDITION_SLUG,
        "has_structure_map": smap_path.is_file(),
        "total_scans": len(disk_scans),
        "expected_scans": expected_scans,
        "content_folios": content_folios,
        "non_content_folios": non_content_folios,
        "codex_unit_folios": len(unit_folio_set),
        "transcribed_folios": sum(1 for fid in disk_scans if (folios_dir / f"{fid}.rst").is_file()),
        "blocked_folios": blocked_folios,
        "blocked_in_units": blocked_in_units,
        "unmapped_scans": unmapped_scans,
        "missing_scans": missing_scans,
        "missing_rst": missing_rst,
        "unit_missing_rst": unit_missing_rst,
        "missing_notes": missing_notes,
        "missing_json": missing_json,
        "total_graphics": total_graphics,
        "missing_crops": missing_crops,
        "ok": audit_ok,
    }


def _invert_plates_deterministic(
    plate_jobs: list[tuple[Path, Path, str]],
    *,
    write: bool,
) -> list[str]:
    """Deterministically invert cropped 1913 diagrams into dark-mode ``archival-plate`` PNGs."""
    if not plate_jobs:
        return []
    changed: list[str] = []
    with tempfile.TemporaryDirectory(prefix="cusa_plates_") as tmp_str:
        tmp_dir = Path(tmp_str)
        for idx, (src_png, dst_png, rel_posix) in enumerate(plate_jobs):
            if not src_png.is_file():
                raise FileNotFoundError(f"Missing archival diagram crop: {src_png}")
            staged = tmp_dir / f"{idx:04d}_{src_png.name}"
            invert_archival_plate(src_png, staged)
            new_bytes = staged.read_bytes()
            same = dst_png.is_file() and _sha256_file(dst_png) == _sha256_bytes(new_bytes)
            if not same:
                changed.append(rel_posix)
                if write:
                    dst_png.parent.mkdir(parents=True, exist_ok=True)
                    dst_png.write_bytes(new_bytes)
    return changed


def _sync_container_summaries(
    ed_dir: Path,
    book_docsrc: Path,
    *,
    write: bool,
    diffs: list[str],
    expected_files: set[str],
) -> list[str]:
    """Compile Book Root and ``liber_i`` / ``liber_ii`` container ``summary.rst`` pages."""
    summaries_dir = ed_dir / "summaries"
    specs = [
        (
            summaries_dir / "index.rst",
            book_docsrc / "summary.rst",
            [
                ("layout", "book"),
                ("type", "summary"),
                ("canonical_id", "DI (Summary)"),
                ("breadcrumb_title", "Summary"),
                ("folio", "0007"),
                ("folios", "0007"),
                ("tracks", ROOT_TRACKS),
            ],
        ),
        (
            summaries_dir / "liber_i" / "index.rst",
            book_docsrc / "liber_i" / "summary.rst",
            [
                ("layout", "book"),
                ("type", "summary"),
                ("order", "1"),
                ("canonical_id", "DI Liber I (Summary)"),
                ("breadcrumb_title", "Summary"),
                ("tracks", PART_TRACKS),
            ],
        ),
        (
            summaries_dir / "liber_ii" / "index.rst",
            book_docsrc / "liber_ii" / "summary.rst",
            [
                ("layout", "book"),
                ("type", "summary"),
                ("order", "2"),
                ("canonical_id", "DI Liber II (Summary)"),
                ("breadcrumb_title", "Summary"),
                ("tracks", PART_TRACKS),
            ],
        ),
    ]
    compiled: list[str] = []
    for src_path, dst_path, fm_fields in specs:
        if not src_path.is_file():
            raise FileNotFoundError(f"Missing container summary source: {src_path}")
        _, raw_body = _split_source_meta_and_body(src_path.read_text(encoding="utf-8"))
        clean_body = _strip_inline_folio_directives(raw_body)
        rendered = _format_frontmatter(fm_fields) + "\n\n" + clean_body + "\n"
        rel_posix = dst_path.relative_to(book_docsrc).as_posix()
        expected_files.add(rel_posix)
        if _write_if_changed(dst_path, rendered, write=write):
            diffs.append(rel_posix)
        compiled.append(rel_posix)
    return compiled


def assemble_edition(
    repo_root: Path | str | None = None,
    *,
    write: bool = True,
    check: bool = False,
    notes_only: bool = False,
) -> dict[str, Any]:
    """Deterministically assemble ``docsrc/de_docta_ignorantia/`` from ``resources/de_docta_ignorantia/``.

    Args:
        repo_root: Repository root directory (defaults to package checkout root).
        write: When ``True`` (and ``check`` is ``False``), write synchronized files to disk.
        check: When ``True``, run non-mutating verification mode and report any diffs.
        notes_only: When ``True``, regenerate/verify only unit ``notes.rst`` files.

    Returns:
        Structured JSON-safe summary dictionary conforming to ``photon_platform.publish``.
    """
    effective_write = bool(write) and not bool(check)
    root = Path(repo_root).expanduser().resolve() if repo_root is not None else default_repo_root()
    ed_dir = root / "resources" / EDITION_SLUG
    folios_dir = ed_dir / "folios"
    en_dir = ed_dir / "en"
    summaries_dir = ed_dir / "summaries"
    notes_dir = ed_dir / "notes"
    book_docsrc = root / "docsrc" / BOOK_DOCSRC

    smap = json.loads((ed_dir / "structure_map.json").read_text(encoding="utf-8"))
    fmap_path = ed_dir / "folio_map.json"
    folio_map_entries: dict[str, Any] = (
        json.loads(fmap_path.read_text(encoding="utf-8")).get("folios", {})
        if fmap_path.is_file()
        else {}
    )

    audit = audit_de_docta_ignorantia_structure(ed_dir, smap=smap)
    smap_units: list[dict[str, Any]] = list(smap.get("units") or [])
    containers: list[dict[str, Any]] = list(smap.get("collections") or [])

    diffs: list[str] = []
    expected_files: set[str] = set()
    coll_results: list[dict[str, Any]] = []
    container_summaries: list[str] = []

    if not notes_only:
        # 1. Sync Book Root and Liber I / Liber II declarative .. collection:: containers
        coll_results = sync_collection_containers(book_docsrc, containers, write=effective_write)
        for cr in coll_results:
            rel_c = str(cr.get("path") or "index.rst")
            expected_files.add(rel_c)
            if cr.get("changed"):
                diffs.append(rel_c)

        # 2. Sync native Latin title page (title-la.rst)
        title_la_src = ed_dir / "apparatus" / "title-la.rst"
        if title_la_src.is_file():
            expected_files.add("title-la.rst")
            if _copy_if_changed(title_la_src, book_docsrc / "title-la.rst", write=effective_write):
                diffs.append("title-la.rst")

        # 3. Sync Book Root and Liber I / Liber II container summary.rst pages
        container_summaries = _sync_container_summaries(
            ed_dir,
            book_docsrc,
            write=effective_write,
            diffs=diffs,
            expected_files=expected_files,
        )

    # 4. Compile all 21 units across 4 synchronized tracks + queue inverted archival plates
    plate_jobs: list[tuple[Path, Path, str]] = []
    units_out: list[dict[str, Any]] = []
    plates_total = 0

    for unit in smap_units:
        unit_path = str(unit["path"])
        order = int(unit["order"])
        canonical_id = str(unit["canonical_id"])
        title = str(unit["title"])
        excerpt = str(unit.get("excerpt") or "")
        folios: list[str] = [str(f) for f in unit["folios"]]
        folios_csv = ", ".join(folios)
        folio_first = folios[0]
        page_first = str(unit.get("page_first") or "")
        unit_dir = book_docsrc / unit_path
        unit_changed: list[str] = []

        # Track 2: Verbatim Rotta 1913 Latin compiled directly from folios/<NNNN>.rst
        rendered_la, unit_plates = compile_unit_la_rst(unit, folios_dir)
        plates_total += len(unit_plates)

        if not notes_only:
            for gfile in unit_plates:
                rel_g = f"{unit_path}/{gfile}"
                expected_files.add(rel_g)
                plate_jobs.append((folios_dir / gfile, unit_dir / gfile, rel_g))

            rel_la = f"{unit_path}/la.rst"
            expected_files.add(rel_la)
            if _write_if_changed(unit_dir / "la.rst", rendered_la, write=effective_write):
                unit_changed.append("la.rst")
                diffs.append(rel_la)

            # Track 1: Original GEOMETOR English translation (index.rst)
            en_src = en_dir / f"{unit_path}.rst"
            if not en_src.is_file():
                raise FileNotFoundError(f"Missing English translation source: {en_src}")
            _, en_body_raw = _split_source_meta_and_body(en_src.read_text(encoding="utf-8"))
            en_body = _strip_inline_folio_directives(en_body_raw)
            anchors_en = _dedupe_anchors(list(unit.get("anchors_en") or []))
            fm_en = _format_frontmatter(
                [
                    ("order", str(order)),
                    ("layout", "book"),
                    ("type", "section"),
                    ("title", title),
                    ("canonical_id", canonical_id),
                    ("original_id", canonical_id),
                    ("excerpt", excerpt),
                    ("folio", folio_first),
                    ("folios", folios_csv),
                    ("page", page_first),
                    ("tracks", UNIT_TRACKS),
                ]
            )
            en_parts: list[str] = [fm_en]
            if anchors_en:
                en_parts.append("\n".join(f".. _{a}:" for a in anchors_en))
            en_parts.append(_rst_overlined_h1(title))
            en_parts.append(en_body)
            rendered_en = "\n\n".join(p for p in en_parts if p).rstrip() + "\n"
            rel_en = f"{unit_path}/index.rst"
            expected_files.add(rel_en)
            if _write_if_changed(unit_dir / "index.rst", rendered_en, write=effective_write):
                unit_changed.append("index.rst")
                diffs.append(rel_en)

            # Track 3: Analytical Summary (summary.rst)
            sum_src = summaries_dir / f"{unit_path}.rst"
            if not sum_src.is_file():
                raise FileNotFoundError(f"Missing unit summary source: {sum_src}")
            _, sum_body_raw = _split_source_meta_and_body(sum_src.read_text(encoding="utf-8"))
            sum_body = _strip_inline_folio_directives(sum_body_raw)
            anchors_sum = _dedupe_anchors(list(unit.get("anchors_summary") or []))
            sum_heading = f"{title} — Structural Synopsis"
            fm_sum = _format_frontmatter(
                [
                    ("order", str(order)),
                    ("layout", "book"),
                    ("type", "summary"),
                    ("title", f"{title} — Summary"),
                    ("canonical_id", canonical_id),
                    ("original_id", canonical_id),
                    ("excerpt", excerpt),
                    ("folio", folio_first),
                    ("folios", folios_csv),
                    ("page", page_first),
                    ("tracks", UNIT_TRACKS),
                ]
            )
            sum_parts: list[str] = [fm_sum]
            if anchors_sum:
                sum_parts.append("\n".join(f".. _{a}:" for a in anchors_sum))
            sum_parts.append(_rst_overlined_h1(sum_heading))
            sum_parts.append(sum_body)
            rendered_sum = "\n\n".join(p for p in sum_parts if p).rstrip() + "\n"
            rel_sum = f"{unit_path}/summary.rst"
            expected_files.add(rel_sum)
            if _write_if_changed(unit_dir / "summary.rst", rendered_sum, write=effective_write):
                unit_changed.append("summary.rst")
                diffs.append(rel_sum)

        # Track 4: Critical Notes + Archival Folio Provenance (notes.rst)
        not_src = notes_dir / f"{unit_path}.rst"
        if not not_src.is_file():
            raise FileNotFoundError(f"Missing unit notes source: {not_src}")
        _, not_body_raw = _split_source_meta_and_body(not_src.read_text(encoding="utf-8"))
        not_body = _PROVENANCE_SPLIT_RE.split(not_body_raw)[0].strip()
        not_body = _strip_inline_folio_directives(not_body)
        anchors_not = _dedupe_anchors(list(unit.get("anchors_notes") or []))
        not_heading = f"{title} — Critical Commentary & Notes"
        prov_table = _render_provenance_table(folios, folios_dir, folio_map_entries)
        fm_not = _format_frontmatter(
            [
                ("order", str(order)),
                ("layout", "book"),
                ("type", "notes"),
                ("title", f"{title} — Notes"),
                ("canonical_id", canonical_id),
                ("original_id", canonical_id),
                ("excerpt", excerpt),
                ("folio", folio_first),
                ("folios", folios_csv),
                ("page", page_first),
                ("tracks", UNIT_TRACKS),
            ]
        )
        not_parts: list[str] = [fm_not]
        if anchors_not:
            not_parts.append("\n".join(f".. _{a}:" for a in anchors_not))
        not_parts.append(_rst_overlined_h1(not_heading))
        not_parts.append(not_body)
        not_parts.append(prov_table.strip())
        rendered_not = "\n\n".join(p for p in not_parts if p).rstrip() + "\n"
        rel_not = f"{unit_path}/notes.rst"
        expected_files.add(rel_not)
        if _write_if_changed(unit_dir / "notes.rst", rendered_not, write=effective_write):
            unit_changed.append("notes.rst")
            diffs.append(rel_not)

        units_out.append(
            {
                "unit": unit_path,
                "canonical_id": canonical_id,
                "folios": folios,
                "pages": str(unit.get("pages") or ""),
                "plates": unit_plates,
                "changed_files": unit_changed,
            }
        )

    # 5. Deterministically invert Cusa's 5 cropped 1913 diagrams into cap_{13,14,15}/
    if not notes_only:
        diffs.extend(_invert_plates_deterministic(plate_jobs, write=effective_write))

        # Prune unexpected stale files left inside docsrc/de_docta_ignorantia/
        if book_docsrc.is_dir():
            for existing_path in sorted(book_docsrc.rglob("*")):
                if not existing_path.is_file():
                    continue
                rel_ex = existing_path.relative_to(book_docsrc).as_posix()
                if rel_ex not in expected_files:
                    diffs.append(f"stale:{rel_ex}")
                    if effective_write:
                        existing_path.unlink()

    # 6. Refresh docsrc/sources/_stats.rst.inc & per-book _stats.rst.inc
    stats_info: dict[str, Any] | None = None
    if not notes_only and (root / "docsrc" / "sources").is_dir():
        stats_info = emit_repo_stats_rst(root, write=effective_write)

    diffs.sort()
    audit_ok = bool(audit.get("ok"))
    reported_diffs = [] if effective_write else diffs

    return {
        "edition": EDITION_SLUG,
        "ok": audit_ok and not reported_diffs,
        "audit_ok": audit_ok,
        "mode": "assembled" if effective_write else "check",
        "audit": audit,
        "folios_total": audit["total_scans"],
        "content_folios_total": audit["content_folios"],
        "codex_unit_folios_total": audit["codex_unit_folios"],
        "blocked_folios": audit["blocked_folios"],
        "units_total": len(units_out),
        "units_count": len(units_out),
        "plates_total": plates_total,
        "collections": coll_results,
        "collections_count": len(coll_results),
        "container_summaries": container_summaries,
        "units": units_out,
        "stats": stats_info,
        "diffs": reported_diffs,
    }


def assemble_all(
    repo_root: Path | str | None = None,
    *,
    write: bool = True,
    check: bool = False,
    notes_only: bool = False,
) -> dict[str, Any]:
    """Assemble all source-backed editions in ``geometor/cusa``."""
    return assemble_edition(
        repo_root=repo_root,
        write=write,
        check=check,
        notes_only=notes_only,
    )


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for ``python -m geometor.cusa.assemble``."""
    parser = argparse.ArgumentParser(
        description=(
            "Deterministically assemble and verify Nicholas of Cusa's "
            "De Docta Ignorantia (1440 / Rotta 1913) Book Codex."
        )
    )
    parser.add_argument("--repo", default=None, help="Path to repository root.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Dry-run audit and deterministic parity check without writing files.",
    )
    parser.add_argument(
        "--notes-only",
        action="store_true",
        help="Regenerate or verify only unit notes.rst provenance tables.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit compact JSON assembly summary.",
    )
    args = parser.parse_args(argv)
    res = assemble_edition(
        args.repo,
        write=not args.check,
        check=args.check,
        notes_only=args.notes_only,
    )
    if args.as_json:
        summary = {k: v for k, v in res.items() if k != "units"}
        print(json.dumps(summary, indent=2, default=str))
    else:
        mode = "CHECK" if args.check else "ASSEMBLED"
        audit = res["audit"]
        print(
            f"[{mode}] cusa:{EDITION_SLUG}: "
            f"{audit['transcribed_folios']}/{audit['total_scans']} transcribed folios "
            f"(blocked={len(audit['blocked_folios'])}, non-codex), "
            f"units={res['units_count']}, plates={res['plates_total']}, "
            f"diffs={len(res['diffs'])}, audit_ok={res['audit_ok']}"
        )
        for d in res["diffs"][:15]:
            print(f"  ! diff -> {d}")
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
