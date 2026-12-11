import argparse
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

from .booking import BookingError, BookingService
from .calendar_export import to_ics
from .catering import CateringError, CateringService, format_kroner
from .config import load_settings
from .directory import Directory
from .formatting import format_percent, format_room, format_slot, render_table
from .legacy.outlook_import import import_outlook_export
from .notifications import NotificationError, build_cancellation, build_notification
from .reports import minutes_by_department, oversized_bookings, room_utilization
from .storage import Storage, StorageError
from .timeutil import parse_datetime, parse_week, week_start


def local_datetime(text: str) -> datetime:
    """argparse type: show parse_datetime's message instead of argparse's generic one."""
    try:
        return parse_datetime(text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lokalebooking", description="Book meeting rooms."
    )
    commands = parser.add_subparsers(dest="command", required=True)

    rooms = commands.add_parser("rooms", help="list all rooms")
    rooms.add_argument("--building", help="only rooms in this building (main, annex)")

    bookings = commands.add_parser("bookings", help="list bookings")
    bookings.add_argument("--room", help="only bookings for this room id")
    bookings.add_argument("--date", type=date.fromisoformat, help="YYYY-MM-DD")
    bookings.add_argument("--organizer", help="only bookings made by this person")

    book = commands.add_parser("book", help="create a booking")
    book.add_argument("--room", required=True)
    book.add_argument("--title", required=True)
    book.add_argument("--organizer", required=True)
    book.add_argument("--start", required=True, type=local_datetime,
                      help='"YYYY-MM-DD HH:MM"')
    book.add_argument("--end", required=True, type=local_datetime,
                      help='"YYYY-MM-DD HH:MM"')
    book.add_argument("--attendees", required=True, type=int)
    book.add_argument("--notify", action="store_true",
                      help="show the calendar notification for the booking")

    cancel = commands.add_parser("cancel", help="cancel a booking")
    cancel.add_argument("id", type=int)
    cancel.add_argument("--notify", action="store_true",
                        help="show the calendar notification for the cancellation")

    report = commands.add_parser("report", help="utilization report for Facilities")
    period = report.add_mutually_exclusive_group()
    period.add_argument("--week", type=parse_week, help='ISO week, e.g. "2026-W50"')
    period.add_argument("--from", dest="first", type=date.fromisoformat, help="YYYY-MM-DD")
    report.add_argument("--to", dest="last", type=date.fromisoformat, help="YYYY-MM-DD")
    report.add_argument("--by-department", action="store_true",
                        help="booked hours per department instead of per room")
    report.add_argument("--oversized", action="store_true",
                        help="list bookings that use a much too large room")

    export = commands.add_parser("export", help="export bookings as an iCalendar file")
    export.add_argument("--room", help="only bookings for this room id")
    export.add_argument("--week", type=parse_week, help='ISO week, e.g. "2026-W50"')
    export.add_argument("--out", type=Path, help="write to this file instead of stdout")

    importer = commands.add_parser("import-outlook", help="import Facilities' Outlook export (CSV)")
    importer.add_argument("file", type=Path)
    importer.add_argument("--dry-run", action="store_true", help="show what would be imported")

    commands.add_parser("people", help="list the staff directory")

    catering = commands.add_parser("catering", help="order coffee, breakfast or lunch for a booking")
    catering_commands = catering.add_subparsers(dest="catering_command", required=True)
    catering_commands.add_parser("menu", help="show the menu and prices")
    order = catering_commands.add_parser("order", help="order for a booking")
    order.add_argument("booking", type=int)
    order.add_argument("item", help="menu item id, e.g. coffee")
    order.add_argument("quantity", type=int)
    show = catering_commands.add_parser("list", help="orders for a booking")
    show.add_argument("booking", type=int)
    invoice = catering_commands.add_parser("invoice", help="monthly invoice per department")
    invoice.add_argument("month", help="YYYY-MM")

    return parser


# -- newer commands ----------------------------------------------------------


def _period(args: argparse.Namespace) -> tuple[date, date]:
    if getattr(args, "last", None) and not args.first:
        raise ValueError("--to needs --from")
    if getattr(args, "last", None) and args.last < args.first:
        raise ValueError("--to must not be before --from")
    if args.week:
        return args.week, args.week + timedelta(days=6)
    if args.first:
        return args.first, args.last or args.first + timedelta(days=6)
    monday = week_start(date.today())
    return monday, monday + timedelta(days=6)


def cmd_report(args: argparse.Namespace, service: BookingService, storage: Storage) -> None:
    first, last = _period(args)
    print(f"Period: {first} - {last}")
    bookings = service.bookings_between(first, last)

    if args.by_department:
        totals = minutes_by_department(bookings, Directory.from_storage(storage))
        rows = [[dept, f"{minutes / 60:.1f}"] for dept, minutes in totals.items()]
        print(render_table(["Department", "Hours"], rows, align_right={1}))
    elif args.oversized:
        rows = [[f"#{b.id}", format_slot(b), b.room_id, str(b.attendees)]
                for b in oversized_bookings(service, bookings)]
        print(render_table(["Id", "When", "Room", "People"], rows, align_right={3}))
    else:
        rows = [
            [r.room_name, str(r.bookings), f"{r.booked_minutes / 60:.1f}", format_percent(r.utilization)]
            for r in room_utilization(service, first, last)
        ]
        print(render_table(["Room", "Bookings", "Hours", "Used"], rows, align_right={1, 2, 3}))


