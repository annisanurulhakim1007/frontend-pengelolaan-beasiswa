"""Single place to align frontend <-> backend endpoints.

If your OpenAPI uses different paths, edit here.
All paths are relative to API_BASE_URL + API_PREFIX (unless noted).
"""

ENDPOINTS = {
    # 1) auth
    "login": "/auth/login",          # POST
    "logout": "/auth/logout",        # POST (optional; frontend also clears session)

    # 2) me
    "me": "/student-profile/me",     # GET

    # 3-5) catalogs
    "scholarship_types": "/scholarship-types",       # GET
    "scholarship_periods": "/scholarship-periods",   # GET
    "requirements": "/requirements",                 # GET

    # 6) create application
    "applications_create": "/applications",          # POST

    # 7) my applications
    "student_applications": "/student-applications", # GET

    # 8) documents upload
    "documents_upload": "/documents",                # POST (multipart)

    # 9) current status
    "application_status": "/application-status",     # GET (expects ?application_id=)

    # 10) status history
    "status_history": "/status-history",             # GET (expects ?application_id=)

    # 11) admin review queue
    "review_queue": "/review-queue",                 # GET

    # 12) admin decisions
    "decisions": "/decisions",                       # POST

    # 13) announcements
    "announcements": "/announcements",               # GET
    "announcements_create": "/announcements",        # POST (admin)
    "announcements_delete": "/announcements/{id}",   # DELETE (admin)

    # 14) notifications
    "notifications": "/notifications",               # GET
    "notifications_mark_read": "/notifications/{id}/read",  # POST (optional)

    # 15) dashboard metrics
    "dashboard_metrics": "/dashboard-metrics",       # GET (admin)
}
