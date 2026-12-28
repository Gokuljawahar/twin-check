# Notes

Working notes, in order. Built during the virtax holiday hackathon.

- 28 Dec 2026: `kill -STOP 1` reports success inside a machine but does nothing: Linux ignores SIGSTOP sent to
  process 1 from its own PID namespace. The app is therefore started by a one-line shell, so it is not process 1.
- 28 Dec 2026: `vx machine stop` returns before the machine has stopped. Removing it is retried until it works.
- 28 Dec 2026: the bisect was tuned on Redis and Python `random` only.
