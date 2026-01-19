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
        sheet = client.open_by_key('1TusPeGEqfKxxXiCwohcJ3kp-Om--a1mBX-Q6jd33ubE').worksheet('Sheet3')

        # Get all values from the sheet
        data = sheet.get_all_records()

        # Prepare a list for bulk insertion
        filter_entries = []

        # Insert into the database
        with transaction.atomic():
            for row in data:
                # Check for required columns
                required_columns = ['Invoice No.', 'Bill Date', 'Year of Supply', 'Customer', 'Party Type', 'PO No.', 'PO Dtd', 'Item', 'Item category', 'Quantity', 'Amount']
                if not all(col in row for col in required_columns):
                    self.stdout.write(self.style.ERROR(f'Missing one or more required columns in row: {row}. Skipping.'))
                    continue  # Skip this row if it doesn't have required columns

                # Handle date conversions
                bill_date = self.convert_to_date(row.get('Bill Date'))
                year_of_supply = self.convert_to_date(row.get('Year of Supply'))
                po_dtd = self.convert_to_date(row.get('PO Dtd'))

                if bill_date is None or year_of_supply is None or po_dtd is None:
                    self.stdout.write(self.style.ERROR(f'Invalid date format in row: {row}. Skipping.'))
                    continue  # Skip this row if any date conversion fails

                # Create Filter_col entry
                filter_entry = Filter_col(
                    invoice_no=row['Invoice No.'],
                    bill_date=bill_date,
                    year_of_supply=year_of_supply,
                    customer=row['Customer'],
                    party_type=row['Party Type'],
                    po_no=row['PO No.'],
                    po_dtd=po_dtd,
                    item=row['Item'],
                    item_category=row['Item category'],
                    quantity=row['Quantity'],
                    amount=row['Amount'],
                )
                filter_entries.append(filter_entry)  # Add to list for bulk insert

            # Bulk create entries if any
            if filter_entries:
                Filter_col.objects.bulk_create(filter_entries)

        self.stdout.write(self.style.SUCCESS('Data imported successfully.'))

    def convert_to_date(self, date_str):
        """Convert date string from MM/DD/YYYY to YYYY-MM-DD."""
        if not date_str:
            return None
        try:
            return datetime.strptime(date_str, '%m/%d/%Y').date()
        except ValueError:
            return None
