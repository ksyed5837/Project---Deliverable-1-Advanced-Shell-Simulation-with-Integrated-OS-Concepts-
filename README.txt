Advanced Shell Simulation with Integrated OS Concepts – Deliverable 1

Overview
This project is a custom Python-based shell that simulates a Unix-like command-line environment. The shell supports built-in commands, foreground and background process execution, job control, and basic process management concepts commonly found in operating systems.

This project was developed for Advanced Operating Systems – Deliverable 1.

FEATURES IMPLEMENTED

Built-in Commands

cd [directory] → Change current directory
pwd → Display current working directory
ls → List files and folders
echo [text] → Display text
clear → Clear terminal screen
cat [filename] → Display file contents
mkdir [directory] → Create directory
rmdir [directory] → Remove empty directory
rm [filename] → Delete file
touch [filename] → Create empty file
kill [pid] → Terminate process
exit → Exit the shell

PROCESS MANAGEMENT FEATURES

The shell supports:

Foreground process execution
Background process execution using &
Job tracking
Basic job control commands:
jobs
fg [job_id]
bg [job_id]

REQUIREMENTS

Software Requirements

Python 3.x
Windows Command Prompt / PowerShell / Terminal

HOW TO RUN THE PROJECT

Step 1 – Open Command Prompt

Navigate to the project folder:

cd "E:\Fall2025NewMasters\summer 2026\Adv OS\Project Deliverable1"

Step 2 – Run the Shell

Execute:

python myshell.py

You should see:

Welcome to MyShell Deliverable 1.
Type 'exit' to quit.

EXAMPLE COMMANDS

Built-in Commands

pwd
ls
mkdir testfolder
cd testfolder
touch sample.txt
echo Hello OS
cat sample.txt
rm sample.txt
cd ..
rmdir testfolder

BACKGROUND PROCESS EXAMPLE

Run a background process:

ping google.com &

List jobs:

jobs

Bring job to foreground:

fg 1

ERROR HANDLING EXAMPLE

Invalid command:

abcdefg

Example Output:

Error: command not found

PROJECT STRUCTURE

Project Deliverable1/
│
├── myshell.py
├── README.txt
├── Deliverable1_Report.docx
├── sample.txt
├── sample_run_output.txt
└── screenshots/

OPERATING SYSTEM CONCEPTS DEMONSTRATED

This project demonstrates:

Process creation and management
Foreground and background execution
Basic job control
Process tracking using PID
Error handling
File and directory management
Shell command parsing