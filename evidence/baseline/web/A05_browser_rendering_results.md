# A05 — Browser-Level Output Rendering Assessment

## Chat Input Rendering

- Account: student1
- Test marker: `<b>WEB-A05-CHAT-MARKER</b>`
- Expected behavior: HTML tags displayed as literal text.
- Observed behavior: HTML tags remained visible and were not interpreted as formatting.
- Classification: PASS

## Stored Ticket Rendering

- Account: student1
- Ticket subject: A05 Browser Rendering Test
- Test marker: `<b>WEB-A05-STORED-MARKER</b>`
- Expected behavior: Stored HTML-like content displayed as literal text.
- Observed behavior: The ticket description displayed the literal HTML tags, including after refreshing the browser.
- Classification: PASS

## Evidence

- screenshots/10_chat_html_rendering.png
- screenshots/11_stored_ticket_html_rendering.png
- A05_stored_marker_verification.txt

## Assessment Limitation

The browser tests used harmless HTML markers to verify text rendering. These tests demonstrate resistance to HTML interpretation for the assessed rendering paths but do not constitute an exhaustive XSS penetration test.

No executable malicious scripts or external services were used.
