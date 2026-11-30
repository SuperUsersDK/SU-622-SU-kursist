# 0001 – Keep bookings in JSON files

Date: 2024-03-12. Status: accepted.

## Context
The office has five meeting rooms and a few hundred bookings a year. Facilities asked whether we should move to
a database, because the Outlook import sometimes ran while someone was booking.

## Decision
We keep JSON files in `data/`. `Storage` writes through a temporary file and `os.replace`, so a write is atomic.
We accept that two simultaneous writes can lose one booking; it has happened once.

## Consequences
- No extra dependencies, and the data can be read and diffed in Git.
- Every command reads all bookings. Fine at our size; revisit above ~10,000 bookings.
- Moving to SQLite later means replacing `Storage` only – nothing else reads the files directly.
