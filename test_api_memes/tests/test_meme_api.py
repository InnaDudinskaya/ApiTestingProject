import pytest
import allure

from test_api_memes.conftest import new_meme


@allure.feature("Authorization")
class TestAuthorization:

    @allure.title("Test successful authorization")
    def test_successful_authorization(self, authorize_endpoint):
        authorize_endpoint.authorize_user("TestUser123")
        authorize_endpoint.check_status_code_200()
        authorize_endpoint.check_token_received()

    @allure.title("Test authorization with empty name")
    def test_authorization_with_empty_name(self, authorize_endpoint):
        authorize_endpoint.authorize_user("")
        authorize_endpoint.check_status_code_is(400)

    @allure.title("Test token validation with valid token")
    def test_token_validation_valid_token(self, authorize_endpoint, check_token_endpoint):
        authorize_endpoint.authorize_user("ValidationUser")
        authorize_endpoint.check_status_code_200()
        token = authorize_endpoint.json["token"]

        check_token_endpoint.check_token_validity(token)
        check_token_endpoint.check_token_is_valid()

    @allure.title("Test token validation with invalid token")
    def test_token_validation_invalid_token(self, check_token_endpoint):
        check_token_endpoint.check_token_validity("invalid_token_12345")
        check_token_endpoint.check_status_code_is(404)


@allure.feature("Meme CRUD Operations")
class TestMemeCRUD:

    @allure.title("Test create new meme")
    def test_create_new_meme(self, create_meme_endpoint, auth_token):
        create_meme_endpoint.set_token(auth_token)

        meme_data = {
            "text": "404 not found.",
            "url": "https://images.meme-arsenal.com/eca8012efce4a5544e7db14553ea15bc.jpg",
            "tags": ["cat", "funny", "animal"],
            "info": {
                "colors": ["brown", "white", "black", "blue"],
                "objects": ["cat", "bed"]
            }
        }

        create_meme_endpoint.create_new_meme(meme_data)
        create_meme_endpoint.check_status_code_200()
        create_meme_endpoint.check_meme_created_with_correct_data(meme_data)

    @allure.title("Test get all memes")
    def test_get_all_memes(self, get_all_memes_endpoint, auth_token, new_meme):
        get_all_memes_endpoint.set_token(auth_token)
        get_all_memes_endpoint.get_all_memes()
        get_all_memes_endpoint.check_status_code_200()
        get_all_memes_endpoint.check_response_contains_memes_list()

        memes_list = get_all_memes_endpoint.json["data"]

        assert len(memes_list) > 0, "No memes found"

        first_meme = memes_list[0]
        get_all_memes_endpoint.check_meme_has_required_fields(first_meme)

        new_meme_id = new_meme.json().get("id") if hasattr(new_meme, 'json') else None
        if new_meme_id:
            meme_ids = [meme["id"] for meme in memes_list]
            assert new_meme_id in meme_ids, "New meme not found in the list"

    @allure.title("Test get meme by ID")
    def test_get_meme_by_id(self, get_meme_by_id_endpoint, auth_token, new_meme):
        get_meme_by_id_endpoint.set_token(auth_token)

        meme_id = new_meme.json()["id"]

        get_meme_by_id_endpoint.get_meme_by_id(meme_id)
        get_meme_by_id_endpoint.check_status_code_200()
        get_meme_by_id_endpoint.check_meme_has_correct_id(meme_id)
        get_meme_by_id_endpoint.check_meme_has_all_required_fields()

    @allure.title("Test update meme with PUT")
    def test_update_meme_put(self, update_meme_put_endpoint, auth_token, new_meme):
        update_meme_put_endpoint.set_token(auth_token)

        meme_id = new_meme.json()["id"]

        update_data = {
            "id": meme_id,
            "text": "Updated funny cat meme",
            "url": "https://img.freepik.com/free-vector/"
                   "simple-vibing-cat-square-meme_742173-4493.jpg?semt=ais_hybrid&w=740&q=80",
            "tags": ["cat", "funny", "updated", "test"],
            "info": {
                "colors": ["black", "white"],
                "objects": ["cat", "glasses"]
            }
        }

        update_meme_put_endpoint.update_meme_put(meme_id, update_data)
        update_meme_put_endpoint.check_status_code_200()
        update_meme_put_endpoint.check_meme_updated_with_put(update_data)

    @allure.title("Test delete meme")
    def test_delete_meme(self, delete_meme_endpoint, auth_token, new_meme):
        delete_meme_endpoint.set_token(auth_token)

        meme_id = new_meme.json()["id"]

        delete_meme_endpoint.delete_meme(meme_id)
        delete_meme_endpoint.check_status_code_200()


