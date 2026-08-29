# Lumora Week 3 Course API Contract

## Purpose

This document defines the frontend/backend contract for the existing Course APIs before Week 3 implementation begins.

The frontend should build its typed models against the response structures defined below.

---

# 1. Get Courses

## Endpoint

GET /api/method/lumora.api.course.get_courses

## Access

Public endpoint.

Guests and authenticated users can access published courses.

## Query Parameters

- `page` — integer, optional, default `1`. Must be at least `1`.
- `page_size` — integer, optional, default `20`. Must be at least `1`.
- `search` — string, optional. Searches published course titles.
- `category` — string, optional. Filters published courses by category.

## Success Response

```json
{
  "courses": [
    {
      "name": "python-basics",
      "title": "Python Basics",
      "slug": "python-basics",
      "description": "Introduction to Python",
      "category": "Python",
      "status": "Published",
      "mentor": "mentor@example.com",
      "thumbnail": "/files/python.png"
    }
  ],
  "total": 1
}
```

## Response Fields

### Course

- `name` — Internal Frappe document name.
- `title` — Course title.
- `slug` — Unique course slug.
- `description` — Course description; may be empty.
- `category` — Course category; may be empty.
- `status` — Always `Published` in this endpoint.
- `mentor` — Mentor user identifier.
- `thumbnail` — Thumbnail URL or file path; may be empty.

### Pagination

- `courses` — Array of courses for the requested page.
- `total` — Total number of matching published courses.

## Validation

The following values must be positive integers:

- `page >= 1`
- `page_size >= 1`

---

# 2. Get Course Detail

## Endpoint

GET /api/method/lumora.api.course.get_course_detail

## Access Rules

### Published Course

Available to guests and authenticated users.

### Draft Course

Available only to:

- The course owner
- Administrator

Other users receive not-found behaviour.

## Query Parameters

- `slug` — string, required. Unique course slug.

## Success Response

```json
{
  "course": {
    "name": "python-basics",
    "title": "Python Basics",
    "slug": "python-basics",
    "description": "Introduction to Python",
    "category": "Python",
    "status": "Published",
    "mentor": "mentor@example.com",
    "thumbnail": "/files/python.png"
  },
  "outline": [
    {
      "name": "chapter-1",
      "title": "Introduction",
      "idx": 1,
      "lessons": [
        {
          "name": "lesson-1",
          "title": "Welcome",
          "idx": 1
        }
      ]
    }
  ]
}
```

## Course Fields

- `name` — Internal Frappe document name.
- `title` — Course title.
- `slug` — Unique course slug.
- `description` — Course description; may be empty.
- `category` — Course category; may be empty.
- `status` — `Published` or `Draft`.
- `mentor` — Mentor user identifier.
- `thumbnail` — Thumbnail URL or file path; may be empty.

## Outline Fields

### Chapter

- `name` — Internal chapter document name.
- `title` — Chapter title.
- `idx` — Chapter ordering value.
- `lessons` — Ordered list of lesson summaries.

### Lesson Summary

- `name` — Internal lesson document name.
- `title` — Lesson title.
- `idx` — Lesson ordering value.

## Important Frontend Rule

The course detail endpoint returns only lesson metadata in the outline.

The following lesson fields are intentionally not returned:

- `content`
- `video_url`

The frontend must not expect lesson content or video URLs from this endpoint.

---

# 3. Error Behaviour

## Course Not Found

A missing course returns not-found behaviour.

Draft courses that the current user is not allowed to access also return not-found behaviour.

This prevents unauthorized users from determining whether a restricted draft course exists.

## Validation

The frontend should send:

- `page >= 1`
- `page_size >= 1`

---

# 4. Type Model Guidance

The frontend can model the main responses as:

```text
GetCoursesResponse
- courses: Course[]
- total: number

GetCourseDetailResponse
- course: Course
- outline: Chapter[]

Chapter
- name: string
- title: string
- idx: number
- lessons: LessonSummary[]

LessonSummary
- name: string
- title: string
- idx: number
```
---

# Contract Status

Status: Draft for frontend review.

This contract reflects the current backend implementation and should be reviewed by the frontend team before Week 3 implementation begins.

---

# 5. Week 3 Service Query Reuse

Course and course-builder services share a common child-record query pattern.

The shared query helper is:

`lumora.utils.queries.get_children`

It is used for:

- Course chapters
- Course detail lesson summaries
- Course-builder chapter listings
- Course-builder lesson listings

The helper accepts:

- `doctype`
- `parent_field`
- `parent_value`
- `fields`
- `order_by`

This is an internal service-layer refactor and does not change the existing Course API request or response contract.
