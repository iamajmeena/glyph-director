"""Job updates that keep their human-readable form for existing callbacks."""
import json


_PREFIX = 'GMA_PROGRESS '


class Progress(str):
    def __new__(cls, message, *, label=None, completed=None, total=None, detail=''):
        value = super().__new__(cls, message)
        value.label = label or message
        value.completed = completed
        value.total = total
        value.detail = detail
        return value

    @property
    def fraction(self):
        if self.total is not None and self.total > 0 and self.completed is not None:
            return min(1.0, max(0.0, self.completed / self.total))
        return None

    def to_worker_line(self):
        return _PREFIX + json.dumps([str(self), self.label, self.completed, self.total, self.detail])


def worker_progress(line):
    if line.startswith(_PREFIX):
        try:
            message, label, completed, total, detail = json.loads(line[len(_PREFIX):])
            if not all(isinstance(part, str) for part in (message, label, detail)):
                return line
            if any(value is not None and type(value) is not int for value in (completed, total)):
                return line
            return Progress(message, label=label, completed=completed, total=total, detail=detail)
        except (ValueError, TypeError):
            pass
    return line