@allure.feature("Negative Tests")
class TestNegativeScenarios:

    @allure.title("Test create meme without authorization")
    def test_create_meme_without_auth(self, create_meme_endpoint):
        meme_data = {
            "text": "Unauthorized meme",
            "url": "https://images.meme-arsenal.com/eca8012efce4a5544e7db14553ea15bc.jpg",
            "tags": ["test"],
            "info": {
                "colors": ["brown", "white", "black", "blue"],
                "objects": ["cat", "bed"]
            }
        }

        create_meme_endpoint.create_new_meme(meme_data)
        create_meme_endpoint.check_status_code_is(401)

    @allure.title("Test create meme with invalid token")
    def test_create_meme_with_invalid_token(self, create_meme_endpoint):
        invalid_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODY2tlciJ9.invalid_signature"
        create_meme_endpoint.set_token(invalid_token)

        meme_data = {
            "text": "Meme with invalid token",
            "url": "https://images.meme-arsenal.com/eca8012efce4a5544e7db14553ea15bc.jpg",
            "tags": ["test", "invalid_token"],
            "info": {
                "colors": ["brown", "white", "black", "blue"],
                "objects": ["cat", "bed"]
            }
        }

        create_meme_endpoint.create_new_meme(meme_data)
        create_meme_endpoint.check_status_code_is(401)

    @allure.title("Test create meme with missing required field")
    def test_create_meme_missing_field(self, create_meme_endpoint, auth_token):
        create_meme_endpoint.set_token(auth_token)

        invalid_meme_data = {
            "url": "https://images.meme-arsenal.com/eca8012efce4a5544e7db14553ea15bc.jpg",
            "tags": ["test", "no_text_field"],
            "info": {
                "colors": ["brown", "white", "black", "blue"],
                "objects": ["cat", "bed"]
            }
        }

        create_meme_endpoint.create_new_meme(invalid_meme_data)
        create_meme_endpoint.check_status_code_is(400)

    @allure.title("Test get non-existent meme")
    def test_get_nonexistent_meme(self, get_meme_by_id_endpoint, auth_token):
        get_meme_by_id_endpoint.set_token(auth_token)
        get_meme_by_id_endpoint.get_meme_by_id(999999)
        get_meme_by_id_endpoint.check_status_code_is(404)

    @allure.title("Test update non-existent meme")
    def test_update_nonexistent_meme(self, update_meme_put_endpoint, auth_token):
        update_meme_put_endpoint.set_token(auth_token)

        update_data = {
            "id": 999999,
            "text": "Non_existent_meme",
            "url": "https://images.meme-arsenal.com/eca8012efce4a5544e7db14553ea15bc.jpg",
            "tags": ["test"],
            "info": {
                "colors": ["brown", "white", "black", "blue"],
                "objects": ["cat", "bed"]
            }
        }

        update_meme_put_endpoint.update_meme_put(999999, update_data)
        update_meme_put_endpoint.check_status_code_is(404)

    @allure.title("Test delete non-existent meme")
    def test_delete_nonexistent_meme(self, delete_meme_endpoint, auth_token):
        delete_meme_endpoint.set_token(auth_token)
        delete_meme_endpoint.delete_meme(999999)
        delete_meme_endpoint.check_status_code_is(404)


