"""PGSQL sync: pull sys_diss + sys_conversation from mindsearch (read-only).

Implemented in P1.
"""

SYNC_QUERY = """
SELECT
    c.conversation_id,
    c.ask_content,
    c.answer_content,
    c.rewritten_chat,
    c.request_id,
    c.trace_id,
    d.diss_reason,
    d.diss_time
FROM sys_diss d
JOIN sys_conversation c ON c.conversation_id = d.conversation_id
WHERE d.is_del = 0
  AND d.diss_time >= :since
ORDER BY d.diss_time DESC
"""
