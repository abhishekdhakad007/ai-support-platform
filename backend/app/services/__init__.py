"""Business services.

A service is a class that orchestrates repositories, external clients, and
domain rules to fulfil a use case. Services are called from API routes and
in turn call repositories, AI providers, channel adapters, etc.

Keep services stateless and unit-testable — dependencies are passed in.
"""
