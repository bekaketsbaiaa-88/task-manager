import json
from pathlib import Path

from models import task_from_dict


class TaskStorage:
    """დავალებებს JSON ფაილში ინახავს და იქიდან ტვირთავს."""

    def __init__(self, path=None):
        if path is None:
            path = Path(__file__).resolve().parent / "tasks.json"
        self.path = Path(path)

    def save(self, tasks):
        """ჯერ დროებით ფაილში წერს, რომ შენახვისას გათიშვამ მონაცემები არ დააზიანოს."""
        data = [task.to_dict() for task in tasks]
        temporary_file = self.path.with_suffix(".tmp")

        with open(temporary_file, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)

        temporary_file.replace(self.path)

    def load(self):
        """ტვირთავს დავალებებს. დაზიანებულ ჩანაწერებს გამოტოვებს და შეტყობინებას ბეჭდავს."""
        try:
            with open(self.path, encoding="utf-8") as file:
                data = json.load(file)
        except FileNotFoundError:
            return []

        if not isinstance(data, list):
            raise ValueError("tasks.json-ში დავალებების სია უნდა იყოს")

        tasks = []
        for number, item in enumerate(data, start=1):
            try:
                tasks.append(task_from_dict(item))
            except (KeyError, TypeError, ValueError, AttributeError) as error:
                print(f"⚠ ჩანაწერი #{number} გამოტოვებულია: {error}")
        return tasks
