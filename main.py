import json
from datetime import date

from models import Task, WorkTask, PRIORITIES, STATUSES
from storage import TaskStorage


class TaskManagerApp:
    """კონსოლური აპლიკაცია: მენიუ და დავალებებზე ყველა მოქმედება."""

    def __init__(self, storage):
        self.storage = storage
        self.tasks = []
        self.menu = {
            "1": ("ყველა დავალება", self.show_all_tasks),
            "2": ("დავალების დამატება", self.add_task),
            "3": ("დავალების რედაქტირება", self.edit_task),
            "4": ("სტატუსის შეცვლა", self.change_status),
            "5": ("დავალების წაშლა", self.delete_task),
            "6": ("ძებნა", self.search_tasks),
            "7": ("ფილტრი (სტატუსი / პროექტი)", self.filter_tasks),
            "8": ("დალაგება (დედლაინი / პრიორიტეტი)", self.sort_tasks),
            "9": ("ვადაგადაცილებული დავალებები", self.show_overdue),
            "10": ("სტატისტიკა", self.show_statistics),
        }

    # ---------- დამხმარე მეთოდები ----------

    def save(self):
        """ყოველი ცვლილების შემდეგ ავტომატურად ინახავს დავალებებს."""
        try:
            self.storage.save(self.tasks)
        except OSError:
            print("⚠ დავალებების შენახვა ვერ მოხერხდა")

    @staticmethod
    def print_list(tasks):
        """დავალებებს ნომრებით ბეჭდავს."""
        if not tasks:
            print("სია ცარიელია")
            return
        for number, task in enumerate(tasks, start=1):
            print(f"{number}. {task.short()}")

    def choose_task(self):
        """აჩვენებს სიას და აბრუნებს არჩეულ დავალებას (ან None-ს)."""
        self.print_list(self.tasks)
        if not self.tasks:
            return None
        try:
            number = int(input("შეიყვანე დავალების ნომერი: "))
        except ValueError:
            print("შეიყვანე მთელი რიცხვი")
            return None
        if not 1 <= number <= len(self.tasks):
            print("ასეთი ნომერი სიაში არ არის")
            return None
        return self.tasks[number - 1]

    @staticmethod
    def choose_option(title, options):
        """აჩვენებს ვარიანტებს ნომრებით და აბრუნებს არჩეულს (ან None-ს)."""
        for number, option in enumerate(options, start=1):
            print(f"  {number}. {option}")
        answer = input(f"{title}: ").strip()
        if answer.isdigit() and 1 <= int(answer) <= len(options):
            return options[int(answer) - 1]
        print("არასწორი არჩევანი")
        return None

    @staticmethod
    def ask_date(text):
        """ითხოვს თარიღს და ამოწმებს ფორმატს."""
        value = input(text).strip()
        try:
            date.fromisoformat(value)
        except ValueError:
            print("არასწორი თარიღი, ფორმატი: YYYY-MM-DD")
            return None
        return value

    # ---------- მენიუს მოქმედებები ----------

    def show_all_tasks(self):
        self.print_list(self.tasks)

    def add_task(self):
        title = input("სათაური: ").strip()
        if not title:
            print("სათაური ცარიელი ვერ იქნება")
            return
        description = input("აღწერა: ").strip()

        deadline = self.ask_date("დედლაინი (YYYY-MM-DD): ")
        if deadline is None:
            return

        priority = self.choose_option("პრიორიტეტი", PRIORITIES)
        if priority is None:
            return

        project = input("პროექტი (ცარიელი — ზოგადი): ").strip() or "ზოგადი"

        task_type = self.choose_option("ტიპი", ["ჩვეულებრივი", "სამუშაო"])
        if task_type is None:
            return

        try:
            if task_type == "სამუშაო":
                assignee = input("პასუხისმგებელი პირი: ")
                new_task = WorkTask(title, description, deadline, priority, assignee, project)
            else:
                new_task = Task(title, description, deadline, priority, project)
        except ValueError as error:
            print(error)
            return

        self.tasks.append(new_task)
        self.save()
        print("✅ დავალება დაემატა")

    def edit_task(self):
        task = self.choose_task()
        if task is None:
            return
        print("ცარიელი პასუხი ძველ მნიშვნელობას ტოვებს.")

        new_title = input(f"სათაური [{task.title}]: ").strip() or task.title
        new_description = input(f"აღწერა [{task.description}]: ").strip() or task.description
        new_deadline = input(f"დედლაინი [{task.deadline}]: ").strip() or task.deadline
        new_priority = input(f"პრიორიტეტი [{task.priority}]: ").strip() or task.priority
        new_project = input(f"პროექტი [{task.project}]: ").strip() or task.project

        # ჯერ ყველაფერს ვამოწმებთ, რომ შეცდომისას დავალება ნახევრად არ შეიცვალოს
        try:
            Task(new_title, new_description, new_deadline, new_priority, new_project)
        except ValueError as error:
            print(error)
            return

        task.title = new_title
        task.description = new_description
        task.deadline = new_deadline
        task.priority = new_priority
        task.project = new_project
        self.save()
        print("✅ დავალება შეიცვალა")

    def change_status(self):
        task = self.choose_task()
        if task is None:
            return
        new_status = self.choose_option("ახალი სტატუსი", STATUSES)
        if new_status is None:
            return
        task.status = new_status
        self.save()
        print(f"✅ სტატუსი შეიცვალა: {task.title} → {new_status}")

    def delete_task(self):
        task = self.choose_task()
        if task is None:
            return
        answer = input(f"ნამდვილად წავშალო „{task.title}“? (კი/არა): ").strip()
        if answer != "კი":
            print("წაშლა გაუქმდა")
            return
        self.tasks.remove(task)
        self.save()
        print("🗑 დავალება წაიშალა")

    def search_tasks(self):
        text = input("საძიებო სიტყვა: ").strip().casefold()
        if not text:
            print("შეიყვანე საძიებო სიტყვა")
            return
        found = [task for task in self.tasks
                 if text in task.title.casefold() or text in task.description.casefold()]
        if not found:
            print("დავალება ვერ მოიძებნა")
            return
        for task in found:
            print("-" * 30)
            task.show()

    def filter_tasks(self):
        kind = self.choose_option("ფილტრი", ["სტატუსით", "პროექტით"])
        if kind == "სტატუსით":
            status = self.choose_option("სტატუსი", STATUSES)
            if status is not None:
                self.print_list(list(filter(lambda task: task.status == status, self.tasks)))
        elif kind == "პროექტით":
            projects = sorted({task.project for task in self.tasks})
            if not projects:
                print("სია ცარიელია")
                return
            project = self.choose_option("პროექტი", projects)
            if project is not None:
                self.print_list(list(filter(lambda task: task.project == project, self.tasks)))

    def sort_tasks(self):
        kind = self.choose_option("დალაგება", ["დედლაინით", "პრიორიტეტით"])
        if kind == "დედლაინით":
            self.print_list(sorted(self.tasks, key=lambda task: task.deadline))
        elif kind == "პრიორიტეტით":
            self.print_list(sorted(self.tasks, key=lambda task: PRIORITIES.index(task.priority), reverse=True))

    def show_overdue(self):
        overdue = [task for task in self.tasks if task.is_overdue()]
        if not overdue:
            print("🎉 ვადაგადაცილებული დავალება არ არის")
            return
        for task in overdue:
            print(f"⚠ {task.title} — {task.deadline_text()}")

    def show_statistics(self):
        if not self.tasks:
            print("სია ცარიელია")
            return
        total = len(self.tasks)
        print(f"სულ დავალება: {total}")

        for status in STATUSES:
            count = sum(1 for task in self.tasks if task.status == status)
            print(f"  {status}: {count}")

        completed = sum(1 for task in self.tasks if task.status == "დასრულებული")
        print(f"შესრულებულია: {completed / total * 100:.0f}%")
        print(f"ვადაგადაცილებული: {sum(1 for task in self.tasks if task.is_overdue())}")

        projects = {}
        for task in self.tasks:
            projects[task.project] = projects.get(task.project, 0) + 1
        print("პროექტების მიხედვით:")
        for project, count in projects.items():
            print(f"  {project}: {count}")

    # ---------- გაშვება ----------

    def load(self):
        """ტვირთავს დავალებებს. წარმატებისას აბრუნებს True-ს."""
        try:
            self.tasks = self.storage.load()
        except json.JSONDecodeError:
            print("tasks.json-ში არასწორი JSON წერია.")
            return False
        except (ValueError, OSError) as error:
            print(f"დავალებების ჩატვირთვა ვერ მოხერხდა: {error}")
            return False
        return True

    def run(self):
        if not self.load():
            return

        overdue_count = sum(1 for task in self.tasks if task.is_overdue())
        if overdue_count:
            print(f"⚠ გაქვს {overdue_count} ვადაგადაცილებული დავალება (იხ. მენიუს პუნქტი 9)")

        while True:
            print("\n===== Task Manager =====")
            for key, (title, action) in self.menu.items():
                print(f"{key}. {title}")
            print("0. გასვლა")

            choice = input("აირჩიე მოქმედება: ").strip()
            print()
            if choice == "0":
                print("ნახვამდის! 👋")
                break
            if choice in self.menu:
                title, action = self.menu[choice]
                action()
            else:
                print("არასწორი არჩევანი")


if __name__ == "__main__":
    app = TaskManagerApp(TaskStorage())
    app.run()
