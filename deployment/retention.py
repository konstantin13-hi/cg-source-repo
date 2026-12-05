#!/usr/bin/env python3
"""Manage stable Docker image versions for the CG/CI/CD pipeline."""

import argparse
import fcntl
import json
import os
import re
import subprocess
import tempfile

from datetime import datetime, timezone
from pathlib import Path


KEEP_STABLE = 3

ALLOWED_APPS = {
    "clinic-v4",
    "university-v4",
}

DEFAULT_STATE_DIR = Path("/var/lib/jenkins/cg-state")

IMAGE_ID_PATTERN = re.compile(r"sha256:[0-9a-f]{64}")
BUILD_PATTERN = re.compile(r"[1-9][0-9]*")


def docker(*args):
    return subprocess.check_output(
        ["docker", *args],
        text=True,
    ).strip()


def image_id(reference):
    return docker(
        "image", "inspect",
        "--format", "{{.Id}}",
        reference,
    )


def load_state(path, app):
    if not path.exists():
        return []

    data = json.loads(path.read_text())

    if not isinstance(data, dict):
        raise ValueError("Invalid registry format")

    if data.get("schema_version") != 1:
        raise ValueError("Unsupported registry schema")

    if data.get("application") != app:
        raise ValueError("Application mismatch")

    versions = data.get("stable_versions")

    if not isinstance(versions, list):
        raise ValueError("Invalid stable version list")

    seen = set()

    for entry in versions:
        build = entry["build"]

        if type(build) is not int or build < 1:
            raise ValueError("Invalid build number")

        if build in seen:
            raise ValueError("Duplicate build number")

        seen.add(build)

        if entry["tag"] != f"cg-{app}:{build}":
            raise ValueError("Invalid image tag")

        if not IMAGE_ID_PATTERN.fullmatch(entry["image_id"]):
            raise ValueError("Invalid image ID")

        datetime.fromisoformat(entry["verified_at"])

    return sorted(
        versions,
        key=lambda item: item["build"],
        reverse=True,
    )


def save_state(path, app, versions):
    data = {
        "schema_version": 1,
        "application": app,
        "stable_versions": versions,
    }

    fd, temporary = tempfile.mkstemp(
        prefix=".stable-",
        dir=path.parent,
    )

    try:
        with os.fdopen(fd, "w") as stream:
            json.dump(data, stream, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())

        os.replace(temporary, path)

    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def record_version(path, app, versions, build):
    tag = f"cg-{app}:{build}"
    identifier = image_id(tag)

    if not IMAGE_ID_PATTERN.fullmatch(identifier):
        raise ValueError("Invalid Docker image ID")

    container = json.loads(
        docker("container", "inspect", f"cg-{app}")
    )[0]

    state = container["State"]

    if not state["Running"]:
        raise RuntimeError("Application is not running")

    if state.get("Health", {}).get("Status") != "healthy":
        raise RuntimeError("Application is not healthy")

    if container["Image"] != identifier:
        raise RuntimeError("Active image does not match candidate")

    for entry in versions:
        if entry["build"] == build:
            if entry["image_id"] != identifier:
                raise RuntimeError("Stable build identity changed")

            print(f"ALREADY RECORDED: {tag}")
            return

    versions.append({
        "build": build,
        "tag": tag,
        "image_id": identifier,
        "verified_at": datetime.now(timezone.utc).isoformat(),
    })

    versions.sort(
        key=lambda item: item["build"],
        reverse=True,
    )

    save_state(path, app, versions)

    print(f"STABLE VERSION RECORDED: {tag}")
    print(f"Image ID: {identifier}")


def protected_container_images():
    identifiers = docker("container", "ls", "-aq").splitlines()

    if not identifiers:
        return set()

    containers = json.loads(
        docker("container", "inspect", *identifiers)
    )

    return {container["Image"] for container in containers}


def application_images(app):
    repository = f"cg-{app}"

    output = docker(
        "image", "ls",
        "--no-trunc",
        "--format", "{{json .}}",
        repository,
    )

    images = {}

    for line in output.splitlines():
        entry = json.loads(line)

        if entry["Repository"] != repository:
            continue

        tag = entry["Tag"]

        if not BUILD_PATTERN.fullmatch(tag):
            continue

        images[f"{repository}:{tag}"] = entry["ID"]

    return images


def cleanup(path, app, versions, dry_run):
    if not versions:
        raise RuntimeError(
            "No stable versions registered; cleanup refused"
        )

    images = application_images(app)

    retained = versions[:KEEP_STABLE]

    protected_ids = {
        entry["image_id"] for entry in retained
    }

    for entry in retained:
        if images.get(entry["tag"]) != entry["image_id"]:
            raise RuntimeError(
                f"Stable image missing or changed: {entry['tag']}"
            )

    stale_tags = set()

    for entry in versions[KEEP_STABLE:]:
        actual = images.get(entry["tag"])

        if actual is None:
            stale_tags.add(entry["tag"])
        elif actual != entry["image_id"]:
            raise RuntimeError(
                f"Historical image identity changed: {entry['tag']}"
            )

    if stale_tags:
        for tag in sorted(stale_tags):
            print(f"STALE REGISTRY ENTRY: {tag}")

        versions = [
            entry for entry in versions
            if entry["tag"] not in stale_tags
        ]

        if not dry_run:
            save_state(path, app, versions)

    protected_ids.update(protected_container_images())

    newest_stable = retained[0]["build"]

    removed = set()

    for tag, identifier in sorted(images.items()):
        build = int(tag.rsplit(":", 1)[1])

        if identifier in protected_ids:
            print(f"KEEP: {tag} (protected image)")
            continue

        if build > newest_stable:
            print(f"KEEP: {tag} (newer candidate)")
            continue

        if dry_run:
            print(f"WOULD REMOVE: {tag}")
            continue

        if image_id(tag) != identifier:
            raise RuntimeError(f"Image identity changed: {tag}")

        if identifier in protected_container_images():
            print(f"KEEP: {tag} (container reference)")
            continue

        docker("image", "rm", tag)

        removed.add(tag)

        remaining = [
            entry for entry in versions
            if entry["tag"] not in removed
        ]

        save_state(path, app, remaining)

        print(f"REMOVED: {tag}")

    print("CLEANUP COMPLETED")


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--app",
        required=True,
        choices=sorted(ALLOWED_APPS),
    )

    parser.add_argument(
        "--state-dir",
        type=Path,
        default=DEFAULT_STATE_DIR,
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True,
    )

    record = commands.add_parser("record")
    record.add_argument("--build", required=True, type=int)

    commands.add_parser("status")

    clean = commands.add_parser("cleanup")
    clean.add_argument("--dry-run", action="store_true")

    args = parser.parse_args()

    os.umask(0o077)

    directory = args.state_dir / args.app
    directory.mkdir(parents=True, exist_ok=True)

    path = directory / "stable-versions.json"
    lock_path = directory / "retention.lock"

    with lock_path.open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)

        versions = load_state(path, args.app)

        if args.command == "record":
            if args.build < 1:
                raise ValueError("Build number must be positive")

            record_version(
                path, args.app, versions, args.build
            )

        elif args.command == "status":
            print(json.dumps(versions, indent=2))

        elif args.command == "cleanup":
            cleanup(
                path, args.app, versions, args.dry_run
            )


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        raise SystemExit(f"RETENTION ERROR: {error}")
