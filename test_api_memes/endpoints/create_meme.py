import requests
import allure
from test_api_memes.endpoints.endpoint import Endpoint


class CreateMeme(Endpoint):

    @allure.step("Create new meme")
    def create_new_meme(self, body: dict):
        self.response = requests.post(
            f"{self.BASE_URL}/meme",
            json=body,
            headers=self.headers
        )
        if self.response.status_code == 200:
            self.json = self.response.json()
        return self.response

    @allure.step("Check meme was created with correct data")
    def check_meme_created_with_correct_data(self, request_body: dict):
        assert "id" in self.json, "ID not found in response"
        assert self.json["text"] == request_body["text"], "Text doesn't match"
        assert self.json["url"] == request_body["url"], "URL doesn't match"
        assert self.json["tags"] == request_body["tags"], "Tags don't match"

        for key in request_body["info"]:
            assert key in self.json["info"], f"Info key {key} not found"
            assert self.json["info"][key] == request_body["info"][key], \
                f"Info {key} doesn't match"
