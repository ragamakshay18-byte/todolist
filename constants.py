"""
Application constants for the Antigravity To-Do List Application.
"""

# Task Priorities
PRIORITY_LOW = "Low"
PRIORITY_MEDIUM = "Medium"
PRIORITY_HIGH = "High"
PRIORITIES = [PRIORITY_LOW, PRIORITY_MEDIUM, PRIORITY_HIGH]

# Task Statuses
STATUS_PENDING = "Pending"
STATUS_IN_PROGRESS = "In Progress"
STATUS_COMPLETED = "Completed"
STATUSES = [STATUS_PENDING, STATUS_IN_PROGRESS, STATUS_COMPLETED]

# Default Categories
CATEGORY_WORK = "Work"
CATEGORY_PERSONAL = "Personal"
CATEGORY_SHOPPING = "Shopping"
CATEGORY_HEALTH = "Health"
CATEGORY_FINANCE = "Finance"
CATEGORY_OTHER = "Other"
CATEGORIES = [CATEGORY_WORK, CATEGORY_PERSONAL, CATEGORY_SHOPPING, CATEGORY_HEALTH, CATEGORY_FINANCE, CATEGORY_OTHER]

# History / Activity Audit Log Actions
ACTION_CREATED = "Created"
ACTION_UPDATED = "Updated"
ACTION_DELETED = "Deleted"
ACTION_COMPLETED = "Completed"
ACTION_RESTORED = "Restored"
ACTION_RETRIEVED = "Retrieved"
ACTION_ARCHIVED = "Archived"
ACTION_CLEARED = "Cleared"
ACTION_IMPORTED = "Imported"
ACTION_BACKUP = "Backup Created"
ACTION_RESTORE = "Backup Restored"

# Styling Colors (HEX & Tailwind/CSS equivalent values for UI styling)
COLOR_MAP = {
    STATUS_PENDING: "#FFA500",      # Orange
    STATUS_IN_PROGRESS: "#3498DB",  # Blue
    STATUS_COMPLETED: "#2ECC71",    # Green
    PRIORITY_LOW: "#95A5A6",        # Grey
    PRIORITY_MEDIUM: "#F1C40F",     # Yellow
    PRIORITY_HIGH: "#E74C3C"        # Red
}

CATEGORY_ICONS = {
    CATEGORY_WORK: "💼",
    CATEGORY_PERSONAL: "👤",
    CATEGORY_SHOPPING: "🛒",
    CATEGORY_HEALTH: "❤️",
    CATEGORY_FINANCE: "💵",
    CATEGORY_OTHER: "📁"
}
