"""Hermes registrations stay fast, offline and profile-neutral."""
from pathlib import Path
import json

from hermes_sdk import HookContext, Plugin, tool
from hermes_sdk.hooks import ToolFinished

from .hyperrizz_plugin import hermes_adapter as _sdk
from .hyperrizz_plugin.service import dispatch, bind_tool_result


def schema(name, description, ops, extra):
    return {"name": name, "description": description, "parameters": {
        "type": "object", "properties": {"op": {"type": "string", "enum": ops},
        "project": {"type": "string"}, **extra}, "required": ["op"], "additionalProperties": False}}


SCHEMAS = [
    schema("hyperrizz_project", "Create and edit film source. Read before writing; writes require the file SHA. Creation starts a live-preview build.",
           ["list", "create", "status", "files", "read", "write", "restore", "reconcile"], {
               "title": {"type": "string"}, "template": {"type": "string", "enum": ["starter", "broadcast"]},
               "path": {"type": "string"}, "content": {"type": "string"}, "expected_sha": {"type": "string"},
               "revision": {"type": "integer"}}),
    schema("hyperrizz_review", "Bind a project to this chat's pane, read frame notes, resolve feedback, or open/checkpoint/close the full editor.",
           ["open", "notes", "note", "resolve", "editor", "checkpoint", "close_editor"], {
               "session_id": {"type": "string"}, "frame": {"type": "integer"}, "revision": {"type": "integer"},
               "text": {"type": "string"}, "note_id": {"type": "string"}}),
    schema("hyperrizz_produce", "Start build/check/render jobs; inspect progress or cancel. Render verifies candidates, including a non-blank opening frame, before publishing. Build after source edits.",
           ["build", "check", "render", "job", "cancel"], {"job": {"type": "string"}}),
]


plugin = Plugin()
_sdk.activate(plugin)
plugin.skill("production", "SKILL.md")


@plugin.on(tool.finished)
def on_tool_finished(ctx: HookContext, event: ToolFinished) -> None:
    with _sdk.bind(ctx.services):
        payload = _sdk.event_payload(event)
        bind_tool_result(**payload)


def _handler(name):
    def handler(args=None, **kwargs):
        # Serialization is enforced on every success and failure path.
        return json.dumps(dispatch(name, args or {}), ensure_ascii=False)
    return handler


for _spec in SCHEMAS:
    _sdk.add_tool(
        plugin,
        name=_spec["name"],
        toolset="hyperrizz",
        schema=_spec,
        handler=_handler(_spec["name"]),
        description=_spec["description"],
        emoji="🎬",
    )
