---
name: send-mail
description: "Sending emails from the API: templates, sender profiles and the send records. Use when sending an email, adding an email template, or debugging an email that never arrived."
metadata:
  rules: 2026-09-05
  type: domain
  reader: both
---

# send-mail

The `email_send` app sends through Django's SMTP backend with no extra packages — **only where `EMAIL_SEND_REAL` is on**, which defaults to production (`not DEBUG`). Locally every email goes to the console: the local database is a production restore, so a status change would otherwise write to real IES addresses. Set `EMAIL_SEND_REAL=1` only when sending itself is what is being tested; the `EmailRecord` is marked `sent` either way, and the `test_smtp` command always sends for real. Code: `email_send/service.py` (the functions and their signatures), `email_send/models.py` (`EmailProfile`, `TemplateBase`, `EmailRecord`). Tests: `email_send/tests.py`.

## Which function

- **`send_named_template_email(template_name, …)`** — what the API's own flows use (invitations, password recovery): it looks the `TemplateBase` up by name and sends it. **If the row is missing it logs a warning and returns `None` — the email silently never leaves.** Callers wrap it so a failed send never breaks the request.
- `send_template_email(template, …)` — the same, with a `TemplateBase` instance in hand.
- `send_simple_email(…)` — subject and HTML body built by the caller, no `TemplateBase` row. The flow notifications go this way: they render `email/flow_notification.html` themselves.

Every send attempt writes an `EmailRecord` (`status` `sent` / `failed` / `pending`, the exception in `errors`): it is the first place to look when an email did not arrive.

## Adding a template

A template is two pieces: the HTML file under `email_send/templates/email/` and a `TemplateBase` row whose `name` is the path relative to the templates dir (`email/<file>.html`) and whose `subject` accepts `{{ variable }}`. The row travels in a **data migration** with `get_or_create`, so it exists in every environment and a re-run touches nothing — `0002_data_invitation_templates.py` is the instance to copy. Creating the row only from the admin or a shell leaves the other environments sending nothing.

`email/password_recovery.html` has no data migration: its row exists only where it was created by hand, so a fresh environment needs it before recovery emails work.

## Sender profile

`EmailProfile` holds the SMTP configuration; the default one (Microsoft 365, `onigies@unam.mx`) also comes from a data migration (`0003_data_email_profile.py`). The row never holds the secret: `password_env_var` stores only the **name** of the environment variable, and each environment defines that variable in its own `.env`. Without an active default profile every send fails with "No email profile available". A template without its own profile uses the default.

| Symptom | Likely cause |
|---|---|
| No email and no `EmailRecord` | `send_named_template_email` found no `TemplateBase` with that name (see the warning in the log) |
| "No email profile" error | No active default `EmailProfile` in the DB |
| `SMTPAuthenticationError` | The env var named by `password_env_var` is missing or wrong in this environment's `.env` |
| Outlook 535 5.7.139 | The account requires Modern Auth / an app password |
