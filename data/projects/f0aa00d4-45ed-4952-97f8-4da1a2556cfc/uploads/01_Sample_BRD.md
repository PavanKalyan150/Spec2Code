# Business Requirements Document (BRD)

## Project: Simple Task Management System

**Document Version:** 1.0\
**Status:** Draft\
**Date:** August 8, 2026

## 1. Business Objective

Create a simple web-based task management system that allows users to
record, organize, track, and complete their daily work tasks.

The system should reduce the need for spreadsheets or manual notes and
provide a single place to understand pending and completed work.

## 2. Business Problem

Users currently track tasks using notes, spreadsheets, or messages. This
makes it difficult to: - Know which tasks are pending. - Track task
progress. - Find previously created tasks. - Distinguish high-priority
work from normal work.

## 3. Scope

### In Scope

-   User registration and login.
-   Create a task.
-   View all tasks.
-   Update task details.
-   Mark a task as completed.
-   Delete a task.
-   Set task priority.
-   Filter tasks by status and priority.

### Out of Scope

-   Team collaboration.
-   File attachments.
-   Real-time notifications.
-   Calendar integration.
-   Mobile application.

## 4. Stakeholders

  Stakeholder     Responsibility
  --------------- -----------------------------------
  End User        Creates and manages tasks
  Product Owner   Defines product requirements
  Developer       Implements the system
  Tester          Validates functional requirements
  Administrator   Monitors application operation

## 5. Business Requirements

### BR-01: User Access

The system shall allow a user to create an account and securely log in.

### BR-02: Task Creation

The system shall allow an authenticated user to create a task with a
title, description, priority, and due date.

### BR-03: Task Tracking

The system shall allow users to view their tasks and identify pending
and completed tasks.

### BR-04: Task Modification

The system shall allow users to edit or delete their own tasks.

### BR-05: Task Completion

The system shall allow users to mark a task as completed.

### BR-06: Task Filtering

The system shall allow users to filter tasks by status and priority.

## 6. Business Rules

-   A task must belong to exactly one user.
-   Task title is mandatory.
-   Priority must be Low, Medium, or High.
-   New tasks have Pending status by default.
-   Only the task owner can modify or delete a task.
-   A completed task cannot be treated as pending.

## 7. Success Criteria

The project is successful when: 1. A user can register and log in. 2. A
logged-in user can perform complete CRUD operations on their tasks. 3.
Task status and priority can be filtered. 4. Users cannot access another
user's tasks. 5. Core operations return a response within 2 seconds
under normal load.

## 8. Assumptions

-   Users have access to a modern web browser.
-   The application is initially intended for small-scale usage.
-   Email verification is not required in version 1.

## 9. Future Enhancements

-   Team workspaces.
-   Notifications and reminders.
-   Recurring tasks.
-   Task comments.
-   Dashboard and analytics.
