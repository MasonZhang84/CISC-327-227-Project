"""A4 end-to-end tests (Member A: Mason).

Workflow 1 (success):  check out a piece of equipment on the Rentals page,
                       then return it.
Workflow 2 (boundary): try to check out equipment whose last unit is
                       already rented out.

"""
import os
import re
import uuid

from playwright.sync_api import Page, expect

BASE_URL = os.environ.get("BASE_URL", "http://localhost:5000")

#Column positions in the HTML tables
EQUIPMENT_ID_COL = 0
EQUIPMENT_AVAILABLE_COL = 4
RENTER_ID_COL = 0
RENTAL_EQUIPMENT_ID_COL = 1
RENTAL_RENTER_ID_COL = 2
RENTAL_RETURN_DATE_COL = 5

ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# Helpers: each one drives the real web UI 
def unique(prefix):
    """A name no other test (or earlier run) will have used."""
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


def equipment_row(page: Page, name):
    page.goto(f"{BASE_URL}/ui/equipment")
    return page.locator("tr").filter(has_text=name)


def add_equipment(page: Page, name, total_units):
    """Add equipment on the Equipment page and return its ID from the table."""
    page.goto(f"{BASE_URL}/ui/equipment")
    page.get_by_label("Name").fill(name)
    page.get_by_label("Category").fill("E2E")
    page.get_by_label("Total Units").fill(str(total_units))
    page.get_by_role("button", name="Add Equipment").click()

    row = page.locator("tr").filter(has_text=name)
    expect(row).to_have_count(1)
    return row.locator("td").nth(EQUIPMENT_ID_COL).inner_text()


def add_renter(page: Page, name, email):
    """Add a renter on the Renters page and return their ID from the table."""
    page.goto(f"{BASE_URL}/ui/renters")
    page.get_by_label("Name").fill(name)
    page.get_by_label("Email").fill(email)
    page.get_by_role("button", name="Add Renter").click()

    row = page.locator("tr").filter(has_text=email)
    expect(row).to_have_count(1)
    return row.locator("td").nth(RENTER_ID_COL).inner_text()


def check_out(page: Page, equipment_id, renter_id):
    """Submit the Check Out form on the Rentals page."""
    page.goto(f"{BASE_URL}/ui/rentals")
    page.get_by_label("Equipment ID").fill(equipment_id)
    page.get_by_label("Renter ID").fill(renter_id)
    page.get_by_role("button", name="Check Out").click()
    expect(page.get_by_role("heading", name="Rentals")).to_be_visible()


def rental_rows(page: Page, equipment_id):
    """Rows in the Rentals table for one piece of equipment (exact ID match)."""
    page.goto(f"{BASE_URL}/ui/rentals")
    id_cell = page.locator(f"td:nth-child({RENTAL_EQUIPMENT_ID_COL + 1})",
                           has_text=re.compile(rf"^{equipment_id}$"))
    return page.locator("tr").filter(has=id_cell)


def unique_email():
    return f"{unique('renter')}@example.com"


# Workflow 1: successful check-out and return

def test_check_out_and_return_equipment(page: Page):
    """A renter checks out the only unit of an item, then returns it.

    Expected: a rental row appears with no return date and the item shows
    0 available; after Return, the row shows a return date, the Return
    button disappears, and the item is back to 1 available.
    """
    name = unique("Kayak")
    equipment_id = add_equipment(page, name, total_units=1)
    renter_id = add_renter(page, "Sam Lee", unique_email())

    check_out(page, equipment_id, renter_id)

    rows = rental_rows(page, equipment_id)
    expect(rows).to_have_count(1)
    rental = rows.first
    expect(rental.locator("td").nth(RENTAL_RENTER_ID_COL)).to_have_text(renter_id)
    expect(rental.locator("td").nth(RENTAL_RETURN_DATE_COL)).to_have_text("-")

    expect(equipment_row(page, name).locator("td").nth(EQUIPMENT_AVAILABLE_COL)).to_have_text("0")

    rental = rental_rows(page, equipment_id).first
    rental.get_by_role("button", name="Return").click()

    rental = rental_rows(page, equipment_id).first
    # Check the format rather than today's date: the container's clock runs on
    # UTC, so in the evening its "today" can be a day ahead of the host's.
    expect(rental.locator("td").nth(RENTAL_RETURN_DATE_COL)).to_have_text(ISO_DATE)
    expect(rental.get_by_role("button", name="Return")).to_have_count(0)

    expect(equipment_row(page, name).locator("td").nth(EQUIPMENT_AVAILABLE_COL)).to_have_text("1")


#Workflow 2: boundary case - no units left 
def test_check_out_refused_when_no_units_left(page: Page):
    """A second renter tries to check out an item whose only unit is out.

    Expected: the check out is refused. Only the first rental exists, the
    second renter has no rental, and Available stays at 0 (not -1).
    The UI shows no error message, so the test checks the tables instead.
    """
    name = unique("Tent")
    equipment_id = add_equipment(page, name, total_units=1)
    first_renter = add_renter(page, "First Renter", unique_email())
    second_renter = add_renter(page, "Second Renter", unique_email())

    check_out(page, equipment_id, first_renter)
    expect(equipment_row(page, name).locator("td").nth(EQUIPMENT_AVAILABLE_COL)).to_have_text("0")

    check_out(page, equipment_id, second_renter)

    rows = rental_rows(page, equipment_id)
    expect(rows).to_have_count(1)
    expect(rows.first.locator("td").nth(RENTAL_RENTER_ID_COL)).to_have_text(first_renter)

    expect(equipment_row(page, name).locator("td").nth(EQUIPMENT_AVAILABLE_COL)).to_have_text("0")
