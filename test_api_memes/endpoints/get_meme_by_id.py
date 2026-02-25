import requests
import allure
from test_api_memes.endpoints.endpoint import Endpoint


class GetMemeById(Endpoint):

    @allure.step("Get meme by ID")
    def get_meme_by_id(self, meme_id: int):
        self.response = requests.get(
            f"{self.BASE_URL}/meme/{meme_id}",
            headers=self.headers
        )
        if self.response.status_code == 200:
            self.json = self.response.json()
        return self.response

    @allure.step("Check meme has correct ID")
    def check_meme_has_correct_id(self, expected_id: int):
        assert self.json["id"] == expected_id, \
            f"Expected ID {expected_id}, got {self.json['id']}"

    @allure.step("Check meme has required fields")
    def check_meme_has_all_required_fields(self):
        required_fields = ["id", "text", "url", "tags", "info", "updated_by"]
        for field in required_fields:
            assert field in self.json, f"Field {field} not found"

        assert isinstance(self.json["tags"], list), "Tags should be a list"
        assert isinstance(self.json["info"], dict), "Info should be a dict"
