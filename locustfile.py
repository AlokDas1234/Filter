from locust import HttpUser, task, between

class DjangoLoadTestUser(HttpUser):
    # Wait time between requests
    wait_time = between(1, 5)  # Adjust for realistic user behavior

    host = "https://filter-nysk.onrender.com"  # Deployed application URL

    @task(3)  # This task runs more frequently defines weight
    def load_index_page(self):
        self.client.get("/", params={
            "party_type": "Private",
            "item_category": "CONTROL CABLE -ARD",
            "item": "6 CORE X 2.5 SQ. MM. CU/ARD.(PVC)",
            "start_bill_date": "2000-01-01",
            "end_bill_date": "2023-12-31",
        })

    @task(1)
    def trigger_import(self):
        self.client.get("/update")  # Trigger data import

    # @task(2)
    # def download_filtered_data(self):
    #     self.client.get("/download/", params={
    #         "party_type": "retail",
    #         "item_category": "electronics",
    #         "item": "mobile",
    #         "start_bill_date": "2023-01-01",
    #         "end_bill_date": "2023-12-31",
    #     })

    def on_start(self):
        # Optional: Add setup or authentication logic if needed
        pass
