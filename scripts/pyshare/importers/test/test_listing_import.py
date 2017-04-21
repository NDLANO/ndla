import IPython
from sys import stderr
from mock import Mock
import unittest
from .. ListingImporter import ListingImporter

class ListingImportTest(unittest.TestCase):

    def test_get_description_returns_the_first_sentence(self):
        text = "A sentence. Another sentence. Final sentence"
        cli = ListingImporter({"env": "local", "file": "fake.csv"}, False)

        ai_mock = Mock()
        ai_mock.get_introduction.return_value = text
        cli._ListingImporter__article_api_cli = ai_mock

        assert cli._ListingImporter__get_description(1, "en") == "A sentence"


    def test_get_cover_photo_returns_the_first_image_or_default(self):
        img_url = "http://i.ndla.no/img.jpg"
        content = "<section><p>hey</p><img src=\"{}\" /></section>".format(img_url)
        cli = ListingImporter({"env": "local", "file": "fake.csv"}, False)

        ai_mock = Mock()
        ai_mock.get_content.return_value = content
        cli._ListingImporter__article_converter_cli = ai_mock

        assert cli._ListingImporter__get_cover_photo(1, "en") == img_url

        ai_mock.get_content.return_value = ""
        assert cli._ListingImporter__get_cover_photo(1, "en") == "https://test.api.ndla.no/image-api/v1/raw/ndla%20logo.jpg"


    def test_get_labels_returns_a_correctly_formatted_list_of_labels(self):
        cli = ListingImporter({"env": "local", "file": "fake.csv"}, False)

        cover = {
            "Labels for \"subject\" gobble gobble": "betong, planke",
            "Labels for \"category\" gobble gobble": "bygg,anlegg",
            "Labels for \"fyll inn selv\" gobble gobble": "",
            "Labels for \"\" gobble gobble": "random, labels, go, here",
        }

        expected = [{"type": "category", "labels": ["bygg", "anlegg"]},
                    {"type": "subject", "labels": ["betong", "planke"]},
                    {"labels": ["random", "labels", "go", "here"]},
                   ]

        assert cli._ListingImporter__get_labels(cover) == expected

    def test_csv_cover_to_api_cover_with_langs(self):
        cli = ListingImporter({"env": "local", "file": "fake.csv"}, False)
        img_url = "http://i.ndla.no/img.jpg"
        content = "<section><p>hey</p><img src=\"{}\" /></section>".format(img_url)
        introduction = "<section>A sentence. Another sentence. Final sentence</section>"

        ac_mock = Mock(name="ac")
        ac_mock.get_content.return_value = content
        cli._ListingImporter__article_converter_cli = ac_mock

        ai_mock = Mock(name="ai")
        ai_mock.get_content.return_value = content
        cli._ListingImporter__article_api_cli = ai_mock

        aa_mock = Mock(name="aa")
        aa_mock.get_languages.return_value = ["nb", "nn"]
        aa_mock.get_introduction.return_value = introduction
        cli._ListingImporter__article_api_cli = aa_mock


        cover = {
            "Labels for \"subject\" gobble gobble": "betong, planke",
            "Labels for \"category\" gobble gobble": "bygg,anlegg",
            "Labels for \"fyll inn selv\" gobble gobble": "",
            "Labels for \"\" gobble gobble": "random, labels, go, here",
            "Tittel": "agurk",
            u"bilde url hvis ikke f\u00f8rste fra artikkel brukes, evt. nytt utsnitt": ""
        }

        expected = [
            {
                "language": "nb",
                "articleApiId": 1,
                "title": "agurk",
                "description": "A sentence",
                "coverPhotoUrl": img_url,
                "labels": [
                    {"labels": ["random", "labels", "go", "here"]},
                    {"type": "subject", "labels": ["betong", "planke"]},
                    {"type": "category", "labels": ["bygg", "anlegg"]},
                ]
            }
        ]

        res = cli._ListingImporter__csv_cover_to_api_cover_with_langs(cover, 1)
        #assert len(res) == len(expected)
        assert res[0] == expected[0]
