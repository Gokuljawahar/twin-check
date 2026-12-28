# Notes

Working notes, in order. Built during the virtax holiday hackathon.

- 28 Dec 2026: `kill -STOP 1` reports success inside a machine but does nothing: Linux ignores SIGSTOP sent to
  process 1 from its own PID namespace. The app is therefore started by a one-line shell, so it is not process 1.
- 28 Dec 2026: `vx machine stop` returns before the machine has stopped. Removing it is retried until it works.
- 28 Dec 2026: the bisect was tuned on Redis and Python `random` only.

## Blind test, declared before the first run

The scan and the bisect are frozen here. `cat twincheck/scan.py twincheck/bisect.py | sha256sum` starts with `64faab553ee13235`.
If they change later, the first results stay and any rerun is labelled not blind.

1. **HAProxy** 3.2, `uuid()`. From its configuration manual only.
2. **CouchDB** 3.5.4, `GET /_uuids`, published image, unmodified. From its user documentation only.

Neither app has been run with this tool, and neither's source has been read for it. The code was written with an AI
assistant, whose general knowledge may include either app. nginx and Postgres were ruled out because some of their
source had been read.

An app that never repeats counts as "nothing to bisect", which is not a success for the bisect. If only the app
description has a mistake, such as a wrong command, it may be corrected, and the correction is recorded here.
