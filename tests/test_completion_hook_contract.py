"""Injection call sites must stay in step with the hook signatures.

The generated complete hook passes ``served_model``; the hook used to drop it
silently as a TypeError inside ``_safe_hook`` and every turn fell back to plain
text. Guard the contract directly instead of mocking the hook away.
"""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest

from hermes_fry_cards.patch import on_message_completed_wait


@pytest.mark.asyncio
async def test_completion_hook_forwards_served_model() -> None:
    ctrl = AsyncMock()
    ctrl.on_completed_wait.return_value = True

    with patch("hermes_fry_cards.patch.get_controller", return_value=ctrl):
        sent = await on_message_completed_wait(
            message_id="message",
            answer="answer",
            model="alias-model",
            served_model="routed-model",
        )

    assert sent is True
    assert ctrl.on_completed_wait.await_args.kwargs["served_model"] == "routed-model"
    assert ctrl.on_completed_wait.await_args.kwargs["model"] == "alias-model"
