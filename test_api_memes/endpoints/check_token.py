import requests
import allure
from test_api_memes.endpoints.endpoint import Endpoint


class CheckToken(Endpoint):

    @allure.step("Check token validity")
    def check_token_validity(self, token: str):
        self.response = requests.get(
            f"{self.BASE_URL}/authorize/{token}",
            headers=self.headers
        )
        return self.response

    @allure.step("Check token is valid")
    def check_token_is_valid(self):
        self.check_status_code_200()
