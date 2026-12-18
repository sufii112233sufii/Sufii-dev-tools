# Contributing

Thanks for helping! Small fixes and new file-type categories are welcome.

1. Fork the repo and create a branch.
2. Make your change and add a test in `tests/`.
3. Run `PYTHONPATH=src python3 -m unittest discover -s tests` - all tests must pass.
4. Open a pull request describing what changed and why.

Keep tools dependency-free (standard library only) and safe by default:
dry-run before moving files, never delete user data.
