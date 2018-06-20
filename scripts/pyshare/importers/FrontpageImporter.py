# -*- coding: utf-8 -*-

import csv
import json
import requests
import shutil
import sys
import os
import shlex
import hashlib
from subprocess import Popen, PIPE
from ..ApiClients import FrontpageInternApiClient, TaxonomyApiClient, ImageApiInternClient, MigrationApiClient, ImageApiClient, BrightcoveApiClient
from ..ndla_settings import ndla_brightcove_account_id, ndla_brightcove_player_id
from ..ndla_utils import info_message, milestone_message, fail_with_message


class FrontpageImporter:
    def __init__(self, settings):
        self.__env = settings["env"]
        self.__file = settings["file"]
        self.client = FrontpageInternApiClient(self.__env)
        self.tax_client = TaxonomyApiClient(self.__env)
        self.image_intern_client = ImageApiInternClient(self.__env)
        self.image_client = ImageApiClient(self.__env)
        self.mig_client = MigrationApiClient()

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
            "latestContent": map(self.__to_taxonomy_id, latest_content),
            "goTo": [id for id in set(map(self.__to_resource_type_id, go_to)) if id is not None]
        }

    def __add_banner_image(self, api_model, schema_data, existing_data):
        desktop_banner_image_url = schema_data["Banner bilde lenke (desktop)"][0]
        mobile_banner_image_url = schema_data["Banner bilde lenke (mobil)"][0]
        existing_banner = existing_data["banner"] if existing_data else {}

        old_desktop_id, old_desktop_url = existing_banner.get("desktopId"), existing_banner.get("desktopUrl")
        desktop_banner_id = self.__prepare_banner_image(desktop_banner_image_url, old_desktop_id, old_desktop_url, api_model)

        old_mobile_id, old_mobile_url = existing_banner.get("mobileId"), existing_banner.get("mobileUrl")
        mobile_banner_id = self.__prepare_banner_image(mobile_banner_image_url, old_mobile_id, old_mobile_url, api_model)

        api_model["bannerImage"] = {
            "desktopImageId": desktop_banner_id,
            "mobileImageId": mobile_banner_id
        }


    def __import_subject(self, csv_file):
        data = self.__read_csv_file(csv_file)
        api_data = self.__convert_to_api_model(data)
        existing_subject_id = self.client.get_subject_page_id_from_external(api_data["externalId"])

        existing_subject_id = existing_subject_id.json() if existing_subject_id.status_code == 200 else {}
        existing_subject_meta = self.client.get_subject_page(existing_subject_id.get("id"))
        existing_subject_meta = existing_subject_meta.json() if existing_subject_meta.status_code == 200 else {}

        self.__add_banner_image(api_data, data, existing_subject_meta)

        if existing_subject_id:
            info_message("{} has been imported before ({}). Updating".format(api_data["name"], existing_subject_id["id"]))
            resp = self.client.update_subject_page(existing_subject_id["id"], api_data)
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

    def __is_same_image(self, img1_path, img2_path):
        img1_hash = hashlib.sha1()
        with open(img1_path, "rb") as f:
            img1_hash.update(f.read())

        img2_hash = hashlib.sha1()
        with open(img2_path, "rb") as f:
            img2_hash.update(f.read())

        return img1_hash.hexdigest() == img2_hash.hexdigest()

    def __download_image(self, image_url, dest_path):
        p = Popen(shlex.split("wget -O {} {}".format(dest_path, image_url)), stdout=PIPE, stderr=PIPE)
        p.wait()
        return dest_path

    def __prepare_banner_image(self, image_url, existing_id, existing_url, api_data):
        old_img_path = "/tmp/old".format(os.path.basename(existing_url))
        self.__download_image(existing_url, old_img_path)

        new_img_name = "/tmp/{}".format(os.path.basename(image_url))
        self.__download_image(image_url, new_img_name)

        if self.__is_same_image(old_img_path, new_img_name):
            return existing_id

        title = api_data.get("name")
        alt_text = "banner bilde for {}".format(title)
        tags = []
        caption = alt_text
        language = "nb"
        license = "copyrighted"
        origin = image_url
        rightsholders = []
        resp = self.image_client.upload_image(new_img_name, title, alt_text, tags, caption, language, license, origin, rightsholders)
        return resp.get("id")

    def __get_image_meta_from_nid(self, banner_image_nid):
        image_id = self.image_intern_client.get_id_from_external_id(banner_image_nid)
        if not image_id:
            try:
                image_id = self.image_intern_client.import_image(banner_image_nid)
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
            return {
                "type": "brightcove",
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

