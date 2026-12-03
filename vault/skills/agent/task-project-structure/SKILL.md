---
name: task-project-structure
description: Use when you create or rework a project in [TASK_MANAGER], file stray tasks, or add a task to a second project. Covers work packages, descriptions, milestones, the "Misc to file" section, showing one task in two projects, and project members.
purpose: Every project reads clearly to someone who knows nothing about it, and no task floats loose outside a work package.
helper_model: opus medium
model_why: project and task writing, not code
created_by: agent
created: [SYNC_START_DATE]
last_used: [SYNC_START_DATE]
source: the Memo starter kit
---

# How a project in [TASK_MANAGER] is structured

## Goal

A teammate, or a reader who knows nothing, opens the project and can see the clusters of work, what each one is for, who owns it, by when, and where it was decided.

## Settings

- Reference project (the one that [YOUR_FIRST_NAME] corrected and likes): {name and link, once there is one}
- Projects or workspaces that must never be mixed (for example a second organisation or a private project): {list}

## When to use

- You create a project, or [YOUR_FIRST_NAME] asks to rework one.
- The nightly sync files the tasks of the section "Misc to file".
- A task belongs to the work of two projects.

## When not to use

- One new task for [YOUR_FIRST_NAME]: the charter covers it.

## Steps

1. **Work packages.** Group work into parent tasks, each a distinct cluster of work with 2 to 4 subtasks. No loose single tasks at the top level of a project.
2. **Milestones at the top level.** Each cluster that must be done by a date gets a milestone task, linked to the tasks that feed it.
3. **Descriptions an ordinary person understands.** Each task says why it matters, what done looks like with a concrete example, what is already decided, and links to the exact chat message, meeting note or transcript where it was discussed. A decision task starts its answer with DECISION.
4. **Project brief.** A key to the sources and a short glossary of the shorthand the team uses.
5. **Owner, date and workstream on every task.** A due date only for a real deadline.
6. **Sections.** Keep the project's own sections (in a pipeline project they are the stages).
7. **Misc to file.** A task that has no work package yet goes in the section "Misc to file", never loose at the top level. The nightly sync files each one under the right parent task, or a new work package if none fits, adds context and links to its description, and lists what it filed in its log line. A task it cannot place stays there and goes in the unsure-items memo.
8. **One task in two projects.** Use the tool's own way to show a task in several projects, if it has one. Add whole work packages, never a lone subtask: a parent task with its subtasks is not a stray. A lone subtask that serves another project gets a link in the description of the matching work package there instead. Log each one.
9. **Members follow the chat channel.** A project with a matching channel in [CHAT_TOOL] has the same people as members. When the channel gains or loses someone, propose the same change for the project in a memo. Adding or removing a member is a step other people see: ask first.
10. Test the result with a cold reader [helper: sonnet medium]: it reads the project with no other context and says what each work package is for. What it cannot say, rewrite.

## Done when

- No open task sits at the top level outside a work package, a milestone or "Misc to file".
- Every description passes the ordinary-reader test.
- Members match the channel, or the difference is in a memo to [YOUR_FIRST_NAME].

## Pitfalls

- A flat list of 30 tasks: nobody can see the clusters.
- A description that only the people in the meeting understand.
- A task of one organisation filed in the project of another.
