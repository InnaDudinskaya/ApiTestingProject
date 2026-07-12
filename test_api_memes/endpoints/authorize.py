import requests
import allure
from test_api_memes.endpoints.endpoint import Endpoint


class Authorize(Endpoint):

    @allure.step("Authorize user")
    def authorize_user(self, name: str):
        data = {"name": name}
        self.response = requests.post(
            f"{self.BASE_URL}/authorize",
            json=data,
            headers=self.headers
        )
        if self.response.status_code == 200:
            self.json = self.response.json()
            self.token = self.response.json()["token"]
        return self.response

    @allure.step("Check token is received")
    def check_token_received(self):
        assert "token" in self.json, "Token not found in response"
        assert isinstance(self.json["token"], str), "Token is not a string"
        assert len(self.json["token"]) > 0, "Token is empty"
