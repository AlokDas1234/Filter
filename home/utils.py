#home/utils.py
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from home.models import Filter_col
from django.db import transaction
from datetime import datetime

def import_data_from_sheet():
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name("creds.json", scope)
    client = gspread.authorize(creds)

    sheet = client.open_by_key('1TusPeGEqfKxxXiCwohcJ3kp-Om--a1mBX-Q6jd33ubE').worksheet('Sheet1')
    data = sheet.get_all_records()

    def clean_quantity(value):
        try:
            return float(value)
        except (ValueError, TypeError):
            return 0

    def parse_date(date_string):
        if not date_string:
            return None
        date_string = date_string.strip()
        parts = date_string.split('/')
        if len(parts) == 3 and len(parts[2]) > 4:
            parts[2] = parts[2][:4]
            date_string = '/'.join(parts)
        try:
            return datetime.strptime(date_string, '%d-%m-%Y').date()
        except ValueError:
            try:
                return datetime.strptime(date_string, '%d/%m/%Y').date()
            except ValueError:
                print(f"Invalid date format: {date_string}")
                return None

    sheet_row_count = len(data)
    print("sheet_row_count:",sheet_row_count)
    db_row_count = Filter_col.objects.count()
    print("db_row_count:",db_row_count)

    if sheet_row_count > db_row_count:
        new_rows = data[db_row_count:]

        for row in new_rows:
            bill_date = parse_date(row.get('Bill Date'))
            po_dtd = parse_date(row.get('PO Dtd'))
            amount = row.get('Amount')
            amount = float(amount) if amount else None
            quantity = clean_quantity(row.get("Quantity"))

            try:
                with transaction.atomic():
                    Filter_col.objects.create(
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
                    )
                    print(f"Added row with invoice_no: {row.get('Invoice No.')}")
            except Exception as e:
                print(f"Error importing row {row}: {e}")
    else:
        print("No new rows to import.")

    print("Data import completed.")
