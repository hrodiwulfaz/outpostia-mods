from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
# Identical to the game's ConfigModding.PublishingDevelopmentFileExclusions: case-insensitive leaf patterns in the
# .NET simple-expression syntax (* and ?), where a matching directory excludes everything beneath it.
PACKAGE_EXCLUSIONS = (".*", "*.import", "*.uid", "*.translation", "*.meta", "*.pdb", "*.cs", "*.csproj",
                      "*.sln", "*.py", "*.deps.json")


def package_path(repository: Path, relative: str) -> Path:
    path = (repository / relative).resolve()
    if not path.is_relative_to(repository.resolve() / "Mods"):
        raise RuntimeError(f"Package must be beneath Mods/: {relative}")
    if not (path / "Content" / "mod.json").is_file():
        raise RuntimeError(f"Package has no Content/mod.json: {relative}")
    return path


def matches_exclusion(name: str) -> bool:
    """Matches one leaf like .NET FileSystemName.MatchesSimpleExpression with ignoreCase."""
    for pattern in PACKAGE_EXCLUSIONS:
        expression = "".join(
            ".*" if character == "*" else "." if character == "?" else re.escape(character)
            for character in pattern)
        if re.fullmatch(expression, name, re.IGNORECASE | re.DOTALL):
            return True
    return False


def copy_content(source: Path, destination: Path) -> None:
    """Copies runtime content without the files and whole directories the game also excludes from uploads."""
    for path in sorted(source.rglob("*")):
        if path.is_symlink():
            raise RuntimeError(f"Package content cannot contain links: {path}")
        relative = path.relative_to(source)
        if not path.is_file() or any(matches_exclusion(part) for part in relative.parts):
            continue
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)


def resolve_game_build(game_build: Path | None, game_dir: Path | None, game_project: Path | None) -> Path | None:
    """Finds the folder that holds Outpostia.dll: given directly, inside an installed game, or in a source checkout."""
    if game_build:
        return game_build.resolve()
    installed = sorted(game_dir.glob("data_Outpostia_*")) if game_dir else []
    if installed:
        return installed[0].resolve()
    if game_project:
        return game_project.resolve() / ".godot/mono/temp/bin/Debug"
    return None


def build_package(package: Path, destination: Path, game_build: Path | None) -> dict:
    copy_content(package / "Content", destination)
    projects = list((package / "Source").glob("*.csproj"))
    if (package / "Source").exists() and len(projects) != 1:
        raise RuntimeError(f"Expected one source project for {package.name}")
    if projects:
        if game_build is None or not (game_build / "Outpostia.dll").is_file():
            raise RuntimeError("Code mods require Outpostia.dll: pass --game-dir, --game-project or --game-build")
        with tempfile.TemporaryDirectory(prefix="outpostia-mod-publish-") as temporary:
            subprocess.run([
                "dotnet", "publish", str(projects[0]), "-c", "Release", "-o", temporary,
                f"-p:OutpostiaBuildDir={game_build}",
            ], check=True)
            libraries = sorted(Path(temporary).glob("*.dll"))
            if not libraries:
                raise RuntimeError(f"No published DLLs for {package.name}")
            for library in libraries:
                if library.name.startswith(("Outpostia.", "GodotSharp", "Steamworks.NET")):
                    raise RuntimeError(f"Host assembly must not be packaged: {library.name}")
                target = destination / "lib" / library.name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(library, target)

    manifest = json.loads((destination / "mod.json").read_text(encoding="utf-8-sig"))
    if not isinstance(manifest.get("name"), str) or not manifest["name"]:
        raise RuntimeError(f"Missing mod identity: {package.name}")
    for relative in manifest.get("dllFiles") or []:
        library = (destination / "lib" / relative).resolve()
        if not library.is_relative_to((destination / "lib").resolve()) or not library.is_file():
            raise RuntimeError(f"Missing or invalid declared DLL: {package.name}/{relative}")
    return manifest


def package_mods(repository: Path, selections: list[str], output: Path, game_build: Path | None = None,
                 zip_packages: bool = False) -> None:
    packages = [package_path(repository, selected) for selected in selections]
    if not packages or len({package.name.casefold() for package in packages}) != len(packages):
        raise RuntimeError("Select at least one package with unique folder names")
    output = output.resolve()
    if output.exists():
        raise RuntimeError(f"Output must not exist; choose a new staging directory: {output}")
    if output.is_relative_to(repository.resolve() / "Mods"):
        raise RuntimeError("Package output must be outside Mods/")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".mod-packages-", dir=output.parent) as temporary:
        staging = Path(temporary) / "mods"
        staging.mkdir()
        manifests = [build_package(package, staging / package.name, game_build) for package in packages]
        identities = [manifest["name"] for manifest in manifests]
        if len(set(identities)) != len(identities):
            raise RuntimeError("Selected packages have duplicate mod identities")
        for manifest in manifests:
            missing = {dependency if isinstance(dependency, str) else dependency.get("name")
                       for dependency in manifest.get("dependencies") or []} - set(identities)
            if missing:
                raise RuntimeError(f"Missing dependencies for {manifest['name']}: {sorted(missing)}")
        if zip_packages:
            for package in packages:
                shutil.make_archive(str(staging / package.name), "zip", root_dir=staging / package.name)
        staging.rename(output)
    print(f"Packaged {', '.join(identities)} -> {output}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build complete runtime packages into a new staging directory.")
    parser.add_argument("packages", nargs="+")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--game-dir", type=Path, default=os.environ.get("OUTPOSTIA_GAME_DIR"),
                        help="Installed game folder; code mods build against the Outpostia.dll inside it.")
    parser.add_argument("--game-project", type=Path, default=os.environ.get("OUTPOSTIA_PROJECT_DIR"),
                        help="Game source checkout; code mods build against its debug build output.")
    parser.add_argument("--game-build", type=Path, help="Folder that holds Outpostia.dll; overrides both above.")
    parser.add_argument("--zip", action="store_true",
                        help="Also write <Package>.zip with mod.json at the archive root, ready for a local install.")
    args = parser.parse_args()
    game_build = resolve_game_build(args.game_build, args.game_dir, args.game_project)
    try:
        package_mods(REPOSITORY_ROOT, args.packages, args.output, game_build, zip_packages=args.zip)
        return 0
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exception:
        print(f"[FAILED] {exception}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
