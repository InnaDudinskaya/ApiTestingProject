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

    @pytest.mark.parametrize("tags, info", [
        # different tags combinations
        ([], {"colors": ["brown"], "objects": ["cat"]}),  # empty array
        (["cat"], {"colors": ["brown", "white"], "objects": ["cat", "bed"]}),  # single tag

        # full tags and info combination: several tags and info with 2 keys and values
        (["cat", "funny", "animal"], {"colors": ["brown", "white"], "objects": ["cat", "bed"]}),

        # different info combinations
        (["cat", "funny", "animal"], {"objects": ["cat", "bed"]}),  # info with single key and value - only objects
        (["cat", "funny", "animal"], {"objects": []}),  # value is empty array
        (["cat", "funny", "animal"], {}),  # empty object
    ])
    @allure.title("Test create new meme with tags: {tags}, info: {info}")
    def test_create_new_meme_parametrized(self, create_meme_endpoint, auth_token, tags, info):
        create_meme_endpoint.set_token(auth_token)

        meme_data = {
            "text": "404 not found.",
            "url": "https://images.meme-arsenal.com/eca8012efce4a5544e7db14553ea15bc.jpg",
            "tags": tags,
            "info": info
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
    def test_delete_meme(self, delete_meme_endpoint, get_meme_by_id_endpoint, auth_token, new_meme):
        delete_meme_endpoint.set_token(auth_token)
        get_meme_by_id_endpoint.set_token(auth_token)

        meme_id = new_meme.json()["id"]

        delete_meme_endpoint.delete_meme(meme_id)
        delete_meme_endpoint.check_status_code_200()

        get_meme_by_id_endpoint.get_meme_by_id(meme_id)
        get_meme_by_id_endpoint.check_status_code_is(404)

        print(f"Meme with ID {meme_id} has been successfully deleted")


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

    @pytest.mark.parametrize("missing_field, invalid_meme_data", [
        ("text", {
            "url": "https://images.meme-arsenal.com/eca8012efce4a5544e7db14553ea15bc.jpg",
            "tags": ["test", "no_text_field"],
            "info": {"colors": ["brown"], "objects": ["cat"]}
        }),
        ("url", {
            "text": "Meme without URL",
            "tags": ["test", "no_url"],
            "info": {"colors": ["brown"], "objects": ["cat"]}
        }),
        ("tags", {
            "text": "Meme without tags",
            "url": "https://images.meme-arsenal.com/eca8012efce4a5544e7db14553ea15bc.jpg",
            "info": {"colors": ["brown"], "objects": ["cat"]}
        }),
        ("info", {
            "text": "Meme without info",
            "url": "https://images.meme-arsenal.com/eca8012efce4a5544e7db14553ea15bc.jpg",
            "tags": ["test", "no_info"]
        }),
    ])
    @allure.title("Test create meme with missing required field: {missing_field}")
    def test_create_meme_missing_field(self, create_meme_endpoint, auth_token, missing_field, invalid_meme_data):
        create_meme_endpoint.set_token(auth_token)

        create_meme_endpoint.create_new_meme(invalid_meme_data)
        create_meme_endpoint.check_status_code_is(400)
        print(f"Got 400 with the '{missing_field}' missing field")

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
                                                 update_meme_put_endpoint,
                                                 get_meme_by_id_endpoint,
                                                 authorize_endpoint,
                                                 user_a_meme):
        token_a, meme_id = user_a_meme

        get_meme_by_id_endpoint.set_token(token_a)
        original_meme = get_meme_by_id_endpoint.get_meme_by_id(meme_id)
        original_text = original_meme.json()["text"]
        original_url = original_meme.json()["url"]
        original_tags = original_meme.json()["tags"]
        original_info = original_meme.json()["info"]

        response_b = authorize_endpoint.authorize_user("UserB")
        token_b = response_b.json()["token"]

        update_meme_put_endpoint.set_token(token_b)
        update_data = {
            "id": meme_id,
            "text": "Hacked by UserB!",
            "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQmT9Mf7ux7jH1N9JRZgQbpk_zXSWJoOEmB6w&s",
            "tags": ["hacked"],
            "info": {"colors": ["black"], "objects": ["hacker"]}
        }

        update_meme_put_endpoint.update_meme_put(meme_id, update_data)

        status_code = update_meme_put_endpoint.response.status_code
        assert status_code == 403, f"Expected 403 Forbidden, got {status_code}"
        print(f"Received the expected 403 Forbidden error – we can't edit other user's meme.")

        get_meme_by_id_endpoint.set_token(token_a)
        updated_meme = get_meme_by_id_endpoint.get_meme_by_id(meme_id)

        assert updated_meme.json()["text"] == original_text, "The meme's text has been changed!"
        assert updated_meme.json()["url"] == original_url, "The meme's URL has been changed!"
        assert updated_meme.json()["tags"] == original_tags, "The meme's tags have been changed!"
        assert updated_meme.json()["info"] == original_info, "The meme's Info has been changed"

        print(f"The meme remains unchanged - all UserA data is safe")

    @allure.title("Test delete meme with another user's token")
    def test_delete_meme_with_another_user_token(self,
                                                 delete_meme_endpoint,
                                                 authorize_endpoint,
                                                 get_meme_by_id_endpoint,
                                                 user_a_meme):
        token_a, meme_id = user_a_meme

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

    @allure.title("Test get any meme with any token - should work")
    def test_get_any_meme_with_any_token(self,
                                         get_meme_by_id_endpoint,
                                         authorize_endpoint,
                                         user_a_meme):
        token_a, meme_id = user_a_meme

        response_b = authorize_endpoint.authorize_user("UserB")
        token_b = response_b.json()["token"]

        get_meme_by_id_endpoint.set_token(token_b)
        get_meme_by_id_endpoint.get_meme_by_id(meme_id)
        get_meme_by_id_endpoint.check_status_code_200()
        assert get_meme_by_id_endpoint.json["id"] == meme_id
        print("UserB successfully reads UserA's meme")


