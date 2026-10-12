import json
import os
import re
import tempfile
import unittest
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import package


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.repository = self.root / "repository"
        self.content = self.repository / "Mods/Official/Test/Content"
        self.content.mkdir(parents=True)
        self.manifest = {"name": "Mod_Test", "dllFiles": [], "dependencies": []}
        self.write_manifest()
        self.output = self.root / "packages"

    def write_manifest(self):
        (self.content / "mod.json").write_text(json.dumps(self.manifest), encoding="utf-8")

    def build(self, selections=None):
        package.package_mods(self.repository, selections or ["Mods/Official/Test"], self.output)

    def test_only_selected_runtime_content_is_packaged(self):
        (self.content / "texture.png").write_bytes(b"texture")
        (self.content / "README.md").write_text("Documentation")
        (self.content / "texture.png.import").write_text("Generated")
        sibling = self.repository / "Mods/Examples/Unused/Content"
        sibling.mkdir(parents=True)
        (sibling / "mod.json").write_text('{"name":"Unused"}')
        self.build()
        self.assertEqual({p.relative_to(self.output).as_posix() for p in self.output.rglob("*") if p.is_file()},
                         {"Test/mod.json", "Test/texture.png", "Test/README.md"})
        self.assertTrue((self.content / "README.md").is_file())

    def test_missing_dependency_does_not_publish_partial_output(self):
        self.manifest["dependencies"] = ["Mod_Missing"]
        self.write_manifest()
        with self.assertRaisesRegex(RuntimeError, "Missing dependencies"):
            self.build()
        self.assertFalse(self.output.exists())

    def test_missing_dll_is_rejected(self):
        self.manifest["dllFiles"] = ["Missing.dll"]
        self.write_manifest()
        with self.assertRaisesRegex(RuntimeError, "declared DLL"):
            self.build()
        self.assertFalse(self.output.exists())

    def test_game_exclusions_apply_case_insensitively_to_files_and_whole_directories(self):
        (self.content / "Source.CS").write_text("source")
        (self.content / "debug.PDB").write_bytes(b"symbols")
        (self.content / "Notes.Md").write_text("kept: Markdown files are content")
        (self.content / "cache.uid").mkdir()
        (self.content / "cache.uid/data.txt").write_text("inside an excluded directory")
        (self.content / ".hidden").mkdir()
        (self.content / ".hidden/data.txt").write_text("hidden")
        (self.content / "Plugin.deps.json").write_text("{}")
        (self.content / "ReadMe.MD").write_text("readme")
        self.build()
        self.assertEqual({p.relative_to(self.output).as_posix() for p in self.output.rglob("*") if p.is_file()},
                         {"Test/mod.json", "Test/Notes.Md", "Test/ReadMe.MD"})

    def test_dependency_objects_count_by_name(self):
        sibling = self.repository / "Mods/Official/Library/Content"
        sibling.mkdir(parents=True)
        (sibling / "mod.json").write_text(json.dumps({"name": "Mod_Library"}))
        self.manifest["dependencies"] = [{"name": "Mod_Library", "minVersion": "1.0"}]
        self.write_manifest()
        self.build(["Mods/Official/Test", "Mods/Official/Library"])
        self.assertTrue((self.output / "Test/mod.json").is_file())

    def test_exclusions_match_the_game_configuration(self):
        game_project = os.environ.get("OUTPOSTIA_PROJECT_DIR")
        if not game_project:
            self.skipTest("Set OUTPOSTIA_PROJECT_DIR to compare with the game's generated config reference")
        reference = Path(game_project) / "Data/Config/Config_reference.generated.json"
        match = re.search(
            r'"PublishingDevelopmentFileExclusions":\s*(\[[^\]]*\])', reference.read_text("utf-8"))
        self.assertIsNotNone(match)
        self.assertEqual(list(package.PACKAGE_EXCLUSIONS), json.loads(match.group(1)))

    def test_existing_output_is_preserved(self):
        self.output.mkdir()
        sentinel = self.output / "keep.txt"
        sentinel.write_text("keep")
        with self.assertRaisesRegex(RuntimeError, "Output must not exist"):
            self.build()
        self.assertEqual(sentinel.read_text(), "keep")

    def test_package_cannot_escape_mods_root(self):
        with self.assertRaisesRegex(RuntimeError, "beneath Mods"):
            self.build(["Mods/../../elsewhere"])

    def test_duplicate_identities_are_rejected(self):
        sibling = self.repository / "Mods/Official/Other/Content"
        sibling.mkdir(parents=True)
        (sibling / "mod.json").write_text(json.dumps(self.manifest))
        with self.assertRaisesRegex(RuntimeError, "duplicate mod identities"):
            self.build(["Mods/Official/Test", "Mods/Official/Other"])
        self.assertFalse(self.output.exists())

    def test_zip_holds_the_package_with_the_manifest_at_the_archive_root(self):
        (self.content / "Localizations/en").mkdir(parents=True)
        (self.content / "Localizations/en/mod.csv").write_text("Mod_Test,Test")
        (self.content / "README.md").write_text("Documentation")
        package.package_mods(self.repository, ["Mods/Official/Test"], self.output, zip_packages=True)
        with zipfile.ZipFile(self.output / "Test.zip") as archive:
            self.assertEqual({name for name in archive.namelist() if not name.endswith("/")},
                             {"mod.json", "Localizations/en/mod.csv", "README.md"})
        self.assertTrue((self.output / "Test/mod.json").is_file())

    def test_third_party_notices_stay_in_the_package(self):
        (self.content / "THIRD-PARTY-NOTICES.md").write_text("Notices")
        self.build()
        self.assertTrue((self.output / "Test/THIRD-PARTY-NOTICES.md").is_file())

    def test_code_mod_without_a_game_build_is_rejected(self):
        source = self.repository / "Mods/Official/Test/Source"
        source.mkdir()
        (source / "Test.csproj").write_text("<Project />")
        with self.assertRaisesRegex(RuntimeError, "Code mods require Outpostia.dll"):
            self.build()
        self.assertFalse(self.output.exists())

    def test_game_build_comes_from_the_given_folder_then_the_installed_game_then_the_checkout(self):
        install = self.root / "install"
        data = install / "data_Outpostia_windows_x86_64"
        data.mkdir(parents=True)
        bare_install = self.root / "bare-install"
        bare_install.mkdir()
        checkout = self.root / "checkout"
        explicit = self.root / "explicit"
        checkout_build = checkout.resolve() / ".godot/mono/temp/bin/Debug"
        self.assertEqual(package.resolve_game_build(explicit, install, checkout), explicit.resolve())
        self.assertEqual(package.resolve_game_build(None, install, checkout), data.resolve())
        self.assertEqual(package.resolve_game_build(None, bare_install, checkout), checkout_build)
        self.assertEqual(package.resolve_game_build(None, None, checkout), checkout_build)
        self.assertIsNone(package.resolve_game_build(None, bare_install, None))
        self.assertIsNone(package.resolve_game_build(None, None, None))

    def test_relative_game_folders_resolve_to_absolute_paths(self):
        data = self.root / "install/data_Outpostia_windows_x86_64"
        data.mkdir(parents=True)
        (self.root / "explicit").mkdir()
        previous = Path.cwd()
        self.addCleanup(os.chdir, previous)
        os.chdir(self.root)
        explicit = package.resolve_game_build(Path("explicit"), None, None)
        installed = package.resolve_game_build(None, Path("install"), None)
        checkout = package.resolve_game_build(None, None, Path("checkout"))
        for resolved in (explicit, installed, checkout):
            self.assertTrue(resolved.is_absolute())
        self.assertEqual(explicit, (self.root / "explicit").resolve())
        self.assertEqual(installed, data.resolve())
        self.assertEqual(checkout, self.root.resolve() / "checkout/.godot/mono/temp/bin/Debug")


