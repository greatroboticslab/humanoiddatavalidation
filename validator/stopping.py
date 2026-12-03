"""Stopping a validation that is already running (the Stop button on the Jobs tab).

A running job cannot be killed from outside, so the long steps call check() between pieces of work (each Whisper
segment, each subtask's LLM call, each pipeline stage) and stop there. Nothing half-done is saved."""


class Stopped(Exception):
    """The user stopped this job."""


def check(should_stop):
    if should_stop and should_stop():
        raise Stopped("stopped by the user")