@allure.feature("Negative Tests - Authorization")
class TestNegativeAuth:

    @allure.title("Test update meme with another user's token")
    def test_update_meme_with_another_user_token(self,
                                                 create_meme_endpoint,
                                                 update_meme_put_endpoint,
                                                 delete_meme_endpoint,
                                                 authorize_endpoint):
        response_a = authorize_endpoint.authorize_user("UserA")
        token_a = response_a.json()["token"]

        create_meme_endpoint.set_token(token_a)
        meme_data = {
            "text": "UserA's meme",
            "url": "https://images.meme-arsenal.com/eca8012efce4a5544e7db14553ea15bc.jpg",
            "tags": ["userA"],
            "info": {"colors": ["brown"], "objects": ["cat"]}
        }
        create_response = create_meme_endpoint.create_new_meme(meme_data)
        meme_id = create_response.json()["id"]

        response_b = authorize_endpoint.authorize_user("UserB")
        token_b = response_b.json()["token"]

        update_meme_put_endpoint.set_token(token_b)
        update_data = {
            "id": meme_id,
            "text": "Hacked by UserB!",
            "url": "https://images.meme-arsenal.com/eca8012efce4a5544e7db14553ea15bc.jpg",
            "tags": ["hacked"],
            "info": {"colors": ["black"], "objects": ["hacker"]}
        }

        update_meme_put_endpoint.update_meme_put(meme_id, update_data)

        status_code = update_meme_put_endpoint.response.status_code
        assert status_code == 403, f"Expected 403 Forbidden, got {status_code}"
        print(f"Received the expected 403 Forbidden error – we can't edit other user's meme.")

        delete_meme_endpoint.set_token(token_a)
        delete_meme_endpoint.delete_meme(meme_id)
        delete_meme_endpoint.check_status_code_200()

    @allure.title("Test delete meme with another user's token")
    def test_delete_meme_with_another_user_token(self,
                                                 create_meme_endpoint,
                                                 delete_meme_endpoint,
                                                 authorize_endpoint,
                                                 get_meme_by_id_endpoint):
        response_a = authorize_endpoint.authorize_user("UserA")
        token_a = response_a.json()["token"]

        create_meme_endpoint.set_token(token_a)
        meme_data = {
            "text": "UserA's meme to delete",
            "url": "https://images.meme-arsenal.com/eca8012efce4a5544e7db14553ea15bc.jpg",
            "tags": ["userA"],
            "info": {"colors": ["brown"], "objects": ["cat"]}
        }
        create_response = create_meme_endpoint.create_new_meme(meme_data)
        meme_id = create_response.json()["id"]

        response_b = authorize_endpoint.authorize_user("UserB")
        token_b = response_b.json()["token"]

        delete_meme_endpoint.set_token(token_b)
        delete_meme_endpoint.delete_meme(meme_id)

        status_code = delete_meme_endpoint.response.status_code
        assert status_code == 403, f"Expected 403 Forbidden, got {status_code}"
        print(f"Received the expected 403 Forbidden error – we can't delete other user's meme.")

        get_meme_by_id_endpoint.set_token(token_a)
        get_response = get_meme_by_id_endpoint.get_meme_by_id(meme_id)
        assert get_response.status_code == 200, "The meme should still exist!"
        print(f"The meme is still alive, userB couldn't delete it.")

        delete_meme_endpoint.set_token(token_a)
        delete_meme_endpoint.delete_meme(meme_id)
        delete_meme_endpoint.check_status_code_200()

    @allure.title("Test get any meme with any token - should work")
    def test_get_any_meme_with_any_token(self,
                                         create_meme_endpoint,
                                         get_meme_by_id_endpoint,
                                         delete_meme_endpoint,
                                         authorize_endpoint):
        response_a = authorize_endpoint.authorize_user("UserA")
        token_a = response_a.json()["token"]

        create_meme_endpoint.set_token(token_a)
        meme_data = {
            "text": "Public meme",
            "url": "https://images.meme-arsenal.com/eca8012efce4a5544e7db14553ea15bc.jpg",
            "tags": ["public"],
            "info": {"colors": ["brown"], "objects": ["cat"]}
        }
        create_response = create_meme_endpoint.create_new_meme(meme_data)
        meme_id = create_response.json()["id"]

        response_b = authorize_endpoint.authorize_user("UserB")
        token_b = response_b.json()["token"]

        get_meme_by_id_endpoint.set_token(token_b)
        get_meme_by_id_endpoint.get_meme_by_id(meme_id)
        get_meme_by_id_endpoint.check_status_code_200()
        assert get_meme_by_id_endpoint.json["id"] == meme_id
        print("UserB successfully reads UserA's meme")

        delete_meme_endpoint.set_token(token_a)
        delete_meme_endpoint.delete_meme(meme_id)
        delete_meme_endpoint.check_status_code_200()


