import requests
import allure
from test_api_memes.endpoints.endpoint import Endpoint


class DeleteMeme(Endpoint):

    @allure.step("Delete meme")
    def delete_meme(self, meme_id: int):
        self.response = requests.delete(
            f"{self.BASE_URL}/meme/{meme_id}",
            headers=self.headers
        )
        return self.response

    @allure.step("Check delete was successful")
    def check_delete_successful(self):
        self.check_status_code_200()
