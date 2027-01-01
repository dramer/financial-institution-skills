# Python

Log named fields, and add a filter as a second layer.

```python
import logging
import re

PATTERNS = [
    re.compile(r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)"),          # Social Security number
    re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]*[A-Za-z]{2,}"),    # email
]


class RedactFilter(logging.Filter):
    def filter(self, record):
        message = record.getMessage()
        for pattern in PATTERNS:
            message = pattern.sub("[REDACTED]", message)
        record.msg, record.args = message, None
        return True


handler = logging.StreamHandler()
handler.addFilter(RedactFilter())
logging.basicConfig(handlers=[handler], level=logging.INFO)

logging.getLogger(__name__).info("profile saved member_id=%s", member.id)
```

- Add the filter to every **handler**. A filter on a logger does not apply to records from its child loggers.
- This filter does not change exception text or values passed in `extra`. Redact those in the formatter, after it has built the final line.
- `logger.exception` writes the exception message, which may repeat user input.
- Give models a safe `__repr__`. Dataclasses print every field unless it is set with `field(repr=False)`. Pydantic has `SecretStr` and `Field(repr=False)`.
- With structlog, put a redacting processor before the renderer.
- In SQLAlchemy, `echo=True` logs parameter values unless `hide_parameters=True` is set.

## Test

```python
def test_logs_hold_no_personal_data(capsys):
    save_profile(make_up_member(ssn="900-00-0001", email="pat@example.com"))
    output = "".join(capsys.readouterr())
    assert "900-00-0001" not in output and "pat@example.com" not in output
```

Check the final output rather than `caplog`, which reads records through its own handler.
