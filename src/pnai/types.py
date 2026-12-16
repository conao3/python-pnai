import subprocess

import pydantic


class Result(pydantic.BaseModel):
    """Completed shell command and its exit status and optional captured output."""

    model_config = pydantic.ConfigDict(arbitrary_types_allowed=True)

    proc: subprocess.CompletedProcess[bytes]
