"""Channel adapters (Telegram, WhatsApp, Web Chat, ...).

A channel adapter is a thin layer that:

1. Receives an inbound webhook from a third-party platform.
2. Normalises the message into the internal ``InboundMessage`` type.
3. Sends replies back through the platform's outbound API.

All channels share the same interface; new channels (Slack, Discord, ...)
are added by implementing a single class.
"""
