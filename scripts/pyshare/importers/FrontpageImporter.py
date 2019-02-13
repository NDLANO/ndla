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
from ..ndla_utils import info_message, warning_message, milestone_message, fail_with_message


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
        headers = list(rows[0].keys())
        return {header: [row[header] for row in rows] for header in headers}

    def __read_csv_file(self, csv_file):
        with open(csv_file, "r") as f:
            return self.get_columns(list(csv.DictReader(f)))

    def __convert_to_api_model(self, schema_data):
        subject_node_id = schema_data["Node id til faget"][0]
        name = schema_data["Navn"][0]
        filters = schema_data.get("Filter") if schema_data.get("Filter") is not None else []
        topical = next(iter(schema_data["Aktuelt"]), None)
        display_in_two_columns = schema_data.get("Dobbel kolonne i visning")[0] if schema_data.get("Dobbel kolonne i visning") is not None else None
        layout = schema_data.get("Layout")[0] if schema_data.get("Layout") is not None else "enkel"
        most_read = schema_data["Mest brukt"]
        facebook = next(iter(schema_data["Facebook"]), None)
        editors_choices = schema_data["Litt forskjellig fra faget"]
        twitter = next(iter(schema_data["Twitter"]), None)
        about_title = schema_data["Om faget: overskrift"]
        about_description = schema_data["Om faget: tekst"]
        about_visual_element = next(iter(schema_data["Om faget: bilde eller brightcove video"]), None)
        latest_content = schema_data["Nytt innhold"]
        go_to = schema_data["Gå direkte til"]
        meta_description = schema_data.get("Metatekst", [])

        return {
            "externalId": subject_node_id,
            "name": name,
            "filters": filters,
            "topical": self.__to_taxonomy_id(topical),
            "layout": self.__to_layout(layout, display_in_two_columns),
            "mostRead": self.__list_of_nids_to_taxonomy_id(most_read),
            "facebook": facebook,
            "editorsChoices": self.__list_of_nids_to_taxonomy_id(editors_choices),
            "twitter": twitter,
            "about": self.__to_about(about_title, about_description, about_visual_element),
            "latestContent": self.__list_of_nids_to_taxonomy_id(latest_content),
            "goTo": [id for id in set(map(self.__to_resource_type_id, go_to)) if id is not None],
            "metaDescription": self.__to_meta_description(meta_description)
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

    @staticmethod
    def __get_category(schema_data):
        return schema_data["Kategori for faget"][0]

    @staticmethod
    def __empty_frontpage():
        return {
            "topical": [],
            "categories": [
                {"name": "studiespesialiserende", "subjects": []},
                {"name": "fellesfag", "subjects": []},
                {"name": "yrkesfag", "subjects": []}
            ]
        }

    def __get_taxonomy_subject(self, subject_name):
        subjects = self.tax_client.get_subjects().json()
        taxonomy_subject = []
        for subject in subjects:
            if subject_name.lower() == subject["name"].lower():
                taxonomy_subject += [subject]

        if len(taxonomy_subject) > 1:
            fail_with_message("Found more than one matching subject for '{}'. Bailing out.".format(subject_name))
        elif len(taxonomy_subject) == 0:
            fail_with_message("Couldn't find subject '{}' in taxonomy. Bailing out.".format(subject_name))

        return taxonomy_subject[0]

    def __update_frontpage_links(self, taxonomy_subject, subject_id, subject_category, subject_filters):
        frontpage = self.client.get_frontpage_data()
        frontpage = frontpage.json() if frontpage.status_code == 200 else self.__empty_frontpage()

        taxonomy_subject["contentUri"] = "urn:frontpage:{}".format(subject_id)
        resp = self.tax_client.update_subject(taxonomy_subject["id"], taxonomy_subject)
        if resp.status_code < 200 or resp.status_code >= 300:
            warning_message("Failed to update subject contentUri for subject '{}'".format(taxonomy_subject["id"]))

        fp_categories = [x["name"] for x in frontpage["categories"]]
        if not subject_category.lower() in fp_categories:
            fail_with_message("'{}' is not a valid frontpage category. Must be one of '{}'".format(subject_category, ", ".join(fp_categories)))

        category = next(iter([cat for cat in frontpage["categories"] if cat["name"] == subject_category.lower()]), None)
        if not category:
            fail_with_message("Couldnt find subject category '{}'. This is a bug".format(subject_category))

        subject = next(iter([subject for subject in category["subjects"] if subject["id"] == taxonomy_subject["id"]]), None)
        if not subject:
            subject = {"id": taxonomy_subject["id"], "filters": []}
            category["subjects"].append(subject)

        subject["filters"] = subject_filters

        resp = self.client.update_frontpage_data(frontpage)
        if resp.status_code < 200 or resp.status_code >= 300:
            fail_with_message("Failed to update frontpage-api frontpage ({}) message was: '{}'".format(resp.status_code, resp.text))
        milestone_message("Successfully updated frontpage-api frontpage")

    def __import_subject(self, csv_file):
        data = self.__read_csv_file(csv_file)
        api_data = self.__convert_to_api_model(data)
        existing_subject_id = self.client.get_subject_page_id_from_external(api_data["externalId"])

        existing_subject_id = existing_subject_id.json() if existing_subject_id.status_code == 200 else {}
        existing_subject_meta = self.client.get_subject_page(existing_subject_id.get("id"))
        existing_subject_meta = existing_subject_meta.json() if existing_subject_meta.status_code == 200 else {}

        taxonomy_subject = self.__get_taxonomy_subject(api_data["name"])
        api_data["filters"] = self.__list_of_filters_to_taxonomy_id(taxonomy_subject, api_data.get("filters"))

        self.__add_banner_image(api_data, data, existing_subject_meta)

        api_data["goTo"] = [] # only temporary until more fields are supported

        if existing_subject_id:
            info_message("{} has been imported before ({}). Updating".format(api_data["name"], existing_subject_id["id"]))
            resp = self.client.update_subject_page(existing_subject_id["id"], api_data)
        else:
            info_message("Creating new subject page for {}".format(api_data["name"]))
            resp = self.client.create_subject_page(api_data)

        if resp.status_code != 200:
            fail_with_message("Failed to import from schema {} ({}): {}".format(csv_file, resp.status_code, resp.text))
            return
        else:
            milestone_message("Successfully imported subject from schema {}: {}".format(csv_file, resp.json()["id"]))
            existing_subject_id["id"] = resp.json()["id"]

        self.__update_frontpage_links(taxonomy_subject, resp.json().get("id", existing_subject_id["id"]), self.__get_category(data), api_data["filters"])

    def __list_of_filters_to_taxonomy_id(self, taxonomy_subject, filters):
        taxonomy_filters = []
        if len(filters) > 0:
            tax_subject_filters = self.tax_client.get_subject_filters(taxonomy_subject["id"])
            tax_subject_filters = tax_subject_filters.json() if tax_subject_filters.status_code == 200 else {}
            url_filters = ([filter for filter in tax_subject_filters if filter["name"] in filters])
            for url_filter in url_filters:
                taxonomy_filters.append(url_filter["id"])
        return list(set(taxonomy_filters))

    @staticmethod
    def __to_layout(layout, display_in_two_columns):
        layouts = {
            "enkel": "single",
            "dobbel": "double",
            "stablet": "stacked"
        }
        if display_in_two_columns is not None:
            return layouts.get("dobbel" if display_in_two_columns.lower() == "ja" else "enkel")
        else:
            return layouts.get(layout, "single")

    def __to_taxonomy_id(self, nid):
        resource_urn = "urn:resource:{one}{nid}"
        topic_urn = "urn:topic:{one}{nid}"

        resource = self.__get_taxonomy_id(self.tax_client.get_resource, resource_urn.format(one="", nid=nid),
                                          resource_urn.format(one="1:", nid=nid))
        if resource is not None:
            return resource

        topic = self.__get_taxonomy_id(self.tax_client.get_topic, topic_urn.format(one="", nid=nid),
                                          topic_urn.format(one="1:", nid=nid))
        if topic is not None:
            return topic

        if nid != "":
            warning_message("resource/topic med node id {} finnes ikke i taksonomi!".format(nid))
        return None

    def __get_taxonomy_id(self, method, url1, url2):
        tax_response = method(url1)
        if tax_response.status_code == 200 and len(tax_response.content) > 0:
            return url1
        tax_response = method(url2)
        if tax_response.status_code == 200 and len(tax_response.content) > 0:
            return url2
        return None

    def __list_of_nids_to_taxonomy_id(self, nids):
        ids = list(map(self.__to_taxonomy_id, nids))
        return [id for id in ids if id]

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

        try:
            size = os.path.getsize(dest_path)
            if size == 0:
                return None
        except:
            return None

        return dest_path

    def __prepare_banner_image(self, image_url, existing_id, existing_url, api_data):
        new_img_name = "/tmp/{}".format(os.path.basename(image_url))
        if not self.__download_image(image_url, new_img_name):
            warning_message("Failed to download new banner image '{}'. Using old image".format(image_url))
            return existing_id or next(iter(self.image_client.search_images().get("results", [])), {}).get("id")

        if existing_url:
            old_img_path = "/tmp/old".format(os.path.basename(existing_url))
            self.__download_image(existing_url, old_img_path)

            if self.__is_same_image(old_img_path, new_img_name):
                return existing_id

        title = api_data.get("name")
        alt_text = "banner bilde for {}".format(title)
        tags = []
        caption = alt_text
        language = "nb"
        license = "COPYRIGHTED"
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

    def __to_about(self, schema_about_title, schema_about_description, schema_about_visual_element):
        languages = {"0": "nb", "1": "nn", "2": "en"}
        about = []
        if not schema_about_visual_element or not schema_about_description or not schema_about_title:
            return about

        if len(schema_about_title) != len(schema_about_description):
            fail_with_message("Different number of arguments in about title and about description")

        for k in range(len(schema_about_title)):
            if not schema_about_title[k] or not schema_about_description[k]:
                continue
            else:
                about.append({
                    "title": schema_about_title[k],
                    "description": schema_about_description[k],
                    "language": languages.get("{}".format(k)),
                    "visualElement": self.__to_visual_element(schema_about_visual_element)
                })

        return about

    def __to_meta_description(self, meta_description):
        languages = {"0": "nb", "1": "nn", "2": "en"}
        meta = []

        if not meta_description:
            return meta

        for m in range(len(meta_description)):
            if not meta_description[m]:
                continue
            else:
                meta.append({
                    "metaDescription": meta_description[m],
                    "language": languages.get("{}".format(m))
                })

        return meta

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
            raise Exception("Ressurs type navn er ugyldig. Må være en av '{}'".format(", ".join(list(name_to_id_map.keys()))))
        return name_to_id_map.get(resourceTypeName, None)

