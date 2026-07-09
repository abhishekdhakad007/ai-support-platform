"""Authentication & authorization.

Future modules:

* ``jwt.py``         — access / refresh token issuing & validation.
* ``api_keys.py``    — tenant-scoped API keys for channel webhooks.
* ``passwords.py``   — hashing + verification (argon2id).
* ``dependencies.py`` — FastAPI dependencies: ``current_user``, ``require_tenant``.

No authentication is implemented in Sprint 1; this package exists so future
sprints can add it without restructuring.
"""
