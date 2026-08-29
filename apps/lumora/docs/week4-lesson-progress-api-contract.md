# LUMORA Week 4 Lesson Content & Progress API Contract

## Purpose

This document defines the proposed frontend/backend contract for Week 4 lesson content delivery and student progress tracking.

The contract is based on the existing Week 3 backend implementation.

---

# 1. Lesson Content Delivery

## Endpoint

GET /api/method/lumora.api.lesson.get_lesson

## Access

Lesson content is enrollment-gated.

An authenticated student must have an active enrollment in the course containing the requested lesson.

Guests cannot access lesson content.

## Query Parameters

- `lesson_name` — string, required. Internal `Lumora Lesson` document name.

## Success Response

```json
{
  "lesson": {
    "name": "lesson-1",
    "title": "Welcome",
    "content": "Lesson content...",
    "video_url": "https://example.com/video"
  }
}

  Response Fields
  Lesson
  name — Internal Frappe lesson document name.
  title — Lesson title.
  content — Lesson content; may be empty.
  video_url — Lesson video URL; may be empty.

Access Validation

The backend must:

1.Find the requested lesson.
2.Determine its chapter.
3.Determine the course containing that chapter.
4.Verify that the current user has an active enrollment in that course.
5.Return the lesson content only after access is approved.

The existing verify_enrollment() service should be reused as the enrollment guard.

Important Frontend Rule

The frontend must not expect lesson content or video_url from:

GET /api/method/lumora.api.course.get_course_detail

The course detail endpoint continues to return lesson metadata only.

2. Lesson Progress
Purpose

Week 4 should allow an enrolled student to record completion of individual lessons.

Progress is associated with the student and lesson.

Proposed Endpoint

POST /api/method/lumora.api.progress.mark_lesson_complete

Access

Only authenticated users with an active enrollment in the lesson's course may update lesson progress.

Guests are rejected.

Users without an active enrollment are rejected.

Request
{
  "lesson_name": "lesson-1"
}
Success Response
{
  "success": true,
  "lesson": "lesson-1",
  "completed": true
}
Rules
A student can mark an enrolled lesson as completed.
Completing a lesson must not create duplicate progress records for the same student and lesson.
Repeating the completion request should remain safe/idempotent.
A student cannot mark a lesson belonging to a course in which they are not actively enrolled.
Progress belongs to the current authenticated student.

3. Get Lesson Progress
Proposed Endpoint

GET /api/method/lumora.api.progress.get_lesson_progress

Access

Only authenticated users may request their lesson progress.

The requested lesson must belong to a course in which the current user has an active enrollment.

Query Parameters
lesson_name — string, required.
Success Response
{
  "lesson": "lesson-1",
  "completed": true
}

If the lesson has not been completed:

{
  "lesson": "lesson-1",
  "completed": false
}

4. Course Progress
Proposed Endpoint

GET /api/method/lumora.api.progress.get_course_progress

Access

Only authenticated users with an active enrollment in the course may request course progress.

Query Parameters
course — string, required. Internal Lumora Course document name.
Success Response
{
  "course": "python-basics",
  "completed_lessons": 3,
  "total_lessons": 5,
  "progress_percent": 60
}
Calculation

Course progress is calculated from lesson completion.

total_lessons — Total number of lessons belonging to the course.
completed_lessons — Number of lessons completed by the current student.
progress_percent — Percentage of completed lessons.

The backend should calculate this value rather than relying on a value supplied by the frontend.

5. Progress Data Model

Week 4 implementation will require persistent progress data associated with:

Student
Lesson
Completion status
Completion timestamp

The exact DocType name and field definitions should be finalized during Week 4 implementation.

6. Error Behaviour
Authentication Required

Unauthenticated users attempting to access lesson content or progress APIs receive permission-denied behaviour.

Enrollment Required

Authenticated users without an active enrollment receive permission-denied behaviour.

Lesson Not Found

A missing lesson returns not-found behaviour.

Course Not Found

A missing course returns not-found behaviour.

7. Existing Week 3 Compatibility

The existing Week 3 Course API contract remains unchanged.

The following continue to work as before:

Get Courses
Get Course Detail
Enrollment
My Courses
Course Builder

The course detail endpoint continues to expose only lesson metadata:

name
title
idx

It must not expose:

content
video_url
8. Week 4 Review Questions

The following points should be reviewed and agreed between the backend and frontend teams before implementation:

Confirm the lesson content endpoint name.
Confirm whether lesson_name or another identifier should be used.
Confirm enrollment requirements for lesson content.
Confirm the progress data model.
Confirm whether progress is binary completion or supports partial progress.
Confirm the progress response structure.
Confirm course progress calculation.
Confirm error responses expected by the frontend.
Confirm whether completion timestamps are exposed to the frontend.