@allure.feature("Data Validation")
class TestDataValidation:

    @pytest.mark.parametrize("url, expected_status", [
        ("https://images.meme-arsenal.com/eca8012efce4a5544e7db14553ea15bc.jpg", 200),  # Valid URL
        # Invalid URLs
        ("not_a_url", 400),
        ("http://example", 400),
        ("http://", 400),
        ("", 400),
    ])
    @allure.title("Test create meme with URL: {url} -> {expected_status}")
    def test_create_meme_url_validation(self, create_meme_endpoint, auth_token, url, expected_status):
        create_meme_endpoint.set_token(auth_token)

        meme_data = {
            "text": "Test meme",
            "url": url,
            "tags": ["test"],
            "info": {"colors": ["brown"], "objects": ["cat"]}
        }

        create_meme_endpoint.create_new_meme(meme_data)
        create_meme_endpoint.check_status_code_is(expected_status)

        if expected_status == 200:
            assert create_meme_endpoint.json["url"] == url, \
                f"Expected URL {url}, got {create_meme_endpoint.json['url']}"

    @pytest.mark.parametrize("tags, expected_status", [
        (["tag1", "tag2", "tag3"], 200),  # Valid case
        ([], 200),  # Valid case, empty array
        ({"key": "value"}, 400),  # Invalid case - not an array
    ])
    @allure.title("Test create meme with tags: {tags} -> expected {expected_status}")
    def test_create_meme_tags_validation(self, create_meme_endpoint, auth_token, tags, expected_status):

        create_meme_endpoint.set_token(auth_token)

        meme_data = {
            "text": "Tags validation test",
            "url": "https://images.meme-arsenal.com/eca8012efce4a5544e7db14553ea15bc.jpg",
            "tags": tags,
            "info": {"colors": ["brown"], "objects": ["cat"]}
        }

        create_meme_endpoint.create_new_meme(meme_data)
        create_meme_endpoint.check_status_code_is(expected_status)

        if expected_status == 200:
            assert create_meme_endpoint.json["tags"] == tags, \
                f"Expected tags {tags}, got {create_meme_endpoint.json['tags']}"

    @pytest.mark.parametrize("info_data, expected_status", [
        ({"colors": ["brown"], "objects": ["cat"]}, 200),  # Valid info with 2 keys and values
        ({"objects": ["cat"]}, 200),  # Valid info with single key and value
        ({}, 200),  # Valid case - empty object

        (["colors", "objects"], 400),  # Invalid case  - not an object
    ])
    @allure.title("Test create meme with info: {info_data} -> expected {expected_status}")
    def test_create_meme_info_validation(self, create_meme_endpoint, auth_token, info_data, expected_status):

        create_meme_endpoint.set_token(auth_token)

        meme_data = {
            "text": "Info test meme",
            "url": "https://images.meme-arsenal.com/eca8012efce4a5544e7db14553ea15bc.jpg",
            "tags": ["test", "info"],
            "info": info_data
        }

        create_meme_endpoint.create_new_meme(meme_data)
        create_meme_endpoint.check_status_code_is(expected_status)

        if expected_status == 200:
            for key in info_data:
                assert key in create_meme_endpoint.json["info"], \
                    f"Field '{key}' not found in response info"
                assert create_meme_endpoint.json["info"][key] == info_data[key], \
                    f"Expected {key}: {info_data[key]}, got {create_meme_endpoint.json['info'][key]}"

            if info_data == {}:
                assert "info" in create_meme_endpoint.json, "Field 'info' not found in response"
                assert isinstance(create_meme_endpoint.json["info"], dict), "info should be a dict"