class RepositoryTests(unittest.TestCase):
    def test_starter_template_keeps_its_reserved_name_and_text_keys(self):
        template = package.REPOSITORY_ROOT / "Mods/Examples/StarterTemplate/Content"
        manifest = json.loads((template / "mod.json").read_text("utf-8"))
        text_keys = {line.split(",", 1)[0]
                     for line in (template / "Localizations/en/mod.csv").read_text("utf-8").splitlines() if line}
        self.assertEqual(manifest["name"], "Mod_StarterTemplate")
        self.assertEqual(text_keys, {manifest["name"], manifest["description"]})
        self.assertEqual(manifest["propertyPatches"], [])

    def test_committed_starter_template_zip_matches_the_template(self):
        template = package.REPOSITORY_ROOT / "Mods/Examples/StarterTemplate/Content"
        expected = {path.relative_to(template).as_posix(): path.read_bytes()
                    for path in template.rglob("*") if path.is_file()}
        with zipfile.ZipFile(package.REPOSITORY_ROOT / "StarterTemplate.zip") as archive:
            packed = {name: archive.read(name) for name in archive.namelist() if not name.endswith("/")}
        self.assertEqual(packed, expected)

    def test_harmony_package_carries_the_notices_of_the_libraries_it_redistributes(self):
        notices = (package.REPOSITORY_ROOT / "Mods/Official/0Harmony/Content/THIRD-PARTY-NOTICES.md").read_text("utf-8")
        for library in (package.REPOSITORY_ROOT / "Mods/Official/0Harmony/Content/lib").glob("*.dll"):
            stem = library.stem
            listed = "Harmony" if stem == "0Harmony" else "Mono.Cecil" if stem.startswith("Mono.Cecil") else stem
            self.assertIn(listed, notices, library.name)


class FixtureTests(unittest.TestCase):
    def test_publish_fixture_matches_the_game_live_test_copy_byte_for_byte(self):
        game_project = os.environ.get("OUTPOSTIA_PROJECT_DIR")
        if not game_project:
            self.skipTest("Set OUTPOSTIA_PROJECT_DIR to compare with the game's committed publish fixture copy")
        source = package.REPOSITORY_ROOT / "Mods/Fixtures/SteamWorkshopPublishFixture/Content"
        copy = Path(game_project) / "Tests/Integration/Fixtures/Mods/SteamWorkshopPublishFixture"

        def files(root):
            return {path.relative_to(root).as_posix(): path.read_bytes()
                    for path in sorted(root.rglob("*")) if path.is_file()}

        expected = files(source)
        actual = files(copy)
        self.assertTrue(expected)
        self.assertEqual(sorted(expected), sorted(actual))
        for relative_path, content in expected.items():
            self.assertEqual(content, actual[relative_path], relative_path)


if __name__ == "__main__":
    unittest.main()
