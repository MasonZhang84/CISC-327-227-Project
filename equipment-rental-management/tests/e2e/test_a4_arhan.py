"""A4 end-to-end tests (Member B: Arhan).

Workflow 3 (success):  add two renters on the Renters page, then delete one.
Workflow 4 (boundary): try to add equipment with 0 total units, then with
                       the smallest allowed value, 1.
"""
import os
import re
import uuid

from playwright.sync_api import Page, expect

BASE_URL = os.environ.get("BASE_URL", "http://localhost:5000")

# Column positions in the HTML tables
RENTER_NAME_COL = 1
RENTER_EMAIL_COL = 2
RENTER_MEMBERSHIP_DATE_COL = 3
EQUIPMENT_NAME_COL = 1
EQUIPMENT_TOTAL_COL = 3
EQUIPMENT_AVAILABLE_COL = 4

ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# Returns a name no other test (or earlier run) will have used. It takes a prefix such as "Alice" as a parameter.
def unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:8]}"

# Adds a renter through the form on the Renters page. It takes the page, the name and the email as parameters.
def addRenter(page: Page, name, email):
    page.goto(f"{BASE_URL}/ui/renters")
    page.get_by_label("Name").fill(name)
    page.get_by_label("Email").fill(email)
    page.get_by_role("button", name="Add Renter").click()

# Returns the rows of the Renters table that contain the given email. It takes the page and the email as parameters.
def renterRows(page: Page, email):
    page.goto(f"{BASE_URL}/ui/renters")
    return page.locator("tr").filter(has_text=email)

# Fills in the Add Equipment form and clicks the button. It takes the page, the name and the total units as parameters.
def submitEquipment(page: Page, name, totalUnits):
    page.get_by_label("Name").fill(name)
    page.get_by_label("Category").fill("E2E")
    page.get_by_label("Total Units").fill(str(totalUnits))
    page.get_by_role("button", name="Add Equipment").click()

# Returns the rows of the Equipment table that contain the given name. It takes the page and the name as parameters.
def equipmentRows(page: Page, name):
    page.goto(f"{BASE_URL}/ui/equipment")
    return page.locator("tr").filter(has_text=name)


# Workflow 3: success - add renters, then delete one

# Tests that added renters appear in the Renters table, and that deleting one removes only that renter.
def testAddRentersThenDeleteOne(page: Page):
    keptName, keptEmail = unique("Alice"), f"{unique('alice')}@example.com"
    deletedName, deletedEmail = unique("Bob"), f"{unique('bob')}@example.com"

    addRenter(page, keptName, keptEmail)
    addRenter(page, deletedName, deletedEmail)

    kept = renterRows(page, keptEmail)
    expect(kept).to_have_count(1)
    expect(kept.locator("td").nth(RENTER_NAME_COL)).to_have_text(keptName)
    expect(kept.locator("td").nth(RENTER_MEMBERSHIP_DATE_COL)).to_have_text(ISO_DATE)
    deleted = renterRows(page, deletedEmail)
    expect(deleted).to_have_count(1)
    expect(deleted.locator("td").nth(RENTER_NAME_COL)).to_have_text(deletedName)

    deleted.get_by_role("button", name="Delete").click()

    expect(page).to_have_url(f"{BASE_URL}/ui/renters")
    expect(renterRows(page, deletedEmail)).to_have_count(0)
    kept = renterRows(page, keptEmail)
    expect(kept).to_have_count(1)
    expect(kept.locator("td").nth(RENTER_EMAIL_COL)).to_have_text(keptEmail)


# Workflow 4: boundary - total units of 0 is refused, 1 is accepted

# Tests that the form refuses 0 total units and adds nothing, then accepts the smallest valid value of 1.
def testAddEquipmentRefusesZeroUnitsAndAcceptsOne(page: Page):
    name = unique("Ladder")
    page.goto(f"{BASE_URL}/ui/equipment")

    submitEquipment(page, name, 0)

    totalUnits = page.get_by_label("Total Units")
    assert totalUnits.evaluate("input => input.validity.rangeUnderflow") is True
    assert totalUnits.evaluate("input => input.validationMessage") != ""
    expect(equipmentRows(page, name)).to_have_count(0)

    submitEquipment(page, name, 1)

    row = equipmentRows(page, name)
    expect(row).to_have_count(1)
    expect(row.locator("td").nth(EQUIPMENT_NAME_COL)).to_have_text(name)
    expect(row.locator("td").nth(EQUIPMENT_TOTAL_COL)).to_have_text("1")
    expect(row.locator("td").nth(EQUIPMENT_AVAILABLE_COL)).to_have_text("1")
