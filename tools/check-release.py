# SPDX-License-Identifier: Apache-2.0
"""Release package inventory + ZIP integrity check (no signing or publishing).

Default checks the complete dist/ directory for the current tools/themes.py.
--sample selects a small representative build for CI; Android still needs the
custom template. --self-test verifies the checker rejects damaged/missing files.
"""
import argparse
from pathlib import Path, PurePosixPath
import sys
import tempfile
import zipfile

import themes

ROOT = Path(__file__).resolve().parents[1]


def expected_files(slugs=None):
    catalog = [themes.file_slug(t) for t in themes.THEMES]
    if not catalog or len(catalog) != len(set(catalog)):
        raise ValueError("empty catalog or duplicate theme filename")
    if "custom-template" in catalog:
        raise ValueError("theme filename conflicts with custom-template")
    if slugs is not None:
        if not slugs or len(slugs) != len(set(slugs)) or not set(slugs) <= set(catalog):
            raise ValueError("sample slugs must be distinct catalog filenames")
        catalog = slugs
    ios_only = {themes.file_slug(t) for t in themes.THEMES if t.get("ios_only")}
    return ({f"iOS/{s}.ktheme" for s in catalog}
            | {f"android/{s}.apk" for s in catalog if s not in ios_only}
            | {"android/custom-template.apk"})


def archive_problem(path):
    try:
        with zipfile.ZipFile(path) as z:
            entries = z.infolist()
            names = [e.filename for e in entries]
            if len(names) != len(set(names)):
                return "duplicate ZIP entries"
            for name in names:
                entry = PurePosixPath(name)
                if not name or "\\" in name or entry.is_absolute() or ".." in entry.parts:
                    return f"invalid ZIP entry path: {name}"
            files = {e.filename for e in entries if not e.is_dir() and e.file_size > 0}
            if path.suffix == ".ktheme":
                if "KakaoTalkTheme.css" not in files or not any(n.startswith("Images/") for n in files):
                    return "missing theme CSS or image files"
            elif not {"AndroidManifest.xml", "resources.arsc"} <= files:
                return "missing AndroidManifest.xml or resources.arsc"
            bad = z.testzip()
            if bad is not None:
                return f"ZIP CRC mismatch: {bad}"
    except Exception as e:
        # Decoder-specific errors (e.g. zlib.error) are also archive failures.
        return f"{type(e).__name__}: {e}"
    return None


def check(dist, slugs=None):
    wanted = expected_files(slugs)
    if not dist.is_dir():
        return [f"distribution directory not found: {dist}"]
    found = {p.relative_to(dist).as_posix(): p
             for p in dist.rglob("*") if p.is_file() or p.is_symlink()}
    errors = [f"missing: {name}" for name in sorted(wanted - set(found))]
    errors += [f"unexpected: {name}" for name in sorted(set(found) - wanted)]
    for name in sorted(wanted & set(found)):
        path = found[name]
        if path.is_symlink():
            errors.append(f"{name}: symbolic links are not release assets")
            continue
        problem = archive_problem(path)
        if problem:
            errors.append(f"{name}: {problem}")
    return errors


def self_test():
    assert expected_files(["bunny-soda"]) == {"iOS/bunny-soda.ktheme", "android/custom-template.apk"}
    clover = ["clover-post"]
    assert expected_files(clover) == {"iOS/clover-post.ktheme", "android/custom-template.apk"}
    sample = [themes.file_slug(themes.THEMES[0])]
    wanted = expected_files(sample)
    with tempfile.TemporaryDirectory() as d:
        dist = Path(d)

        def create(name):
            out = dist / name
            out.parent.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_STORED) as z:
                if out.suffix == ".ktheme":
                    z.writestr("KakaoTalkTheme.css", b"fixture-css")
                    z.writestr("Images/fixture.png", b"fixture-image")
                else:
                    z.writestr("AndroidManifest.xml", b"fixture-manifest")
                    z.writestr("resources.arsc", b"fixture-resources")
            return out

        for name in expected_files(clover):
            create(name)
        assert not check(dist, clover)
        apk = create("android/clover-post.apk")
        assert "unexpected: android/clover-post.apk" in check(dist, clover)
        apk.unlink()
        (dist / "iOS/clover-post.ktheme").unlink()
        for name in wanted:
            create(name)
        assert not check(dist, sample)
        ktheme = next(n for n in wanted if n.endswith(".ktheme"))
        (dist / ktheme).unlink()
        assert any(e.startswith("missing: ") for e in check(dist, sample))
        create(ktheme)
        extra = dist / "unexpected.txt"
        extra.write_text("not an asset", encoding="utf-8")
        assert any(e.startswith("unexpected: ") for e in check(dist, sample))
        extra.unlink()
        out = dist / ktheme
        data = out.read_bytes()
        out.write_bytes(data.replace(b"fixture-css", b"broken--css"))
        assert any("CRC" in e for e in check(dist, sample))
        out.write_bytes(data[:8])
        assert check(dist, sample)
        create(ktheme)
        with zipfile.ZipFile(out, "w") as z:
            z.writestr("KakaoTalkTheme.css", b"fixture-css")
        assert any("missing theme CSS or image" in e for e in check(dist, sample))
    print("release checker self-test passed (missing, extra, CRC, corrupt, missing entry)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, default=ROOT / "dist")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--sample", nargs="+", metavar="SLUG")
    group.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    try:
        errors = check(args.dist, args.sample)
    except ValueError as e:
        errors = [str(e)]
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print(f"verified {len(expected_files(args.sample))} release filenames and ZIP/CRC checks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
