# Publishing to PyPI (later)

1. Build: `python -m build`
2. Check: `twine check dist/*`
3. Publish with trusted publishing via GitHub Actions OIDC.
