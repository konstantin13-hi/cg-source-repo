"""Unit tests for deployment retention policy."""

import contextlib
import io
import json
import subprocess
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from deployment import retention as r


APP = "clinic-v4"


def identifier(build):
    return f"sha256:{build:064x}"


def version(build):
    return {
        "build": build,
        "tag": f"cg-{APP}:{build}",
        "image_id": identifier(build),
        "verified_at": "2026-12-05T00:00:00+00:00",
    }


class RetentionTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.path = (
            Path(self.temp.name) / "stable-versions.json"
        )

        self.versions = [
            version(n) for n in range(5, 0, -1)
        ]

        self.images = {
            entry["tag"]: entry["image_id"]
            for entry in self.versions
        }

        self.output = io.StringIO()

        redirect = contextlib.redirect_stdout(self.output)
        redirect.__enter__()

        self.addCleanup(
            redirect.__exit__, None, None, None
        )

    def container(self, health="healthy", build=5):
        return json.dumps([{
            "Image": identifier(build),
            "State": {
                "Running": True,
                "Health": {"Status": health},
            },
        }])

    def run_cleanup(self, protected=None, dry_run=False):
        with (
            patch.object(
                r, "application_images",
                return_value=self.images,
            ),
            patch.object(
                r, "protected_container_images",
                return_value=set(protected or []),
            ),
            patch.object(
                r, "image_id",
                side_effect=self.images.__getitem__,
            ),
            patch.object(r, "docker") as docker,
        ):
            r.cleanup(
                self.path,
                APP,
                self.versions,
                dry_run,
            )

            return docker

    def test_001_empty_registry(self):
        self.assertEqual(
            r.load_state(self.path, APP), []
        )

    def test_002_save_and_load(self):
        r.save_state(self.path, APP, self.versions)

        self.assertEqual(
            r.load_state(self.path, APP),
            self.versions,
        )

    def test_003_corrupted_registry(self):
        self.path.write_text("{invalid json")

        with self.assertRaises(ValueError):
            r.load_state(self.path, APP)

    def test_004_application_isolation(self):
        r.save_state(self.path, APP, self.versions)

        with self.assertRaises(ValueError):
            r.load_state(self.path, "university-v4")

    def test_005_record_stable_version(self):
        with (
            patch.object(
                r, "image_id",
                return_value=identifier(5),
            ),
            patch.object(
                r, "docker",
                return_value=self.container(),
            ),
        ):
            r.record_version(
                self.path, APP, [], 5
            )

        saved = r.load_state(self.path, APP)

        self.assertEqual(len(saved), 1)
        self.assertEqual(saved[0]["build"], 5)
        self.assertEqual(
            saved[0]["image_id"], identifier(5)
        )

    def test_006_duplicate_registration(self):
        r.save_state(self.path, APP, self.versions)

        before = self.path.read_bytes()

        with (
            patch.object(
                r, "image_id",
                return_value=identifier(5),
            ),
            patch.object(
                r, "docker",
                return_value=self.container(),
            ),
        ):
            r.record_version(
                self.path, APP, self.versions, 5
            )

        self.assertEqual(
            self.path.read_bytes(), before
        )

    def test_007_reject_unhealthy(self):
        with (
            patch.object(
                r, "image_id",
                return_value=identifier(5),
            ),
            patch.object(
                r, "docker",
                return_value=self.container("unhealthy"),
            ),
        ):
            with self.assertRaises(RuntimeError):
                r.record_version(
                    self.path, APP, [], 5
                )

        self.assertFalse(self.path.exists())

    def test_008_reject_wrong_image(self):
        with (
            patch.object(
                r, "image_id",
                return_value=identifier(5),
            ),
            patch.object(
                r, "docker",
                return_value=self.container(build=4),
            ),
        ):
            with self.assertRaises(RuntimeError):
                r.record_version(
                    self.path, APP, [], 5
                )

        self.assertFalse(self.path.exists())

    def test_009_keep_three_stable(self):
        docker = self.run_cleanup()

        removed = {
            call.args[-1]
            for call in docker.call_args_list
        }

        self.assertEqual(removed, {
            f"cg-{APP}:1",
            f"cg-{APP}:2",
        })

        saved = r.load_state(self.path, APP)

        self.assertEqual(
            [entry["build"] for entry in saved],
            [5, 4, 3],
        )

    def test_010_protect_container_images(self):
        docker = self.run_cleanup(
            protected={identifier(1)}
        )

        docker.assert_called_once_with(
            "image", "rm", f"cg-{APP}:2"
        )

        saved = r.load_state(self.path, APP)

        self.assertEqual(
            [entry["build"] for entry in saved],
            [5, 4, 3, 1],
        )

    def test_011_protect_new_candidate(self):
        self.images[f"cg-{APP}:6"] = identifier(6)

        docker = self.run_cleanup()

        removed = {
            call.args[-1]
            for call in docker.call_args_list
        }

        self.assertNotIn(f"cg-{APP}:6", removed)

    def test_012_dry_run(self):
        r.save_state(self.path, APP, self.versions)

        before = self.path.read_bytes()

        docker = self.run_cleanup(dry_run=True)

        docker.assert_not_called()

        self.assertEqual(
            self.path.read_bytes(), before
        )

        self.assertIn(
            "WOULD REMOVE:",
            self.output.getvalue(),
        )

    def test_013_empty_cleanup_refused(self):
        with patch.object(r, "docker") as docker:
            with self.assertRaises(RuntimeError):
                r.cleanup(self.path, APP, [], False)

        docker.assert_not_called()

    def test_014_changed_stable_image(self):
        self.images[f"cg-{APP}:5"] = identifier(99)

        with (
            patch.object(
                r, "application_images",
                return_value=self.images,
            ),
            patch.object(r, "docker") as docker,
        ):
            with self.assertRaises(RuntimeError):
                r.cleanup(
                    self.path,
                    APP,
                    self.versions,
                    False,
                )

        docker.assert_not_called()

    def test_015_partial_cleanup_failure(self):
        r.save_state(self.path, APP, self.versions)

        with (
            patch.object(
                r, "application_images",
                return_value=self.images,
            ),
            patch.object(
                r, "protected_container_images",
                return_value=set(),
            ),
            patch.object(
                r, "image_id",
                side_effect=self.images.__getitem__,
            ),
            patch.object(
                r, "docker",
                side_effect=[
                    "",
                    subprocess.CalledProcessError(
                        1, ["docker", "image", "rm"]
                    ),
                ],
            ),
        ):
            with self.assertRaises(
                subprocess.CalledProcessError
            ):
                r.cleanup(
                    self.path,
                    APP,
                    self.versions,
                    False,
                )

        saved = r.load_state(self.path, APP)

        self.assertEqual(
            [entry["build"] for entry in saved],
            [5, 4, 3, 2],
        )


    def test_016_missing_retained_image(self):
        del self.images[f"cg-{APP}:4"]

        with (
            patch.object(
                r, "application_images",
                return_value=self.images,
            ),
            patch.object(r, "docker") as docker,
        ):
            with self.assertRaises(RuntimeError):
                r.cleanup(
                    self.path,
                    APP,
                    self.versions,
                    False,
                )

        docker.assert_not_called()

    def test_017_reconcile_stale_registry(self):
        r.save_state(self.path, APP, self.versions)

        del self.images[f"cg-{APP}:1"]

        docker = self.run_cleanup()

        docker.assert_called_once_with(
            "image", "rm", f"cg-{APP}:2"
        )

        saved = r.load_state(self.path, APP)

        self.assertEqual(
            [entry["build"] for entry in saved],
            [5, 4, 3],
        )

    def test_018_changed_historical_image(self):
        self.images[f"cg-{APP}:1"] = identifier(99)

        with (
            patch.object(
                r, "application_images",
                return_value=self.images,
            ),
            patch.object(r, "docker") as docker,
        ):
            with self.assertRaises(RuntimeError):
                r.cleanup(
                    self.path,
                    APP,
                    self.versions,
                    False,
                )

        docker.assert_not_called()


if __name__ == "__main__":
    unittest.main()
