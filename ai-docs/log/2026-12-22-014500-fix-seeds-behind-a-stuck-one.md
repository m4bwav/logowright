## [2026-12-22] fix | `render` gives up on the seeds behind a stuck one (0.2.3)

A render that ran out of time keeps running in ComfyUI, so the next seed stays "pending", and time in the queue is not counted against `--timeout`. 0.2.2 would have sat there until the 12 hour queue limit. `comfy_queue.py` now has `wait_each`, which knows that the jobs were queued in a row; `render` uses it.