def cmd_export(args: argparse.Namespace, service: BookingService, storage: Storage) -> None:
    bookings = service.list_bookings(room_id=args.room)
    if args.week:
        bookings = [b for b in bookings if args.week <= b.start.date() <= args.week + timedelta(days=6)]
    ics = to_ics(bookings, service.list_rooms(), load_settings().calendar_domain,
                 Directory.from_storage(storage))
    if args.out:
        args.out.write_text(ics, encoding="utf-8", newline="")
        print(f"Wrote {len(bookings)} bookings to {args.out}")
    else:
        # The iCalendar text already ends lines with CRLF. Write bytes, so a text-mode
        # stdout on Windows does not turn them into CR CR LF.
        sys.stdout.flush()
        sys.stdout.buffer.write(ics.encode("utf-8"))
        sys.stdout.buffer.flush()


def cmd_import(args: argparse.Namespace, service: BookingService, storage: Storage) -> None:
    result = import_outlook_export(storage, args.file, dry_run=args.dry_run)
    verb = "Would import" if args.dry_run else "Imported"
    print(f"{verb} {len(result.imported)} bookings")
    for booking in result.imported:
        print(f"  #{booking.id} {format_slot(booking)} {booking.room_id} {booking.title}")
    for reason in result.skipped:
        print(f"  skipped {reason}")


def cmd_people(args: argparse.Namespace, service: BookingService, storage: Storage) -> None:
    rows = [[p.initials, p.name, p.department, p.email] for p in storage.load_people()]
    print(render_table(["Initials", "Name", "Department", "Email"], rows))


def item_name(menu: dict, item_id: str) -> str:
    item = menu.get(item_id)
    return item.name if item else f"{item_id} (no longer on the menu)"


def cmd_catering(args: argparse.Namespace, service: BookingService, storage: Storage) -> None:
    catering = CateringService(storage, service)
    menu = {item.id: item for item in catering.menu()}

    if args.catering_command == "menu":
        rows = [[item.id, item.name, format_kroner(item.price_ore)] for item in menu.values()]
        print(render_table(["Id", "Item", "Price"], rows, align_right={2}))
    elif args.catering_command == "order":
        order = catering.place_order(args.booking, args.item, args.quantity)
        print(f"Ordered {order.quantity} x {item_name(menu, order.item_id)} for booking #{order.booking_id}")
    elif args.catering_command == "list":
        for order in catering.orders_for(args.booking):
            print(f"{order.quantity:>3} x {item_name(menu, order.item_id)}")
    elif args.catering_command == "invoice":
        try:
            year, month = (int(part) for part in args.month.split("-"))
            if not 1 <= month <= 12:
                raise ValueError
        except ValueError:
            raise ValueError(f"--month must be YYYY-MM, not {args.month!r}") from None
        lines = catering.invoice(year, month, Directory.from_storage(storage))
        rows = [[line.department, line.item_name, str(line.quantity), format_kroner(line.amount_ore)]
                for line in lines]
        print(render_table(["Department", "Item", "Qty", "Amount"], rows, align_right={2, 3}))


NEWER_COMMANDS = {
    "report": cmd_report,
    "export": cmd_export,
    "import-outlook": cmd_import,
    "people": cmd_people,
    "catering": cmd_catering,
}


def main(argv: list[str] | None = None) -> int:
    # On Windows a piped stdout/stderr defaults to the ANSI code page (cp1252), so æøå
    # in output and error messages would reach Claude Code and other tools garbled.
    # Always write UTF-8.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    storage = Storage()
    service = BookingService(storage)

    try:
        if args.command in NEWER_COMMANDS:
            NEWER_COMMANDS[args.command](args, service, storage)

        elif args.command == "rooms":
            for room in service.list_rooms(building=args.building):
                print(format_room(room))

        elif args.command == "bookings":
            for b in service.list_bookings(room_id=args.room, day=args.date,
                                           organizer=args.organizer):
                print(f"#{b.id:<3} {b.start:%Y-%m-%d %H:%M}-{b.end:%H:%M}  "
                      f"{b.room_id:<14} {b.title} ({b.organizer}, {b.attendees} people)")

        elif args.command == "book":
            booking = service.create_booking(
                room_id=args.room,
                title=args.title,
                organizer=args.organizer,
                start=args.start,
                end=args.end,
                attendees=args.attendees,
            )
            print(f"Booked #{booking.id}: {booking.room_id} "
                  f"{booking.start:%Y-%m-%d %H:%M}-{booking.end:%H:%M}")
            if args.notify:
                print(build_notification(booking))

        elif args.command == "cancel":
            storage.load_orders()  # a broken catering file fails here, before the cancellation is saved
            booking = service.cancel_booking(args.id)
            print(f"Cancelled #{args.id}")
            removed = CateringService(storage, service).cancel_for_booking(args.id)
            if removed:
                print(f"Cancelled {removed} catering order(s)")
            if args.notify:
                print(build_cancellation(booking))

    except (BookingError, CateringError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except (StorageError, NotificationError, ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    return 0
