#!/usr/bin/env python3
"""
Deliverable 1: Advanced Shell Simulation with Process Management
A small Unix-like shell written in Python.

Supported built-ins:
cd, pwd, exit, echo, clear, ls, cat, mkdir, rmdir, rm, touch, kill, jobs, fg, bg

External commands are executed using subprocess. Background jobs are supported by
adding & at the end of a command, for example: sleep 10 &
"""

import os
import shlex
import shutil
import signal
import subprocess
import sys
from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class Job:
    job_id: int
    process: subprocess.Popen
    command: str
    status: str = "Running"


class MiniShell:
    def __init__(self) -> None:
        self.jobs: Dict[int, Job] = {}
        self.next_job_id = 1
        self.running = True

    def prompt(self) -> str:
        return f"myshell:{os.getcwd()}$ "

    def cleanup_jobs(self) -> None:
        """Update status for completed background jobs."""
        for job in list(self.jobs.values()):
            code = job.process.poll()
            if code is not None and job.status == "Running":
                job.status = f"Done ({code})"

    def run(self) -> None:
        print("Welcome to MyShell Deliverable 1. Type 'exit' to quit.")
        while self.running:
            self.cleanup_jobs()
            try:
                line = input(self.prompt()).strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if not line:
                continue
            self.execute_line(line)

    def execute_line(self, line: str) -> None:
        background = False
        if line.endswith("&"):
            background = True
            line = line[:-1].strip()

        try:
            args = shlex.split(line)
        except ValueError as exc:
            print(f"Error: {exc}")
            return

        if not args:
            return

        command = args[0]
        builtins = {
            "cd": self.cmd_cd,
            "pwd": self.cmd_pwd,
            "exit": self.cmd_exit,
            "echo": self.cmd_echo,
            "clear": self.cmd_clear,
            "ls": self.cmd_ls,
            "cat": self.cmd_cat,
            "mkdir": self.cmd_mkdir,
            "rmdir": self.cmd_rmdir,
            "rm": self.cmd_rm,
            "touch": self.cmd_touch,
            "kill": self.cmd_kill,
            "jobs": self.cmd_jobs,
            "fg": self.cmd_fg,
            "bg": self.cmd_bg,
        }

        if command in builtins:
            if background:
                print("Error: built-in commands are handled directly and should not be run with &.")
                return
            builtins[command](args[1:])
        else:
            self.run_external(args, line, background)

    # Built-in commands
    def cmd_cd(self, args: List[str]) -> None:
        target = args[0] if args else os.path.expanduser("~")
        try:
            os.chdir(os.path.expanduser(target))
        except FileNotFoundError:
            print(f"cd: no such directory: {target}")
        except NotADirectoryError:
            print(f"cd: not a directory: {target}")
        except PermissionError:
            print(f"cd: permission denied: {target}")

    def cmd_pwd(self, args: List[str]) -> None:
        print(os.getcwd())

    def cmd_exit(self, args: List[str]) -> None:
        print("Exiting MyShell.")
        self.running = False

    def cmd_echo(self, args: List[str]) -> None:
        print(" ".join(args))

    def cmd_clear(self, args: List[str]) -> None:
        os.system("cls" if os.name == "nt" else "clear")

    def cmd_ls(self, args: List[str]) -> None:
        path = args[0] if args else "."
        try:
            for name in sorted(os.listdir(path)):
                print(name)
        except FileNotFoundError:
            print(f"ls: cannot access '{path}': No such file or directory")
        except NotADirectoryError:
            print(path)
        except PermissionError:
            print(f"ls: permission denied: {path}")

    def cmd_cat(self, args: List[str]) -> None:
        if not args:
            print("cat: missing file operand")
            return
        for filename in args:
            try:
                with open(filename, "r", encoding="utf-8") as file:
                    print(file.read(), end="")
                    if not file.readable():
                        print()
            except FileNotFoundError:
                print(f"cat: {filename}: No such file or directory")
            except IsADirectoryError:
                print(f"cat: {filename}: Is a directory")
            except PermissionError:
                print(f"cat: {filename}: Permission denied")

    def cmd_mkdir(self, args: List[str]) -> None:
        if not args:
            print("mkdir: missing directory name")
            return
        for dirname in args:
            try:
                os.mkdir(dirname)
                print(f"Directory created: {dirname}")
            except FileExistsError:
                print(f"mkdir: cannot create directory '{dirname}': File exists")
            except PermissionError:
                print(f"mkdir: permission denied: {dirname}")

    def cmd_rmdir(self, args: List[str]) -> None:
        if not args:
            print("rmdir: missing directory name")
            return
        for dirname in args:
            try:
                os.rmdir(dirname)
                print(f"Directory removed: {dirname}")
            except FileNotFoundError:
                print(f"rmdir: failed to remove '{dirname}': No such file or directory")
            except OSError:
                print(f"rmdir: failed to remove '{dirname}': Directory not empty or invalid")

    def cmd_rm(self, args: List[str]) -> None:
        if not args:
            print("rm: missing file name")
            return
        for filename in args:
            try:
                os.remove(filename)
                print(f"File removed: {filename}")
            except FileNotFoundError:
                print(f"rm: cannot remove '{filename}': No such file or directory")
            except IsADirectoryError:
                print(f"rm: cannot remove '{filename}': Is a directory")
            except PermissionError:
                print(f"rm: permission denied: {filename}")

    def cmd_touch(self, args: List[str]) -> None:
        if not args:
            print("touch: missing file name")
            return
        for filename in args:
            try:
                with open(filename, "a", encoding="utf-8"):
                    os.utime(filename, None)
                print(f"Touched file: {filename}")
            except PermissionError:
                print(f"touch: permission denied: {filename}")

    def cmd_kill(self, args: List[str]) -> None:
        if not args:
            print("kill: missing pid")
            return
        try:
            pid = int(args[0])
            os.kill(pid, signal.SIGTERM)
            print(f"Sent termination signal to process {pid}")
        except ValueError:
            print("kill: pid must be a number")
        except ProcessLookupError:
            print(f"kill: process not found: {args[0]}")
        except PermissionError:
            print(f"kill: permission denied: {args[0]}")
        except AttributeError:
            print("kill: not supported on this system")

    def cmd_jobs(self, args: List[str]) -> None:
        self.cleanup_jobs()
        if not self.jobs:
            print("No background jobs.")
            return
        for job in self.jobs.values():
            print(f"[{job.job_id}] PID={job.process.pid} {job.status} - {job.command}")

    def cmd_fg(self, args: List[str]) -> None:
        if not args:
            print("fg: missing job id")
            return
        job = self.get_job(args[0], "fg")
        if not job:
            return
        print(f"Bringing job [{job.job_id}] to foreground: {job.command}")
        try:
            job.process.wait()
            job.status = "Done"
            del self.jobs[job.job_id]
        except KeyboardInterrupt:
            print("Foreground job interrupted.")

    def cmd_bg(self, args: List[str]) -> None:
        if not args:
            print("bg: missing job id")
            return
        job = self.get_job(args[0], "bg")
        if not job:
            return
        if job.process.poll() is None:
            job.status = "Running"
            print(f"Job [{job.job_id}] is running in background: {job.command}")
        else:
            print(f"Job [{job.job_id}] has already completed.")

    def get_job(self, value: str, command_name: str) -> Optional[Job]:
        try:
            job_id = int(value)
        except ValueError:
            print(f"{command_name}: job id must be a number")
            return None
        job = self.jobs.get(job_id)
        if not job:
            print(f"{command_name}: no such job: {job_id}")
            return None
        return job

    def run_external(self, args: List[str], command_line: str, background: bool) -> None:
        if shutil.which(args[0]) is None:
            print(f"Error: command not found: {args[0]}")
            return
        try:
            process = subprocess.Popen(args)
            if background:
                job_id = self.next_job_id
                self.next_job_id += 1
                self.jobs[job_id] = Job(job_id, process, command_line)
                print(f"Started background job [{job_id}] PID={process.pid}: {command_line}")
            else:
                process.wait()
        except FileNotFoundError:
            print(f"Error: command not found: {args[0]}")
        except PermissionError:
            print(f"Error: permission denied: {args[0]}")
        except Exception as exc:
            print(f"Error running command: {exc}")


if __name__ == "__main__":
    MiniShell().run()
