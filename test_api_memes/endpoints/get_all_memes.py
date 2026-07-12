import requests
import allure
from test_api_memes.endpoints.endpoint import Endpoint


class GetAllMemes(Endpoint):

    @allure.step("Get all memes")
    def get_all_memes(self):
        self.response = requests.get(
            f"{self.BASE_URL}/meme",
            headers=self.headers
        )
        if self.response.status_code == 200:
            self.json = self.response.json()
        return self.response

    @allure.step("Check response contains list of memes")
    def check_response_contains_memes_list(self):
        assert isinstance(self.json, dict), "Response is not a dictionary"
        assert "data" in self.json, "Response doesn't contain 'data' field"
        assert isinstance(self.json["data"], list), "Field 'data' is not a list"
        assert len(self.json["data"]) > 0, "No memes in data list"

    @allure.step("Check meme structure in list")
    def check_meme_has_required_fields(self, meme: dict):
        required_fields = ["id", "text", "url", "tags", "info", "updated_by"]
        for field in required_fields:
            assert field in meme, f"Field {field} not found in meme"
            