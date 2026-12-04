from locust import HttpUser, between, task


class DeFiUser(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        # Авторизуемся при старте пользователя
        response = self.client.post(
            "/token", data={"username": "admin", "password": "admin123"}
        )
        if response.status_code == 200:
            token = response.json()["access_token"]
            self.client.headers.update({"Authorization": f"Bearer {token}"})
        else:
            print("Failed to login:", response.text)

    @task(3)
    def get_tvl(self):
        # 3 раза запрашиваем TVL Aave
        self.client.get(
            "/tvl/aave?start_date=2026-11-01&end_date=2026-11-26&granularity=day"
        )

    @task(1)
    def compare_protocols(self):
        # 1 раз запрашиваем сравнение
        self.client.get(
            "/compare?slugs=aave,uniswap&metric=tvl&start_date=2026-11-20&end_date=2026-11-26"
        )
