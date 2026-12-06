"""Deterministic source-first assembly, folio-layer audit, and cold-rebuild parity tests for Cusa."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from PIL import Image

from geometor.cusa.assemble import (
    EDITION_SLUG,
    IA_BASE_URL,
    assemble_all,
    assemble_edition,
    audit_de_docta_ignorantia_structure,
    compile_unit_la_rst,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
ED_DIR = REPO_ROOT / "resources" / EDITION_SLUG
DOC_DDI = REPO_ROOT / "docsrc" / EDITION_SLUG
DOC_DMC = REPO_ROOT / "docsrc" / "de_mathematicis_complementis"

EXPECTED_BLOCKED_FOLIOS = ["0011", "0032", "0139", "0140"]
EXPECTED_PLATES_BY_UNIT = {
    "liber_i/cap_13": ["0076.g1.png", "0077.g1.png", "0077.g2.png"],
    "liber_i/cap_14": ["0079.g1.png"],
    "liber_i/cap_15": ["0079.g2.png"],
}


def _sha256_file(path: Path) -> str:
    """Return lowercase hexadecimal SHA-256 digest of ``path``."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _border_luma_median(png_path: Path) -> float:
    """Estimate median border grayscale luminance for polarity verification."""
    with Image.open(png_path) as im:
        gray = im.convert("L")
        w, h = gray.size
        bw = max(1, min(16, w // 12))
        bh = max(1, min(16, h // 12))
        strips = (
            gray.crop((0, 0, w, bh)),
            gray.crop((0, h - bh, w, h)),
            gray.crop((0, 0, bw, h)),
            gray.crop((w - bw, 0, w, h)),
        )
        hist = [0] * 256
        for strip in strips:
            sh = strip.histogram()
            for idx in range(256):
                hist[idx] += sh[idx]
        target = max(1, sum(hist) // 2)
        acc = 0
        for level, count in enumerate(hist):
            acc += count
            if acc >= target:
                return float(level)
        return 255.0


def test_folio_layer_manifests_and_transparent_blocked_folios() -> None:
    """Verify all 244 archival scans, manifests, crops, and honest non-codex blocked flags."""
    folios_dir = ED_DIR / "folios"
    manifest = json.loads((ED_DIR / "pdf_manifest.json").read_text(encoding="utf-8"))
    smap = json.loads((ED_DIR / "structure_map.json").read_text(encoding="utf-8"))
    fmap = json.loads((ED_DIR / "folio_map.json").read_text(encoding="utf-8"))

    disk_scans = sorted(
        p.stem
        for p in folios_dir.glob("[0-9][0-9][0-9][0-9].png")
        if re.fullmatch(r"\d{4}", p.stem)
    )
    assert len(disk_scans) == 244
    assert manifest["total_scans"] == 244
    assert smap["total_scans"] == 244
    assert set(smap["folios"].keys()) == set(disk_scans)
    assert set(fmap["folios"].keys()) == set(disk_scans)

    for fid in disk_scans:
        assert (folios_dir / f"{fid}.notes.rst").is_file(), f"Missing {fid}.notes.rst"
        assert (folios_dir / f"{fid}.json").is_file(), f"Missing {fid}.json"
        assert str(fmap["folios"][fid]["url"]).startswith(IA_BASE_URL)
        if fid in EXPECTED_BLOCKED_FOLIOS:
            assert smap["folios"][fid]["status"] == "blocked"
            assert smap["folios"][fid].get("transcription_blocked") is True
            assert not (folios_dir / f"{fid}.rst").is_file()
        else:
            assert (folios_dir / f"{fid}.rst").is_file(), f"Missing {fid}.rst"

    audit = audit_de_docta_ignorantia_structure(ED_DIR, smap=smap)
    assert audit["ok"] is True
    assert audit["total_scans"] == 244
    assert audit["transcribed_folios"] == 240
    assert audit["codex_unit_folios"] == 55
    assert audit["blocked_folios"] == EXPECTED_BLOCKED_FOLIOS
    assert audit["blocked_in_units"] == []
    assert audit["unmapped_scans"] == []
    assert audit["missing_scans"] == []
    assert audit["missing_rst"] == []
    assert audit["unit_missing_rst"] == []
    assert audit["missing_notes"] == []
    assert audit["missing_json"] == []
    assert audit["total_graphics"] == 6
    assert audit["missing_crops"] == []


def test_compile_unit_la_rst_depagination_footnotes_and_plates() -> None:
    """Verify all 21 Latin tracks compile cleanly with balanced footnotes and exact diagram plates."""
    smap = json.loads((ED_DIR / "structure_map.json").read_text(encoding="utf-8"))
    folios_dir = ED_DIR / "folios"
    compiled: dict[str, str] = {}
    plates_found: dict[str, list[str]] = {}

    for unit in smap["units"]:
        rst, plates = compile_unit_la_rst(unit, folios_dir)
        upath = str(unit["path"])
        compiled[upath] = rst
        if plates:
            plates_found[upath] = plates

        assert ".. folio::" not in rst
        assert ".. py_file::" not in rst
        assert "— Latin (1440 / 1514–1913)" not in rst
        assert f":title: {unit['title_la']}" in rst
        assert f":folios: {', '.join(unit['folios'])}" in rst

        refs = set(re.findall(r"\[#([A-Za-z0-9_]+)\]_", rst))
        defs = set(re.findall(r"^\.\.\s+\[#([A-Za-z0-9_]+)\]", rst, re.MULTILINE))
        assert refs == defs, f"Unbalanced footnotes in {upath}: refs={refs} defs={defs}"
        for line in rst.splitlines():
            assert len(line) < 10_000, f"Line exceeds docutils limit in {upath}"

    assert len(compiled) == 21
    assert plates_found == EXPECTED_PLATES_BY_UNIT
    # Verify 3-folio sentence merge (0153 -> 0154 -> 0155) and merged Rotta footnote (1) in II.11
    assert "ita quod necessario illa in omnibus sunt" in compiled["liber_ii/cap_11"]
    assert "footnote-continuation" not in compiled["liber_ii/cap_11"]
    assert "Pelacane" in compiled["liber_ii/cap_11"]


def test_assemble_check_mode_zero_diffs_and_footer_only_folios() -> None:
    """Verify check mode reports zero diffs, footer-only folios, universal summaries, and dark plates."""
    res = assemble_edition(REPO_ROOT, check=True)
    assert res["ok"] is True
    assert res["audit_ok"] is True
    assert res["diffs"] == []
    assert res["collections_count"] == 3
    assert res["units_count"] == 21
    assert res["plates_total"] == 5
    assert res["blocked_folios"] == EXPECTED_BLOCKED_FOLIOS

    res_all = assemble_all(REPO_ROOT, check=True)
    assert res_all["ok"] is True
    assert res_all["diffs"] == []

    # Container summaries & native Latin title page across both books
    assert (DOC_DDI / "summary.rst").is_file()
    assert (DOC_DDI / "title-la.rst").is_file()
    assert (DOC_DDI / "liber_i" / "summary.rst").is_file()
    assert (DOC_DDI / "liber_ii" / "summary.rst").is_file()
    assert (DOC_DMC / "summary.rst").is_file()

    # Zero inline .. folio:: directives anywhere in docsrc/de_docta_ignorantia/
    for rst_file in sorted(DOC_DDI.rglob("*.rst")):
        txt = rst_file.read_text(encoding="utf-8")
        assert not re.search(r"^\s*\.\.\s+folio::", txt, re.MULTILINE), (
            f"Unexpected inline .. folio:: directive in {rst_file}"
        )

    # Verify compact provenance colophons and dark-mode plate inversion parity
    smap = json.loads((ED_DIR / "structure_map.json").read_text(encoding="utf-8"))
    for unit in smap["units"]:
        notes_txt = (DOC_DDI / unit["path"] / "notes.rst").read_text(encoding="utf-8")
        assert ".. container:: provenance-colophon" in notes_txt
        assert "**Archival Provenance:**" in notes_txt
        assert "resources/de_docta_ignorantia/folios" in notes_txt
        assert ".. list-table::" not in notes_txt
        assert f"``{unit['folios'][0]}``" in notes_txt
        assert f"``{unit['folios'][-1]}``" in notes_txt

    for upath, plate_names in EXPECTED_PLATES_BY_UNIT.items():
        for pname in plate_names:
            dst_png = DOC_DDI / upath / pname
            src_png = ED_DIR / "folios" / pname
            assert dst_png.is_file(), f"Missing inverted archival plate {dst_png}"
            assert _border_luma_median(dst_png) < 30.0, f"Expected dark ground in {dst_png}"
            assert _border_luma_median(src_png) > 120.0, f"Raw crop should remain un-inverted: {src_png}"


def test_cold_rebuild_byte_for_byte_parity(tmp_path: Path) -> None:
    """Cold-assembling docsrc/de_docta_ignorantia/ into tmp_path matches committed files byte-for-byte."""
    (tmp_path / "resources").symlink_to(REPO_ROOT / "resources", target_is_directory=True)
    (tmp_path / "docsrc").mkdir()

    res = assemble_edition(tmp_path, write=True)
    assert res["ok"] is True
    assert res["audit_ok"] is True
    assert res["diffs"] == []
    assert res["units_count"] == 21
    assert res["plates_total"] == 5
    assert res["collections_count"] == 3

    rebuilt_codex = tmp_path / "docsrc" / EDITION_SLUG
    rebuilt_files = sorted(
        p.relative_to(rebuilt_codex).as_posix() for p in rebuilt_codex.rglob("*") if p.is_file()
    )
    committed_files = sorted(
        p.relative_to(DOC_DDI).as_posix() for p in DOC_DDI.rglob("*") if p.is_file()
    )
    assert rebuilt_files == committed_files, (
        f"File inventory mismatch: "
        f"only_rebuilt={sorted(set(rebuilt_files) - set(committed_files))[:10]}, "
        f"only_committed={sorted(set(committed_files) - set(rebuilt_files))[:10]}"
    )

    mismatches = [
        rel
        for rel in rebuilt_files
        if _sha256_file(rebuilt_codex / rel) != _sha256_file(DOC_DDI / rel)
    ]
    assert mismatches == [], f"Byte-level mismatches on cold rebuild: {mismatches[:10]}"

    chk = assemble_edition(tmp_path, check=True)
    assert chk["ok"] is True
    assert chk["diffs"] == []
