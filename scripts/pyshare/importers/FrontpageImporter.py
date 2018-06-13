# -*- coding: utf-8 -*-

import csv
import json
from ..ApiClients import FrontpageInternApiClient, TaxonomyApiClient, ImageApiInternClient, MigrationApiClient, ImageApiClient, BrightcoveApiClient
from ..ndla_settings import ndla_brightcove_account_id, ndla_brightcove_player_id
from ..ndla_utils import info_message, milestone_message, fail_with_message


class FrontpageImporter:
    def __init__(self, settings):
        self.__env = settings["env"]
        self.__file = settings["file"]
        self.client = FrontpageInternApiClient("local" or self.__env)
        self.tax_client = TaxonomyApiClient(self.__env)
        self.image_intern_client = ImageApiInternClient(self.__env)
        self.image_client = ImageApiClient(self.__env)
        self.mig_client = MigrationApiClient()
        self.brightcove_client = BrightcoveApiClient()

    def start(self):
        self.__import_subject(self.__file)

    def get_columns(self, rows):
        headers = rows[0].keys()
        return {header: [row[header] for row in rows if row[header]] for header in headers}

    def __read_csv_file(self, csv_file):
        with open(csv_file, "r") as f:
            return self.get_columns(list(csv.DictReader(f)))

    def __convert_to_api_model(self, schema_data):
        subject_node_id = schema_data["Node id til faget"][0]
        name = schema_data["Navn"][0]
        topical = schema_data["Aktuelt"][0]
        display_in_two_columns = schema_data["Dobbel kolonne i visning"][0]
        most_read = schema_data["Mest brukt"]
        facebook = schema_data["Facebook"][0]
        editors_choices = schema_data["Litt forskjellig fra faget"]
        twitter = schema_data["Twitter"][0]
        about_title = schema_data["Om faget: overskrift"][0]
        about_description = schema_data["Om faget: tekst"][0]
        about_visual_element = schema_data["Om faget: bilde eller brightcove video"][0]
        desktop_banner_image_nid = schema_data["Banner bilde node id (desktop)"][0]
        mobile_banner_image_nid = schema_data["Banner bilde node id (mobil)"][0]
        latest_content = schema_data["Nytt innhold"]
        go_to = schema_data["Gå direkte til"]

        return {
            "externalId": subject_node_id,
            "name": name,
            "topical": self.__to_taxonomy_id(topical),
            "displayInTwoColumns": display_in_two_columns.lower() == "ja",
            "mostRead": map(self.__to_taxonomy_id, most_read),
            "facebook": facebook,
            "editorsChoices": map(self.__to_taxonomy_id, editors_choices),
            "twitter": twitter,
            "about": {
                "title": about_title,
                "description": about_description,
                "visualElement": self.__to_visual_element(about_visual_element)
            },
            "bannerImage": {
                "mobileImageId": int(self.__get_image_meta_from_nid(mobile_banner_image_nid).get("id")),
                "desktopImageId": int(self.__get_image_meta_from_nid(desktop_banner_image_nid).get("id")),
            },
            "latestContent": map(self.__to_taxonomy_id, latest_content),
            "goTo": [id for id in set(map(self.__to_resource_type_id, go_to)) if id is not None]
        }

    def __import_subject(self, csv_file):
        data = self.__read_csv_file(csv_file)
        api_data = self.__convert_to_api_model(data)

        api_id = self.client.get_subject_page_id_from_external(api_data["externalId"])
        if api_id.status_code == 200:
            info_message("{} has been imported before ({}). Updating".format(api_data["name"], api_id.json()["id"]))
            resp = self.client.update_subject_page(api_id.json()["id"], api_data)
        else:
            info_message("Creating new subject page for {}".format(api_data["name"]))
            resp = self.client.create_subject_page(api_data)

        if resp.status_code != 200:
            fail_with_message("Failed to import from schema {} ({}): {}".format(csv_file, resp.status_code, resp.text))
        else:
            milestone_message("Successfully imported subject from schema {}: {}".format(csv_file, resp.json()["id"]))

    def __to_taxonomy_id(self, nid):
        resource_urn = "urn:resource:1:{nid}".format(nid=nid)
        topic_urn = "urn:topic:1:{nid}".format(nid=nid)

        if self.tax_client.get_resource(resource_urn).status_code == 200:
            return resource_urn
        elif self.tax_client.get_topic(topic_urn).status_code == 200:
            return topic_urn
        else:
            raise Exception("resource/topic med node id {} finnes ikke i taksonomi!".format(nid))

    def __get_image_meta_from_nid(self, banner_image_nid):
        image_id = self.image_intern_client.get_id_from_external_id(banner_image_nid)
        if not image_id:
            try:
                image_id = self.image_intern_client.import_image(image_nid)
                image_id = image_id["id"]
            except:
                pass

            if not image_id:
                raise Exception("Kunne ikke importere banner bilde med node id {}".format(banner_image_nid))

        return self.image_client.get_image(image_id)

    def __to_visual_element(self, schema_visual_element):
        node_type = self.mig_client.get_node_type(schema_visual_element)
        if node_type == "image":
            image_meta = self.__get_image_meta_from_nid(schema_visual_element)
            if not image_meta:
                raise Exception("Kunne ikke finne eller importere bilde med node id {}".format(schema_visual_element))
            image_id = int(image_meta["id"])
            return {
                "type": "image",
                "id": str(image_id),
                "alt": image_meta["alttext"]["alttext"]
            }
        elif node_type.lower() == "video":
            video_meta = self.brightcove_client.get_video_meta("ref:{}".format(schema_visual_element))
            if not video_meta:
                raise Exception("Video med id ref:{} finnes ikke i Brightcove!".format(schema_visual_element))

            return {
                "type": "brightcove",
                "alt": video_meta.get("description"),
                "id": schema_visual_element
            }
        else:
            raise Exception("Visuelt element av typen '{}' er ikke støttet!".format(node_type))

    def __to_resource_type_id(self, resourceTypeName):
        name_to_id_map = {
            "Fagstoff": "urn:resourcetype:subjectMaterial",
            "Fagartikkel": "urn:resourcetype:academicArticle",
            "Film og filmklipp": "urn:resourcetype:movieAndClip",
            "Forelesning og presentasjon": "urn:resourcetype:lectureAndPresentation",
            "Oppslagsverk og ordliste": "urn:resourcetype:dictionary",
            "Veiledning": "urn:resourcetype:guidance ",
            "Verktøy og mal": "urn:resourcetype:toolAndTemplate",
            "Tegning og illustrasjon": "urn:resourcetype:drawingAndIllustration",
            "Simulering": "urn:resourcetype:simulation",
            "Lydopptak": "urn:resourcetype:soundRecording"
        }
        if resourceTypeName and resourceTypeName not in name_to_id_map:
            raise Exception("Ressurs type navn er ugyldig. Må være en av '{}'".format(", ".join(name_to_id_map.keys())))
        return name_to_id_map.get(resourceTypeName, None)

