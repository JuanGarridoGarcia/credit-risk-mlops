"""Fixtures shared by every kind of test."""

# The local S3 of the tests of the files in S3 (T40): the fixture ``s3``.
pytest_plugins = ["tests.s3_support"]
