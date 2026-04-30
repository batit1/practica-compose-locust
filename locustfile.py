from locust import HttpUser, task, between

class ApiUser(HttpUser):
    wait_time = between(1, 2)

    @task(3)
    def fact_with_cache(self):
        self.client.get("/fact")

    @task(1)
    def fact_without_cache(self):
        self.client.get("/fact/no-cache")

    @task(1)
    def health(self):
        self.client.get("/health")
