import allure


class Endpoint:
    BASE_URL = "http://memesapi.course.qa-practice.com"
    response = None
    json = None
    token = None
    headers = None

    def __init__(self):
        self.update_headers()

    def update_headers(self):
        if self.token:
            self.headers = {
                "Content-Type": "application/json",
                "Authorization": self.token
            }
        else:
            self.headers = {"Content-Type": "application/json"}

    def set_token(self, token: str):
        self.token = token
        self.update_headers()

    @allure.step("Check response status code")
    def check_status_code_200(self):
        assert self.response.status_code == 200, \
            f"Expected 200, got {self.response.status_code}"

    @allure.step("Check response status code is correct")
    def check_status_code_is(self, expected_code: int):
        assert self.response.status_code == expected_code, \
            f"Expected {expected_code}, got {self.response.status_code}"

    @allure.step("Check response has JSON format")
    def check_response_is_json(self):
        content_type = self.response.headers.get("Content-Type", "")
        assert "application/json" in content_type, \
            f"Expected JSON, got {content_type}"
