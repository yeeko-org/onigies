---
name: snackbar
description: Global toast notification after async operations (success, error, warning). Trigger when showing user feedback after create, update, delete, copy, or any action that needs a confirmation message.
metadata:
  rules: 2026-09-05
  type: pattern-recipe
  reader: both
---

# snackbar

`useDashboardStore()` (`store/dash.js`) exposes `showSnackbar(message?, action?)`; with no message it shows «Cambios guardados».

`action = { label, handler }` turns the toast into an **offer**: an outlined button that closes the snackbar and runs `handler`, and a 12 s timeout instead of 4 s so it can be read and reached. Use it to propose the next step without taking it (cp capture offers «Marcar como completado» to the observable once its groups allow it); a confirmation needs no action.

`showError(message)` is the error variant: same toast, `error` color, no action. Use it for a failure the component detects itself without an API error to parse (e.g. a `{errors}` result whose message the helper did not already show).

## Recommended messages

| Action | Message |
|--------|---------|
| Create | `'<Resource> creado'` |
| Update | `'Cambios guardados'` |
| Delete | `'<Resource> eliminado'` |
| Copy to clipboard | `'URL copiada al portapapeles'` |

## Notes

- Success toasts go **inside `try`**, after the operation succeeds.
- API errors go through `notifyApiError` (`useApiError`) or the `error_msg` of `fail` (`utils/api.js`, used by the store actions), never a raw `showSnackbar` in a `catch`: they extract the API message consistently.
- The composables that own the operation (`useFlowActions`, `useApiError`) call `showSnackbar` themselves; don't repeat the toast in the component that uses them.
