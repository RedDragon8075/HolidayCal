"""
    GCalendar Docstring
"""
import logging
from pathlib import Path
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional

from gcsa.google_calendar import GoogleCalendar
from gcsa.calendar import Calendar, CalendarListEntry
from gcsa.event import Event
from gcsa.acl import AccessControlRule, ACLRole, ACLScopeType

@dataclass
class GCalendar:
    credentials_path: Path
    gc: GoogleCalendar = field(init=False, repr=False)
    logger: logging.Logger = field(init=False, repr=False)

    def __post_init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
        self.gc = GoogleCalendar(credentials_path=str(self.credentials_path))

    def find_calendar(self, calendar_name: str) -> Optional[CalendarListEntry]:
        """Check if a calendar exists by name. Returns the CalendarListEntry if found, None otherwise."""
        for cal in self.gc.get_calendar_list():
            if cal.summary == calendar_name:
                self.logger.debug(f'Found calendar: {cal.summary} (id={cal.calendar_id})')
                return cal
        self.logger.debug(f'Calendar not found: {calendar_name}')
        return None

    def create_calendar(self, calendar_name: str, description: str = None, timezone: str = None) -> Calendar:   # type: ignore
        """Create a new calendar and return it."""
        new_cal = Calendar(
            summary=calendar_name,
            description=description,
            timezone=timezone
        )
        created: Calendar = self.gc.add_calendar(new_cal)   # type: ignore
        self.logger.info(f'Created calendar: {created.summary} (id={created.calendar_id})')
        return created

    def share_calendar(self, calendar_id: str, email: str, role: str = ACLRole.READER,
                       scope_type: str = ACLScopeType.USER):
        """Share a calendar with a user, group, or domain."""
        rule = AccessControlRule(
            role=role,
            scope_type=scope_type,
            scope_value=email
        )
        self.gc.add_acl_rule(rule, calendar_id=calendar_id)
        self.logger.info(f'Shared calendar {calendar_id} with {email} as {role}')

    def get_or_create_calendar(self, calendar_name: str, description: str = None,   # type: ignore
                               timezone: str = None,    # type: ignore
                               share_with: list[dict] = None) -> str:   # type: ignore
        """Find a calendar by name or create it. Returns the calendar_id.

        share_with is a list of dicts with keys: email, role (optional), scope_type (optional).
        Example: [{"email": "team@example.com", "role": ACLRole.WRITER}]
        """
        existing = self.find_calendar(calendar_name)
        if existing:
            self.logger.info(f'Using existing calendar: {calendar_name}')
            return existing.calendar_id # type: ignore

        created = self.create_calendar(calendar_name, description, timezone)
        if share_with:
            for entry in share_with:
                self.share_calendar(
                    calendar_id=created.calendar_id,    # type: ignore
                    email=entry["email"],
                    role=entry.get("role", ACLRole.WRITER),
                    scope_type=entry.get("scope_type", ACLScopeType.USER)
                )
        return created.calendar_id  # type: ignore

    def add_event(self, calendar_id: str, summary: str, start: date | datetime,
                  end: date | datetime = None, description: str = None, # type: ignore
                  location: str = None) -> Event:   # type: ignore
        """Add an event to a calendar."""
        event = Event(
            summary=summary,
            start=start,
            end=end,
            description=description,
            location=location
        )
        created = self.gc.add_event(event, calendar_id=calendar_id)
        self.logger.info(f'Added event: {created.summary} on {created.start} (id={created.event_id})')
        return created

    def update_event(self, calendar_id: str, event: Event) -> Event:
        """Update an existing event."""
        updated = self.gc.update_event(event, calendar_id=calendar_id)
        self.logger.info(f'Updated event: {updated.summary} (id={updated.event_id})')
        return updated

    def delete_event(self, calendar_id: str, event: Event | str):
        """Delete an event by Event object or event_id string."""
        self.gc.delete_event(event, calendar_id=calendar_id)
        event_id = event if isinstance(event, str) else event.event_id
        self.logger.info(f'Deleted event: {event_id}')

    def get_events(self, calendar_id: str, time_min: date | datetime = None,    # type: ignore
                   time_max: date | datetime = None) -> list[Event]:    # type: ignore
        """Get events from a calendar, optionally filtered by date range."""
        events = list(self.gc.get_events(
            time_min=time_min,
            time_max=time_max,
            calendar_id=calendar_id
        ))
        self.logger.debug(f'Retrieved {len(events)} events from {calendar_id}')
        return events

    def find_event_by_summary(self, calendar_id: str, summary: str,
                              time_min: date | datetime = None, # type: ignore
                              time_max: date | datetime = None) -> Optional[Event]: # type: ignore
        """Find an event by its summary/title. Returns first match or None."""
        for event in self.gc.get_events(
            query=summary,
            time_min=time_min,
            time_max=time_max,
            calendar_id=calendar_id
        ):
            if event.summary == summary:
                return event
        return None
