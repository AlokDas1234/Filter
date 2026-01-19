# \home\management\commands\import_data.py
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from django.core.management.base import BaseCommand
from home.models import Filter_col
from django.db import transaction
from datetime import datetime


class Command(BaseCommand):
    help = 'Import data from Google Sheets to Filter_col'

    def handle(self, *args, **kwargs):
        # Setup the credentials and access the Google Sheets
        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_name("creds.json", scope)
        client = gspread.authorize(creds)

        # Open the sheet
        sheet = client.open_by_key('1TusPeGEqfKxxXiCwohcJ3kp-Om--a1mBX-Q6jd33ubE').worksheet('Sheet1')
        data = sheet.get_all_records()

        def clean_quantity(value):
            try:
                # Attempt to convert to a float
                return float(value)
            except (ValueError, TypeError):
                # Return a default value (e.g., 0) if conversion fails
                return 0

        def parse_date(date_string):
            """
            Parse the date string into a date object.
            If the date string is invalid or blank, return None.
            """
            if not date_string:  # Return None if the date string is blank
                return None

            date_string = date_string.strip()  # Remove extra whitespace
            # Check if the year is too long and trim it to 4 digits if necessary
            parts = date_string.split('/')
            if len(parts) == 3 and len(parts[2]) > 4:
                parts[2] = parts[2][:4]  # Trim year to 4 digits
                date_string = '/'.join(parts)

            try:
                return datetime.strptime(date_string, '%d-%m-%Y').date()
            except ValueError:
                try:
                    return datetime.strptime(date_string, '%d/%m/%Y').date()
                except ValueError:
                    print(f"Invalid date format: {date_string}")
                    return None  # Return None for invalid dates

        for row in data:
            # Parse dates, handling blank or invalid values gracefully
            bill_date = parse_date(row.get('Bill Date'))  # None if blank
            po_dtd = parse_date(row.get('PO Dtd'))  # None if blank
            # Handle empty Amount field
            amount = row.get('Amount')
            amount = float(amount) if amount else None  # Convert to float or set None if empty
            quantity=row.get("Quantity")
            quantity=clean_quantity(quantity)
            # Use a nested atomic block for each row to isolate transactions
            try:
                with transaction.atomic():
                    Filter_col.objects.create(
                        invoice_no=row.get('Invoice No.'),
                        bill_date=bill_date,  # Can be None
                        year_of_supply=row.get('Year of Supply'),
                        customer=row.get('Customer'),
                        party_type=row.get('Party Type'),
                        po_no=row.get('PO No.'),
                        po_dtd=po_dtd,  # Can be None
                        item=row.get('Item'),
                        item_category=row.get('Item category'),
                        quantity=quantity,
                        amount=amount,
                    )
            except Exception as e:
                print(f"Error importing row {row}: {e}")

        print("Data imported successfully.")
