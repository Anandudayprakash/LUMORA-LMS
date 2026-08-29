import mimetypes

import frappe

from lumora.api.permissions import verify_course_access
from lumora.exceptions import ValidationException


MAX_LUMORA_FILE_SIZE = 10 * 1024 * 1024  # 10 MiB

ALLOWED_MIME_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "application/pdf",
    "text/plain",
}


def _detect_file_type(file_name, content):
    """Detect and validate the basic file signature."""

    extension_type = mimetypes.guess_type(file_name)[0]

    signatures = {
        "image/jpeg": lambda data: data.startswith(b"\xff\xd8\xff"),
        "image/png": lambda data: data.startswith(b"\x89PNG\r\n\x1a\n"),
        "image/webp": lambda data: (
            len(data) >= 12
            and data.startswith(b"RIFF")
            and data[8:12] == b"WEBP"
        ),
        "application/pdf": lambda data: data.startswith(b"%PDF-"),
    }

    if extension_type not in ALLOWED_MIME_TYPES:
        raise ValidationException(
            f"File type '{extension_type or 'unknown'}' is not allowed."
        )

    # Validate binary formats using their actual file signatures.
    if extension_type in signatures:
        if not signatures[extension_type](content):
            raise ValidationException(
                "File content does not match its file type."
            )

    return extension_type


def validate_file_content(file_name, content):
    """Validate uploaded file content server-side."""

    if not file_name:
        raise ValidationException("File name is required.")

    if not content:
        raise ValidationException("File content is required.")

    if len(content) > MAX_LUMORA_FILE_SIZE:
        raise ValidationException(
            "File size must not exceed 10 MiB."
        )

    return _detect_file_type(file_name, content)


def save_private_file(
    file_name,
    content,
    attached_to_doctype,
    attached_to_name,
    attached_to_field=None,
):
    """Save an LMS file as a private Frappe File."""

    validate_file_content(file_name, content)

    if attached_to_doctype == "Lumora Course":
        verify_course_access(attached_to_name)

    elif attached_to_doctype == "Lumora Lesson":
        lesson = frappe.get_doc("Lumora Lesson", attached_to_name)
        chapter = frappe.get_doc("Lumora Chapter", lesson.chapter)
        verify_course_access(chapter.course)

    file_doc = frappe.utils.file_manager.save_file(
        fname=file_name,
        content=content,
        dt=attached_to_doctype,
        dn=attached_to_name,
        df=attached_to_field,
        is_private=1,
    )

    return {
        "name": file_doc.name,
        "file_name": file_doc.file_name,
        "file_url": file_doc.file_url,
        "is_private": file_doc.is_private,
        "file_size": file_doc.file_size,
    }
