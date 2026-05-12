---
phase: 01-web-ui-interface
plan_id: 09
title: Fix PromptBox Input Blocking
status: complete
gap_closure: true
source_uat_test: 5
severity: blocker
created: 2026-05-10T19:49:08Z
completed: 2026-05-10T19:49:29Z
---

## Problem

PromptBox disabled when backend offline (page.tsx:80). User cannot type without WebSocket connection.

## Root Cause

```typescript
<PromptBox
  onSubmit={handleSubmit}
  disabled={connectionStatus !== 'connected'}  // Line 80
/>
```

Logic blocks input when `connectionStatus` is not 'connected'. Should allow typing regardless of connection status.

## Solution

Remove `disabled` prop from PromptBox. Allow user to type and submit messages even when backend offline. WebSocket hook will queue messages and send when connection restored.

## Tasks

1. Remove `disabled` prop from PromptBox in page.tsx:80
2. Verify textarea accepts input when backend offline
3. Test message submission queues correctly (check useJarvisSocket behavior)

## Affected Files

- `frontend/app/page.tsx` (line 80)

## Verification

Re-run UAT tests 5, 6, 7:
- Test 5: Can type in prompt box without backend
- Test 6: Messages display in chat area
- Test 7: WebSocket echo works when backend running

## Dependencies

None

## Estimated Time

5 minutes
