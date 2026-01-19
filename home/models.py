from django.db import models
# home/models
class Filter_col(models.Model):
    invoice_no = models.CharField(max_length=100,null=True,blank=True)
    bill_date = models.DateField(null=True,blank=True)
    year_of_supply = models.CharField(max_length=100,null=True,blank=True)
    customer = models.CharField(max_length=255,null=True,blank=True)
    party_type = models.CharField(max_length=100,null=True,blank=True, db_index=True)
    po_no = models.CharField(max_length=100,null=True,blank=True)
    po_dtd = models.DateField(null=True,blank=True)
    item = models.CharField(max_length=255,null=True,blank=True, db_index=True)
    item_category = models.CharField(max_length=100,null=True,blank=True, db_index=True)
    quantity = models.IntegerField(null=True,blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0,null=True,blank=True)  # example default value

    class Meta:
        verbose_name = 'Filter Column'
        verbose_name_plural = 'Filter Columns'

    def __str__(self):
        return f'Invoice No: {self.invoice_no} - Customer: {self.customer}'


#Not Required
# class DummyModel(models.Model):
#     name = models.CharField(max_length=100)
#     description = models.TextField()
#
#     class Meta:
#         db_table = 'dummy_model'  # Specify the database table name