@allure.feature("Data Validation")
class TestDataValidation:

    @pytest.mark.parametrize("invalid_url", [
        "not_a_url",
        "http://example",
        "http://",
        "https://",
        "",
    ])
    @allure.title("Test create meme with invalid URL: {invalid_url}")
    def test_create_meme_invalid_url(self, create_meme_endpoint, auth_token, invalid_url):
        create_meme_endpoint.set_token(auth_token)

        meme_data = {
            "text": "Test meme",
            "url": invalid_url,
            "tags": ["test"],
            "info": {"colors": ["brown"], "objects": ["cat"]}
        }

        create_meme_endpoint.create_new_meme(meme_data)
        create_meme_endpoint.check_status_code_is(400)

    @pytest.mark.parametrize("invalid_tags", [
        # Invalid cases - tags are not arrays
        "not a list",
        123,
        {"key": "value"},
        None,
        True,
    ])
    @allure.title("Test create meme with invalid tags type: {invalid_tags}")
    def test_create_meme_tags_validation(self, create_meme_endpoint, auth_token, invalid_tags):
        create_meme_endpoint.set_token(auth_token)

        meme_data = {
            "text": "Tags validation test",
            "url": "https://images.meme-arsenal.com/eca8012efce4a5544e7db14553ea15bc.jpg",
            "tags": invalid_tags,
            "info": {"colors": ["brown"], "objects": ["cat"]}
        }

        create_meme_endpoint.create_new_meme(meme_data)
        create_meme_endpoint.check_status_code_is(400)

    @pytest.mark.parametrize("invalid_info", [
        # Invalid cases - info is not an object
        ["colors", "objects"],
        "not an object",
        123,
        None,
        True,
    ])
    @allure.title("Test create meme with invalid info: {invalid_info}")
    def test_create_meme_info_validation(self, create_meme_endpoint, auth_token, invalid_info):
        create_meme_endpoint.set_token(auth_token)

        meme_data = {
            "text": "Info validation test",
            "url": "https://images.meme-arsenal.com/eca8012efce4a5544e7db14553ea15bc.jpg",
            "tags": ["cat", "funny", "animal"],
            "info": invalid_info
        }

        create_meme_endpoint.create_new_meme(meme_data)
        create_meme_endpoint.check_status_code_is(400)
