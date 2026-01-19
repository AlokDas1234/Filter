import time
import random
from django.db import IntegrityError, OperationalError
from django.core.management.base import BaseCommand
from home.models import Filter_col
from datetime import datetime
import gspread
from oauth2client.service_account import ServiceAccountCredentials


class Command(BaseCommand):
    help = 'Import data from Google Sheets to Filter_col with retry logic'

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

        # Function to perform batch insert with retry logic
        def bulk_create_with_retry(model, objects, batch_size=500, max_retries=5):
            retries = 0
            while retries < max_retries:
                try:
                    # Split the objects into batches
                    for i in range(0, len(objects), batch_size):
                        batch = objects[i:i+batch_size]
                        model.objects.bulk_create(batch)
                    print(f"Successfully inserted {len(objects)} records.")
                    return True  # Exit successfully
                except IntegrityError as e:
                    print(f"Integrity error: {e}")
                    break  # Stop if there's a database constraint error
                except OperationalError as e:
                    retries += 1
                    wait_time = min(2 ** retries, 30)  # Exponential backoff
                    print(f"Error: {e}. Retrying {retries}/{max_retries} after {wait_time} seconds...")
                    time.sleep(wait_time + random.uniform(0, 2))  # Adding jitter
                except Exception as e:
                    print(f"Unexpected error: {e}. Aborting.")
                    break  # Stop if an unexpected error occurs
            return False  # Fail after max retries

        # List to hold Filter_col instances to be inserted
        objects_to_insert = []

        # Process each row in the sheet and add to the objects list
        for index, row in enumerate(data):
            bill_date = parse_date(row.get('Bill Date'))
            po_dtd = parse_date(row.get('PO Dtd'))
            amount = row.get('Amount')
            amount = float(amount) if amount else None
            quantity = row.get("Quantity")
            quantity = clean_quantity(quantity)

            # Add each row to the batch list as a Filter_col instance
            objects_to_insert.append(Filter_col(
                invoice_no=row.get('Invoice No.'),
                bill_date=bill_date,
                year_of_supply=row.get('Year of Supply'),
                customer=row.get('Customer'),
                party_type=row.get('Party Type'),
                po_no=row.get('PO No.'),
                po_dtd=po_dtd,
                item=row.get('Item'),
                item_category=row.get('Item category'),
                quantity=quantity,
                amount=amount,
            ))

            # After every 500 records, attempt to insert them in bulk
            if len(objects_to_insert) >= 500:
                success = bulk_create_with_retry(Filter_col, objects_to_insert)
                if success:
                    objects_to_insert.clear()  # Clear the batch list after successful insert
                else:
                    print("Error during batch insert, retrying...")
                    break

        # Insert any remaining records that didn't reach a full batch
        if objects_to_insert:
            bulk_create_with_retry(Filter_col, objects_to_insert)

        print("Data import completed.")
