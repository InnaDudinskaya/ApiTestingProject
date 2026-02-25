import requests
import allure
from test_api_memes.endpoints.endpoint import Endpoint


class UpdateMemePut(Endpoint):

    @allure.step("Update meme with PUT")
    def update_meme_put(self, meme_id: int, body: dict):
        self.response = requests.put(
            f"{self.BASE_URL}/meme/{meme_id}",
            json=body,
            headers=self.headers
        )
        if self.response.status_code == 200:
            self.json = self.response.json()
        return self.response

    @allure.step("Check meme was updated with PUT")
    def check_meme_updated_with_put(self, request_body: dict):
        assert self.json["text"] == request_body["text"], "Text not updated"
        assert self.json["url"] == request_body["url"], "URL not updated"
        assert self.json["tags"] == request_body["tags"], "Tags not updated"
        assert self.json["info"] == request_body["info"], "Info not updated"
