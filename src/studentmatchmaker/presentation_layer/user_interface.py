"""Implements the application user interface (rich console)."""

import inspect

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, FloatPrompt, IntPrompt, Prompt
from rich.table import Table

from studentmatchmaker.application_base import ApplicationBase
from studentmatchmaker.errors import AppError
from studentmatchmaker.service_layer.app_services import (
    PROFICIENCIES,
    STATUSES,
    AppServices,
)

_STATUS_STYLE = {"open": "yellow", "matched": "green", "closed": "dim"}


class UserInterface(ApplicationBase):
    """UserInterface class definition."""

    def __init__(self, config: dict) -> None:
        """Initialize object."""
        self._config_dict = config
        self.META = config["meta"]
        super().__init__(subclass_name=self.__class__.__name__,
                         logfile_prefix_name=self.META["log_prefix"])
        self.SVC = AppServices(config)
        self._console = Console()
        self._logger.log_debug(
            f'{inspect.currentframe().f_code.co_name}: initialized')

        self._main_menu = [
            ("1", "Tutors"),
            ("2", "Subjects"),
            ("3", "Students"),
            ("4", "Tutor–Subject assignments"),
            ("5", "Student requests"),
            ("6", "Find tutors by subject"),
            ("7", "Reports"),
            ("0", "Exit"),
        ]

    # ================================================================= #
    #  Main loop                                                        #
    # ================================================================= #

    def start(self):
        """Start the main user interface loop."""
        self._logger.log_debug(
            f'{inspect.currentframe().f_code.co_name}: user interface started')
        self._banner()
        try:
            while True:
                choice = self._menu("Main menu", self._main_menu, search_key="6")
                match choice:
                    case "0":
                        break
                    case "1":
                        self._run(self._tutors_menu)
                    case "2":
                        self._run(self._subjects_menu)
                    case "3":
                        self._run(self._students_menu)
                    case "4":
                        self._run(self._assignments_menu)
                    case "5":
                        self._run(self._requests_menu)
                    case "6":
                        self._run(self._search_screen)
                    case "7":
                        self._run(self._reports_menu)
        except EOFError:
            pass  # Ctrl-D at any prompt exits cleanly.
        self._console.print(
            "\n[bold green]Goodbye![/bold green] "
            "Thanks for using Student-Matchmaker.\n")

    # ================================================================= #
    #  Tutors                                                           #
    # ================================================================= #

    def _tutors_menu(self):
        menu = [("1", "List tutors"), ("2", "Add tutor"), ("3", "View tutor"),
                ("4", "Edit tutor"), ("5", "Delete tutor"), ("0", "Back")]
        while True:
            c = self._menu("Tutors", menu)
            match c:
                case "0":
                    return
                case "1":
                    self._run(self._tutor_list)
                case "2":
                    self._run(self._tutor_add)
                case "3":
                    self._run(self._tutor_view)
                case "4":
                    self._run(self._tutor_edit)
                case "5":
                    self._run(self._tutor_delete)

    def _tutor_list(self):
        self._console.print(self._tutors_table(self.SVC.list_tutors()))
        self._pause()

    def _tutor_add(self):
        first = Prompt.ask("First name")
        last = Prompt.ask("Last name")
        email = Prompt.ask("Email")
        phone = Prompt.ask("Phone", default="")
        bio = Prompt.ask("Bio", default="")
        rate = FloatPrompt.ask("Hourly rate", default=0.0)
        active = Confirm.ask("Active?", default=True)
        t = self.SVC.add_tutor(first, last, email, phone, bio, rate, active)
        self._success(f"Created tutor #{t.tutor_id}: {t.full_name}")

    def _tutor_view(self):
        t = self.SVC.get_tutor(IntPrompt.ask("Tutor id"))
        subjects = self.SVC.subjects_for_tutor(t.tutor_id)
        body = (f"[bold]{t.full_name}[/bold]\n"
                f"Email: {t.email}\nPhone: {t.phone or '—'}\n"
                f"Rate: ${t.hourly_rate:.2f}/hr\n"
                f"Active: {'yes' if t.active else 'no'}\n"
                f"Bio: {t.bio or '—'}\n\n"
                f"Teaches: " +
                (", ".join(f"{s.name} ({s.proficiency})" for s in subjects)
                 if subjects else "[dim]no subjects assigned[/dim]"))
        self._console.print(Panel(body, title=f"Tutor #{t.tutor_id}",
                                  border_style="cyan", box=box.ROUNDED))
        self._pause()

    def _tutor_edit(self):
        t = self.SVC.get_tutor(IntPrompt.ask("Tutor id"))
        first = Prompt.ask("First name", default=t.first_name)
        last = Prompt.ask("Last name", default=t.last_name)
        email = Prompt.ask("Email", default=t.email)
        phone = Prompt.ask("Phone", default=t.phone or "")
        bio = Prompt.ask("Bio", default=t.bio or "")
        rate = FloatPrompt.ask("Hourly rate", default=t.hourly_rate)
        active = Confirm.ask("Active?", default=t.active)
        self.SVC.edit_tutor(t.tutor_id, first, last, email, phone, bio, rate, active)
        self._success(f"Updated tutor #{t.tutor_id}")

    def _tutor_delete(self):
        t = self.SVC.get_tutor(IntPrompt.ask("Tutor id"))
        if Confirm.ask(f"Delete {t.full_name} (#{t.tutor_id})?", default=False):
            self.SVC.remove_tutor(t.tutor_id)
            self._success("Tutor deleted.")
        else:
            self._info("Cancelled.")

    # ================================================================= #
    #  Subjects                                                         #
    # ================================================================= #

    def _subjects_menu(self):
        menu = [("1", "List subjects"), ("2", "Add subject"),
                ("3", "Edit subject"), ("4", "Delete subject"), ("0", "Back")]
        while True:
            c = self._menu("Subjects", menu)
            match c:
                case "0":
                    return
                case "1":
                    self._run(self._subject_list)
                case "2":
                    self._run(self._subject_add)
                case "3":
                    self._run(self._subject_edit)
                case "4":
                    self._run(self._subject_delete)

    def _subject_list(self):
        self._console.print(self._subjects_table(self.SVC.list_subjects()))
        self._pause()

    def _subject_add(self):
        name = Prompt.ask("Subject name")
        category = Prompt.ask("Category", default="General")
        level = Prompt.ask("Level", default="All Levels")
        s = self.SVC.add_subject(name, category, level)
        self._success(f"Created subject #{s.subject_id}: {s.name}")

    def _subject_edit(self):
        s = self.SVC.get_subject(IntPrompt.ask("Subject id"))
        name = Prompt.ask("Name", default=s.name)
        category = Prompt.ask("Category", default=s.category)
        level = Prompt.ask("Level", default=s.level)
        self.SVC.edit_subject(s.subject_id, name, category, level)
        self._success(f"Updated subject #{s.subject_id}")

    def _subject_delete(self):
        s = self.SVC.get_subject(IntPrompt.ask("Subject id"))
        if Confirm.ask(f"Delete {s.name} (#{s.subject_id})? "
                       "This also removes its assignments and requests.",
                       default=False):
            self.SVC.remove_subject(s.subject_id)
            self._success("Subject deleted.")
        else:
            self._info("Cancelled.")

    # ================================================================= #
    #  Students                                                         #
    # ================================================================= #

    def _students_menu(self):
        menu = [("1", "List students"), ("2", "Add student"),
                ("3", "Edit student"), ("4", "Delete student"), ("0", "Back")]
        while True:
            c = self._menu("Students", menu)
            match c:
                case "0":
                    return
                case "1":
                    self._run(self._student_list)
                case "2":
                    self._run(self._student_add)
                case "3":
                    self._run(self._student_edit)
                case "4":
                    self._run(self._student_delete)

    def _student_list(self):
        self._console.print(self._students_table(self.SVC.list_students()))
        self._pause()

    def _student_add(self):
        first = Prompt.ask("First name")
        last = Prompt.ask("Last name")
        email = Prompt.ask("Email")
        phone = Prompt.ask("Phone", default="")
        grade = Prompt.ask("Grade level", default="")
        s = self.SVC.add_student(first, last, email, phone, grade)
        self._success(f"Created student #{s.student_id}: {s.full_name}")

    def _student_edit(self):
        s = self.SVC.get_student(IntPrompt.ask("Student id"))
        first = Prompt.ask("First name", default=s.first_name)
        last = Prompt.ask("Last name", default=s.last_name)
        email = Prompt.ask("Email", default=s.email)
        phone = Prompt.ask("Phone", default=s.phone or "")
        grade = Prompt.ask("Grade level", default=s.grade_level or "")
        self.SVC.edit_student(s.student_id, first, last, email, phone, grade)
        self._success(f"Updated student #{s.student_id}")

    def _student_delete(self):
        s = self.SVC.get_student(IntPrompt.ask("Student id"))
        if Confirm.ask(f"Delete {s.full_name} (#{s.student_id})? "
                       "This also removes their requests.", default=False):
            self.SVC.remove_student(s.student_id)
            self._success("Student deleted.")
        else:
            self._info("Cancelled.")

    # ================================================================= #
    #  Assignments                                                      #
    # ================================================================= #

    def _assignments_menu(self):
        menu = [("1", "Assign a subject to a tutor"),
                ("2", "Remove an assignment"),
                ("3", "List a tutor's subjects"), ("0", "Back")]
        while True:
            c = self._menu("Tutor–Subject assignments", menu)
            match c:
                case "0":
                    return
                case "1":
                    self._run(self._assign_add)
                case "2":
                    self._run(self._assign_remove)
                case "3":
                    self._run(self._assign_list)

    def _assign_add(self):
        tutor = self.SVC.get_tutor(IntPrompt.ask("Tutor id"))
        self._console.print(self._subjects_table(self.SVC.list_subjects()))
        subject_id = IntPrompt.ask("Subject id to assign")
        prof = Prompt.ask("Proficiency", choices=list(PROFICIENCIES),
                          default="Intermediate")
        self.SVC.assign_subject(tutor.tutor_id, subject_id, prof)
        self._success(f"Assigned {tutor.full_name} to subject #{subject_id}.")

    def _assign_remove(self):
        tutor_id = IntPrompt.ask("Tutor id")
        subjects = self.SVC.subjects_for_tutor(tutor_id)
        self._console.print(self._subjects_table(subjects))
        subject_id = IntPrompt.ask("Subject id to remove")
        self.SVC.unassign_subject(tutor_id, subject_id)
        self._success("Assignment removed.")

    def _assign_list(self):
        tutor = self.SVC.get_tutor(IntPrompt.ask("Tutor id"))
        subjects = self.SVC.subjects_for_tutor(tutor.tutor_id)
        self._console.print(Panel(f"Subjects taught by [bold]{tutor.full_name}[/bold]",
                                  border_style="cyan", box=box.ROUNDED))
        self._console.print(self._subjects_table(subjects))
        self._pause()

    # ================================================================= #
    #  Requests                                                         #
    # ================================================================= #

    def _requests_menu(self):
        menu = [("1", "List requests"), ("2", "Create request"),
                ("3", "Match request to a tutor"), ("4", "Close request"),
                ("5", "Delete request"), ("0", "Back")]
        while True:
            c = self._menu("Student requests", menu)
            match c:
                case "0":
                    return
                case "1":
                    self._run(self._request_list)
                case "2":
                    self._run(self._request_create)
                case "3":
                    self._run(self._request_match)
                case "4":
                    self._run(self._request_close)
                case "5":
                    self._run(self._request_delete)

    def _request_list(self):
        choice = Prompt.ask("Filter", choices=["all", *STATUSES], default="all")
        status = None if choice == "all" else choice
        self._console.print(self._requests_table(self.SVC.list_requests(status)))
        self._pause()

    def _request_create(self):
        self._console.print(self._students_table(self.SVC.list_students()))
        student_id = IntPrompt.ask("Student id")
        self._console.print(self._subjects_table(self.SVC.list_subjects()))
        subject_id = IntPrompt.ask("Subject id")
        notes = Prompt.ask("Notes", default="")
        r = self.SVC.create_request(student_id, subject_id, notes)
        self._success(f"Created request #{r.request_id} ({r.status}).")

    def _request_match(self):
        r = self.SVC.get_request(IntPrompt.ask("Request id"))
        self._console.print(Panel(
            f"Request #{r.request_id}: [bold]{r.student_name}[/bold] "
            f"needs [bold]{r.subject_name}[/bold] · status {r.status}",
            border_style="cyan", box=box.ROUNDED))
        _, tutors = self.SVC.find_tutors_for_subject(r.subject_name)
        if not tutors:
            self._info(f"No active tutors currently teach {r.subject_name}.")
            return
        self._console.print("[bold]Candidate tutors:[/bold]")
        self._console.print(self._tutors_table(tutors, proficiency=True))
        tutor_id = IntPrompt.ask("Tutor id to match")
        updated = self.SVC.match_request(r.request_id, tutor_id)
        self._success(f"Matched to {updated.tutor_name} · status {updated.status}.")

    def _request_close(self):
        r = self.SVC.close_request(IntPrompt.ask("Request id"))
        self._success(f"Request #{r.request_id} closed.")

    def _request_delete(self):
        r = self.SVC.get_request(IntPrompt.ask("Request id"))
        if Confirm.ask(f"Delete request #{r.request_id}?", default=False):
            self.SVC.remove_request(r.request_id)
            self._success("Request deleted.")
        else:
            self._info("Cancelled.")

    # ================================================================= #
    #  Search                                                           #
    # ================================================================= #

    def _search_screen(self):
        subjects = self.SVC.list_subjects()
        self._console.print(Panel(
            "Available subjects: " +
            ", ".join(s.name for s in subjects),
            title="Find tutors by subject", border_style="green", box=box.ROUNDED))
        name = Prompt.ask("Enter subject name")
        subject, tutors = self.SVC.find_tutors_for_subject(name)
        if not tutors:
            self._info(f"No active tutors currently teach {subject.name}.")
            return
        self._console.print(
            f"\nTutors who teach [bold yellow]{subject.name}[/bold yellow] "
            f"([dim]{subject.category} · {subject.level}[/dim]):")
        self._console.print(self._tutors_table(tutors, proficiency=True))
        self._pause()

    # ================================================================= #
    #  Reports                                                          #
    # ================================================================= #

    def _reports_menu(self):
        menu = [("1", "Tutors per subject"), ("2", "Subjects per tutor"),
                ("3", "Open requests"), ("4", "Coverage gaps"), ("0", "Back")]
        while True:
            c = self._menu("Reports", menu)
            match c:
                case "0":
                    return
                case "1":
                    self._run(self._report_tutors_per_subject)
                case "2":
                    self._run(self._report_subjects_per_tutor)
                case "3":
                    self._run(self._report_open_requests)
                case "4":
                    self._run(self._report_coverage_gaps)

    def _report_tutors_per_subject(self):
        t = Table(title="Active tutors per subject", box=box.SIMPLE_HEAVY)
        t.add_column("Subject"); t.add_column("Category")
        t.add_column("Tutors", justify="right")
        for row in self.SVC.report_tutors_per_subject():
            count = row["tutor_count"]
            style = "red" if count == 0 else ""
            t.add_row(row["subject"], row["category"], f"[{style}]{count}[/{style}]" if style else str(count))
        self._console.print(t); self._pause()

    def _report_subjects_per_tutor(self):
        t = Table(title="Subjects per tutor", box=box.SIMPLE_HEAVY)
        t.add_column("Tutor"); t.add_column("Active")
        t.add_column("Subjects", justify="right")
        for row in self.SVC.report_subjects_per_tutor():
            t.add_row(row["tutor"], "yes" if row["active"] else "no",
                      str(row["subject_count"]))
        self._console.print(t); self._pause()

    def _report_open_requests(self):
        t = Table(title="Open requests", box=box.SIMPLE_HEAVY)
        t.add_column("#", justify="right"); t.add_column("Student")
        t.add_column("Subject"); t.add_column("Candidate tutors", justify="right")
        for row in self.SVC.report_open_requests():
            cand = row["candidate_tutors"]
            cell = f"[red]{cand}[/red]" if cand == 0 else str(cand)
            t.add_row(str(row["request_id"]), row["student_name"],
                      row["subject_name"], cell)
        self._console.print(t); self._pause()

    def _report_coverage_gaps(self):
        gaps = self.SVC.report_coverage_gaps()
        if not gaps:
            self._info("No coverage gaps — every subject has an active tutor.")
            return
        t = Table(title="Coverage gaps (no active tutor)", box=box.SIMPLE_HEAVY)
        t.add_column("Subject"); t.add_column("Category")
        for row in gaps:
            t.add_row(f"[red]{row['subject']}[/red]", row["category"])
        self._console.print(t); self._pause()

    # ================================================================= #
    #  Rendering helpers                                                #
    # ================================================================= #

    def _tutors_table(self, tutors, proficiency: bool = False) -> Table:
        t = Table(box=box.SIMPLE_HEAVY, show_lines=False)
        t.add_column("ID", justify="right", style="bold")
        t.add_column("Name"); t.add_column("Email")
        t.add_column("Rate", justify="right")
        if proficiency:
            t.add_column("Proficiency")
        else:
            t.add_column("Active", justify="center")
        for x in tutors:
            last = x.proficiency if proficiency else ("✓" if x.active else "—")
            t.add_row(str(x.tutor_id), x.full_name, x.email,
                      f"${x.hourly_rate:.2f}", last or "—")
        if not tutors:
            t.add_row("—", "[dim]no tutors[/dim]", "", "", "")
        return t

    def _subjects_table(self, subjects) -> Table:
        show_prof = any(getattr(s, "proficiency", None) for s in subjects)
        t = Table(box=box.SIMPLE_HEAVY)
        t.add_column("ID", justify="right", style="bold")
        t.add_column("Name"); t.add_column("Category"); t.add_column("Level")
        if show_prof:
            t.add_column("Proficiency")
        for s in subjects:
            row = [str(s.subject_id), s.name, s.category, s.level]
            if show_prof:
                row.append(s.proficiency or "—")
            t.add_row(*row)
        if not subjects:
            t.add_row("—", "[dim]no subjects[/dim]", "", "")
        return t

    def _students_table(self, students) -> Table:
        t = Table(box=box.SIMPLE_HEAVY)
        t.add_column("ID", justify="right", style="bold")
        t.add_column("Name"); t.add_column("Email"); t.add_column("Grade")
        for s in students:
            t.add_row(str(s.student_id), s.full_name, s.email, s.grade_level or "—")
        if not students:
            t.add_row("—", "[dim]no students[/dim]", "", "")
        return t

    def _requests_table(self, requests) -> Table:
        t = Table(box=box.SIMPLE_HEAVY)
        t.add_column("#", justify="right", style="bold")
        t.add_column("Student"); t.add_column("Subject")
        t.add_column("Status"); t.add_column("Matched tutor")
        for r in requests:
            style = _STATUS_STYLE.get(r.status, "")
            status = f"[{style}]{r.status}[/{style}]" if style else r.status
            t.add_row(str(r.request_id), r.student_name, r.subject_name,
                      status, r.tutor_name or "—")
        if not requests:
            t.add_row("—", "[dim]no requests[/dim]", "", "", "")
        return t

    # ================================================================= #
    #  UI primitives                                                    #
    # ================================================================= #

    def _banner(self):
        self._console.print(Panel.fit(
            "[bold cyan]STUDENT-MATCHMAKER[/bold cyan]\n"
            f"[dim]{self.META['app_name']} · {self.META['version']}[/dim]",
            box=box.DOUBLE, border_style="cyan", padding=(1, 6)))

    def _menu(self, title: str, items, search_key: str = None) -> str:
        table = Table(box=box.SIMPLE, show_header=False, pad_edge=False)
        table.add_column("key", style="bold yellow", justify="right")
        table.add_column("label")
        for key, label in items:
            marker = "  [green]◄ search[/green]" if key == search_key else ""
            table.add_row(key, f"{label}{marker}")
        self._console.print(Panel(table, title=f"[bold]{title}[/bold]",
                                  border_style="cyan", box=box.ROUNDED))
        valid = sorted(k for k, _ in items)
        return Prompt.ask("[bold cyan]Select[/bold cyan]", choices=valid,
                          show_choices=False)

    def _run(self, action):
        """Execute a UI action, rendering any application error cleanly."""
        try:
            action()
        except AppError as e:
            self._error(str(e))
        except EOFError:
            raise  # let the main loop exit cleanly on Ctrl-D
        except KeyboardInterrupt:
            self._info("Cancelled.")
        except Exception as e:  # noqa: BLE001 - last-resort guard for the console
            self._logger.log_error(f"Unexpected UI error: {e}")
            self._error(f"Unexpected error: {e}")

    def _success(self, msg: str):
        self._console.print(Panel(f"[green]{msg}[/green]",
                                  border_style="green", box=box.ROUNDED))

    def _error(self, msg: str):
        self._console.print(Panel(f"[red]{msg}[/red]", title="Error",
                                  border_style="red", box=box.ROUNDED))

    def _info(self, msg: str):
        self._console.print(Panel(msg, border_style="yellow", box=box.ROUNDED))

    def _pause(self):
        Prompt.ask("[dim]Press Enter to continue[/dim]", default="")
