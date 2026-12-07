"""Offline integrity gate for the Phase 16.5 automation-only branch."""
import subprocess
import sys

BASE = "f6cb26a4d2b2d6e8b5080f8e8bee178f4f5cf339"
FRONTEND = "88a33b9f1c40a88412b9935c7885cc9479f4a87d"
ALLOWED = {"development/PHASE-16.5.md", "development/check_integrity.py"}

def git(*args):
    return subprocess.check_output(["git", *args], stderr=subprocess.STDOUT)

def main():
    if git("rev-parse", "HEAD:index.html").decode().strip() != FRONTEND:
        raise ValueError("Frontend differs from accepted blob")
    if git("status", "--porcelain", "-z", "--untracked-files=all"):
        raise ValueError("Working tree is not clean")
    paths = set(git("diff", "--no-renames", "--name-only", "-z", BASE, "HEAD").decode().split("\0")) - {""}
    if not paths <= ALLOWED:
        raise ValueError("Unexpected changed paths: " + repr(sorted(paths - ALLOWED)))
    print("PASS: accepted frontend and automation-only path boundary")

if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        print("FAIL:", exc, file=sys.stderr)
        sys.exit(1)
