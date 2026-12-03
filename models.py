from datetime import date

PRIORITIES = ["დაბალი", "საშუალო", "მაღალი"]
STATUSES = ["ახალი", "მიმდინარე", "დასრულებული"]


class Task:
    """ინახავს დავალების მონაცემებს და ამოწმებს მათ სისწორეს."""

    def __init__(self, title, description, deadline, priority, project="ზოგადი", status="ახალი"):
        self.title = title
        self.description = description
        self.deadline = deadline
        self.priority = priority
        self.project = project
        self.status = status

    @property
    def title(self):
        return self._title

    @title.setter
    def title(self, value):
        if not value.strip():
            raise ValueError("სათაური ცარიელი ვერ იქნება")
        self._title = value.strip()

    @property
    def deadline(self):
        return self._deadline

    @deadline.setter
    def deadline(self, value):
        try:
            date.fromisoformat(value)
        except ValueError:
            raise ValueError("თარიღი უნდა იყოს ფორმატით YYYY-MM-DD")
        self._deadline = value

    @property
    def priority(self):
        return self._priority

    @priority.setter
    def priority(self, value):
        if value not in PRIORITIES:
            raise ValueError("პრიორიტეტი უნდა იყოს: " + " / ".join(PRIORITIES))
        self._priority = value

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        if value not in STATUSES:
            raise ValueError("სტატუსი უნდა იყოს: " + " / ".join(STATUSES))
        self._status = value

    def days_left(self):
        """აბრუნებს, რამდენი დღე რჩება დედლაინამდე (უარყოფითი — თუ ვადა გავიდა)."""
        return (date.fromisoformat(self.deadline) - date.today()).days

    def is_overdue(self):
        """ვადაგადაცილებულია, თუ დედლაინი გავიდა და დავალება არ დასრულებულა."""
        return self.status != "დასრულებული" and self.days_left() < 0

    def short(self):
        """დავალებას ერთ ხაზზე აჩვენებს სიისთვის."""
        line = f"{self.title} | {self.project} | {self.priority} | {self.status} | {self.deadline}"
        if self.is_overdue():
            line = line + " ⚠ ვადაგადაცილებული"
        return line

    def show(self):
        print(f"სათაური: {self.title}")
        print(f"აღწერა: {self.description}")
        print(f"დედლაინი: {self.deadline} ({self.deadline_text()})")
        print(f"პრიორიტეტი: {self.priority}")
        print(f"სტატუსი: {self.status}")
        print(f"პროექტი: {self.project}")

    def deadline_text(self):
        if self.status == "დასრულებული":
            return "დასრულებულია"
        days = self.days_left()
        if days < 0:
            return f"ვადა გადაცილებულია {-days} დღით"
        if days == 0:
            return "დედლაინი დღესაა"
        return f"დარჩა {days} დღე"

    def to_dict(self):
        return {
            "type": "task",
            "title": self.title,
            "description": self.description,
            "deadline": self.deadline,
            "priority": self.priority,
            "project": self.project,
            "status": self.status,
        }


class WorkTask(Task):
    """სამუშაო დავალება, რომელსაც დამატებით პასუხისმგებელი პირი ჰყავს."""

    def __init__(self, title, description, deadline, priority, assignee, project="ზოგადი", status="ახალი"):
        super().__init__(title, description, deadline, priority, project, status)
        self.assignee = assignee

    @property
    def assignee(self):
        return self._assignee

    @assignee.setter
    def assignee(self, value):
        if not value.strip():
            raise ValueError("პასუხისმგებელი პირი ცარიელი ვერ იქნება")
        self._assignee = value.strip()

    def short(self):
        return super().short() + f" | 👤 {self.assignee}"

    def show(self):
        super().show()
        print(f"პასუხისმგებელი პირი: {self.assignee}")

    def to_dict(self):
        data = super().to_dict()
        data["type"] = "work"
        data["assignee"] = self.assignee
        return data


def task_from_dict(data):
    """ლექსიკონიდან აღადგენს Task ან WorkTask ობიექტს."""
    if data.get("type") == "work":
        return WorkTask(
            data["title"],
            data["description"],
            data["deadline"],
            data["priority"],
            data["assignee"],
            data.get("project", "ზოგადი"),
            data.get("status", "ახალი"),
        )
    return Task(
        data["title"],
        data["description"],
        data["deadline"],
        data["priority"],
        data.get("project", "ზოგადი"),
        data.get("status", "ახალი"),
    )
